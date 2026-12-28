"""Fabric connections: find one, say how to create one of any type, and look at what is behind it.

A connection is the address of a source together with its sign-in, and Fabric keeps both. This file never sees a
password and never asks for one: what needs a sign-in is created by the person, in Fabric.
"""
import hashlib
import json
import pathlib
import re
import tempfile
import time
import urllib.parse

import definitions
import sources
from fabric import api, run_once, stop

DOORS = {  # how Power Query opens each type of connection. {0} and {1} are the parts of its address
    "SQL": "Sql.Database({0}, {1})", "PostgreSQL": "PostgreSQL.Database({0}, {1})", "MySql": "MySQL.Database({0}, {1}, [ReturnSingleDatabase = true])",
    "Oracle": "Oracle.Database({0}, [HierarchicalNavigation = true])", "OData": 'OData.Feed({0}, null, [Implementation = "2.0"])', "Web": "Web.Contents({0})",
    "SharePoint": "SharePoint.Files({0}, [ApiVersion = 15])", "AzureBlobs": "AzureStorage.Blobs({0})", "AzureDataLakeStorage": "AzureStorage.DataLake({0})",
    "Lakehouse": "Lakehouse.Contents([HierarchicalNavigation = true])", "Warehouse": "Fabric.Warehouse([HierarchicalNavigation = true])",
}
SIGN_IN = {
    "Anonymous": "without a sign-in", "Basic": "user and password", "OAuth2": "your account, with its own sign-in window", "Key": "a key", "ServicePrincipal": "an application of your company",
    "WorkspaceIdentity": "the identity of the workspace", "SharedAccessSignature": "a SAS token", "Windows": "a Windows user", "KeyPair": "a pair of keys",
}
KNOWN_AS = {  # what people call them, when it is not the name that Fabric uses
    "SQL": "SQL Server, Azure SQL", "MySql": "MySQL", "Web": "web address, API, JSON, CSV", "SharePoint": "SharePoint files and lists", "Cds": "Dataverse, Dynamics 365",
    "AzureBlobs": "Azure Blob Storage", "AzureDataLakeStorage": "Azure Data Lake", "GoogleBigQuery": "BigQuery", "AmazonS3": "S3",
}
IN_SPANISH = {"Basic": "Básica", "Key": "Key", "OAuth2": "OAuth 2.0", "ServicePrincipal": "Entidad de servicio", "SharedAccessSignature": "Firma de acceso compartido (SAS)"}  # how Fabric in Spanish calls each way of signing in
PORTAL = "https://app.fabric.microsoft.com, the gear at the top on the right, and then 'Manage connections and gateways' ('Administrar conexiones y puertas de enlace' in Spanish)"


def pages(path):
    """Every page of a list that Fabric gives in pages."""
    found, page = [], None
    while True:
        answer = api("fabric", path, page=page)
        found += answer["value"]
        there = urllib.parse.parse_qs(urllib.parse.urlsplit(answer.get("continuationUri") or "").query)  # the address of the next page, which has to arrive as Fabric gives it
        page = there.get("continuationToken", [None])[0] or answer.get("continuationToken")  # without an address, as fab does when it follows the pages itself
        if not page:
            return found


def every():
    """All the connections this person can use."""
    return pages("connections")


def known_as(kind):
    return f"{kind} ({KNOWN_AS[kind]})" if kind in KNOWN_AS else kind


def has(words, text):
    """Whether a text has all the words, with or without spaces between them."""
    text = text.casefold()
    return all(word in text or word in text.replace(" ", "") for word in " ".join(words).casefold().split())


def describe(connection):
    sign_in = (connection.get("credentialDetails") or {}).get("credentialType")
    return f"{connection['displayName'] or connection['id']} | {known_as(connection['connectionDetails']['type'])} | {connection['connectionDetails'].get('path') or ''} | {SIGN_IN.get(sign_in, sign_in or 'unknown sign-in')}"


def search(words):
    """Print the connections that have these words in the name, the type or the address."""
    found = [connection for connection in every() if has(words, describe(connection))]
    print(f"{len(found)} connections" + (" (name | type | address | sign-in)" if found else ". You can create one: see connection-types"))
    for connection in sorted(found, key=describe)[:30]:
        print(" ", describe(connection))
    if len(found) > 30:
        print("  ... Add words to --search to see fewer: part of the name, of the type or of the address")


def find(text):
    """One connection, by its id or its name. Fabric sometimes adds the name of the person at the end."""
    all_of_them = every()
    for same in (lambda one: one["id"] == text, lambda one: one["displayName"] == text, lambda one: (one["displayName"] or "").casefold().startswith(text.casefold())):
        if found := [connection for connection in all_of_them if same(connection)]:
            if len(found) > 1:
                stop(f"there are {len(found)} connections called like that. Use the id of one of them:\n" + "\n".join(f"{connection['id']} | {describe(connection)}" for connection in found[:10]))
            return found[0]
    stop(f"there is no connection called '{text}', or you cannot use it. See the ones you have with: connections --search ...")


