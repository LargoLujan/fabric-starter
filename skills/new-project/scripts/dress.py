"""Give the reports of a project their colors and their letter: a style of the gallery, the colors of the person, or the ones of their logo. The numbers do not change.

  look FOLDER     the style that the report has, the ones that it can have, and a page that shows the report in all of them
  draft FOLDER    choose one: --style NAME, or --color with one to four colors, or --logo FILE. With --dark or --light, and --font. --none: as Power BI makes it. It only writes it in plan.json
  plan FOLDER     check it again and show it, after changing plan.json by hand
  apply FOLDER    write the report with its style in Fabric. --replace: also if somebody changed the report there
  theme FOLDER    leave the style in a file, for the other reports that they have
"""
import argparse
import pathlib
import sys

import build
import definitions
import paper
import star
import style
from fabric import show, speak, stop

PAGE = "styles.html"
WORDS = {
    "en": {"title": "The style of the report of {project}", "head": "| What | How it is going to be |", "name": "Style", "own": "Your colors", "colors": "Colors", "band": "{0}, in the band of the title and in the bars", "second": "{0}, to mark what matters",
           "letter": "Letter", "mode": "Background", "light": "Light", "dark": "Dark", "good": "Measured", "passes": "It is read well, and its colors are told apart, also with color blindness", "fails": "WARNING: it does not pass this: {0}",
           "clean": "As Power BI makes it, with the name of the project above. It has no colors of its own", "none": "The report goes back to how it was at the beginning: without a style.",
           "same": "Only the look changes: the same page, with the same totals and the same numbers.", "again": "Nothing new is created. This is written again: {0}.", "later": "The report is not in Fabric yet. The step `report` makes it with this style.",
           "see": "To see it before saying yes, open this file in the browser: {0}", "theme": "The file is here: {0}. In Power BI Desktop, in the report that you want: View, the arrow of Themes, Browse for themes."},
    "es": {"title": "El estilo del informe de {project}", "head": "| Qué | Cómo va a quedar |", "name": "Estilo", "own": "Tus colores", "colors": "Colores", "band": "{0}, en la banda del título y en las barras", "second": "{0}, para señalar lo importante",
           "letter": "Letra", "mode": "Fondo", "light": "Claro", "dark": "Oscuro", "good": "Medido", "passes": "Se lee bien, y sus colores se distinguen, también con daltonismo", "fails": "AVISO: esto no lo pasa: {0}",
           "clean": "Como lo hace Power BI, con el nombre del proyecto arriba. No lleva colores propios", "none": "El informe vuelve a como estaba al principio: sin estilo.",
           "same": "Solo cambia el aspecto: la misma página, con los mismos totales y los mismos números.", "again": "No se crea nada nuevo. Se vuelve a escribir: {0}.", "later": "El informe todavía no está en Fabric. El paso `report` lo hace ya con este estilo.",
           "see": "Para verlo antes de decir que sí, abre este fichero en el navegador: {0}", "theme": "El fichero está aquí: {0}. En Power BI Desktop, en el informe que quieras: Ver, la flecha de Temas, Buscar temas."},
}


def reports(project):
    """The pieces that have the style, of the ones that are in Fabric: the report, the one of the star and the one to print."""
    return [kind for kind in ("report", "star_report", "paper") if kind in project.state.get("items", {})]


def page(project, first=None):
    """A page with their report in every style, and the one that they have chosen above. It is made on this computer, and only for them."""
    wanted = [first] if first else []
    chosen = style.make(first)["id"] if first else None
    return style.preview(wanted + [name for name in style.GALLERY if name != chosen], project.plan, project.folder / PAGE)


def named(wanted, language):
    """How a style is called, for people."""
    one = style.make(wanted)
    return style.GALLERY[one["id"]][language]["name"] if one["id"] in style.GALLERY else WORDS[language]["own"] + ": " + ", ".join(style.asked(wanted)["own"])


def look(project):
    plan, words = project.plan, WORDS[project.plan["language"]]
    now = named(plan["style"], plan["language"]) if plan.get("style") else "none: as Power BI makes it"
    show(project=plan["project"], style=now, report=project.link("report") if reports(project) else "not in Fabric yet: the step report makes it, with the style that they choose")
    print(f"\n| {words['name']} | " + {"en": "Good for", "es": "Va bien para"}[plan["language"]] + " | id |\n|---|---|---|")
    for name, one in style.GALLERY.items():
        print(f"| {one[plan['language']]['name']} | {one[plan['language']]['for']} | {name} |")
    print(f"\nTheir report in all of them, with numbers that are not theirs: {page(project, plan.get('style'))}")
    print("ASK: which one do they want? They can say one of these, the colors of their brand (one or two codes, such as #1F5FA8), or give their logo (a PNG or an SVG), and its colors are taken from it.")
    print("ASK, only if they say nothing of it: light or dark? Any of them can be dark. Light is read better on paper and with a projector.")


