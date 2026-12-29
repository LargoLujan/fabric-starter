"""The live data in an Eventhouse: a KQL database that cleans the events when they enter and adds them up when somebody asks.

There is no notebook and nothing to turn on. An Eventstream leaves each event as text in the bronze table. An update policy
cleans it into another table, a materialized view keeps each event once, and a function adds up the windows of time.
"""
import ast
import json
import re

import definitions
import sources
from fabric import api, in_time, run_once, stop

ORDERS = {"y": "ymd", "d": "dmy", "M": "mdy"}  # the first letter of the format says in which order the date is written
KQL_TYPES = {"integer": "long", "decimal": "real", "date": "datetime", "datetime": "datetime", "text": "string"}
UNREAD = ("d.M.yyyy", "yyyyMMdd", "yyyy-M", "M/d/yyyy h:mm a", "M/d/yyyy h:mm:ss a")  # the formats of sources that as_moment does not read
OURS = ("_arrived_at", "_source", "_sent", "_why")  # the columns that this adds

HELPERS = r'''
// Texts with their type. What cannot be read stays empty: it is not lost, it is still in bronze
.create-or-alter function with (folder = "live") as_text(value: string) {
    replace_regex(value, @'^[\s\x{00a0}\x{202f}]+|[\s\x{00a0}\x{202f}]+$', '')
}

.create-or-alter function with (folder = "live") as_decimal(value: string, comma: bool) {
    let text = replace_regex(value, @'[\s€$£%\x{00a0}\x{202f}]', '');
    case(comma and text matches regex @'^-?(\d+|\d{1,3}(\.\d{3})+)(,\d+)?$', todouble(replace_string(replace_string(text, '.', ''), ',', '.')),
         not(comma) and text matches regex @'^-?(\d+|\d{1,3}(,\d{3})+)(\.\d+)?$', todouble(replace_string(text, ',', '')),
         real(null))
}

.create-or-alter function with (folder = "live") as_integer(value: string, comma: bool) {
    let number = as_decimal(value, comma);
    iff(value contains iff(comma, ',', '.') or isnull(number), long(null), tolong(number))
}

.create-or-alter function with (folder = "live") as_moment(value: string, order: string) {
    let clean = replace_regex(value, @'^[\s\x{00a0}\x{202f}]+|[\s\x{00a0}\x{202f}]+$', '');
    let part = extract_all(@'^(\d{1,4})[-/](\d{1,2})[-/](\d{1,4})(?:[T ](\d{1,2}):(\d{2})(?::(\d{2}(?:\.\d+)?))?)?$', clean)[0];
    let one = toint(part[0]);
    let two = toint(part[1]);
    let three = toint(part[2]);
    iff(clean matches regex @'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}', todatetime(clean), // as applications write them, with their time zone or without it
        iff(strlen(iff(order == 'ymd', tostring(part[0]), tostring(part[2]))) != 4, datetime(null), make_datetime(iff(order == 'ymd', one, three), iff(order == 'mdy', one, two), case(order == 'ymd', three, order == 'mdy', two, one), coalesce(toint(part[3]), 0), coalesce(toint(part[4]), 0), coalesce(todouble(part[5]), 0.0))))
}
'''


def used(live):
    return live.get("via") == "eventhouse"


def tables(live):
    """The names inside the KQL database, which has no schemas: the layer goes in the name."""
    return {"bronze": f"bronze_{live['table']}", "rows": f"silver_{live['table']}_rows", "silver": f"silver_{live['table']}", "gold": f"gold_{live['gold']}", "read": f"read_{live['table']}", "aside": f"aside_{live['table']}"}


def problems(plan):
    live, found = plan["live"], []
    named = [name for name, column in live["columns"].items() if column.get("format") in sources.NAMED]
    if named:
        found.append(f"With an Eventhouse, a date cannot have the name of the month: {', '.join(named)}.")
    if unread := [f"{name} ({column['format']})" for name, column in live["columns"].items() if column.get("format") in UNREAD]:
        found.append(f"With an Eventhouse, a date cannot be written with AM or PM, with points, as yyyyMMdd or without its day: {', '.join(unread)}.")
    if any(name in OURS for name in live["columns"]):
        found.append(f"With an Eventhouse, a column cannot be called {', '.join(OURS)}. Give it another name in live.columns.")
    for field in ("keep", "hot"):
        if not isinstance(live.get(field), int) or not 1 <= live[field] <= 36500:
            found.append(f"live.{field} has to be a number of days, from 1 to 36500.")
    if not found and live["hot"] > live["keep"]:
        found.append("live.hot cannot be more days than live.keep: what is not kept cannot be close at hand.")
    return found


