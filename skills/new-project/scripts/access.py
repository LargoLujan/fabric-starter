"""One rule for everybody, and a list of people that says what each one sees. And two things that go with it: what can be taken out of the report, and if it is really closed.
Its commands are the ones of govern.py: draft --by-person --list, draft --export, people and closed.

The list is a file of the person, a CSV or an Excel, with two columns: the account that each one signs in with, and what they see, or * for everything. What holds everywhere here:
  - No account is printed, nor written in plan.json, in state.json or in a version: only how many there are, and what the list says that is not in the data.
  - The table with the list is next to the one of gold, hidden in the model, and closed by its role. It is in state["tables"] from before it exists, so remove.py deletes it as the others. When the
    project has another way of saying who sees what, it is deleted: it keeps accounts.
  - Whoever is not in the list sees nothing. The people still have to be in the role, in Fabric.
The accounts go to Fabric inside a temporary notebook, because a file in the lakehouse could stay there."""
import collections
import contextlib
import copy
import csv
import functools
import hashlib
import io
import json
import re
import time

import build
import connections
import definitions
import fabric
import govern
import incremental
import remove
import sources
import star
from fabric import caught, in_time, or_else, part_of, run_once, several, show, stop, together
from sources import SourceError

MOST = 10000  # rows of a list: they go inside a notebook
ASKED = 50  # people that check asks for, one by one. Each one takes about a second
HIDDEN = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff\u00ad"))  # what an account copied from an email or a page can have, and nobody sees
ACCOUNT = re.compile(r"(?!')[^@\s,;<>\"]+@[^@\s,;<>\"']+\.[^@\s,;<>\"'.]+")  # o'neil@ is a good one
WORDS = {
    "en": {"table": "{table}_access", "role": "Their own data", "title": "WHO SEES WHAT: {project}", "head": "| What they see | People | {total} |", "all": "Everything", "own": "Their own part: {things}", "thing": ("thing", "different things"), "more": "And {number} more",
           "nobody": "| Whoever is not in the list | — | Nothing |",
           "how": "There is only one role, {role}, and the list says what each person sees. To give or take access, you change the list, and not the model.",
           "people": ("person", "people"), "several": "{people} with more than one thing: they see all of theirs.", "strange": "This is in the list, and not in the data: {values}. Is it written as it is there? Each person needs one row for each thing that they see.",
           "hidden strange": "Things of the list that are not in the data: {number}. They are not said here, because they look personal. Are they written as they are there?",
           "all strange": "Nothing of what the list says is in the data, so those people would see nothing. It is not said here, because it can be names of people. Is it the right column? Is it written as it is there?",
           "alone": "Nobody in the list has this one, and only whoever sees everything sees it: {values}.", "left": "Rows without {column}: only whoever sees everything sees them.",
           "kept": "The list is saved in a table, {table}, in {place}. It is hidden in the report. Whoever has a key of the workspace can read it, and change it.",
           "notebook": "It goes there inside a temporary notebook, which is deleted at the end. The recycle bin of the workspace keeps it for some days.",
           "in the role": "Each person has to be in the role too, in Fabric: a group with all of them is best. In the role and not in the list, or in the list and not in the role: they see nothing.",
           "card": "The model already reads the data with the card, and the card cannot read that table yet. So this goes in two rounds: first the list, then a step of yours in Fabric, and then the model.",
           "gone": "The list of people is deleted too: the table {table}, in {place}.", "same": "The list stays as it is: {people}.", "missing": "The file of the list is not on this computer any more. The one of Fabric stays as it is.",
           "changes": "Since the last time, people who come in: {came}. Who are not in it any more: {left}. Who see another thing: {others}.", "unknown changes": "What changes could not be compared with the list of now.",
           "export": {"none": "Taking the data to Excel: **no**. The report does not let anybody export.", "shown": "Taking the data to Excel: **only what is seen** in each chart.", "all": "Taking the data to Excel: **yes**, also the rows below each chart."},
           "not a lock": "This is not a lock: whoever sees a number can copy it. What each person can see is closed by the roles.",
           "by hand": "Somebody changed the report, and writing it again would take that away. It is better by hand: in the report, **Edit** > **File** > **Settings** > **Export data**.",
           "closed": "IS IT REALLY CLOSED?: {project}", "closed head": "| | | |\n|---|---|---|", "yes": "Yes", "no": "**No**", "look": "Look at it in Fabric",
           "questions": {
               "keys": "Are you the only one with a key to the workspace?", "keys no": "Besides you, {who} with one that sees every row: the roles do not filter them. Whoever only looks does not need a key: take it back in **Manage access**, and share the report with them.",
               "viewers": "Is it true that nobody comes in as a Viewer?", "viewers no": "{who}. With that key, every table can be read with SQL, whatever the roles say. Take it back in **Manage access**, and share the report with them.",
               "keys look": "In your workspace, **Manage access**: whoever is Admin, Member or Contributor sees everything, and a Viewer can read the tables.",
               "card": "Does the model read with an account of its own?", "card no": "It reads with the account of whoever looks. For them to see data they need a permission on the tables, and with it they can jump over the roles. Steps 1, 2 and 4 of sharing.",
               "card look": "The three dots of the model, **Settings** > **Gateway and cloud connections**: it has to use the card, and SSO has to be off.",
               "roles": "Are there roles?", "roles no": "Whoever has the report sees every row. If that is not what you want, say who has to see what.", "roles look": "The three dots of the model, **Security**.",
               "export": "Is taking the data to Excel turned off?", "export no": "The report lets them take {what}. It is a choice, and not a lock: say if you want it another way.", "export what": {"shown": "what is seen in each chart", "all": "also the rows below each chart"}, "export free": "Nobody has chosen, so the report may let them. Say how you want it: no, only what is seen, or everything.",
               "export look": "In the report, **Edit** > **File** > **Settings** > **Export data**.",
               "others": "Is this the only report on that model?", "others no": "{who} more with that model. The roles filter there too, but what is shown and who has it is another matter: look at each one.", "others look": "In your workspace, the three dots of the model, **View lineage**.",
               "one role": "Is each person in a role, and in only one?", "one role look": "The three dots of the model, **Security**. Whoever is in two sees the rows of both. And if one filters rows and the other hides a column, the charts give that person an error.",
               "rights": "Is it true that nobody can do more than look?", "rights look": "The three dots of the model and of the report, **Manage permissions**: nobody with Build, Reshare or Write who does not need it. And in the lakehouse, only the card.",
               "mail": "Is it true that no email goes out with everything?", "mail look": "In the report, **Subscribe**: a subscription that you make for others carries what you see, which is everything. Each person makes their own.",
               "web": "Is it true that it is not on the Internet?", "web look": "**Settings** (the gear) > **Manage embed codes**. There has to be none of this report: anybody could see it, without an account.",
               "filters": "Is it true that no name is left in a filter?", "filters look": "Open the report in edit mode, and look at the filters and at what is chosen in them: it is saved in the report, and everybody reads it."},
           "who": {"User": ("person", "people"), "Group": ("group", "groups"), "EntireTenant": ("whole organization", "whole organizations")}, "app": ("app", "apps"), "report": ("report", "reports"),
           "apps": "There is {apps} with a key too. An app looks at no report, but whoever runs it can read everything. The card of the workspace can be one: look in **Manage access** whose it is.",
           "closed star_model": "All this is of {model} and its report. The second model, {name}, has its own people and its own card: look at it in the same way.",
           "closed paper": "The report to print, {name}, can always be saved as a PDF or an Excel: it is made for that. It has what your model lets each person see, and nothing else.",
           "closed end": "A Yes is what Fabric says now. This guide does not change anything here."},
    "es": {"table": "{table}_permisos", "role": "Cada cual lo suyo", "title": "QUIÉN VE QUÉ: {project}", "head": "| Qué ve | Personas | {total} |", "all": "Todo", "own": "Lo suyo: {things}", "thing": ("cosa", "cosas distintas"), "more": "Y {number} más",
           "nobody": "| Quien no está en la lista | — | Nada |",
           "how": "Hay un solo rol, {role}, y la lista dice qué ve cada persona. Para dar o quitar acceso se cambia la lista, y no el modelo.",
           "people": ("persona", "personas"), "several": "{people} con más de una cosa: se ven todas.", "strange": "Esto está en la lista, y no en los datos: {values}. ¿Está escrito igual? Cada persona necesita una fila por cada cosa que ve.",
           "hidden strange": "Cosas de la lista que no están en los datos: {number}. No se dicen aquí, porque parecen personales. ¿Están escritas igual?",
           "all strange": "Nada de lo que dice la lista está en los datos, así que esas personas no verían nada. No se dice aquí, porque pueden ser nombres de personas. ¿Es la columna que toca? ¿Está escrito igual?",
           "alone": "Nadie de la lista tiene esto, y solo lo ve quien lo ve todo: {values}.", "left": "Filas sin {column}: solo las ve quien lo ve todo.",
           "kept": "La lista se guarda en una tabla, {table}, en {place}. En el informe está oculta. Quien tenga una llave del área puede leerla, y cambiarla.",
           "notebook": "Llega ahí dentro de un cuaderno temporal, que se borra al acabar. La papelera del área lo guarda unos días.",
           "in the role": "Cada persona tiene que estar también en el rol, en Fabric: lo mejor es un grupo con todas. En el rol y no en la lista, o en la lista y no en el rol: no ve nada.",
           "card": "El modelo ya lee los datos con la tarjeta, y la tarjeta todavía no puede leer esa tabla. Por eso va en dos veces: primero la lista, después un paso tuyo en Fabric, y luego el modelo.",
           "gone": "Se borra también la lista de personas: la tabla {table}, en {place}.", "same": "La lista se queda como está: {people}.", "missing": "El fichero de la lista ya no está en este ordenador. La de Fabric se queda como está.",
           "changes": "Desde la última vez, personas que entran: {came}. Que ya no están: {left}. Que ven otra cosa: {others}.", "unknown changes": "No se ha podido comparar con la lista de ahora.",
           "export": {"none": "Llevarse los datos a Excel: **no**. El informe no deja exportar a nadie.", "shown": "Llevarse los datos a Excel: **solo lo que se ve** en cada gráfico.", "all": "Llevarse los datos a Excel: **sí**, también las filas que hay debajo de cada gráfico."},
           "not a lock": "Esto no es un candado: quien ve un número lo puede copiar. Lo que ve cada persona lo cierran los roles.",
           "by hand": "Alguien cambió el informe, y al escribirlo otra vez se perdería. Es mejor hacerlo a mano: en el informe, **Edit** (Editar) > **File** (Archivo) > **Settings** (Configuración) > **Export data** (Exportar datos).",
           "closed": "¿ESTÁ CERRADO DE VERDAD?: {project}", "closed head": "| | | |\n|---|---|---|", "yes": "Sí", "no": "**No**", "look": "Míralo en Fabric",
           "questions": {
               "keys": "¿Solo tú tienes una llave del área?", "keys no": "Además de ti, {who} con una que lo ve todo: los roles no les filtran. Quien solo mira no necesita llave: quítasela en **Manage access** (Administrar acceso), y compártele el informe.",
               "viewers": "¿Nadie entra como Viewer?", "viewers no": "{who}. Con esa llave se leen todas las tablas con SQL, digan lo que digan los roles. Quítala en **Manage access** (Administrar acceso), y comparte el informe.",
               "keys look": "En tu área, **Manage access** (Administrar acceso): quien es Admin, Member o Contributor lo ve todo, y un Viewer puede leer las tablas.",
               "card": "¿El modelo lee con una cuenta suya?", "card no": "Lee con la cuenta de quien mira. Para que vean datos necesitan permiso en las tablas, y con él se pueden saltar los roles. Son los pasos 1, 2 y 4 de compartir.",
               "card look": "Los tres puntos del modelo, **Settings** (Configuración) > **Gateway and cloud connections** (Conexiones de puerta de enlace y nube): tiene que usar la tarjeta, y el SSO apagado.",
               "roles": "¿Hay roles?", "roles no": "Quien tenga el informe ve todas las filas. Si no es lo que quieres, di quién tiene que ver qué.", "roles look": "Los tres puntos del modelo, **Security** (Seguridad).",
               "export": "¿Está cerrado llevarse los datos a Excel?", "export no": "El informe deja llevarse {what}. Es una elección, y no un candado: si lo quieres de otra forma, dilo.", "export what": {"shown": "lo que se ve en cada gráfico", "all": "también las filas que hay debajo de cada gráfico"}, "export free": "Nadie ha elegido, y puede que el informe deje llevárselos. Di cómo lo quieres: no, solo lo que se ve, o todo.",
               "export look": "En el informe, **Edit** (Editar) > **File** (Archivo) > **Settings** (Configuración) > **Export data** (Exportar datos).",
               "others": "¿Es el único informe de ese modelo?", "others no": "{who} más con ese modelo. Ahí también filtran los roles, pero qué se enseña y quién lo tiene es otra cosa: mira cada uno.", "others look": "En tu área, los tres puntos del modelo, **View lineage** (Ver linaje).",
               "one role": "¿Está cada persona en el rol, y solo en uno?", "one role look": "Los tres puntos del modelo, **Security** (Seguridad). Quien está en dos ve las filas de los dos. Y si uno filtra filas y el otro cierra una columna, a esa persona los gráficos le dan error.",
               "rights": "¿Nadie tiene más permisos que mirar?", "rights look": "Los tres puntos del modelo y del informe, **Manage permissions** (Administrar permisos): nadie con crear, volver a compartir o escribir si no le hace falta. Y en el lakehouse, solo la tarjeta.",
               "mail": "¿No sale ningún correo con todo?", "mail look": "En el informe, **Subscribe** (Suscribirse): una suscripción que haces tú para otros lleva lo que ves tú, que es todo. Que cada persona se haga la suya.",
               "web": "¿No está en Internet?", "web look": "**Settings** (la rueda, Configuración) > **Manage embed codes** (Administrar códigos para insertar). No tiene que haber ninguno de este informe: lo vería cualquiera, sin cuenta.",
               "filters": "¿No ha quedado un nombre en un filtro?", "filters look": "Abre el informe para editarlo, y mira los filtros y lo que está elegido en ellos: se guarda en el informe, y lo lee todo el mundo."},
           "who": {"User": ("persona", "personas"), "Group": ("grupo", "grupos"), "EntireTenant": ("organización entera", "organizaciones enteras")}, "app": ("aplicación", "aplicaciones"), "report": ("informe", "informes"),
           "apps": "También hay {apps} con llave. Una aplicación no mira informes, pero quien la maneja puede leerlo todo. La tarjeta del área puede ser una: mira en **Manage access** (Administrar acceso) de quién es.",
           "closed star_model": "Todo esto es de {model} y su informe. El segundo modelo, {name}, tiene sus propias personas y su propia tarjeta: míralo igual.",
           "closed paper": "El informe para imprimir, {name}, siempre se puede guardar en PDF o en Excel: está hecho para eso. Lleva lo que tu modelo deja ver a cada persona, y nada más.",
           "closed end": "Un Sí es lo que dice Fabric ahora. Esta guía no cambia nada aquí."},
}
CHECK = '''
import json
import math
import uuid

import sempy.fabric as semantic


def ask(query, **who):
    """The rows that the model answers, to the account that runs this or to somebody else."""
    return semantic.evaluate_dax(uuid.UUID(MODEL), query, workspace=uuid.UUID(WORKSPACE), **who).values.tolist()


def number(value):
    """A number, to add it up: the library that asks sends all of them as texts. What is empty adds nothing, and there is more than one way of saying it."""
    return 0 if value is None or type(value).__name__ == "NAType" or value != value else float(value)


def why(error, accounts):
    """What went wrong, without the account of anybody."""
    text = " ".join(str(error).split())
    for account in sorted(accounts, key=len, reverse=True):
        text = text.lower().replace(account, "(an account)")
    return f"{type(error).__name__}: {' '.join('(an account)' if '@' in word else word for word in text.split())[:600]}"


def close(some, others):
    return all(math.isclose(one, other, rel_tol=1e-9, abs_tol=1e-6) for one, other in zip(some, others))


def look():
    people, parts = {}, {}
    for account, sees in ask(LIST):
        people.setdefault(account, set()).add(sees)
    for value, *numbers in ask(PARTS):
        name = "" if value is None or value != value else str(value).lower()
        parts[name] = [number(one) + other for one, other in zip(numbers, parts.get(name, [0] * len(numbers)))]
    whole = [sum(numbers) for numbers in zip(*parts.values())]

    def has(account):
        """What the list says that an account sees, in numbers."""
        sees = people.get(account, set())
        return whole if "*" in sees else [sum(numbers) for numbers in zip([0] * len(whole), *(parts[one] for one in sees if one in parts))]

    answer = {}
    try:
        me, *numbers = ask(MINE, role=ROLE)[0]
        answer["me"] = {"in": "all" if "*" in people.get(me, ()) else "some" if me in people else "", "sees": [number(one) for one in numbers], "has": has(me)}
    except Exception as error:  # said in the answer: of a notebook that fails, Fabric only says that it failed
        return {"me": why(error, people)}
    count, others = {"same": 0, "more": 0, "less": 0, "failed": 0}, sorted(set(people) - {me})  # without the role, whoever asks has a key of the workspace, and sees everything
    for account in others[:OTHERS]:
        try:
            numbers, wanted = [number(one) for one in ask(MINE, effective_user_name=account)[0][1:]], has(account)
            count["same" if close(numbers, wanted) else "more" if numbers[0] > wanted[0] else "less"] += 1
        except Exception as error:
            count["failed"] += 1
            answer["why"] = why(error, people)
            if count["failed"] == 3 and count["failed"] == sum(count.values()):  # it does not let this account ask for anybody
                break
    return answer | {"others": count, "people": len(others)}


notebookutils.notebook.exit(json.dumps(look()))'''


