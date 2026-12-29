"""The report to print of a project made with new-project: the numbers of its model on paper, or in a PDF that comes out the same each time.

  paper.py look FOLDER       what there is: the totals of the model, by what the paper can be shared out, what it can ask, and if there is one already (changes nothing)
  paper.py draft FOLDER [--group COLUMN] [--rows COLUMN] [--totals TOTAL ...] [--ask COLUMN ...] [--landscape | --portrait] [--size a4|letter] [--name NAME] [--again]
                             write a proposal in plan.json, in its part "paper". If there was one, only what is said here changes. --group none: without parts. --ask none: without questions.
                             --again: propose everything again
  paper.py plan FOLDER       check that part, and show what the paper has, what it asks and what is made (changes nothing)
  paper.py apply FOLDER      write the paper, look if it is right and put it in Fabric. --replace: also over what somebody changed there
  paper.py open FOLDER [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--only "Category = Food / Drinks" ...] [--pdf]
                             its link, with that chosen already (changes nothing)
  paper.py check FOLDER      if the paper adds up to the same as the model (changes nothing)
"""
import argparse
import datetime
import json
import re
import sys
import time
import urllib.parse

import build
import definitions
import govern
import incremental
import rdl
import style
from fabric import api, caught, in_time, or_else, run_once, show, speak, stop
from sources import alike, safe_name

FEW, MANY = govern.FEW, 500  # the most values for the parts of the proposal, and for its rows: with more, nobody wants it on paper
LONGEST = 2000  # letters: a longer link does not open
PARTS = {"name", "group", "rows", "totals", "ask", "size", "landscape"}
# https://learn.microsoft.com/power-bi/paginated-reports/paginated-reports-save-to-power-bi-service
LICENSE = "to put a report to print in a workspace, Microsoft asks for a paid one: Power BI Pro, or Premium Per User. The free trial of Power BI counts too while it lasts, and it is not the one of Fabric."
APPS = ("publishAppToEntireOrganization", "automaticallyPushAppToEndUsers")  # what Power BI calls publishing an app, which takes the same license: https://learn.microsoft.com/power-bi/collaborate-share/service-create-distribute-apps
# Only what is most likely. With the free license, the real Fabric answered UnknownError to each paper sent like the ones of this guide, also to the example of Microsoft, and the older API of Power BI said
# PowerBINotLicensedException. With a paid one, nobody has tried yet
NO_REASON = (f"Fabric does not say why. The most likely reason is the license: {LICENSE} To know it, do look: it says if Power BI sees no paid one in this account. If look says nothing about it, ASK them which one "
             "they have: in app.powerbi.com, they click their picture, at the top on the right, and it is written there. If they have none, do this same step again when they do. "
             "If they have one, it is something else, and this guide does not know what: say it as it is, and stop there.")
WORDS = {
    "en": {"title": "A REPORT TO PRINT: {project}", "and": "and", "head": "| | |\n|---|---|",
           "each": "| On each sheet | The name of the project, {dates}the day when it was made and the page number |", "dates": "the dates that were chosen, ", "group": "| A part for each | {group}, with its total |",
           "rows": "| A row for each | {rows} |", "day": "day ({rows})", "totals": "| What is added up | {totals}. At the end, the total of everything |", "asks": "| Before it opens, it asks | {asked}. If nobody touches anything, everything comes out |", "asks nothing": "| Before it opens, it asks | Nothing: everything comes out |",
           "sheet": "| The sheet | {size}, {way} |", "a4": "A4", "letter": "Letter, the size of the United States", "portrait": "upright", "landscape": "on its side",
           "what for": "The report that you have is for looking at on a screen. This one is for paper: a meeting, an email, a folder. Its table goes on in the next sheet with its titles, and its PDF comes out the same each time.",
           "makes": "With your yes, one piece is made in {area}: {name}. In Fabric, it is a paginated report. Nothing of what you have changes.", "again": "With your yes, {name} is written again. Nothing else changes.",
           "same": "{name} is in Fabric already, as you see it here. There is nothing to change.", "by hand": "Somebody changed {name} by hand, and those changes stay. What you change here does not reach it.",
           "who": "Whoever opens it reads with their own account, and sees on paper the same that your model lets them see.", "roles": "The roles of your project count here too: {roles}.",
           "hidden": "Whoever is in {role} cannot see {hidden}, and this paper has it: it will give them an error. Take it out of the paper, or do not share the paper with them.",
           "left": "Not in it: {left}. {room}", "wider": "On its side, there is room for {number} totals.", "full": "There is room for {number} totals at most.",
           "personal": "{column} seems to say who somebody is. If you choose one of them in a link, it is written in the link."},
    "es": {"title": "UN INFORME PARA IMPRIMIR: {project}", "and": "y", "head": "| | |\n|---|---|",
           "each": "| En cada hoja | El nombre del proyecto, {dates}el día en que se hizo y el número de página |", "dates": "las fechas que se eligieron, ", "group": "| Una parte para cada | {group}, con su total |",
           "rows": "| Una fila para cada | {rows} |", "day": "día ({rows})", "totals": "| Lo que se suma | {totals}. Al final, el total de todo |", "asks": "| Antes de abrirse, pregunta | {asked}. Si nadie toca nada, sale todo |", "asks nothing": "| Antes de abrirse, pregunta | Nada: sale todo |",
           "sheet": "| La hoja | {size}, {way} |", "a4": "A4", "letter": "Carta, el tamaño de Estados Unidos", "portrait": "en vertical", "landscape": "apaisada",
           "what for": "El informe que ya tienes es para mirarlo en pantalla. Este es para el papel: una reunión, un correo, una carpeta. Su tabla sigue en la hoja siguiente con sus títulos, y su PDF sale igual cada vez.",
           "makes": "Con tu sí, se crea una pieza en {area}: {name}. En Fabric es un informe paginado (paginated report). Nada de lo que tienes cambia.", "again": "Con tu sí, {name} se vuelve a escribir. No cambia nada más.",
           "same": "{name} ya está en Fabric, como lo ves aquí. No hay nada que cambiar.", "by hand": "Alguien cambió {name} a mano, y esos cambios se quedan. Lo que cambies aquí no le llega.",
           "who": "Quien lo abre lee con su propia cuenta, y ve en el papel lo mismo que le deja ver tu modelo.", "roles": "Los roles de tu proyecto valen también aquí: {roles}.",
           "hidden": "Quien esté en {role} no puede ver {hidden}, y este papel lo lleva: le dará un error. Quítalo del papel, o no compartas el papel con esas personas.",
           "left": "Se quedan fuera: {left}. {room}", "wider": "Con la hoja apaisada caben {number} totales.", "full": "Caben {number} totales como mucho.",
           "personal": "{column} parece decir quién es alguien. Si eliges uno en un enlace, queda escrito en el enlace."},
}