def text(value):
    return "'" + str(value).replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ") + "'"


def named(name):
    """A name with spaces or accents goes in brackets."""
    return f"[{text(name)}]"


def to_kql(node):
    """The calculation of a total. A division is always with decimals, and by zero it is empty, as in the rest of the project."""
    if isinstance(node, ast.BinOp):
        left, right = to_kql(node.left), to_kql(node.right)
        if isinstance(node.op, ast.Div):
            return f"iff({right} == 0, real(null), todouble({left}) / {right})"
        return f"({left} {({ast.Add: '+', ast.Sub: '-', ast.Mult: '*'})[type(node.op)]} {right})"
    if isinstance(node, ast.UnaryOp):
        return f"(-{to_kql(node.operand)})"
    return named(node.id) if isinstance(node, ast.Name) else repr(node.value)


def reading(name, column):
    value, kind = f"raw_{name}", column["type"]
    if kind in ("integer", "decimal"):
        value = f"as_{kind}({value}, {'true' if column.get('decimal') == ',' else 'false'})"
    elif kind == "text":
        value = f"as_text({value})"
    else:
        value = f"as_moment({value}, '{ORDERS[column['format'][0]]}')"
    return f"{named(name)} = {value}"


def sums(plan):
    """Each total with its calculation. A count is the number of events. One with decimals is rounded: 6.6 and not 6.6000000000000005."""
    columns = plan["live"]["columns"]

    def total(words):
        whole = not re.search(r"[/.]", words) and not any(column["type"] == "decimal" and name in words for name, column in columns.items())
        calculation = f"sum({to_kql(sources.parse(words, columns))})"
        return calculation if whole else f"round({calculation}, 6)"

    return {measure["name"]: "count()" if "count" in measure else total(measure["sum"]) for measure in plan["live"]["measures"]}


def lookup(plan):
    """The columns of the table of the project that the events point to: it is read from the lakehouse, without copying it. If silver keeps its history, only
    the versions valid now. That is looked at in the table itself: in the plan it can be there before new-data makes it, or go away after."""
    join = plan["live"]["join"]
    if not join:
        return ""
    wanted = [name for name in plan["live"]["by"] if name not in plan["live"]["columns"]]
    if not wanted:
        return ""
    return (f"\n    | lookup kind=leftouter (external_table({text(join['table'])}) | where column_ifexists('_current', true)"
            f" | project {named(join['main_column'])} = {named(join['lookup_column'])}, {', '.join(map(named, wanted))}) on {named(join['main_column'])}")


def streams_of():
    import streams  # not above: it uses door, and door uses this
    return streams


def window_names(plan):
    return streams_of().words(plan)


def windows(plan):
    """The function of gold: it works out the windows each time, so an event that comes late is in its window as soon as it enters."""
    live, names, (start, end) = plan["live"], tables(plan["live"]), window_names(plan)
    totals = ", ".join(f"{named(name)} = {calculation}" for name, calculation in sums(plan).items())
    none = text(definitions.TEXTS[plan["language"]]["none"])
    kinds = streams_of().columns(plan)
    by = "".join(f", {named(name)} = iff(isempty({named(name)}), {none}, {named(name)})" if kinds[name]["type"] == "text" else f", {named(name)}" for name in live["by"])
    return f"""{names['silver']}{lookup(plan)}
    | summarize {totals}, _events = count() by {start} = bin({named(live['time'])}, {live['window']}m){by}
    | extend {end} = {start} + {live['window']}m"""