# ---------------------------------------------------------------- the file of the person

def lines_of(origin):
    """The rows of the file, as text, without the empty ones. A SourceError says what is wrong, and never what a cell has."""
    if re.match(r"\w{2,}:/", origin):
        raise SourceError("The list of people has to be a file of this computer, a CSV or an Excel, and not an address of the web.")
    (file, *others), sheet = sources.files_of(origin)
    if others:
        raise SourceError("The list of people has to be in only one file.")
    if file.suffix.lower() not in (".csv", ".txt", ".tsv", ".xlsx", ".xlsm"):
        raise SourceError(f"The list of people has to be a CSV or an Excel, and {file.name} is not one.")
    try:
        content = sources.excel_to_csv(file, sheet) if file.suffix.lower() in (".xlsx", ".xlsm") else file.read_bytes()
    except SourceError:
        raise
    except Exception as error:  # another program has it open, or it is not what its name says
        raise SourceError(f"{file.name} could not be read ({type(error).__name__}). Is it open in another program? Close it there, and do this again.") from None
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = content.decode("cp1252", "replace")
    if "\x00" in text:
        raise SourceError(f"{file.name} is not a text file. Save it as CSV, or as an Excel.")
    first = next((line for line in text.splitlines() if line.strip(" ,;\t|\"")), "")
    try:
        lines = [[cell.translate(HIDDEN).strip() for cell in line] for line in csv.reader(io.StringIO(text, newline=""), delimiter=max(";,\t|", key=first.count))]
    except csv.Error:
        raise SourceError(f"{file.name} cannot be read as a table. Save it again as CSV, or as an Excel.") from None
    return [line for line in lines if any(line)]