# ---------------------------------------------------------------- what there is

def project_of(folder):
    """The project, which needs its model: it is what the paper reads."""
    project = incremental.project_of(folder)
    if "model" not in project.state["done"]:
        stop("this project has no semantic model yet, and that is what the paper reads. Build it with the new-project guide (/fabric-starter:new-project), until its report. Nothing was changed.")
    if "model" not in project.state["items"]:
        stop("the model of this project is not there now: the last command was cut while it was making it again. Do status, with the new-project guide (/fabric-starter:new-project): it says how to go on. Nothing was changed.")
    return project


def applied(folder):
    """The project, with its paper in Fabric."""
    project = project_of(folder)
    if "paper" not in project.state["items"]:
        stop("this project has no report to print in Fabric yet. Do draft and plan, show it, and do apply after their yes.")
    return project


def colors(plan):
    """The colors and the letter of the paper: the ones of the style of the report, but always on white, also if the one of the screen is dark. A ValueError if what the plan says of them is not right."""
    return style.make({**style.written_so(plan.get("style")), "mode": "light"})


def written(project, paper):
    """The file of the paper, with the plan of now."""
    return rdl.report(project.plan, project.state["items"]["model"], paper, colors(project.plan))


def file_of(project):
    """Where its file is on this computer. Fabric only takes it with the name of the report."""
    return project.files("paper") / f"{project.name('paper')}.rdl"


def waits(project):
    """Why the paper that is in Fabric is not the one of the plan. Empty if it is, or if there is none. It asks Fabric nothing: the file that was uploaded is on this computer.
    Without its model, which a command that was cut can leave out for a while, there is nothing to say yet: the model goes first."""
    if not {"paper", "model"} <= set(project.state["items"]):
        return ""
    file, by_hand = file_of(project), project.touched("paper")
    if file.exists() and build.mark(project.files("paper")) != project.state.get("uploaded", {}).get("paper"):
        return "what was changed by hand in the file of the paper is not in Fabric yet. Do apply after their yes: it puts it there" if by_hand else "the last apply did not finish, and the paper in Fabric is the one of before. Do apply again"
    if by_hand:  # it is what they want, whatever the plan says
        return ""
    if "paper" not in project.plan or wrong(project):
        return "the paper in Fabric is from before the last changes of plan.json, and the part paper of the plan does not go with them. Do plan: it says what to put right"
    if not file.exists() or file.read_text(encoding="utf-8") != written(project, project.plan["paper"]):
        return "the paper in Fabric is from before the last changes of plan.json, or of this guide. Show it with plan, and write it again with apply after their yes"
    return ""


def unlicensed():
    """If Power BI says that this account has no paid license. It does not say it of a paper, but of publishing an app. With any other answer, or with none, nobody knows."""
    said = or_else(lambda: api("powerbi", "availableFeatures"), {})
    features = said.get("features") if isinstance(said, dict) else None  # a proxy can answer with a page of its own, and look goes on without this note
    return any(one.get("name") in APPS and one.get("extendedState") == "UserNotLicensed" for one in features or [])