def types():
    return pages("connections/supportedConnectionTypes?showAllCreationMethods=true")


def print_types(words):
    """What Fabric asks for each type of connection, said by Fabric itself."""
    found = [kind for kind in types() if has(words, known_as(kind["type"]))]
    print(f"{len(found)} types of connection")
    if len(found) > 12:
        return print("  " + ", ".join(known_as(kind["type"]) for kind in found) + "\nAdd words to --search to see what each one asks for")
    for kind in found:
        for method in kind["creationMethods"]:
            fields = ", ".join(field["name"] + ("" if field["required"] else " (optional)") + (f" (one of: {', '.join(values)})" if (values := list(filter(None, field.get("allowedValues") or []))) else "") for field in method["parameters"]) or "nothing"
            print(f"  {known_as(kind['type'])}" + (f", method {method['name']}" if len(kind["creationMethods"]) > 1 else "") + f". It asks for: {fields}")
        print(f"    Sign-in: {'; '.join(f'{name} ({SIGN_IN[name]})' if name in SIGN_IN else name for name in kind['supportedCredentialTypes'])}")


def connect(folder, name, type_name, fields, sign_in):
    """Create a connection without a sign-in, or say exactly how the person creates it in Fabric."""
    kind = next((kind for kind in types() if kind["type"].casefold() == type_name.casefold()), None) or stop(f"Fabric has no type of connection called '{type_name}'. See them with: connection-types --search ...")
    method = next((method for method in kind["creationMethods"] if set(fields) <= {field["name"] for field in method["parameters"]} and {field["name"] for field in method["parameters"] if field["required"]} <= set(fields)), None)
    if not method:
        stop(f"the fields of {kind['type']} are not these ones. It asks for: " + " or ".join(", ".join(field["name"] + ("" if field["required"] else " (optional)") for field in method["parameters"]) for method in kind["creationMethods"]))
    if sign_in not in kind["supportedCredentialTypes"]:
        stop(f"{kind['type']} does not accept the sign-in '{sign_in}'. It accepts: {', '.join(kind['supportedCredentialTypes'])}")
    connections = every()
    if any(connection["displayName"] == name for connection in connections):
        stop(f"there is already a connection called '{name}'. Use it, or choose another name.")
    made = pathlib.Path(folder, "connection.json")
    if made.exists() and any(connection["id"] == json.loads(made.read_text(encoding="utf-8"))["id"] for connection in connections):
        stop(f"this project already created a connection, {json.loads(made.read_text(encoding='utf-8'))['name']}. Use it, or use another project folder.")
    if sign_in != "Anonymous":
        print(f"This connection needs a sign-in ({SIGN_IN.get(sign_in, sign_in)}), and only the person can do that part. In Fabric:")
        print(f"1. Open {PORTAL}\n2. New ('Nuevo' in Spanish), and then Cloud ('Nube'). If the data is in a server inside the company, On-premises ('Local'): it needs a gateway that somebody has already installed")
        print(f"3. Connection name: {name}\n4. Connection type: {kind['type']} (the list can have a longer name, such as SQL Server for SQL)")
        print("\n".join(f"5. {field}: {value}" for field, value in fields.items()))
        spanish = f" ('{IN_SPANISH[sign_in]}' in Spanish)" if sign_in in IN_SPANISH else ""
        account = "Then Edit credentials ('Editar credenciales'), and the person signs in with their account in the window that opens. If it does not open, the browser is blocking it"
        print(f"6. Authentication method: {sign_in}{spanish}. {account if sign_in == 'OAuth2' else 'The password or the key is written there by the person. Never in this conversation'}\n7. Create\nThen find it with: connections --search \"{name}\"")
        return
    body = lambda skip: {
        "connectivityType": "ShareableCloud", "displayName": name, "privacyLevel": "Public",
        "connectionDetails": {"type": kind["type"], "creationMethod": method["name"], "parameters": [{"name": field["name"], "dataType": field["dataType"], "value": fields[field["name"]]} for field in method["parameters"] if field["name"] in fields]},
        "credentialDetails": {"singleSignOnType": "None", "connectionEncryption": "NotEncrypted", "skipTestConnection": skip, "credentials": {"credentialType": "Anonymous"}}}
    try:
        answer, said = api("fabric", "connections", body(False)), "Created, and Fabric has reached the source"
    except SystemExit as error:
        if kind["type"] != "Web" or "(404)" not in str(error):
            raise
        # The address of an API alone often answers 404 Not Found: its data is in the addresses below it, which look opens
        answer, said = api("fabric", "connections", body(True)), "Created. Its address alone answers 404 Not Found, as the start of many APIs does: look opens the addresses below it"
    definitions.write(made, {"id": answer["id"], "name": name})
    print(f"{said}: {describe(answer)}")


