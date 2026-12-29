"""Choose what the report of a project tells, with the approach of an area, and how it looks: a style of the gallery, the colors of the person, or the ones of their logo.

  look FOLDER     the approaches that fit their data, the styles, and a page that shows the report in all of them. --focus NAME: the KPIs of one approach, one by one
  draft FOLDER    choose. What it tells: --focus NAME, with --kpi, --target and --column if they want others, or --focus none for the usual report. How it looks: --style NAME, or --color with one to four
                  colors, or --logo FILE, with --dark or --light, and --font. --none: as Power BI makes it. It only writes it in plan.json
  plan FOLDER     check it again and show it, after changing plan.json by hand
  apply FOLDER    write in Fabric what is not as the plan says: only the report, or its totals and its model too. --replace: also if somebody changed them there
  theme FOLDER    leave the style in a file, for the other reports that they have
"""
import argparse
import copy
import html
import pathlib
import sys
import tempfile

import build
import definitions
import focus
import focus_drawing
import focus_plan
import paper
import practice
import star
import style
from fabric import part_of, show, speak, stop

PAGE = "styles.html"
WORDS = {
    "en": {"title": "The style of the report of {project}", "head": "| What | How it is going to be |", "name": "Style", "colors": "Colors", "band": "{0}, in the band of the title and in the bars", "second": "{0}, to mark what matters",
           "letter": "Font", "mode": "Background", "light": "Light", "dark": "Dark", "good": "Measured", "passes": "The text is easy to read, and its colors can be told apart, with color blindness too", "fails": "WARNING: it does not pass this: {0}",
           "clean": "As Power BI makes it, with the name of the project above. It has no colors of its own", "none": "The report goes back to how it was at the beginning: without a style.",
           "same": "Only the look changes: the same page, with the same totals and the same numbers.", "seen": "The totals and the numbers are the same: only how they are shown changes.", "again": "Nothing new is created. This is written again: {0}.", "later": "The report is not in Fabric yet. The step `report` makes it with this style.",
           "see": "To see it before saying yes, open this file in the browser: {0}", "theme": "The file is here: {0}. In Power BI Desktop, in the report that you want: Design, Import theme.",
           "tells": "The report of {project}: what it tells, and how it looks", "approach": "Approach", "bare": "As Power BI makes it, without colors of its own", "other": "The report has {0}.", "usual": "The report goes back to the usual page: your totals, a chart by date and bars by group.",
           "new": "New totals, which the KPIs need: {0}.", "gone": "These totals go, because the approach of before had put them: {0}.", "stay": "The other totals give the same as now: {0}.", "gold": "The table of gold is added up again, with the same data. That is why it takes longer than a change of colors.",
           "apart": "This stays as it is: {0}. Its own guide puts the new totals in it.", "soon": "This part is not in Fabric yet. The steps that are left of the project make it like this.",
           "choose": "Choose how to tell your data, and with which colors", "how": "1. How to tell it", "each": "Each approach answers its own questions. That is why its page is another one: other numbers, other charts and another order. These are the ones that fit your data. Tell Claude the name of the one that you want.",
           "yours": "The numbers are yours, worked out on this computer. It is a drawing: Power BI can show it a little differently.", "made_up": "Your data is not on this computer, so the numbers are made up. Look at what each one shows, and where.",
           "always": "The usual report", "always_for": "Your totals, a chart by date and bars by group. It works with any data", "chosen": "the one that you have chosen", "kpis": "Its KPIs: {0}.", "more": "What the others need: {0}."},
    "es": {"title": "El estilo del informe de {project}", "head": "| Qué | Cómo va a quedar |", "name": "Estilo", "colors": "Colores", "band": "{0}, en la banda del título y en las barras", "second": "{0}, para señalar lo importante",
           "letter": "Letra", "mode": "Fondo", "light": "Claro", "dark": "Oscuro", "good": "Medido", "passes": "Se lee bien, y sus colores se distinguen, también con daltonismo", "fails": "AVISO: esto no lo pasa: {0}",
           "clean": "Como lo hace Power BI, con el nombre del proyecto arriba. No lleva colores propios", "none": "El informe vuelve a como estaba al principio: sin estilo.",
           "same": "Solo cambia el aspecto: la misma página, con los mismos totales y los mismos números.", "seen": "Los totales y los números son los mismos: solo cambia cómo se ven.", "again": "No se crea nada nuevo. Se vuelve a escribir: {0}.", "later": "El informe todavía no está en Fabric. El paso `report` lo hace ya con este estilo.",
           "see": "Para verlo antes de decir que sí, abre este fichero en el navegador: {0}", "theme": "El fichero está aquí: {0}. En Power BI Desktop, en el informe que quieras: Design (Diseño), Import theme (Importar tema).",
           "tells": "El informe de {project}: qué cuenta y cómo se ve", "approach": "Enfoque", "bare": "Como lo hace Power BI, sin colores propios", "other": "El informe tiene {0}.", "usual": "El informe vuelve a la página de siempre: tus totales, una línea por fechas y barras por grupos.",
           "new": "Totales nuevos, que hacen falta para los KPIs: {0}.", "gone": "Estos totales se van, porque los había puesto el enfoque de antes: {0}.", "stay": "Los demás totales dan lo mismo que ahora: {0}.", "gold": "La tabla gold se suma otra vez, con los mismos datos. Por eso tarda más que un cambio de colores.",
           "apart": "Esto se queda como está: {0}. Los totales nuevos se los pone su propia guía.", "soon": "Esta parte todavía no está en Fabric. Los pasos que le faltan al proyecto la hacen ya así.",
           "choose": "Elige cómo contar tus datos, y con qué colores", "how": "1. Cómo contarlos", "each": "Cada enfoque contesta a sus propias preguntas. Por eso su página es distinta: otros números, otros gráficos y otro orden. Estos son los que encajan con tus datos. Dile a Claude el nombre del que quieras.",
           "yours": "Las cifras son las tuyas, calculadas en este ordenador. Es un dibujo: Power BI puede enseñarlo un poco distinto.", "made_up": "Tus datos no están en este ordenador, así que las cifras son inventadas. Fíjate en qué enseña cada uno, y dónde.",
           "always": "El informe de siempre", "always_for": "Tus totales, una línea por fechas y barras por grupos. Vale para cualquier dato", "chosen": "el que has elegido", "kpis": "Sus KPIs: {0}.", "more": "Lo que falta para los demás: {0}."},
}