def look(folder):
    project = project_of(folder)
    plan = project.plan
    show(project=plan["project"], language=plan["language"], model=f"{project.name('model')}, {project.link('model')}")
    found = caught(lambda: govern.totals_in_model(project))
    print("\nWHAT THE MODEL ADDS UP TO, read in Fabric now" + (f": it did not answer. {govern.why(found)}" if isinstance(found, SystemExit) else ""))
    for name, total in ({} if isinstance(found, SystemExit) else found).items():
        print(f"- {name}: {govern.number(total or 0, plan['language'])}")
    print("\nTHE COLUMNS. Each one can be a part (--group, but not the dates), a row (--rows), and something that it asks before it opens (--ask)")
    for column in definitions.groups_of(plan):
        print(f"- {definitions.label(plan, column)} ({column}): {govern.values_of(project, column)}")
    if plan.get("copy_of"):
        return print("\nTHE PAPER: the copy in Production does not have one yet. It is made in Tests, and this guide does not take it to Production")
    if "paper" not in project.state["items"]:
        print("\nTHE PAPER: there is none in Fabric yet." + (" There is a proposal in plan.json." if "paper" in plan else ""))
        if unlicensed():
            print(f"NOTE: Power BI says that this account has no paid license, and {LICENSE} Without it, Fabric will most likely not take the paper. Tell them before the plan, and ASK if they want to go on")
        return show(next_step="plan" if "paper" in plan else "draft")
    print(f"\nTHE PAPER: {project.name('paper')}" + (f". {rdl.said(plan, project.state['paper'], 'by')}" if fits(plan, project.state["paper"]) else ""))
    seen = caught(lambda: project.look_at(["paper"])["paper"])
    if isinstance(seen, SystemExit):
        print(f"NOTE: {govern.why(seen)}")
    elif not seen[1]:
        print("NOTE: somebody deleted it in Fabric. If they want it again: plan, and apply after their yes")
    elif project.would_lose("paper", seen[0]):
        print("NOTE: somebody changed it in Fabric, after this guide wrote it. That change stays, unless apply --replace writes it again")
    if project.touched("paper"):
        print(f"NOTE: its file was changed by hand, in {project.files('paper')}. This guide does not write over it")
    if waiting := waits(project):
        print(f"NOTE: {waiting}")
    show(open_it=project.link("paper"), next_step="plan" if waiting or not isinstance(seen, SystemExit) and not seen[1] else "none. Its link with something chosen: open")


def counted(project):
    """How many different values each column of gold has, {column: number}. Empty if the model does not answer: then the proposal follows the order of the plan."""
    names = list(definitions.groups_of(project.plan))
    row = or_else(lambda: govern.rows(project, "EVALUATE ROW(" + ", ".join(f'"c{place}", DISTINCTCOUNT({definitions.dax_column(project.plan, name)})' for place, name in enumerate(names)) + ")")[0], {})
    return {name: row[f"[c{place}]"] for place, name in enumerate(names) if f"[c{place}]" in row}


# ---------------------------------------------------------------- the plan

def well_made(paper):
    """If the part paper of a plan has all that it needs, each thing of its kind. Somebody can have changed it by hand."""
    def names(them):
        return isinstance(them, list) and all(isinstance(one, str) for one in them)
    return isinstance(paper, dict) and set(paper) == PARTS and isinstance(paper["name"], str) and isinstance(paper["group"], (str, type(None))) and isinstance(paper["rows"], str) \
        and names(paper["totals"]) and names(paper["ask"]) and paper["size"] in [*rdl.SIZES] and isinstance(paper["landscape"], bool)


def fits(plan, paper):
    """If the columns and the totals of a paper are ones that the plan has now."""
    return well_made(paper) and {column for column in (paper["group"], paper["rows"], *paper["ask"]) if column} <= set(definitions.groups_of(plan)) and set(paper["totals"]) <= {measure["name"] for measure in plan["gold"]["measures"]}


def questions_of_always(plan, group):
    """What the paper asks if nobody says anything else: from, to and, of the parts, which ones. The months are not asked twice."""
    kinds, month = definitions.groups_of(plan), definitions.TEXTS[plan["language"]]["month"]
    day = next((name for name, kind in kinds.items() if kind == "date"), None)
    return [name for name in (day, group if group != month or not day else None) if name]


def propose(plan, values, **chosen):
    """A paper that goes well with these data. The parts are of the column with the fewest values, if they are few, and the rows of the next one: like that, each part has some rows. With no other column, the
    rows are the months. values: how many each column has. chosen: what the person said already."""
    kinds, month = definitions.groups_of(plan), definitions.TEXTS[plan["language"]]["month"]
    day = next((name for name, kind in kinds.items() if kind == "date"), None)
    groups = [name for name, kind in kinds.items() if kind != "date" and name not in definitions.times_of(plan) and not (day and name == month)]  # what an approach takes out of the date is not a part of a paper
    by_size = sorted(groups, key=lambda name: values.get(name, len(groups) - groups.index(name)))  # if nobody knows how many there are: a category comes after its products
    group = chosen["group"] if "group" in chosen else next((name for name in by_size if 1 < values.get(name, 2) <= FEW and name != chosen.get("rows")), None)
    if group and "group" not in chosen and "rows" not in chosen and len(groups) == 1 and not day:
        group = None  # with only one column, each part would have one row
    rows = chosen.get("rows") or next((name for name in groups if name != group and values.get(name, 2) <= MANY), None) or (month if day and month != group else next((name for name in groups if name != group), day))
    paper = {"name": f"{safe_name(plan['project'])}_{'para_imprimir' if plan['language'] == 'es' else 'to_print'}", "group": group, "rows": rows, "totals": [],
             "ask": questions_of_always(plan, group), "size": "letter" if definitions.TEXTS[plan["language"]]["culture"] == "en-US" else "a4", "landscape": False, **chosen}
    paper["totals"] = chosen.get("totals") or [measure["name"] for measure in plan["gold"]["measures"]][:rdl.most(paper)]
    return paper