def schema(plan):
    """The whole database. Each line can be run again without losing anything: that is why it can be applied twice."""
    live, names = plan["live"], tables(plan["live"])
    columns = ", ".join(f"{named(name)}: {KQL_TYPES[column['type']]}" for name, column in live["columns"].items())
    texts = ", ".join(f"{named(name)}: string" for name in live["columns"])
    renamed = ", ".join(f"raw_{name} = {named(name)}" for name in live["columns"])
    readings = ",\n        ".join(reading(name, column) for name, column in live["columns"].items())
    without = " or ".join(f"{'isempty' if live['columns'][name]['type'] == 'text' else 'isnull'}({named(name)})" for name in live["key"])
    policy = json.dumps([{"IsEnabled": True, "Source": names["bronze"], "Query": f"clean_{live['table']}()", "IsTransactional": True}])
    return "\n".join([f"""// Bronze: each event as it came, with every value as text
.create-merge table {names['bronze']} ({texts}, _source: string, _arrived_at: string)

.alter table {names['bronze']} policy ingestionbatching '{{"MaximumBatchingTimeSpan": "00:00:10"}}'
""", HELPERS, f"""
// Each value with its type, and in _why the reason to set an event aside, if there is one
.create-or-alter function with (folder = "live") {names['read']}() {{
    {names['bronze']}
    | project _arrived_at = todatetime(_arrived_at), _source = iff(isempty(_source), 'eventstream', _source), {renamed}
    | extend
        {readings}
    | extend _why = case({without}, 'without its key', isnull({named(live['time'])}), 'without a time that can be read', {named(live['time'])} > _arrived_at + 1d, 'with a time in the future', '')
}}

.create-or-alter function with (folder = "live") {names['aside']}() {{
    {names['read']}() | where _why != ''
}}

// Silver: the update policy cleans each event when it enters, and the materialized view keeps the first one of each key
.create-merge table {names['rows']} ({columns}, _source: string, _arrived_at: datetime)

.create-or-alter function with (folder = "live") clean_{live['table']}() {{
    {names['read']}() | where _why == '' | project {', '.join(named(name) for name in live['columns'])}, _source, _arrived_at
}}

.alter table {names['rows']} policy update @'{policy}'

.create-or-alter {view(plan)}

// Gold: the windows of time, added up when somebody asks
.create-or-alter function with (folder = "live", skipvalidation = true) {names['gold']}() {{
    {windows(plan)}
}}
"""])


QUESTIONS = {
    "en": [("Windows", "The totals of each window of time. Nothing is saved: they are added up now", "{gold}()\n| order by {start} asc"),
           ("Last events", "The last events that entered, each one once", "{silver}\n| top 20 by _arrived_at desc"),
           ("Set aside", "What entered and could not be read, with the reason. It is still whole in bronze", "{aside}()\n| project _arrived_at, _why, _source\n| order by _arrived_at desc"),
           ("Sliding window", "The same, with windows that overlap: each one starts one minute after the one before", "{silver}\n| extend {start} = range(bin({time}, 1m) - {before}m, bin({time}, 1m), 1m)\n| mv-expand {start} to typeof(datetime)\n| summarize events = count() by {start}\n| order by {start} asc"),
           ("Chart", "How many events in each window, drawn", "{gold}()\n| summarize events = sum(_events) by {start}\n| render columnchart"),
           ("Where the space goes", "The rows of each table, and what they take. Fabric takes a while to bring it up to date: to count now, {bronze} | count", ".show tables details\n| project TableName, TotalRowCount, HotOriginalSize, TotalOriginalSize")],
    "es": [("Tramos", "Los totales de cada tramo de tiempo. No hay nada guardado: se suman ahora", "{gold}()\n| order by {start} asc"),
           ("Últimos eventos", "Los últimos eventos que entraron, cada uno una vez", "{silver}\n| top 20 by _arrived_at desc"),
           ("Apartados", "Lo que entró y no se pudo leer, con el motivo. Sigue entero en bronze", "{aside}()\n| project _arrived_at, _why, _source\n| order by _arrived_at desc"),
           ("Ventana deslizante", "Lo mismo, con ventanas que se pisan: cada una empieza un minuto después de la anterior", "{silver}\n| extend {start} = range(bin({time}, 1m) - {before}m, bin({time}, 1m), 1m)\n| mv-expand {start} to typeof(datetime)\n| summarize events = count() by {start}\n| order by {start} asc"),
           ("Gráfico", "Cuántos eventos hay en cada tramo, dibujado", "{gold}()\n| summarize events = sum(_events) by {start}\n| render columnchart"),
           ("Dónde se va el espacio", "Las filas de cada tabla y lo que ocupan. Fabric tarda en ponerlo al día: para contar ahora, {bronze} | count", ".show tables details\n| project TableName, TotalRowCount, HotOriginalSize, TotalOriginalSize")],
}


