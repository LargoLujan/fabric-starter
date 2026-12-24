"""The other way in of the live data: an Eventstream, where events are sent one by one instead of leaving files.

It has one source (a custom endpoint, with an address where anything can send its events), one SQL operator that gives each
value as text, and one destination: the bronze table. The key of the address is read each time it is needed, stays in memory,
and is never printed or saved.
"""
import base64
import hashlib
import hmac
import json
import time
import urllib.error
import urllib.parse
import urllib.request

import definitions
import house
from fabric import api, in_time, run, stop

JSON = {"type": "Json", "properties": {"encoding": "UTF8"}}
SOURCE, OPERATOR, STREAM, DESTINATION = "app", "as_text", "events_as_text", "bronze"
ADDED = {"eventprocessedutctime", "partitionid", "eventenqueuedutctime"}  # the columns that Fabric adds in the table
BATCH, BATCH_BYTES = 500, 200_000  # events in each sending: the limit of the service is one megabyte
LOST = "What is not JSON is lost at the Eventstream, and Fabric does not say it."
CLOSED = ("WARNING: the way in of the events is closed. This guide closed it for a moment, to make silver again, and it had to stop before it opened it. "
          "What is sent waits, one day at most: after that it is lost. To open it now: resume")
GOING = {"Pausing": "Paused", "Resuming": "Running", "Creating": "Running"}  # what it is doing, and how it will be. Until then, Fabric takes no other order


def used(live):
    return live.get("via", "files") != "files"


def query(plan):
    """Each value as text, with the name that it has in bronze. A lakehouse takes the types of the first event, and loses
    without a word each later event with a value that does not fit: with everything as text, all of them fit."""
    live = plan["live"]
    lines = [f"    TRY_CAST([{column['original']}] AS nvarchar(max)) AS [{name}]" for name, column in live["columns"].items()]
    lines += ["    TRY_CAST([_sent] AS nvarchar(max)) AS [_source]", "    CAST(EventEnqueuedUtcTime AS nvarchar(max)) AS [_arrived_at]"]
    return "SELECT\n" + ",\n".join(lines) + f"\nINTO [{STREAM}]\nFROM [{live['stream']}-stream]"


def topology(plan, workspace_id, item_id):
    live = plan["live"]
    first = f"{live['stream']}-stream"
    where = house.destination(plan, workspace_id, item_id) if house.used(live) else {"type": "Lakehouse", "properties": {
        "workspaceId": workspace_id, "itemId": item_id, "schema": plan["layers"]["bronze"], "deltaTable": live["table"], "minimumRows": 1, "maximumDurationInSeconds": 60}}
    return {
        "sources": [{"name": SOURCE, "type": "CustomEndpoint", "properties": {}}],
        "destinations": [{"name": DESTINATION, "type": where["type"], "inputNodes": [{"name": STREAM}], "properties": {**where["properties"], "inputSerialization": JSON}}],
        "streams": [{"name": first, "type": "DefaultStream", "properties": {}, "inputNodes": [{"name": SOURCE}]},
                    {"name": STREAM, "type": "DerivedStream", "properties": {"inputSerialization": JSON}, "inputNodes": [{"name": OPERATOR}]}],
        "operators": [{"name": OPERATOR, "type": "SQL", "inputNodes": [{"name": first}], "properties": {
            "query": query(plan), "advancedSettings": {"eventsOutOfOrderPolicy": "Adjust", "eventsOutOfOrderMaxDelayInSeconds": 0, "eventsLateArrivalMaxDelayInSeconds": 5}}}],
        "compatibilityLevel": "1.1"}


def write(target, plan, state):
    where = state["workspace_id"]
    definitions.write(target / "eventstream.json", topology(plan, where, state["items"]["live_base" if house.used(plan["live"]) else "lakehouse"]))
    definitions.write(target / "eventstreamProperties.json", {"retentionTimeInDays": 1, "eventThroughputLevel": "Low"})


def address(project):
    return f"workspaces/{project.state['workspace_id']}/eventstreams/{project.state['items']['live_stream']}"


def nodes(project):
    """The parts of the Eventstream, as Fabric has them now."""
    return api("fabric", f"{address(project)}/topology")


def destination(project):
    found = next((one for one in nodes(project)["destinations"] if one["name"] == DESTINATION), None)
    return found or stop(f"the Eventstream has lost its destination '{DESTINATION}': somebody changed it in Fabric. Look at it here: {project.link('live_stream')}")