def kept(plan, was, chosen):
    """What stays of the paper of before when the person changes something of it. What was only a proposal, and does not go with the change, is proposed again."""
    gone = set()
    if chosen.get("group") and chosen["group"] == was["rows"]:
        gone |= {"rows"}
    if chosen.get("rows") and chosen["rows"] == was["group"]:
        gone |= {"group"}
    if "group" in {*chosen, *gone} and was["ask"] == questions_of_always(plan, was["group"]):
        gone |= {"ask"}
    if {"size", "landscape"} & set(chosen) and was["totals"] == [measure["name"] for measure in plan["gold"]["measures"]][:rdl.most(was)]:
        gone |= {"totals"}
    return {name: value for name, value in was.items() if name not in gone}


def draft(folder, again=False, **chosen):
    project = project_of(folder)
    project.stop_if_production()
    plan, was = project.plan, project.plan.get("paper")
    day = next((name for name, kind in definitions.groups_of(plan).items() if kind == "date"), None)

    def named(name):
        """A column or a total as the plan calls it. People also say none, and the date."""
        found = govern.called(plan, name)
        return None if alike(name) in ("none", "ninguno", "ninguna", "nada") else day if day and found == name and alike(name) in ("date", "dates", "fecha", "fechas") else found
    chosen = {name: value if name in ("name", "size", "landscape") else named(value) if name in ("group", "rows") else [one for one in map(named, value) if one] for name, value in chosen.items()}
    was, values = kept(plan, was, chosen) if well_made(was) and not again else {}, counted(project)
    project.plan["paper"] = propose(plan, values, **{**was, **chosen})
    definitions.write(project.folder / "plan.json", project.plan)
    show(plan_written_in=project.folder / "plan.json")
    if (many := values.get(rows := project.plan["paper"]["rows"], 0)) > MANY:
        print(f"NOTE: {definitions.label(plan, rows)} has {many} different values, and each one is a row: more than {many // rdl.lines(project.plan['paper'])} sheets. ASK if they want it like that, or a row for each value of another column (--rows)")
    print_plan(project)


def wrong(project):
    """What is not right in the part paper of the plan."""
    plan, paper, problems = project.plan, project.plan.get("paper"), []
    if not isinstance(paper, dict):
        return ["plan.json has no part paper. Run draft first."]

    def need(condition, problem):
        if not condition:
            problems.append(problem)
        return condition
    if "rows" in paper and not paper["rows"]:
        return [f"paper.rows needs a column, and there is no other one for it. The columns are: {', '.join(definitions.groups_of(plan))}. Without parts, any of them can go in the rows: --group none."]
    if not well_made(paper):
        return [f"paper needs these parts, as draft writes them, and no other one: {', '.join(sorted(PARTS))}. paper.size is {' or '.join(rdl.SIZES)}. Do draft --again: it writes all of it again."]
    kinds, totals = definitions.groups_of(plan), [measure["name"] for measure in plan["gold"]["measures"]]
    known = ", ".join(kinds)
    dates = [name for name, kind in kinds.items() if kind == "date"]
    for field, names in (("group", [paper["group"]] if paper["group"] else []), ("rows", [paper["rows"]]), ("ask", paper["ask"])):
        for name in names:
            need(name in kinds, f"paper.{field} has '{name}', which is not a column of gold now. They are: {known}.")
    need(paper["group"] not in dates, f"paper.group cannot be {paper['group']}: there would be a part for each day. For a row for each day, put it in paper.rows. For a part for each month, paper.group is {definitions.TEXTS[plan['language']]['month']}.")
    need(paper["group"] != paper["rows"], "paper.group and paper.rows are the same column: each part would have only one row.")
    need(len([name for name in paper["ask"] if name in dates]) <= 1, "paper.ask has more than one column of dates, and the paper can only ask about one: it is where From and To go.")
    need(len({alike(name) for name in paper["ask"]}) == len(paper["ask"]), "paper.ask has the same column twice.")
    need(paper["totals"], "paper.totals is empty: a paper needs at least one total.")
    need(len(set(paper["totals"])) == len(paper["totals"]), "paper.totals has the same total twice.")
    for name in paper["totals"]:
        need(name in totals, f"paper.totals has '{name}', which is not a total of the plan now. They are: {', '.join(totals)}.")
    room, wide = rdl.most(paper), rdl.most({**paper, "landscape": True})
    need(len(paper["totals"]) <= room, f"{len(paper['totals'])} totals do not fit side by side: there is room for {room}" + (f", and for {wide} with the sheet on its side (--landscape)" if wide > room else "") + ". The rest of the sheet would come out as another sheet, almost blank.")
    others = {name.lower() for name in project.plan["names"].values()} | {project.name(kind).lower() for kind in project.state["items"] if kind != "paper"}
    need(re.fullmatch(r"\w[\w -]{0,99}", paper["name"]) and paper["name"] == paper["name"].strip() and paper["name"].lower() not in others, "paper.name needs a name that the project does not have yet, with letters, numbers, spaces, _ and -.")
    if "paper" in project.state["items"]:
        need(project.state["paper"]["name"] == paper["name"], f"paper.name cannot change once it is in Fabric: it is {project.state['paper']['name']}.")
    try:
        colors(plan)
    except (TypeError, ValueError) as error:
        problems.append(f"style is not right in plan.json, and the paper has its colors. {error}")
    return problems