def read_list(origin):
    """What the file says, as its table has it: [[account, what they see]], everything in small letters, in order and without anything twice. With *, the rest of that person says nothing.
    And what is wrong, in sentences: of a row, only its number. An account never comes out of here in a sentence."""
    lines = lines_of(origin)
    wide = max(map(len, lines), default=0)
    lines = [line + [""] * (wide - len(line)) for line in lines]
    used = [place for place in range(wide) if any(line[place] for line in lines)]  # an Excel can have empty columns at its side
    lines = [[line[place] for place in used] for line in lines]
    head = lines[0] if lines and not any("@" in cell for cell in lines[0]) else None  # a list can come without a row of names
    data = [(number, line) for number, line in enumerate(lines, 1) if line is not head]
    if not data:
        return [], ["The list of people is empty. It needs one row for each person and thing that they see: their account, and what it is, or * for everything. To close the report to everybody, take the people out of the role in Fabric."]
    if len(used) != 2:
        return [], [f"The list of people has {several(len(used), 'column')}, and it needs two: the account that each person signs in with, and what they see. " + ("Take the others out." if len(used) > 2 else "* is everything.")]
    mark = [sum("@" in line[place] for _, line in data) for place in (0, 1)]
    if not any(mark):
        return [], ["The list of people has no accounts. In one of its two columns goes the one that each person signs in with, which has an @."]
    who = 0 if mark[0] >= mark[1] else 1
    found, bad, values = set(), {"account": [], "value": []}, {line[1 - who].lower() for _, line in data}
    if head and head[1 - who].lower() in values:  # it is not a row of names: it is a person without a good account
        bad["account"].append(1)
    for number, line in data:
        account, value = line[who].lower(), line[1 - who].lower()
        if not ACCOUNT.fullmatch(account):
            bad["account"].append(number)
        elif not value:
            bad["value"].append(number)
        else:
            found.add((account, value))
    problems = [f"In the list of people, {'the row' if len(rows) == 1 else 'the rows'} {', '.join(map(str, rows[:20]))}{' and more' if len(rows) > 20 else ''} {what}. The empty rows do not count." for rows, what in (
        (bad["account"], "cannot be used: what is there is not one account, such as the one that a person signs in with"), (bad["value"], "cannot be used: it does not say what that person sees, or * for everything")) if rows]
    everything = {account for account, value in found if value == definitions.EVERYTHING}
    rows = sorted([account, value] for account, value in found if value == definitions.EVERYTHING or account not in everything)
    if len(rows) > MOST:
        problems.append(f"The list of people has {len(rows)} rows, and this takes {MOST} at most. With so many, it is better a role for each thing, and a group of your company in each role.")
    return rows, problems