def reports(project):
    """The pieces that have the style, of the ones that are in Fabric: the report, the one of the star and the one to print."""
    return [kind for kind in ("report", "star_report", "paper") if kind in project.state.get("items", {})]


def steps_again(project):
    """The steps that have to go again so that Fabric is as the plan says: only the report for its colors or for a target, the model too for other KPIs, and gold too for other totals. The ones that nobody has
    done yet are not here."""
    old = project.out_of_date()
    return [name for name in ("gold", "model", "report") if name in old]


def is_told_otherwise(project):
    """If the report has other numbers than what Fabric has, or it is not there yet: more than how it looks changes."""
    return "model" in steps_again(project) or "model" not in project.state.get("done", []) and bool(project.plan.get("focus"))


# ---------------------------------------------------------------- the page to choose

def their_rows(project):
    """The rows of their data, if it is on this computer: with them, the drawings have their numbers. None if it is not, or if its files went somewhere else. They are read once."""
    if not hasattr(project, "rows"):
        try:
            project.rows = focus_plan.rows_there(project)
        except (build.SourceError, OSError):
            project.rows = None
    return project.rows


def with_approach(plan, name, rows):
    """A plan with one approach, the one that it has or another one, and its KPIs worked out: (plan, numbers)."""
    now = copy.deepcopy(plan)
    if (plan.get("focus") or {}).get("id") != name:
        focus_plan.choose(now, name, rows=rows)
    return (now, focus.Numbers(now, rows)) if rows else practiced(now)


def practiced(plan):
    """The approach of a plan with practice data, for when nobody can read theirs from here. It only has what their data has, so its page has the same pieces as theirs, with other numbers."""
    name, language = plan["focus"]["id"], plan["language"]
    able, _ = focus_plan.able_to(copy.deepcopy(plan), name, [], None)
    with tempfile.TemporaryDirectory() as folder:
        other, rows = build.only_files([str(practice.file(name, language, folder))], language)
    here = focus.possible(focus.ALL[name], other, None, rows)  # with everything: the same total can come out of other columns than theirs. What they do not have goes out after it
    here["found"] = {role: column for role, column in here["found"].items() if role in able["found"] or focus.ALL[name]["roles"][role]["is"] not in ("group", "date")}
    here["totals"], here["kpis"] = {one: about for one, about in here["totals"].items() if one in able["totals"]}, [one for one in here["kpis"] if one in able["kpis"]]
    kpis = [kpi for kpi in plan["focus"]["kpis"] if kpi["id"] != focus.OWN]
    focus.add(other, name, here, {kpi["id"]: kpi["target"] for kpi in kpis if "target" in kpi}, [kpi["id"] for kpi in kpis])
    return other | {part: plan[part] for part in ("project", "style") if part in plan}, focus.Numbers(other, rows)