def print_plan(project):
    plan, problems = project.plan, wrong(project)
    if not problems:
        paper, words, there = plan["paper"], WORDS[plan["language"]], "paper" in project.state["items"]
        label = lambda column: definitions.label(plan, column)  # noqa: E731
        day, names, asked = rdl.day_of(plan, paper), [measure["name"] for measure in plan["gold"]["measures"]], rdl.WORDS[plan["language"]]
        asks = [*([asked["StartDate"], asked["EndDate"]] if day else []), *map(label, rdl.lists_of(plan, paper))]
        is_day = definitions.groups_of(plan)[paper["rows"]] == "date"
        print("\n" + words["title"].format(project=plan["project"]) + "\n\n" + words["head"])
        print(words["each"].format(dates=words["dates"] if day else ""))
        if paper["group"]:
            print(words["group"].format(group=label(paper["group"])))
        print(words["rows"].format(rows=words["day"].format(rows=label(paper["rows"])) if is_day else label(paper["rows"])))
        print(words["totals"].format(totals=govern.in_words(paper["totals"], words)))
        print(words["asks"].format(asked=govern.in_words(asks, words)) if asks else words["asks nothing"])
        print(words["sheet"].format(size=words[paper["size"]], way=words["landscape" if paper["landscape"] else "portrait"]))
        lines = [words["what for"], words["who"]]
        if roles := govern.roles_in(project.state):
            lines.append(words["roles"].format(roles=govern.in_words([role["name"] for role in roles], words)))
            on_it = {*paper["totals"], *[label(column) for column in (paper["group"], paper["rows"], *paper["ask"]) if column]}
            lines += [words["hidden"].format(role=role["name"], hidden=govern.in_words(hidden, words)) for role in roles if (hidden := [name for name in govern.hidden_by(plan, role) if name in on_it])]
        if left := [name for name in names if name not in paper["totals"]]:
            room, wide = rdl.most(paper), rdl.most({**paper, "landscape": True})
            lines.append(words["left"].format(left=govern.in_words(left, words), room="" if len(paper["totals"]) < room else words["wider"].format(number=wide) if wide > room else words["full"].format(number=room)).strip())
        lines += [words["personal"].format(column=label(column)) for column in rdl.lists_of(plan, paper) if govern.personal(govern.table_of(plan, column), column)]
        lines.append(words["makes" if not there else "by hand" if project.touched("paper") else "again" if waits(project) else "same"].format(name=paper["name"], area=plan["workspace"]))
        print("\n" + "\n".join(f"- {line}" for line in lines))
    print("\n" + ("\n".join(f"FIX: {problem}" for problem in problems) or "The plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right."))
    return not problems


# ---------------------------------------------------------------- in Fabric

def goes_first(project):
    """Stop if the model in Fabric is not the one of the plan: the paper would ask it for something that it does not have."""
    if left := build.unfinished(project.state):
        stop(f"the new-data guide (/fabric-starter:new-data) goes first: {left}. Nothing was changed.")
    old = next((step for step in ("silver", "gold", "model") if project.of_another_plan(step)), "gold" if project.not_in_gold() else None)
    if old == "model" and (waiting := project.rules_wait()):
        stop(f"the data-rules guide (/fabric-starter:data-rules) goes first: {waiting}. Nothing was changed.")
    if old:
        stop(f"the step '{old}' goes first, with the new-project guide (/fabric-starter:new-project): it was done before the last change of plan.json, and the paper would ask the model for something that it does not have. Nothing was changed.")


def right(project, text, way_out=""):
    """Stop if a file would not work in Fabric. Nothing has been uploaded yet."""
    if problems := rdl.wrong(text, project.state["items"]["model"]):
        stop("the file of the paper is not right, and it was not uploaded: " + "; ".join(problems) + "." + way_out)