def queryset(plan, uri, name):
    """The queries, ready to open and run in Fabric."""
    live = plan["live"]
    values = tables(live) | {"time": named(live["time"]), "before": live["window"] - 1, "start": window_names(plan)[0]}
    source = "11111111-1111-4111-8111-111111111111"
    return {"queryset": {"version": "1.0.0", "dataSources": [{"id": source, "clusterUri": uri, "type": "AzureDataExplorer", "databaseName": name}],
                         "tabs": [{"id": f"22222222-2222-4222-8222-{number:012d}", "title": title, "dataSourceId": source, "content": f"// {what}\n" + query.format(**values)}
                                  for number, (title, what, query) in enumerate(QUESTIONS.get(plan["language"], QUESTIONS["en"]), 1)]}}


def destination(plan, workspace_id, database_id):
    """Where the Eventstream leaves the events, after its SQL operator: read there, an event that is not JSON is lost alone.
    With direct ingestion, the KQL database would lose with it all the good ones that entered in the same batch."""
    live = plan["live"]
    return {"type": "Eventhouse", "properties": {"dataIngestionMode": "ProcessedIngestion", "workspaceId": workspace_id, "itemId": database_id, "databaseName": live["house"], "tableName": tables(live)["bronze"]}}


# ---------------------------------------------------------------- in Fabric

def address(project):
    """Where the database answers."""
    return api("fabric", f"workspaces/{project.state['workspace_id']}/eventhouses/{project.state['items']['live_house']}")["properties"]["queryServiceUri"]


def build(project):
    plan, state = project.plan, project.state
    live, where = plan["live"], state["workspace_id"]
    if not state["items"].get("live_house") or not project.ours("live_house"):
        print(f"Creating the Eventhouse, {project.name('live_house')}...", flush=True)
        project.publish("live_house", lambda target: definitions.write(target / "EventhouseProperties.json", {}))
        state["items"].pop("live_base", None)
    made = api("fabric", f"workspaces/{where}/eventhouses/{state['items']['live_house']}")["properties"].get("databasesItemIds")
    if made and not state["items"].get("live_base") and project.exists("live_base"):  # made in Fabric itself, an Eventhouse brings a database with its name: that one is used
        state["items"]["live_base"] = made[0]
        project.save()

    def base(target):
        definitions.write(target / "DatabaseProperties.json", {"databaseType": "ReadWrite", "parentEventhouseItemId": state["items"]["live_house"], "oneLakeCachingPeriod": f"P{live['hot']}D", "oneLakeStandardStoragePeriod": f"P{live['keep']}D"})
        definitions.write(target / "DatabaseSchema.kql", schema(plan))

    in_time()
    print("Writing the KQL database. It takes one or two minutes...", flush=True)
    project.publish("live_base", base)
    in_time()
    uri = address(project)
    if state["items"].get("live_queries") and project.ours("live_queries"):
        return  # the person may have written more queries there
    project.publish("live_queries", lambda target: definitions.write(target / "RealTimeQueryset.json", queryset(plan, uri, project.name("live_base"))))


ASK = r'''
import json, time, requests
uri, database = %s, %s
headers = {"Authorization": "Bearer " + notebookutils.credentials.getToken(uri), "Accept": "application/json"}


def ask(kind, text):
    answer = requests.post(f"{uri}/v1/rest/{kind}", headers=headers, json={"db": database, "csl": text}, timeout=600)
    if not answer.ok:
        try:
            why = answer.json()["error"]["@message"]
        except Exception:
            why = answer.text[:600]
        raise RuntimeError(f"{answer.status_code} to {text[:200]}: {why}")
    table = answer.json()["Tables"][0]
    return [dict(zip([column["ColumnName"] for column in table["Columns"]], row)) for row in table["Rows"]]


found = {}
try:
    for order in json.loads(%s):
        ask("mgmt", order)
    for name, (kind, text) in json.loads(%s).items():
        found[name] = ask(kind, text)
except Exception as error:  # said in the answer: of a notebook that fails, Fabric only says that it failed
    found = {"_error": str(error)}
notebookutils.notebook.exit(json.dumps(found, default=str))
'''