def problems_of(project):
    """What has to be corrected in the file of the list before showing the plan. If the list is in Fabric already and its file is not here any more, that is not a problem: it stays as it is."""
    rule = rule_of(project.plan)
    if not rule or is_away(project):
        return []
    try:
        return read_list(rule["from"])[1]
    except SourceError as error:
        return [f"{error} That is where the list of people was. Say where it is now: draft --by-person and --list." if "does not exist" in str(error) else str(error)]


def is_away(project):
    """If the file of the list is not on this computer, and its table is in Fabric with what it had."""
    return not sources.exists(rule_of(project.plan)["from"]) and bool(project.state.get("people", {}).get(table_in(project.plan), {}).get("sha"))


def rule_of(plan):
    """The rule of a list of people that the plan has, or nothing."""
    return govern.part_in(govern.part_in(plan, "rules"), "by_person")


def table_in(plan, name=None):
    """The table with the list, as state["tables"] says it: gold.ventas_resumen_permisos."""
    return f"{plan['layers']['gold']}.{name or rule_of(plan)['table']}"


def listed(roles):
    """The role that looks at a list of people, or None: a model has roles, or a list."""
    return next((role for role in roles if role.get("list")), None)


def mark(rows):
    """What a list is like. Only to know if it is another one."""
    return hashlib.sha256(json.dumps(rows).encode("utf-8")).hexdigest()[:20]


def left_over(project):
    """The tables of a list that nothing uses any more: neither the plan, nor the model that is in Fabric."""
    used = {table_in(project.plan)} if rule_of(project.plan) else set()
    if there := listed(govern.roles_in(project.state)):
        used.add(table_in(project.plan, there["list"]))
    return [table for table in project.state.get("people", {}) if table not in used]


# ---------------------------------------------------------------- the plan

def draft(project, column, origin):
    """The part of the plan with one rule for everybody. The people stay in their file."""
    plan, rules = project.plan, dict(govern.part_in(project.plan, "rules"))
    words, before = WORDS[plan["language"]], govern.part_in(rules, "by_person")
    try:
        place = str(sources.files_of(origin)[0][0].resolve()) + (f"#{origin.partition('#')[2]}" if "#" in origin and not re.search(r"#[^/\\]*\.\w+$", origin) else "")
    except SourceError as error:
        stop(f"{error} --list says where the file with the list of people is. Nothing was changed.")
    if "@" in place:  # the plan is written before anybody looks at it
        stop("the place of that file has an @, and that can be the account of somebody: plan.json goes in the versions. Move the file to another folder, or give it another name. Nothing was changed.")
    rules.pop("roles", None)  # one of the two: the plan says that they go away
    rules["by_person"] = {"column": govern.called(plan, column), "table": before.get("table") or words["table"].format(table=plan["gold"]["table"])[:100], "role": before.get("role") or words["role"], "from": place}
    return rules


def parts_now(project, column):
    """What there is of each value of a column now: {value in small letters: [how the data write it, its first total]}. "" is what has nothing there. Asked with the account of the person, whom no role filters."""
    plan = project.plan
    found, name = {}, definitions.dax_column(plan, column)
    for row in govern.rows(project, f'EVALUATE ADDCOLUMNS(DISTINCT({name}), "total", [{plan["gold"]["measures"][0]["name"]}])'):
        value = next((one for key, one in row.items() if key != "[total]"), None)
        text = "" if value is None else str(value)
        one = found.setdefault(text.strip().lower(), [text, 0])
        one[1] += row.get("[total]") or 0
    return found


def by_account(rows):
    """What each person of a list sees, {account: {what}}. It never goes out of the computer, nor to the screen."""
    people = collections.defaultdict(set)
    for account, value in rows:
        people[account].add(value)
    return people