def by_hand(project):
    """The file that somebody changed here is the one that goes. It has to be the only one, with the name of the report, and right."""
    if project.plan["paper"] != project.state["paper"]:
        stop(f"the file of the paper was changed by hand, in {project.files('paper')}, and what changed in the plan is not in it. Nothing was changed. ASK what they want. To have the paper as the plan says: "
             "keep a copy of what they changed, delete that folder, and do this again. To keep it as they have it: leave the part paper of plan.json as it was.")
    there = [file.name for file in project.files("paper").rglob("*") if file.is_file() and file.name not in (".platform", *build.LITTER)]
    if there != [file_of(project).name]:
        stop(f"in {project.files('paper')} there has to be only one file, {file_of(project).name}, and there is: {', '.join(there) or 'nothing'}. Nothing was changed.")
    right(project, file_of(project).read_text(encoding="utf-8-sig"), f" Somebody changed it by hand. Put it right there, in {file_of(project)}. Or, to have the paper as the plan says: keep a copy of what they changed, delete that folder, and do this again.")


def apply(folder, replace=False):
    project = project_of(folder)
    project.stop_if_production()
    with incremental.one_at_a_time(project, "apply"):
        project.begin()  # a command that was cut can have left the paper made, and then its name does not change any more
        if problems := wrong(project):
            stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
        goes_first(project)
        project.replace, paper, text = replace, project.plan["paper"], written(project, project.plan["paper"])
        right(project, text)
        if "paper" not in project.state["items"]:
            project.state["paper"] = paper  # its name is there, and look_at needs it
        if project.touched("paper"):
            by_hand(project)
        print("Looking at what there is in Fabric...", flush=True)
        seen = project.look_at(["paper"])
        project.ask_first(seen)
        project.state["paper"] = paper
        project.save()
        print("Writing the paper, if it is not there already as the plan says. It takes less than one minute...", flush=True)
        wrote = upload(project, lambda target: definitions.write(target / f"{paper['name']}.rdl", text), seen)
    show(**{"written" if wrote else "already in Fabric as the plan says": f"{project.name('paper')}, a report to print: {rdl.said(project.plan, paper, 'what')}"}, open_it=project.link("paper"),
         next_step="check. It says if the paper adds up to the same as the model, and it needs no other yes")


def dressed(project):
    """The paper that is in Fabric, with the colors that the plan has now. What it adds up and what it asks stay as they are."""
    paper = project.state["paper"]
    if project.touched("paper"):
        return print(f"NOTE: {project.name('paper')} was changed by hand, so it stays as they have it: its colors too")
    if wrong(project) or project.plan["paper"] != paper:
        return print(f"NOTE: {project.name('paper')} was not written again: what the plan says of it is not what Fabric has. With the print-report guide (/fabric-starter:print-report): plan, and apply after their yes. It puts the colors too")
    print(f"Writing {project.name('paper')}. It takes less than one minute...", flush=True)
    upload(project, lambda target: definitions.write(target / f"{paper['name']}.rdl", written(project, paper)), None)


def upload(project, writer, seen):
    """Put it in Fabric, if it is not there already as it has to be: it returns how many it wrote. Fabric can say that it could not import a report, and take the same file a moment later."""
    for wait in (10, 20, 0):
        wrote = caught(lambda: project.publish_all({"paper": writer}, seen))
        if not isinstance(wrote, SystemExit):
            return wrote
        if not wait or "failed to import" not in str(wrote).lower():
            if re.search('could not create.*Fabric answered 400.*"UnknownError"', str(wrote), re.DOTALL):
                stop(f"{str(wrote).removeprefix('STOPPED: ')}\n{NO_REASON}")
            raise wrote
        print("Fabric could not take the file now. It happens sometimes with these reports. Once more...", flush=True)
        in_time(wait)
        time.sleep(wait)
        seen = None  # it may have made something: it has to be looked at again


# ---------------------------------------------------------------- to open it

def a_date(text):
    try:
        return datetime.datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        stop(f"'{text}' is not a date. Write it as YYYY-MM-DD, such as 2026-01-31.")


def values_there(project, column, wanted):
    """These values as they are written in the data. The link is read letter by letter: with another accent or another capital, the paper would come out empty."""
    plan, paper = project.plan, project.state["paper"]
    label, found = definitions.label(plan, column), caught(lambda: govern.rows(project, rdl.questions(plan, paper)[rdl.lists_of(plan, paper)[column]]))
    if isinstance(found, SystemExit):
        print(f"NOTE: the model did not say now which values {label} has, so they go in the link as they were given. {govern.why(found)}")
        return wanted
    there = {alike(value): value for value in (row["[PaperValue]"] for row in found)}
    if missing := [value for value in wanted if alike(value) not in there]:
        personal = govern.personal(govern.table_of(plan, column), column) or any("@" in value for value in there.values())
        stop(f"{label} has no {' or '.join(missing)}. " + ("Its values are not said here, because they look personal." if personal else f"It has: {', '.join(there.values())}." if len(there) <= FEW else f"It has {len(there)} values: look at how it is written in the report."))
    return list(dict.fromkeys(there[alike(value)] for value in wanted))