def ask(project, questions=None, orders=()):
    """Ask the database, from a notebook that is deleted at the end: the Fabric CLI cannot speak with it."""
    code = ASK % tuple(json.dumps(one) for one in (address(project), project.name("live_base"), json.dumps(list(orders)), json.dumps(questions or {})))
    again = project.state.get("live_remake") if orders else None  # the name of this time that silver is made again: if an earlier command had to end before it did, its answer is still good
    found = run_once(project.plan["workspace"], *([f"{code}# {again}\n", 86400] if again else [code]))
    if "_error" in found:
        stop(f"the KQL database did not answer. {found['_error']}\nIt is here: {project.link('live_base')}")
    for row in found.pop("numbers", []):
        found.setdefault(row["_name"], []).append(json.loads(row["_found"]))
    return found


def outside(project):
    """The table of the lakehouse that gives gold its columns, seen from the database without copying it. A definition cannot
    bring it, and writing one takes it away: that is why it is made each time, before asking."""
    if not (join := project.plan["live"]["join"]):
        return []
    path = f"abfss://{project.state['workspace_id']}@onelake.dfs.fabric.microsoft.com/{project.state['items']['lakehouse']}/Tables/{project.plan['layers']['silver']}/{join['table']}"
    return [f".create-or-alter external table {join['table']} kind=delta (h@'{path};impersonate')"]


def counts(plan):
    """What to ask to know that nothing is missing: the same numbers, worked out again from the tables."""
    live, names = plan["live"], tables(plan["live"])
    key = ", ".join(map(named, live["key"]))
    values = ", ".join(named(name) for name in live["columns"])
    totals = ", ".join(f"{named(name)} = {calculation}" for name, calculation in sums(plan).items())
    unread = ", ".join(f"{named(name)} = countif(isnotempty(as_text(raw_{name})) and isnull({named(name)}))" for name, column in live["columns"].items() if column["type"] != "text")
    # all of them in one query, which sees the database as it was in one moment: asked one by one, what enters in the middle would be in some and not in others
    numbers = {
        "bronze": f"{names['bronze']} | summarize events = count()",
        "sent": f"{names['bronze']} | where isnotempty(_source) | summarize events = count() by sent = _source",
        "aside": f"{names['aside']}() | summarize events = count() by _why",
        "valid": f"{names['read']}() | where _why == '' | summarize events = count()",
        "keys": f"{names['read']}() | where _why == '' | summarize by {key} | count",
        "changed": f"{names['read']}() | where _why == '' | summarize different = dcount(tostring(pack_array({values}))) by {key} | where different > 1 | count",
        "unread": f"{names['read']}() | summarize {unread}",
        "silver": f"{names['silver']} | summarize events = count(), newest = max({named(live['time'])})",
        "silver_totals": f"{names['silver']} | summarize {totals}",
        "gold": f"{names['gold']}() | summarize rows_ = count(), windows = count_distinct({window_names(plan)[0]}), events = sum(_events)",
        "gold_totals": f"{names['gold']}() | summarize {', '.join(f'{named(name)} = sum({named(name)})' for name in sums(plan))}",
    }
    return {
        "numbers": ("query", "union\n" + ",\n".join(f"({query} | project _name = '{name}', _found = tostring(pack_all()))" for name, query in numbers.items() if not (name == "unread" and not unread))),
        "health": ("mgmt", f".show materialized-view {names['silver']} | project IsHealthy, IsEnabled, LastRunResult"),
        "failures": ("mgmt", f".show ingestion failures | where Table in ({text(names['bronze'])}, {text(names['rows'])}) | summarize events = count(), failed_at = max(FailedOn), why = take_any(Details)"),
    }


def view(plan):
    live, names = plan["live"], tables(plan["live"])
    return f"""materialized-view {names['silver']} on table {names['rows']} {{
    {names['rows']} | summarize arg_min(_arrived_at, *) by {', '.join(map(named, live['key']))}
}}"""


def reads_differently(before, live):
    """Whether silver has to be made again: its key, a type, or what is set aside is not the same."""
    return any(before[field] != live[field] for field in ("columns", "key", "time"))


def forget(live):
    """Silver goes, and bronze stays: Fabric does not change the type of a column, or the key of a materialized view, that has data."""
    names = tables(live)
    return [f".drop materialized-view {names['silver']} ifexists", f".drop table {names['rows']} ifexists"]


def remake(plan):
    """Clean again everything that bronze has. The view is made while its table is empty: made later, it would not see what was there."""
    names = tables(plan["live"])
    return [f".drop materialized-view {names['silver']} ifexists", f".clear table {names['rows']} data", f".create-or-alter {view(plan)}", f".set-or-append {names['rows']} <| clean_{plan['live']['table']}()"]