def page(project, first=None):
    """The page to choose, made on this computer and only for them: the approaches that fit their data, each one with its page, and the report that the plan has in every style. first: the style that they have
    chosen, which goes before the others."""
    plan, language, rows = project.plan, project.plan["language"], their_rows(project)
    words, now, say = WORDS[language], (plan.get("focus") or {}).get("id"), html.escape
    fits = dict(focus_plan.fitting(plan, rows)[0])
    names = list(dict.fromkeys(filter(None, [now, *fits])))
    drawings = {name: focus_drawing.Drawing(*with_approach(plan, name, rows), style.make("clean")) for name in names}
    usual = focus.take_out(copy.deepcopy(plan))
    numbers = rows and style.theirs(usual, rows) or style.invented(usual)

    def card(title, about, drawing, more=()):
        return f'<article><header><h3>{say(title)}</h3><p class="small">{say(about)}.</p></header>\n{drawing}\n' + (f'<div class="about">{"".join(f"<p>{say(line)}</p>" for line in more)}</div>' if more else "") + "</article>"

    def of(name):
        """One approach: its page, with the colors that the report would have with it, and its KPIs."""
        made, about = drawings[name], focus.ALL[name][language]
        lacks = focus_plan.lacking(plan, focus.ALL[name], fits[name]) if name in fits else []
        return card(about["name"] + (f" ({words['chosen']})" if name == now else ""), about["for"], made.dressed(style.make(made.plan.get("style") or "clean")),
                    [words["kpis"].format(", ".join(kpi["name"] for kpi in focus.kpis(made.plan))), *([words["more"].format("; ".join(f"{kpis}: {roles}" for kpis, roles in lacks))] if lacks else [])])

    above = None
    if names:
        cards = [of(name) for name in names] + [card(words["always"], words["always_for"], style.drawing(style.make(usual.get("style") or "clean"), numbers, language))]
        above = words["choose"], f'<h2>{words["how"]}</h2><p>{words["each"]}</p><p class="small">{words["yours" if rows else "made_up"]}</p>\n<div class="all wide">{"".join(cards)}</div>'
    chosen = style.make(first)["id"] if first else None
    return style.preview(([first] if first else []) + [name for name in style.GALLERY if name != chosen], plan, project.folder / PAGE,
                         page={"title": plan["project"], "made_up": not rows} if now else numbers, drawn=drawings[now].dressed if now else None, above=above)


# ---------------------------------------------------------------- the commands

def look(project, args):
    plan, words = project.plan, WORDS[project.plan["language"]]
    if args.focus:
        return focus_plan.details(plan, args.focus, args.column, their_rows(project))
    show(project=plan["project"], approach=focus_plan.name_of(plan, plan["focus"]["id"]) if plan.get("focus") else "none: the usual report", style=style.named(plan["style"], plan["language"]) if plan.get("style") else "none: as Power BI makes it",
         report=project.link("report") if reports(project) else "not in Fabric yet: the step report makes it, with what they choose")
    focus_plan.table(plan, their_rows(project), "look")
    print(f"\n| {words['name']} | " + {"en": "Good for", "es": "Va bien para"}[plan["language"]] + " | id |\n|---|---|---|")
    for name, one in style.GALLERY.items():
        print(f"| {one[plan['language']]['name']} | {one[plan['language']]['for']} | {name} |")
    print(f"\nTheir report with each approach that fits, and in each style: {page(project, plan.get('style'))}")
    print("ASK, after the approach: which style do they want? They can say one of these, the colors of their brand (one or two codes, such as #1F5FA8), or give their logo (a PNG or an SVG), and its colors are taken from it. An approach already comes with one that goes well with it.")
    print("ASK, only if they say nothing of it: light or dark? Any of them can be dark. Light is read better on paper and with a projector.")