def chosen(args):
    """What the person wants, as plan.json says it."""
    given = [part for part in ("style", "color", "logo") if getattr(args, part)]
    if args.none:
        if given or args.dark or args.light or args.font:
            stop("--none is a report without a style: it does not go with any other choice.")
        return None
    if len(given) != 1:
        stop("say one thing: --style with a name of the gallery, or --color with their colors, or --logo with the file of their logo.")
    try:
        colors = args.color or args.logo and style.colors_in(args.logo)[:2]  # with more, the charts would look like a flag
    except OSError:
        stop(f"there is no file called {args.logo}.")
    if args.logo:
        print(f"The main colors of the logo: {', '.join(colors)}. The logo is read on this computer, and it goes nowhere.")
    if args.style and not style.called(args.style):
        style.asked(args.style)  # it stops, and says the ones that there are
    wanted = {"name": style.called(args.style)["id"]} if args.style else {"colors": style.asked({"colors": colors})["own"]}
    if args.dark or args.light:
        wanted["mode"] = "dark" if args.dark else "light"
    if args.font:
        wanted["font"] = args.font
    return wanted["name"] if list(wanted) == ["name"] else wanted


def problems_of(plan):
    return style.wrong(plan["style"]) if plan.get("style") else []


def print_plan(project):
    plan, words, problems = project.plan, WORDS[project.plan["language"]], problems_of(project.plan)
    if not problems:
        print("\n" + words["title"].format(project=plan["project"]) + "\n")
        if plan.get("style"):
            one, failed = style.make(plan["style"]), [check[plan["language"]] for check in style.checks(style.make(plan["style"])) if not check["ok"]]
            about = style.GALLERY.get(one["id"])
            print(words["head"] + "\n|---|---|")
            print(f"| {words['name']} | {named(plan['style'], plan['language'])}" + (f". {about[plan['language']]['for']}" if about else "") + " |")
            print(f"| {words['colors']} | " + (words["clean"] if not one["theme"] else words["band"].format(one["brand"]) + "; " + words["second"].format(one["accent"])) + " |")
            print(f"| {words['letter']} | {one['font']} |\n| {words['mode']} | {words[one['mode']]} |")
            print(f"| {words['good']} | {words['fails'].format('; '.join(failed)) if failed else words['passes']} |\n")
            for note in one["notes"][plan["language"]]:
                print(f"- {note}")
        else:
            print(f"- {words['none']}")
        there = [f"`{project.name(kind)}`" for kind in reports(project)]
        print(f"- {words['same']}\n- " + (words["again"].format(", ".join(there)) if there else words["later"]))
        if plan.get("style"):
            print(f"- {words['see'].format(page(project, plan['style']))}")
    print("\n" + ("\n".join(f"FIX: {problem}" for problem in problems) or "The plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right."))
    return not problems


def draft(project, args):
    project.stop_if_production()
    try:
        wanted = chosen(args)
        style.make(wanted) if wanted else None
    except ValueError as error:
        stop(str(error))
    if wanted:
        project.plan["style"] = wanted
    else:
        project.plan.pop("style", None)
    definitions.write(project.folder / "plan.json", project.plan)
    show(plan_written_in=project.folder / "plan.json")
    print_plan(project)


def apply(project, replace):
    project.stop_if_production()
    if problems := problems_of(project.plan):
        stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
    if "model" not in project.state.get("done", []):
        stop("the report comes after the step model of the new-project guide (/fabric-starter:new-project). The style is written down: the step report makes the report with it.")
    project.replace = replace
    others = {kind: guide.dressed for kind, guide in (("star_report", star), ("paper", paper)) if kind in reports(project)}
    if others:  # before the first one is written: all of them, or none
        project.ask_first(project.look_at(others))
    build.step(project, "report")
    for dressed in others.values():
        dressed(project)
    print("Say it: the look is new, and the numbers are the same. If they had a report open, they have to reload the page.")


def theme(project, to):
    language = project.plan["language"]
    if not project.plan.get("style"):
        stop("this project has no style yet. Run draft first.")
    one = style.make(project.plan["style"])
    found = style.theme(one, style.called_as(one, project.plan))
    if not found:
        stop(f"the style {named(project.plan['style'], language)} is Power BI as it comes: there is no file to take to other reports.")
    file = pathlib.Path(to) if to else project.folder / f"theme-{one['id']}.json"
    definitions.write(file, found)
    print(WORDS[language]["theme"].format(file))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("look", "draft", "plan", "apply", "theme"):
        commands.add_parser(name).add_argument("folder")
    options = commands.choices["draft"]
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
    if args.command == "look":
        look(project)
    elif args.command == "draft":
        draft(project, args)
    elif args.command == "plan":
        sys.exit(not print_plan(project))
    elif args.command == "apply":
        apply(project, args.replace)
    else:
        theme(project, args.to)


if __name__ == "__main__":
    speak()
    main()