def print_list(project, rows, *more):
    """The table of the list: how many people see each thing, and what they see now. No account, and no value that looks personal. more: what else has to be said below it, before their yes."""
    plan, rule = project.plan, rule_of(project.plan)
    words, language, column, name = WORDS[plan["language"]], plan["language"], rule["column"], definitions.label(plan, rule["column"])
    people, parts = by_account(rows), caught(lambda: parts_now(project, column))
    known, total = not isinstance(parts, SystemExit), plan["gold"]["measures"][0]["name"]
    everybody = [account for account, sees in people.items() if definitions.EVERYTHING in sees]
    count = collections.Counter(value for account, sees in people.items() if account not in everybody for value in sees)
    shy = govern.personal(govern.table_of(plan, column), column) or any("@" in value for value in [*count, *(parts if known else ())])
    print("\n" + words["title"].format(project=plan["project"]) + "\n\n" + words["head"].format(total=govern.cell(total)) + "\n|---|---|---|")
    there = sorted((value for value in count if known and value in parts), key=lambda value: (-count[value], value))
    own = shy or not there  # if nothing of the list is in the data, or nobody could look, it can be anything: the name of each person, for example
    if own and count:
        print(f"| {words['own'].format(things=several(len(count), *words['thing']))} | {len(people) - len(everybody)} | {'' if known else '?'} |")
    for value in [] if own else sorted(there[:govern.FEW]):
        print(f"| {govern.cell(name)} = {govern.cell(parts[value][0])} | {count[value]} | {govern.number(parts[value][1], language)} |")
    if not own and len(there) > govern.FEW:
        print(f"| {words['more'].format(number=len(there) - govern.FEW)} | | |")
    if everybody:
        print(f"| {words['all']} | {len(everybody)} | {govern.number(sum(one for _, one in parts.values()), language) if known else '?'} |")
    print(words["nobody"])
    lines = [words["how"].format(role=rule["role"])]
    if both := sum(len(sees) > 1 for sees in people.values()):
        lines.append(words["several"].format(people=several(both, *words["people"])))
    if known:
        strange, alone = sorted(set(count) - set(parts)), sorted(parts[value][0] for value in set(parts) - set(count) if value)
        if strange:
            lines.append(words["hidden strange"].format(number=len(strange)) if shy else words["all strange"] if own else words["strange"].format(values=", ".join(f"{name} = {value}" for value in strange[:govern.FEW]) + (f" (+{len(strange) - govern.FEW})" if len(strange) > govern.FEW else "")))
        if alone and not shy:
            lines.append(words["alone"].format(values=", ".join(alone[:govern.FEW]) + (f" (+{len(alone) - govern.FEW})" if len(alone) > govern.FEW else "")))
        if parts.get("", ["", 0])[1]:
            lines.append(words["left"].format(column=name))
    print("\n" + "\n".join(f"- {line}" for line in [*lines, *more]))
    if not known:
        print(f"\nNOTE: the model did not answer now, and that is why its numbers are missing, and nobody has looked if what the list says is in the data, so it is not said here. {govern.why(parts)}")


def print_rule(project, had, again):
    """What the plan says of a list of people, before their yes. had: the roles that the model has now. again: what to say of them, if the model is written again."""
    plan, words = project.plan, WORDS[project.plan["language"]]
    rule, state = rule_of(plan), project.state
    place = {"table": table_in(plan), "place": state["destination"]["name"]}
    gone = [role["name"] for role in had if role["name"] != rule["role"]]
    leaves = [govern.WORDS[plan["language"]]["leaves"].format(roles=govern.in_words(gone, govern.WORDS[plan["language"]]))] if gone else []
    if is_away(project):
        return print(f"\n- {words['missing']}")
    rows, kept = read_list(rule["from"])[0], state.get("people", {}).get(table_in(plan), {})
    new = not kept.get("sha")
    print_list(project, rows, *leaves, *([words["kept"].format(**place), words["notebook"]] if new else []), words["in the role"], govern.WORDS[plan["language"]]["keys"], *again,
               *([words["card"]] if waits_for_the_card(project) else []), *gone_with_it(project))


def gone_with_it(project):
    """What to say of the list, if it goes away with this plan: its table keeps accounts, so it is deleted."""
    plan, words, there = project.plan, WORDS[project.plan["language"]], listed(govern.roles_in(project.state))
    tables = {*left_over(project), *([table_in(plan, there["list"])] if there and (not rule_of(plan) or rule_of(plan)["table"] != there["list"]) else [])}
    return [words["gone"].format(table=table, place=project.state["destination"]["name"]) for table in sorted(tables)]


def needs_the_card(project):
    """If the model reads with the card, and what the card can read is said table by table: only in a lakehouse."""
    return project.state["destination"]["type"] == "Lakehouse" and govern.reads_with(project) == "card"


def waits_for_the_card(project):
    """If the person has to let the card read the table of the list before the model has it, and nobody has said it to them yet."""
    there, table = listed(govern.roles_in(project.state)), table_in(project.plan)
    has_it = there and table_in(project.plan, there["list"]) == table
    return "model" in project.state["done"] and not has_it and not project.state.get("people", {}).get(table, {}).get("asked") and needs_the_card(project)


def of_the_card(project):
    """What to look at first when a model with a list cannot read its tables. Without the card, what helps is to delete the model, and here that would take away its connection and the people of its role."""
    if not rule_of(project.plan) or not needs_the_card(project):
        return ""
    return (f"\nLOOK FIRST AT THIS: the model reads the data with the card, and it can be that the card cannot read {table_in(project.plan)} yet. In the lakehouse {project.state['destination']['name']}: Manage OneLake security, the role "
            f"{govern.SHARE[project.plan['language']]['door']}, Data in role, Edit data. A new permission can take some minutes. Do not delete the model: its connection, and the people of its role, would go with it")


@contextlib.contextmanager
def with_its_list(project):
    """Around the step of the model: what it says when the model cannot read its tables is of a model without a list."""
    try:
        yield
    except SystemExit as ending:
        if "the model could not read the table" in str(ending.code) and (more := or_else(lambda: of_the_card(project), "")):
            raise SystemExit(ending.code + more) from None
        raise


def is_other(project):
    """If the list of the plan is not the one that Fabric has. Without its file, the one of there is the good one."""
    rule = rule_of(project.plan)
    return bool(rule) and not is_away(project) and project.state.get("people", {}).get(table_in(project.plan), {}).get("sha") != mark(read_list(rule["from"])[0])


# ---------------------------------------------------------------- the table with the list

def project_of(folder):
    """The project, for apply. With a list of people, the model can be missing: when a project is built again with the plan that it had, the list goes before the model, and this makes the two."""
    project = incremental.project_of(folder)
    if rule_of(project.plan) and "gold" in project.state["done"] and "model" not in project.state["done"]:
        return project
    return govern.project_of(folder, asks=False)