def wait_for(project, wanted, seconds=420):
    """Wait until the destination is as wanted (Running or Paused), and return how it is at the end. If this command has to end before, Fabric goes on
    with it, and the same command waits for it again."""
    until = time.time() + seconds
    while True:
        status = destination(project)["status"]
        if status in (wanted, "Failed", "Error") or time.time() > until:
            return status
        in_time(what="the Eventstream goes on with it in Fabric")
        time.sleep(8)


def switch(project, wanted):
    """Close the way to bronze, or open it again where it was. What is sent in the meantime waits in the Eventstream, one day at most."""
    found = destination(project)
    if (wait_for(project, GOING[found["status"]]) if found["status"] in GOING else found["status"]) == wanted:  # it was, or an earlier command had asked for it
        return wanted
    path = f"{address(project)}/destinations/{found['id']}/"
    if wanted == "Paused":
        code, text = run("api", "-A", "fabric", path + "pause", "-X", "post")
    else:
        code, text = run("api", "-A", "fabric", path + "resume", "-X", "post", "-i", '{"startType": "WhenLastStopped"}')
    if code or '"status_code": 200' not in text:
        stop(f"Fabric did not do it.\n{text[-600:]}")
    return wait_for(project, wanted)


def key(project):
    """Where to send, and a signature that is worth ten minutes. The key itself does not leave this function."""
    if run("config", "get", "debug_enabled")[1].strip().lower() == "true":
        stop("the Fabric CLI is writing everything it receives in a file, and the key of the Eventstream would stay there. Turn that off first: fab config set debug_enabled false")
    source = next((one for one in nodes(project)["sources"] if one["name"] == SOURCE), None)
    if not source:
        stop(f"the Eventstream has lost its source '{SOURCE}': somebody changed it in Fabric. Look at it here: {project.link('live_stream')}")
    found = api("fabric", f"{address(project)}/sources/{source['id']}/connection")
    parts = dict(part.split("=", 1) for part in found["accessKeys"]["primaryConnectionString"].split(";") if part)
    place = f"https://{found['fullyQualifiedNamespace']}/{found['eventHubName']}"
    return f"{place}/messages", sign(place, parts["SharedAccessKeyName"], parts["SharedAccessKey"], int(time.time()) + 600)


def sign(place, name, secret, until):
    quoted = urllib.parse.quote_plus(place.lower())
    signature = base64.b64encode(hmac.new(secret.encode(), f"{quoted}\n{until}".encode(), hashlib.sha256).digest())
    return f"SharedAccessSignature sr={quoted}&sig={urllib.parse.quote_plus(signature)}&se={until}&skn={name}"


def batches(lines):
    batch, size = [], 0
    for line in lines:
        length = len(line.encode("utf-8")) + 50
        if batch and (len(batch) == BATCH or size + length > BATCH_BYTES):
            yield batch
            batch, size = [], 0
        batch.append(line)
        size += length
    if batch:
        yield batch


def post(url, signature, batch):
    """Send some events. If the answer does not come, they are sent again: a repeated one enters bronze twice and silver once."""
    body = json.dumps([{"Body": line} for line in batch]).encode("utf-8")
    for wait in (3, 10, 20, 0):
        request = urllib.request.Request(url, body, {"Authorization": signature, "Content-Type": "application/vnd.microsoft.servicebus.json"})
        try:
            with urllib.request.urlopen(request, timeout=30):
                return None
        except urllib.error.HTTPError as error:
            reason = f"it answered {error.code} ({error.reason})"
            if error.code in (400, 403, 413):
                return reason
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            reason = f"this computer could not reach it ({getattr(error, 'reason', error)})"
        time.sleep(wait)
    return reason


def send(project, lines, sent):
    """Send the events, each one as one line of JSON. sent(number) writes down how many have gone, and that they begin to go."""
    url, signature = key(project)
    total = 0
    sent(total)
    for batch in batches(lines):
        if problem := post(url, signature, batch):
            stop(f"the Eventstream did not take the events: {problem}. {total} of {len(lines)} were sent. Send the file again: it goes on from there.")
        total += len(batch)
        sent(total)


def commits(project):
    """The writings that bronze has had: with one more, something has entered."""
    live = project.state["live"]
    code, text = run("ls", f"{project.path('lakehouse')}/Tables/{project.plan['layers']['bronze']}/{live['table']}/_delta_log")
    return set() if code else {name for name in text.split() if name.endswith(".json")}


def arrived(project, before, seconds=120):
    """Wait until bronze has something new. The seconds that it took, or None."""
    began = time.time()
    while time.time() - began < seconds:
        if commits(project) - before:
            return round(time.time() - began)
        time.sleep(3)
    return None