def open_it(folder, first=None, last=None, only=(), pdf=False):
    project = applied(folder)
    plan, paper = project.plan, project.state["paper"]
    if not fits(plan, paper):
        stop(f"{waits(project) or 'the paper does not go with plan.json'}. Nothing was changed.")
    lists, day = rdl.lists_of(plan, paper), rdl.day_of(plan, paper)
    can = ", ".join([*(["--from", "--to"] if day else []), *[f"--only \"{definitions.label(plan, column)} = ...\"" for column in lists]]) or "nothing"
    asks = f"The paper asks: {can}. For it to ask something else: draft --ask, plan, and apply after their yes. Nothing was changed."
    if (first or last) and not day:
        stop(f"the paper does not ask about dates. {asks}")
    first, last = (a_date(text) if text else None for text in (first, last))
    if first and last and first > last:
        stop(f"{first} comes after {last}: with those dates the paper would be empty.")
    given = [(name, value.isoformat()) for name, value in zip(rdl.DATES, (first, last)) if value]
    for text in only or ():
        name, equal, values = text.partition("=")
        column = govern.called(plan, name.strip())
        if not equal or not govern.parts_of(values):
            stop(f"'{text}' does not say what to choose. Write it like this: \"Category = Food\", or \"Category = Food / Drinks\" for several values.")
        if column not in lists:
            stop(f"the paper does not ask about '{name.strip()}'. {asks}")
        given += [(rdl.parameter(column), value) for value in values_there(project, column, govern.parts_of(values))]
        if govern.personal(govern.table_of(plan, column), column):
            print(f"WARNING: {definitions.label(plan, column)} seems to say who somebody is, and what was chosen is written in the link. Whoever has the link can read it")
    asked = [f"rp:{name}={urllib.parse.quote(value, safe='')}" for name, value in given] + (["rdl:format=PDF"] if pdf else [])
    link = f"https://app.powerbi.com/groups/{project.state['workspace_id']}/rdlreports/{project.state['items']['paper']}" + (f"?{'&'.join(asked)}" if asked else "")
    if len(link) > LONGEST:
        stop(f"with so many values the link has {len(link)} letters, and the longest one that opens has {LONGEST}. Choose fewer values, or choose them in the paper itself: {project.link('paper')}")
    if waiting := waits(project):
        print(f"NOTE: {waiting}")
    show(open_it=link)
    print("The link gives no permission: whoever opens it needs to be able to see the paper and the data of the model" + (". It downloads the PDF, after some seconds" if pdf else ""))


# ---------------------------------------------------------------- if it adds up

TAKE = '''
import json
import time
import xml.etree.ElementTree as ET

import requests

WHO = {"Authorization": "Bearer " + notebookutils.credentials.getToken("pbi")}


def taken():
    """What the paper adds up to, as Fabric draws it with nothing chosen. The file never leaves this notebook: only its sums do."""
    one = requests.post(f"{REPORT}/ExportTo", headers=WHO, json={"format": "XML"}, timeout=60)
    if one.status_code != 202:
        return {"answered": one.status_code, "says": one.text[:300]}
    export = f"{REPORT}/exports/{one.json()['id']}"
    for _ in range(100):
        time.sleep(3)
        one = requests.get(export, headers=WHO, timeout=60)
        if one.status_code not in (200, 202) or one.json()["status"] in ("Succeeded", "Failed"):
            break
    if one.status_code != 200 or one.json()["status"] != "Succeeded":
        return {"answered": one.status_code, "says": one.text[:300]}
    one = requests.get(f"{export}/file", headers=WHO, timeout=60)
    if one.status_code != 200:
        return {"answered": one.status_code, "says": one.text[:300]}
    rows = [row for row in ET.fromstring(one.content).iter() if any(column in row.attrib for column in COLUMNS)]
    return {"rows": len(rows), "sums": [sum(float(row.get(column) or 0) for row in rows) for column in COLUMNS]}


notebookutils.notebook.exit(json.dumps(taken()))
'''


def asked_for(project):
    """What the question of the paper adds up to, {total: number}, with every date and every value: what comes out if nobody chooses anything. It is read in the file that was uploaded. None if it is
    not there as this guide writes it, because somebody changed it by hand."""
    paper, file = project.state["paper"], file_of(project)
    text = file.read_text(encoding="utf-8-sig") if file.exists() else written(project, paper)
    question, dates = (rdl.asked_in(text, name) for name in ("Rows", "Dates"))
    if not question or rdl.needed(question) - ({*rdl.DATES} if dates else set()) or not all(f'"PaperTotal{number}"' in question for number, _ in enumerate(paper["totals"], 1)):
        return None
    for name, value in zip(rdl.DATES, (govern.rows(project, dates)[0].get(f"[{column}]") for column in rdl.DATES.values()) if dates else ()):
        question = question.replace(f"@{name}", definitions.dax_value("text", (value or "1900-01-01")[:10]))
    rows = govern.rows(project, question)
    return {name: sum(row.get(f"[PaperTotal{number}]") or 0 for row in rows) for number, name in enumerate(paper["totals"], 1)}