def writer(project, table, rows):
    """The notebook that puts the list in its table, wherever gold is: the same lines that write gold. The accounts are only in one line of it, which cannot fail, and it answers with a number."""
    plan, destination, (account, sees) = project.plan, project.state["destination"], definitions.PEOPLE[project.plan["language"]]
    place = {**plan, "gold": {**plan["gold"], "table": table.partition(".")[2]}}
    start, save, saved = definitions.gold_place(place, destination | {"ours": False})  # with its whole address: a temporary notebook has no lakehouse
    return (f'import json\n\n{start}\n\nPEOPLE = {json.dumps(json.dumps(rows))}\n\n\ndef put():\n    """Write the list, and read how many rows there are. What fails is said without what the list has."""\n    try:\n'
            f'        table = spark.createDataFrame([tuple(one) for one in json.loads(PEOPLE)], "{account} string, {sees} string")\n        {save}\n        return {saved}.count()\n'
            '    except Exception as error:\n        return type(error).__name__\n\n\nnotebookutils.notebook.exit(json.dumps(put()))')


def put(project):
    """Save the list in its table, if the one that is there is another one. Cut at any moment, the same order goes on."""
    plan, state, table = project.plan, project.state, table_in(project.plan)
    if is_away(project):
        return print(f"NOTE: {WORDS['en']['missing']}")
    rows, problems = read_list(rule_of(plan)["from"])
    if problems:
        stop("the list of people is not ready. Nothing was changed.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
    tables, about = state.setdefault("tables", []), several(len(by_account(rows)), "person", "people")
    if table not in tables:
        if build.is_there(project, table)[0]:
            stop(f"{state['destination']['name']} already has {table}, and this project did not create it. Nothing was changed. Choose another name in plan.json, in rules.by_person.table.")
        tables.append(table)  # written down before it exists: remove.py deletes what is here
        project.save()
    kept = state.setdefault("people", {}).get(table, {})
    if kept.get("sha") == mark(rows) and (state["destination"]["type"] != "Lakehouse" or build.is_there(project, table)[0]):  # somebody can have deleted it. In a warehouse, asking takes a minute: see settle
        return print(f"The list of people is already in {table}: {about}")
    state["people"][table] = {"asked": True} if kept.get("asked") else {}  # until it is seen there whole, nobody knows which one it has
    project.save()
    in_time()
    print(f"Saving the list of people in {table}, with a temporary notebook. It takes about one minute...", flush=True)
    answer = run_once(state["workspace"], writer(project, table, rows))
    fabric.clear_old()  # the notebook of an order that was cut can reach Fabric later than its command, and it has the accounts inside
    if answer != len(rows):
        stop(f"the list of people was not saved whole in {table}{f' ({answer})' if isinstance(answer, str) else ''}. Whoever is missing in it sees nothing. Do the same again. If it says this again, look if {state['destination']['name']} can be written: {project.link('destination' if 'destination' in state['items'] or not state['destination']['ours'] else 'lakehouse')}")
    state["people"][table] |= {"sha": mark(rows), "people": len(by_account(rows)), "rows": len(rows), "written": time.time()}
    project.save()
    print(f"The list of people is in {table}: {about}")


def in_model(project, table):
    """The list as the model has it now, asked with the account of the person: only that one, and the others that can write there, can read it."""
    name = definitions.quote(table.partition(".")[2])
    account, sees = definitions.PEOPLE[project.plan["language"]]
    return sorted([next((value for key, value in row.items() if key.endswith(f"[{one}]")), None) or "" for one in (account, sees)] for row in govern.rows(project, f"EVALUATE {name}"))


def settle(project, again=False):
    """Make the model look at its tables again, and wait until it has the list of now: what is written in a warehouse, or in a database, takes a moment to reach the copy that a model reads.
    It is written down only when it has been seen there: if this is cut before, the next order does it. again: also if it was seen already."""
    state, role = project.state, listed(govern.roles_in(project.state))
    table = table_in(project.plan, role["list"]) if role else ""
    there, base = state.get("people", {}).get(table, {}), f"groups/{state['workspace_id']}/datasets/{state['items'].get('model')}"
    if not there.get("sha") or there.get("settled") == there["sha"] and not again:
        return
    while True:
        answer = build.refresh(base, lambda: fabric.time_left() <= 0)
        if answer["status"] == "Unknown":
            in_time()
        if answer["status"] == "Completed" and mark(in_model(project, table)) == there["sha"]:
            there["settled"] = there["sha"]
            return project.save()
        unseen = build.UNSEEN in str(answer.get("serviceExceptionJson"))
        if state["destination"]["type"] == "Lakehouse" and not unseen or time.time() - there["written"] > build.COPY_TAKES:  # also the time of the commands before this one, as in the step of the model
            if failed := answer["status"] != "Completed":  # the table can be missing: the same order writes it again
                del there["sha"]
                project.save()
            stop(f"the list is saved, and the model does not have it yet{': it could not read its tables' if failed else ''}. Until it does, people see what the list of before said or, if there was none, an error. In the workspace, the three dots of {project.name('model')}, Refresh now. "
                 f"And do the same again in a few minutes. It is here: {govern.page_of(project)}{or_else(lambda: of_the_card(project), '') if failed else ''}")
        print(build.NOT_YET if unseen else f"The copy of {state['destination']['name']} that the model reads is not ready yet. Waiting...", flush=True)
        in_time(30, "the list is saved, and the model does not see it yet" if unseen else "the list is saved, and the copy that the model reads is not ready yet")
        time.sleep(30)


def clear(project):
    """Delete the tables of a list that nothing uses any more, wherever they are, as remove.py does with the ones of a place that is not of the project. The model goes first: without the table, its rule
    would give an error to everybody."""
    for table in left_over(project):
        in_time()
        only = copy.copy(project)
        only.state = project.state | {"tables": [table], "new_schemas": []}
        remove.empty_destination(only)
        project.state["tables"] = [one for one in project.state.get("tables", []) if one != table]
        del project.state["people"][table]
        if not project.state["people"]:
            del project.state["people"]
        project.save()
        print("The list of people is not in Fabric any more")


def before_the_model(project):
    """What a list of people needs before its model is written. False if the person has to do something first in Fabric."""
    if not rule_of(project.plan):
        return True
    put(project)
    table = table_in(project.plan)
    if waits_for_the_card(project):
        print(f"WARNING: the model has not changed yet, and people see the same as before. It reads the data with the card, and the card cannot read {table} yet. With this table in the model, every chart would give an error.\n"
              f"ASK them to do this in Fabric, in the lakehouse {project.state['destination']['name']}: Manage OneLake security, the role {govern.SHARE[project.plan['language']]['door']}. In Data in role, Edit data, mark {table} too, and then Add data. It is here: {project.link('lakehouse' if project.state['destination']['ours'] else 'destination')}")
        show(next_step="apply again, only when they say that it is done. It goes on with the model, and it needs no other yes")
        project.state["people"][table]["asked"] = True  # once it is said: if this is cut before, it is said again
        project.save()
        return False
    return True


# ---------------------------------------------------------------- only the list

def people(folder, origin=None, yes=False):
    """Change the list, and not the model: who sees what is others from that moment."""
    project = govern.project_of(folder)
    project.stop_if_production()
    plan, rule = project.plan, rule_of(project.plan)
    if not listed(govern.roles_in(project.state)):
        stop("the model does not look at a list of people yet, so there is no list to change. Do first draft --by-person and --list, plan and, after their yes, apply. Nothing was changed.")
    if waiting := (project.rules_wait() if rule else "the plan does not have the list any more"):
        stop(f"{waiting}. Nothing was changed.")
    if origin:
        rule["from"] = draft(project, rule["column"], origin)["by_person"]["from"]
    if problems := build.wrong_rules(plan) or problems_of(project):
        stop("the list of people is not ready. Nothing was changed.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
    if is_away(project):
        stop("the file of the list is not on this computer any more. Say where it is, with --list. Nothing was changed.")
    rows, table, words = read_list(rule["from"])[0], table_in(plan), WORDS[plan["language"]]
    if not yes:
        before = caught(lambda: by_account(in_model(project, table)))
        now = by_account(rows)
        said = words["unknown changes"] if isinstance(before, SystemExit) else words["changes"].format(came=len(set(now) - set(before)), left=len(set(before) - set(now)), others=sum(before[one] != now[one] for one in set(now) & set(before)))
        print_list(project, rows, said, words["in the role"])
        print("\nIt is already like this in Fabric: there is nothing to change." if before == now and not is_other(project)
              else f"\nNothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right. Then: people, with --yes{' and the same --list' if origin else ''}")
        return
    with incremental.one_at_a_time(project, "apply"):
        if origin:  # before the table: another order could put back the list of the other file
            definitions.write(project.folder / "plan.json", plan)
        put(project)
        settle(project, again=True)
    print("The model was not changed. It has the list of now: whoever is in it, and in the role, sees their part when they open the report again, or press refresh")
    show(next_step="check. It asks the model as if it were somebody of the role, and it needs no other yes")


# ---------------------------------------------------------------- if it works

def check(project, role):
    """Ask the model as somebody of the role, and compare with what the list says of the account that asks. And one by one, for each person of the list, if Fabric lets this account do it."""
    plan, state, how = project.plan, project.state, govern.reads_with(project)
    language, names, table = plan["language"], [one["name"] for one in plan["gold"]["measures"]], definitions.quote(plan["gold"]["table"])
    if role["column"] not in definitions.groups_of(plan) or project.not_in_gold():
        stop("plan.json has changed since the list was put in the model, so there is nothing to compare with. Nothing was changed. Do plan: it says what goes now.")
    facts, column = {"rows": f"COUNTROWS({table})", **{f"m{place}": f"[{name}]" for place, name in enumerate(names)}}, definitions.dax_column(plan, role["column"])
    asked = ", ".join(f'"{name}", {dax} + 0' for name, dax in facts.items())
    account, sees = definitions.PEOPLE[language]
    listed_in = definitions.quote(role["list"])
    questions = {"LIST": f'EVALUATE SELECTCOLUMNS({listed_in}, "who", {listed_in}[{account}], "sees", {listed_in}[{sees}])', "MINE": f'EVALUATE ROW("who", LOWER(USERPRINCIPALNAME()), {asked})',
                 "PARTS": f'EVALUATE ADDCOLUMNS(DISTINCT({column}), {", ".join(f"{chr(34)}{name}{chr(34)}, CALCULATE({dax}) + 0" for name, dax in facts.items())})', "MODEL": state["items"]["model"], "WORKSPACE": state["workspace_id"], "ROLE": role["name"]}
    print(f"A temporary notebook asks {project.name('model')} as if it were somebody of the role {role['name']}. It takes about two minutes...", flush=True)
    code = (f"# The model as it was written the last time: {project.sent('model')}. The list: {state.get('people', {}).get(table_in(plan, role['list']), {}).get('sha')}\n"  # after a change this is another question, and nobody takes the answer to the one of before
            + "".join(f"{name} = {json.dumps(text)}\n" for name, text in questions.items()) + f"OTHERS = {ASKED if how in ('card', 'fixed') else 0}\n{CHECK}")
    answer = run_once(state["workspace"], code)
    me, others, wrong = answer["me"], answer.get("others", {}), []
    real = "ask one person of each kind to open the report with their own account, and to say which total they see"
    if isinstance(me, str):
        stop(f"the model could not be asked as somebody of the role, so nobody has checked the list yet. {govern.why(me)}\nIt can be that this account is not an Admin of the workspace, or that the capacity does not let anybody ask it from outside (its XMLA endpoint). "
             f"To check it by hand: {real}")
    said, has = {"": "is not in the list, so it has to see nothing", "some": "is in the list with its part", "all": "is in the list with everything"}[me["in"]], me["has"]
    same = all(map(build.equal, me["sees"], has))
    seen = ", ".join(f"{name} {govern.number(one, language)}" + ("" if build.equal(one, other) else f", and it has to be {govern.number(other, language)}") for name, one, other in zip(names, me["sees"][1:], has[1:]))
    print(f"{role['name']}, asked with the account of this guide, which {said}: {seen}. Match: {'yes' if same else 'NO, something is wrong'}")
    if not same:
        wrong.append("the rule does not do what the list says")
    done = sum(others.values())
    if not answer["people"]:
        pass  # there is nobody else in the list
    elif how not in ("card", "fixed"):
        print("NOTE: the others were not asked for one by one: the model still reads the data with the account of whoever looks (step 4 of share), and theirs cannot read it")
    elif done == others["failed"]:
        print(f"NOTE: Fabric did not let this account ask as the people of the list ({govern.why(answer.get('why', 'it did not say why'))}). So what each one sees is not proved: {real}")
    else:
        print(f"People of the list asked for one by one: {done} of {answer['people']}. They see what the list says: {others['same']}" + (f". Fabric did not answer for {others['failed']}" if others["failed"] else ""))
        if others["less"]:
            print(f"NOTE: {several(others['less'], 'person', 'people')} of the list with less than it says. Most likely they are not in the role yet: step 3 of share")
        if others["more"]:
            wrong.append(f"{several(others['more'], 'person', 'people')} of the list with more than it says: they have a key of the workspace, or they are in another role")
    if wrong:
        touched = project.would_lose("model", project.in_fabric("model")) == "ask"
        stop(f"{', and '.join(wrong)}. Do not share the report yet. " + (f"Somebody changed the model in Fabric, after this guide wrote it. ASK if that change can go. Only then: {govern.write_again(project)}, and check." if touched
             else "Do check again, in case the data was loading at the same time. If it says the same, nobody should use the report until it is right."))
    if me["in"] == "":
        print("This proves that whoever is not in the list sees nothing. To see the other half too: add your own account to the list with one thing, people, and check again. Then, take it out")
    print("That each person can open the report is another matter: the steps of share")
    show(next_step="share. It gives the five steps that only they can do, with their links")


# ---------------------------------------------------------------- taking the data to Excel

REPORTS = ("report", "star_report")  # the ones with that setting. The one to print does not have it: it is made to be taken


def exports(project, kind="report"):
    """What a report of Fabric lets people take out: none, shown or all, "" if nobody has chosen, and None if it could not be read."""
    now = project.in_fabric(kind) if kind in project.state["items"] else None
    try:
        found = json.loads(now[1]["definition/report.json"]).get("settings", {}).get("exportDataMode") if now else None
    except (KeyError, ValueError):
        return None
    return None if not now else next((name for name, value in definitions.EXPORT.items() if value == found), "")


def print_export(project):
    """What the plan says about taking the data to Excel. Nothing if nobody has chosen, or if the report has it already."""
    wanted, words = govern.part_in(project.plan, "rules").get("export"), WORDS[project.plan["language"]]
    there = [kind for kind in REPORTS if kind in project.state["items"]]
    if not wanted or there and all(exports(project, kind) == wanted for kind in there):
        return []
    by_hand = [kind for kind in there if project.changed_by_hand(kind, project.in_fabric(kind))]
    return [words["export"][wanted], words["not a lock"], *([words["by hand"]] if by_hand else [])]


def carry_export(project, replace=False):
    """Write again each report that lets people take out something else than what the plan says."""
    wanted = govern.part_in(project.plan, "rules").get("export")
    if not wanted:
        return
    if "report" not in project.state["items"]:
        return print("What can be taken out of the report goes with it: this project has no report yet")
    for kind in REPORTS:
        if kind not in project.state["items"]:
            continue
        name, there = project.name(kind), f"ASK them to choose it there: Edit > File > Settings > Export data. It is here: {project.link(kind)}"
        if (now := exports(project, kind)) == wanted:
            print(f"{name} already has what can be taken out of it")
            continue
        if now is not None and not replace and project.changed_by_hand(kind, project.in_fabric(kind)):
            print(f"NOTE: somebody changed {name}, so it was not written again. {there}")
            continue
        if kind == "report":
            with part_of("apply"):
                build.step(project, kind)
        elif not star.changed_roles(project):  # with other roles its model goes first, and apply says it at its end
            star.dressed(project)
        print(f"What can be taken out of {name} is in it now: {wanted}. It is not a lock: whoever sees a number can copy it" if exports(project, kind) == wanted
              else f"WARNING: {name} still does not say what can be taken out of it, so it can be that whoever looks takes the data. {there}")


# ---------------------------------------------------------------- is it really closed?

def most_exported(project):
    """Of the reports of the project, the one that lets people take more: what it lets, and its name if there is more than one. None if one of them could not be read: a question without an answer is never a yes."""
    found = {kind: exports(project, kind) for kind in REPORTS if kind in project.state["items"]}
    if not found or None in found.values():
        return None
    most = max(found.values(), key=("none", "shown", "all", "").index)
    return most, "" if len(found) == 1 else f"**{', '.join(project.name(kind) for kind, one in found.items() if one == most)}**: "


def closed(folder):
    """The questions that say if what each person sees is really closed, with what can be seen from here. It only looks. What Fabric does not say is never a yes."""
    project = govern.project_of(folder)
    plan, state = project.plan, project.state
    words = WORDS[plan["language"]]
    ask, them = words["questions"], govern.WORDS[plan["language"]]["and"]
    keys, how, now, export, others = together(lambda: caught(lambda: connections.pages(f"workspaces/{state['workspace_id']}/roleAssignments")), lambda: or_else(lambda: govern.reads_with(project), None),
                                              lambda: or_else(lambda: project.in_fabric("model"), None), lambda: or_else(functools.partial(most_exported, project), None), lambda: remove.made_by_hand(project, "model"))

    def who(*roles, but=0):
        """How many people and groups have one of these keys, in words. but: how many of them are the person who is asking."""
        count = collections.Counter(one["principal"]["type"] for one in keys if one["role"] in roles)
        count["User"] -= but
        return f" {them} ".join(several(count[kind], *names) for kind, names in words["who"].items() if count[kind] > 0)

    there = re.findall(r"(?m)^role ", "\n".join(content.decode("utf-8", "replace") for path, content in now[1].items() if path.startswith("definition/roles/"))) if now else None
    hidden = isinstance(keys, SystemExit)
    apps = 0 if hidden else sum(one["principal"]["type"] not in words["who"] for one in keys)
    rows = [("keys", None if hidden else who("Admin", "Member", "Contributor", but=1)), ("viewers", None if hidden else who("Viewer")), ("card", None if how is None else "" if how in ("card", "fixed") else "no"),
            ("roles", None if there is None else "" if there else "no"), ("export", None if export is None else "" if export[0] == "none" else ask["export what"].get(export[0], "free")), ("others", None if others is None else several(len(others), *words["report"]) if others else ""),
            *((name, None) for name in ("one role", "rights", "mail", "web", "filters"))]
    print("\n" + words["closed"].format(project=plan["project"]) + "\n\n" + words["closed head"])
    for name, found in rows:
        why = ask["keys look" if name == "viewers" else f"{name} look"] if found is None else "" if not found else ask["export free" if found == "free" else f"{name} no"].format(who=found, what=found)
        print(f"| {ask[name]} | {words['look' if found is None else 'no' if found else 'yes']} | {export[1] if name == 'export' and found else ''}{why} |")
    print("\n" + "\n".join(f"- {line}" for line in [*([words["apps"].format(apps=several(apps, *words["app"]))] if apps else []),
                                                          *(words[f"closed {kind}"].format(name=project.name(kind), model=project.name("model")) for kind in ("star_model", "paper") if kind in state["items"]), words["closed end"]]))
    if old := star.changed_roles(project):
        print("\n" + old)
    print("\nNothing was changed. Next: copy the table to the person word for word, and help them first with each No")
    if plan.get("copy_of"):
        print("This is the copy in Production: its roles change in Tests, and come with deploy")