def table_of(connection, query):
    """The table that a query opens, as a copy asks for it: its kind, its database, its schema and its name. Or a text: why a copy cannot open it.

    A copy goes to the source without Power Query, so it only knows whole tables, and not every type of connection has been tried.
    """
    kind, path = connection["connectionDetails"]["type"], connection["connectionDetails"].get("path") or ""
    if kind == "SharePoint":
        return "a copy gives the columns of a list other names, and does not read a file as a table"
    if kind == "OData":
        return "a copy from OData guesses each type from the first row, and fails if that row has something empty"
    if kind != "SQL":
        return f"this guide has only tried the copies with SQL, and not with {kind}"
    lines = [line.strip().rstrip(",") for line in query.split("\n")]
    if query.lstrip().startswith("(") or not all(re.fullmatch(r'(let|in|Step\d+|Source = .*|Step\d+ = \w+\{\[.*\]\}\[Data\])', line) for line in lines):
        return "the table comes from a query of your own, and a copy only opens whole tables"
    found = {field: value.replace('""', '"') for line in lines if line.startswith("Step") for field, value in re.findall(r'(\w+) = "((?:[^"]|"")*)"', line)}
    server, _, database = path.partition(";")
    if "fabric.microsoft.com" in server:
        return "it is a table in Fabric: give its address in Fabric, and not a connection"
    if not {"Schema", "Item"} <= set(found) or not (database or found.get("Name")):
        return "the query does not name one table"
    return {"kind": "AzureSql" if ".database.windows.net" in server.lower() else "SqlServer", "database": database or found["Name"], "schema": found["Schema"], "table": found["Item"]}


def count(workspace, connection, queries, schema="", second=""):
    """How many rows the source has now, asked from outside the copy that brings them.

    For a dataflow, also what it needs before it exists: the schema where it writes, and the place of its two connections.
    """
    code = "\n".join(["import json", "from pyspark.sql import functions as F", f"connection = {json.dumps(connection)}", definitions.ASK,
                      f"queries = json.loads({json.dumps(json.dumps(queries))})",
                      'answer = {"rows": {name: ask("#table(type table [rows = Int64.Type], {{Table.RowCount(" + query + ")}})").first()["rows"] for name, query in queries.items()}}',
                      *([f"""
import requests

notebookutils.fs.mkdirs({json.dumps(schema)})
known = requests.get("https://api.powerbi.com/v2.0/myorg/me/gatewayClusterDatasources", headers={{"Authorization": "Bearer " + notebookutils.credentials.getToken("pbi")}})
known.raise_for_status()
answer["places"] = {{one["id"]: one["clusterId"] for one in known.json()["value"] if one["id"] in {json.dumps([connection, second])}}}"""] if schema else []),
                      "notebookutils.notebook.exit(json.dumps(answer))"])
    return run_once(workspace, code, old=1200)  # if a command had to end while the copy went on, the next one can read what this one asked