def chosen(args, now):
    """The style that the person wants, as plan.json says it. now: the one that the plan has: a font, or the dark, can be asked for without saying the style again."""
    given = [part for part in ("style", "color", "logo") if getattr(args, part)]
    if args.none:
        if given or args.dark or args.light or args.font:
            stop("--none is a report without a style: it does not go with any other choice.")
        return None
    if len(given) > 1 or not given and not (now and (args.dark or args.light or args.font)):
        stop("say one thing: --style with a name of the gallery, or --color with their colors, or --logo with the file of their logo. Or --focus, with the approach that they want.")
    try:
        colors = args.color or args.logo and style.colors_in(args.logo)[:2]  # with more, the charts would look like a flag
    except OSError:
        stop(f"there is no file called {args.logo}.")
    if args.logo:
        print(f"The main colors of the logo: {', '.join(colors)}. The logo is read on this computer, and it goes nowhere.")
    if args.style and not style.called(args.style):
        style.asked(args.style)  # it stops, and says the ones that there are
    wanted = {"name": style.called(args.style)["id"]} if args.style else {"colors": style.asked({"colors": colors})["own"]} if colors else style.written_so(now)
    if args.dark or args.light:
        wanted["mode"] = "dark" if args.dark else "light"
    if args.font:
        wanted["font"] = args.font
    return wanted["name"] if list(wanted) == ["name"] else wanted


def page_of(plan):
    """What a report with an approach has, to say it inside a sentence."""
    said = focus_plan.words_in(plan)["page"]
    return said[0].lower() + said[1:]


def about_style(plan):
    """The lines of the table that say how the report looks, and what to keep in mind of its colors."""
    words, language, one = WORDS[plan["language"]], plan["language"], style.make(plan["style"])
    failed, about = [check[language] for check in style.checks(one) if not check["ok"]], style.GALLERY.get(one["id"])
    return [(words["name"], style.named(plan["style"], language) + (f". {about[language]['for']}" if about else "")),
            (words["colors"], words["clean"] if not one["theme"] else words["band"].format(one["brand"]) + "; " + words["second"].format(one["accent"])),
            (words["letter"], one["font"]), (words["mode"], words[one["mode"]]), (words["good"], words["fails"].format("; ".join(failed)) if failed else words["passes"])], one["notes"][language]


def about_totals(project):
    """What happens with the totals when the report tells another thing: the new ones, the ones that go and the ones that stay."""
    plan, words, before = project.plan, WORDS[project.plan["language"]], project.state.get("totals") or {}
    names = [measure["name"] for measure in plan["gold"]["measures"]]
    parts = {"new": [f"**{name}** = {focus_plan.worked_out(plan, name)}" for name in names if name not in before], "gone": [name for name in before if name not in names], "stay": [name for name in names if name in before]}
    return [words[part].format(", ".join(some)) for part, some in parts.items() if some] if before else []


def print_plan(project, doubts=()):
    plan, language = project.plan, project.plan["language"]
    words, problems, approach = WORDS[language], build.validate(plan), plan.get("focus")
    if not problems:
        steps, told, there = steps_again(project), is_told_otherwise(project), reports(project)
        rows, lines = [], []
        if approach:
            about = focus.approach_of(plan)[language]
            rows = [(words["approach"], f"{about['name']}. {about['for']}"), ("KPIs", ", ".join(kpi["name"] for kpi in focus.kpis(plan)))]
        if plan.get("style"):
            of_style, lines = about_style(plan)
            rows, lines = rows + of_style, [*lines]
        elif approach:
            rows.append((words["name"], words["bare"]))
        else:
            lines = [words["none"]] if not told else []
        lines += focus_plan.in_plan(plan)[1:] if approach else []
        if told:
            lines += [words["other"].format(page_of(plan)) if approach else words["usual"], *about_totals(project)]
        else:
            lines.append(words["seen" if approach else "same"])
        pieces = [f"`{project.name({'gold': 'gold_notebook'}.get(name, name))}`" for name in (steps if told else there)]
        lines += [words["again"].format(", ".join(pieces))] if pieces else [words["soon" if approach else "later"]]
        lines += [words["gold"]] if "gold" in steps else []
        if apart := [f"`{project.name(kind)}`" for kind in there if kind != "report"] if told else []:
            lines.append(words["apart"].format(", ".join(apart)))
        if approach or plan.get("style"):
            lines.append(words["see"].format(page(project, plan.get("style"))))
        print("\n" + words["tells" if approach else "title"].format(project=plan["project"]) + "\n")
        if rows:
            print(words["head"] + "\n|---|---|\n" + "\n".join(f"| {what} | {how} |" for what, how in rows) + "\n")
        print("\n".join(f"- {line}" for line in lines))
        if approach and (out := focus_plan.out_of_page(plan)):
            print(f"NOTE: the page has no room for {', '.join(out)}. They are in the model, for other reports, and in the page that says how each number is read. Say it to the person")
    print("\n" + ("\n".join(f"FIX: {problem}" for problem in problems) or (
        "The plan is not ready yet: the questions below, with ASK, go first. Nothing has been changed yet.\nNext: ask them. If an answer changes something, do draft again with it. If not, do plan: it prints the one to show." if doubts else
        "The plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right.")))
    for doubt in doubts:
        print(f"ASK before anything else: {doubt}")
    return not problems