def drawn(project):
    """What the paper adds up to on the sheet, {total: number}: a temporary notebook takes it out of Fabric as data, and adds it up. Or a text that says why nobody could."""
    columns = [rdl.saved_as(project.plan)[name] for name in project.state["paper"]["totals"]]
    address = f"https://api.powerbi.com/v1.0/myorg/groups/{project.state['workspace_id']}/reports/{project.state['items']['paper']}"
    code = (f"# The paper and the model as they were written the last time: {project.sent('paper')} {project.sent('model')}\n"  # after another apply this is another question, and nobody takes the answer to the one of before
            f"REPORT, COLUMNS = {json.dumps(address)}, {json.dumps(columns)}\n{TAKE}")
    answer = caught(lambda: run_once(project.state["workspace"], code))
    if isinstance(answer, SystemExit):
        return govern.why(answer)
    if "sums" not in answer:
        return f"it answered {answer['answered']}" + (": this account, or this company, cannot take reports out like this" if answer["answered"] == 403 else f": {govern.why(answer['says'])}")
    return dict(zip(project.state["paper"]["totals"], answer["sums"])) if answer["rows"] else "in what came out there were no rows with those names"


def check(folder):
    """If the paper adds up to the same as the model: first what it asks for and then, if Fabric lets this account take it out, what is on the sheet."""
    project = applied(folder)
    plan, paper, language = project.plan, project.state["paper"], project.plan["language"]
    if not fits(plan, paper):
        stop(f"there is nothing to compare with: {waits(project)}. Nothing was changed.")
    if waiting := waits(project):
        print(f"NOTE: {waiting}. This checks the one that is there")
    model = caught(lambda: govern.totals_in_model(project))
    if isinstance(model, SystemExit) or set(paper["totals"]) - set(model):
        stop("the model did not say its totals, so there is nothing to compare with. Nothing was changed. " + (govern.why(model) if isinstance(model, SystemExit) else "It does not have all of them yet: do the steps gold and model of the new-project guide (/fabric-starter:new-project)."))
    said = lambda name, total: f"{name} {govern.number(total, language)}"  # noqa: E731

    def compared(found, where):
        """Say each total next to the one of the model, and stop if one is another number."""
        same = {name: build.equal(model[name], found[name]) for name in paper["totals"]}
        for name in paper["totals"]:
            print(f"- {name}: {govern.number(model[name], language)} in the model, and {govern.number(found[name], language)} {where}. Match: {'yes' if same[name] else 'NO, something is wrong'}")
        if not all(same.values()):
            stop("the paper does not add up to the same as the model. Nobody should print it yet. Do check again, in case the data was loading at the same time. "
                 "If it says the same, show the person both numbers, and look at the file of the paper: " + str(file_of(project)))
    asked = caught(lambda: asked_for(project))
    if isinstance(asked, SystemExit):
        stop(f"the model did not answer what the paper asks for, so the paper will not open either. Nothing was changed. {govern.why(asked)}")
    print(f"A temporary notebook takes {project.name('paper')} out of Fabric as data, and adds it up. It takes about two minutes...", flush=True)
    sheet = drawn(project)
    print("\nWHAT THE PAPER ADDS UP TO, with everything in it")
    if isinstance(sheet, dict):
        compared(sheet, "on the paper")
        return show(open_it=project.link("paper"), next_step="none. Its link with something chosen: open")
    if asked:
        compared(asked, "in what the paper asks for")
    print(f"NOTE: Fabric did not let this guide take the paper out to add it up ({sheet}), so nobody has seen yet what is on the sheet. "
          f"ASK the person to open it, without choosing anything, and to look at its last line, {rdl.WORDS[language]['total']}. It has to say: {', '.join(said(name, model[name]) for name in paper['totals'])}")
    show(open_it=project.link("paper"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("look", "draft", "plan", "apply", "open", "check"):
        commands.add_parser(name).add_argument("folder")
    new, link = commands.choices["draft"], commands.choices["open"]
    for name in ("--name", "--group", "--rows"):
        new.add_argument(name)
    new.add_argument("--totals", nargs="+")
    new.add_argument("--ask", nargs="+")
    new.add_argument("--size", choices=list(rdl.SIZES))
    way = new.add_mutually_exclusive_group()
    way.add_argument("--landscape", action="store_true", default=None)
    way.add_argument("--portrait", action="store_false", dest="landscape", default=None)
    new.add_argument("--again", action="store_true")
    commands.choices["apply"].add_argument("--replace", action="store_true")
    link.add_argument("--from", dest="first")
    link.add_argument("--to", dest="last")
    link.add_argument("--only", nargs="+", action="extend")
    link.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    if args.command == "look":
        look(args.folder)
    elif args.command == "draft":
        draft(args.folder, args.again, **{name: value for name in ("name", "group", "rows", "totals", "ask", "size", "landscape") if (value := getattr(args, name)) is not None})
    elif args.command == "plan":
        sys.exit(not print_plan(project_of(args.folder)))
    elif args.command == "apply":
        apply(args.folder, args.replace)
    elif args.command == "check":
        check(args.folder)
    else:
        open_it(args.folder, args.first, args.last, args.only, args.pdf)


if __name__ == "__main__":
    speak()
    main()