def door(connection, address):
    """The first step of the query, what is left of the address, the name of the file if it is one, and the parts of a web address.

    In SharePoint, Lists/ and the name of a list opens that list; Lists/ alone, the names of the lists. Any other address is a file.
    A part of a web address can change from page to page: page={1+1} is 1, 2, 3...; offset={0+100} is 0, 100, 200...; cursor={next} is the
    token that each answer gives for the next page ({next:*}: and * the first time). The first page is read to look at the source; the
    query reads them all. Without any of them, the pages are found when the source is looked at: a link to the next one, or a header Link.
    """
    kind, path = connection["connectionDetails"]["type"], connection["connectionDetails"].get("path") or ""
    if address.lower().endswith(".pq"):
        file = pathlib.Path(address)
        if not file.is_file():
            stop(f"the file {address} does not exist.")
        return [["(" + file.read_text(encoding="utf-8-sig").strip() + ")", ""]], "", file.stem, None
    if kind not in DOORS:
        stop(f"this guide does not know how Power Query opens a connection of type {kind}. Write the query in a file that ends in .pq, with the address of the connection ({path or 'it has none'}), and use that file instead of the name of the table.")
    if kind == "Web":
        rest = address[len(path):] if address.startswith(path) else address
        rest, inside = re.fullmatch(r"(.+?\.xls[xm]?)/(.+)", rest, re.IGNORECASE).groups() if re.search(r"\.xls[xm]?/.", rest, re.IGNORECASE) else (rest, "")
        where, _, asked = rest.partition("?")
        asked = dict(urllib.parse.parse_qsl(asked, keep_blank_values=True))
        growing = [name for name, value in asked.items() if sources.COUNTER.fullmatch(value) or sources.CURSOR.fullmatch(value)]
        if len(growing) > 1:
            stop(f"only one part of the address can change from page to page, and there are {len(growing)}: {', '.join(growing)}.")
        pages, rest = None, dict(asked)
        if growing:
            name = growing[0]
            if counter := sources.COUNTER.fullmatch(asked[name]):
                start, step = map(int, counter.groups())
                if not step:
                    stop(f"{name} has to grow from page to page: {{{start}+0}} would ask for the same page each time.")
                pages, asked[name] = {"by": "counter", "name": name, "start": start, "step": step}, str(start)
            else:
                pages = {"by": "cursor", "name": name, "field": None, "start": sources.CURSOR.fullmatch(asked[name]).group(1) or None}
                asked = {key: value for key, value in asked.items() if key != name} | ({name: pages["start"]} if pages["start"] else {})
            del rest[name]
        options = ([f"RelativePath = {sources.m_value(where.lstrip('/'))}"] if where.strip("/") else []) + ([f"Query = [{', '.join(f'{sources.m_name(name)} = {sources.m_value(value)}' for name, value in asked.items())}]"] if asked else [])
        step = f"Web.Contents({sources.m_value(path)}" + (f", [{', '.join(options)}]" if options else "") + ")"
        web = {"base": path, "relative": where.lstrip("/"), "asked": rest, "pages": pages}
        return [[step, ""]], inside, (where or path.split("?")[0]).rstrip("/").split("/")[-1], web
    if kind == "SharePoint" and re.match(r"lists(/|$)", address, re.IGNORECASE):  # the lists of the site, by their title, and not its files
        return [[f'SharePoint.Tables({sources.m_value(path)}, [Implementation = "2.0", ViewMode = "Default"])', ""]], address[6:], "", None
    parts = path.split(";")
    if kind == "SQL" and len(parts) == 1:
        return [[f"Sql.Databases({sources.m_value(parts[0])})", ""]], address, "", None
    return [[DOORS[kind].format(*map(sources.m_value, [*parts, ""])), ""]], address, "", None


def look(workspace, connection, addresses):
    """What is behind a connection, for each address: the names that come next, or the facts of one table.

    It runs in a notebook in that workspace, deleted at the end. The answers are kept for two hours, so that the plan does not ask again.
    """
    doors, here = {address: door(connection, address) for address in addresses}, pathlib.Path(__file__).parent
    memory, version = pathlib.Path(tempfile.gettempdir(), "fabric-starter"), hashlib.sha256((here / "inside.py").read_bytes() + (here / "sources.py").read_bytes()).hexdigest()
    files = {address: memory / (hashlib.sha256(json.dumps([connection["id"], doors[address], version]).encode()).hexdigest()[:24] + ".json") for address in addresses}
    answers = {address: json.loads(file.read_text(encoding="utf-8")) for address, file in files.items() if file.exists() and time.time() - file.stat().st_mtime < 7_200}
    if missing := [address for address in addresses if address not in answers]:
        print("Looking at the source from a temporary notebook, which is deleted at the end. It takes about two minutes...", flush=True)
        code = "\n".join(["import decimal, json, re, types", "from pyspark.sql import functions as F", f"connection = {json.dumps(connection['id'])}", definitions.ASK, f"TIDY = {json.dumps(definitions.TIDY)}",
                          "sources = types.ModuleType('sources')", f"exec({json.dumps((here / 'sources.py').read_text(encoding='utf-8'))}, sources.__dict__)", (here / "inside.py").read_text(encoding="utf-8"),
                          f"notebookutils.notebook.exit(json.dumps({{address: look(*start) for address, start in json.loads({json.dumps(json.dumps({address: doors[address] for address in missing}))}).items()}}))"])
        for address, answer in run_once(workspace, code).items():
            if "error" in answer:
                stop(explain(connection, address, answer["error"]))
            answers[address] = answer
            definitions.write(files[address], answer)
    return answers


def explain(connection, address, error):
    """The error of the source, with what to do when it is the usual one."""
    where = f"'{address}' in the connection '{connection['displayName']}'" if address else f"the connection '{connection['displayName']}'"
    if "Credentials are required" in error or "credential" in error.lower():
        return f"Fabric could not get into {where}. Either its sign-in is no longer valid, or the query goes to an address that is not the one of the connection ({connection['connectionDetails'].get('path')}). To sign in again: {PORTAL}, this connection, Settings, Edit credentials ('Editar credenciales' in Spanish).\n{error}"
    if "timeout" in error.lower() or "timed out" in error.lower():
        return f"{where} took too long to answer: there is a limit of about four minutes. Ask for less, with a .pq file that filters the rows.\n{error}"
    return f"could not read {where}.\n{error}"