def draft(project, args):
    project.stop_if_production()
    told, looks = args.focus or args.kpi or args.target or args.column, args.none or any(getattr(args, part) for part in ("style", "color", "logo", "font", "dark", "light"))
    before, doubts = copy.deepcopy(project.plan), build.put_focus(project, args) if told else []
    if looks or not told:
        try:
            wanted = chosen(args, project.plan.get("style"))
            style.make(wanted) if wanted else None
        except ValueError as error:
            stop(str(error))
        if wanted:
            project.plan["style"] = wanted
        else:
            project.plan.pop("style", None)
    if project.plan != before:
        definitions.write(project.folder / "plan.json", project.plan)
    show(plan_written_in=project.folder / "plan.json")
    print_plan(project, doubts)


def apply(project, replace):
    project.stop_if_production()
    if problems := build.validate(project.plan):
        stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
    if "model" not in project.state.get("done", []):
        stop("the report comes after the step model of the new-project guide (/fabric-starter:new-project). What they chose is written down: the steps that are left make the report with it.")
    project.replace, told = replace, is_told_otherwise(project)
    steps = [name for name in steps_again(project) if name != "report"]
    others = {kind: guide.dressed for kind, guide in (("star_report", star), ("paper", paper)) if kind in reports(project)}
    if steps or others:  # before the first one is written: all of them, or none
        project.ask_first(project.look_at([*({"gold": "gold_notebook"}.get(name, name) for name in steps), *(["report"] if steps else []), *others]))
    with part_of("apply"):
        for name in [*steps, "report"]:
            build.step(project, name)
    for dressed in others.values():
        dressed(project)
    print(("Show them word for word the table of what each KPI says, and the lines with Match. If one says NO, stop, and say what it means. " if project.plan.get("focus") else "Say it: the report is again the usual one. ") if told
          else "Say it: the look is new, and the numbers are the same. ", end="")
    print("If they had a report open, they have to reload the page.")


def theme(project, to):
    language = project.plan["language"]
    if not project.plan.get("style"):
        stop("this project has no style yet. Run draft first.")
    one = style.make(project.plan["style"])
    found = style.theme(one, style.called_as(one, project.plan))
    if not found:
        stop(f"the style {style.named(project.plan['style'], language)} is Power BI as it comes: there is no file to take to other reports.")
    file = pathlib.Path(to) if to else project.folder / f"theme-{one['id']}.json"
    definitions.write(file, found)
    print(WORDS[language]["theme"].format(file))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("look", "draft", "plan", "apply", "theme"):
        commands.add_parser(name).add_argument("folder")
    for name in ("look", "draft"):
        commands.choices[name].add_argument("--focus")
        commands.choices[name].add_argument("--column", nargs="+", default=[])
    options = commands.choices["draft"]
    options.add_argument("--kpi", nargs="+", default=[])
    options.add_argument("--target", nargs="+", default=[])
    options.add_argument("--style")
    options.add_argument("--color", nargs="+")
    options.add_argument("--logo")
    options.add_argument("--font", choices=style.LETTERS)
    options.add_argument("--none", action="store_true")
    light = options.add_mutually_exclusive_group()
    light.add_argument("--dark", action="store_true")
    light.add_argument("--light", action="store_true")
    commands.choices["apply"].add_argument("--replace", action="store_true")
    commands.choices["theme"].add_argument("--to")
    args = parser.parse_args()
    project = build.Project(args.folder)
    try:
        if args.command == "look":
            look(project, args)
        elif args.command == "draft":
            draft(project, args)
        elif args.command == "plan":
            sys.exit(not print_plan(project))
        elif args.command == "apply":
            apply(project, args.replace)
        else:
            theme(project, args.to)
    except build.SourceError as error:
        stop(str(error))


if __name__ == "__main__":
    speak()
    main()
