"""Build the web pages of the guide from guide/en.md and guide/es.md, with the pictures of images/: one page for each part.

Usage: pip install markdown && python site/build.py
"""
import hashlib
import html
import json
import pathlib
import re
import shutil
import sys

import markdown

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "skills/new-project/scripts"), str(ROOT / "images")]
import draw  # noqa: E402  the small signs are the ones of the pictures
import route  # noqa: E402  the questions and the pieces are the ones that the guide uses

OUT = ROOT / "site/public"
REPO = "https://github.com/LargoLujan/fabric-starter"
AUTHOR = "https://manuellujanvilchez.onrender.com/"
WEB = AUTHOR + "fabric-starter/"  # where site/public is published
# The stages of the guide, in order: the folder of each one in each language, and the video that it goes with. To add a stage:
#   1. Its text, in guide/en.md and in guide/es.md: "## 14. Its name", after the last stage and before the help, and its row in the table of the way, at the beginning.
#   2. Its line here, at the end, and the title of its video in "films", in the two languages of TEXT.
#   3. In tests/test_site.py, its number in WAITING, until its video is out. And then: python images/draw.py && python site/build.py
# Everything else comes out of the guide and of this list: the menu, the pages, the links, the colors, and the numbers of the tests.
# A line can be here before its text: the web has only the stages that the guide has today
STAGES = (
    dict(en="", es="", film=1, block=dict(en="Build it", es="Montarlo")),  # the wizard, which is in the cover. A block begins here
    dict(en="first-project/", es="primer-proyecto/", film=1),
    dict(en="your-data/", es="tus-datos/", film=1),
    dict(en="loads/", es="cargas/", film=2),
    dict(en="live-data/", es="en-directo/", film=3),
    dict(en="who-sees-what/", es="quien-ve-que/", film=4, block=dict(en="Look after it", es="Cuidarlo")),
    dict(en="order/", es="orden/", film=5),
    dict(en="versions/", es="versiones/", film=6),
    dict(en="production/", es="produccion/", film=7),
    dict(en="style/", es="estilo/", film=8, block=dict(en="Make it better", es="Mejorarlo")),
    dict(en="better-model/", es="modelo/", film=9),
    dict(en="to-print/", es="para-imprimir/", film=10),
    dict(en="one-rule/", es="una-sola-regla/", film=11),
    dict(en="ask-your-data/", es="pregunta/", film=12),
    dict(en="share/", es="repartir/", film=13),
    dict(en="it-grows/", es="crece/", film=14),
    dict(en="no-copies/", es="sin-copiar/", film=15),
)
HOME, HELP = {"en": "", "es": "es/"}, {"en": "help/", "es": "ayuda/"}
COUNT = {lang: len(re.findall(r"^## \d+\. ", (ROOT / f"guide/{lang}.md").read_text(encoding="utf-8"), re.M)) for lang in HOME}
if len(set(COUNT.values())) > 1 or COUNT["en"] > len(STAGES):
    raise SystemExit(f"guide/en.md has {COUNT['en']} stages, guide/es.md has {COUNT['es']}, and STAGES, in site/build.py, has a line for {len(STAGES)}. The two languages need the same ones, and each stage needs its line.")
NOW = STAGES[:COUNT["en"]]  # the ones that the guide has today
FOLDERS = {lang: (HOME[lang], *(HOME[lang] + one[lang] for one in NOW), HOME[lang] + HELP[lang]) for lang in HOME}  # where each page is: the cover, the stages, and the help, which goes last
# The videos of the series: number -> address. The guide says the minute of each step in a comment: <!-- video 1 3:51 -->
VIDEOS = {
    "en": {1: "https://youtu.be/k3c4uNpxWFg", 2: "https://youtu.be/6sCfvu-WR7k", 3: "https://youtu.be/8IdkXjDB0Ds", 4: "https://youtu.be/XMCdH09HnAo", 5: "https://youtu.be/FWjctUZVnQU", 6: "https://youtu.be/CMmEOdys81k", 7: "https://youtu.be/s5fvK2m5Pwo"},
    "es": {1: "https://youtu.be/x4gi58krsJ4", 2: "https://youtu.be/uAcHx5YyWNI", 3: "https://youtu.be/5ll2aIn2Sas", 4: "https://youtu.be/fFWPeS8fVl0", 5: "https://youtu.be/fF-dkbiGs1c", 6: "https://youtu.be/GGBsFArMCNs", 7: "https://youtu.be/sZO6-mMAlzI"},
}
FILMS = {film: tuple(number for number, one in enumerate(NOW, 1) if one["film"] == film) for film in sorted({one["film"] for one in NOW})}  # the stages that each video goes with
# The short video lives next to the published site, in videos/, so that cloning this repository stays small
YOUTUBE = {"en": "https://youtu.be/ljSnYqM11Oo", "es": "https://youtu.be/d8v23h_BSXk"}
# Only its own files: no inline scripts or styles, no other servers
POLICY = "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; media-src 'self'; base-uri 'none'; form-action 'none'"
PLAYER = "; frame-src https://www.youtube-nocookie.com"  # and the player, when there are videos: guide.js opens it when somebody asks for a minute
TEXT = {  # what is only in the web. The rest is the text of the guide
    "en": dict(home="Start", menu="Stages", stage_of="Stage {} of {}", all="All {} stages", see="All", here="You are here", part="Stage {}", of="Step {} of {}", steps="The {} steps", inside_part="On this page", before="Before", after="Next", video_at="Video {} · {}",
               start="Start here", code="See it on GitHub", copy="Copy", copied="Copied", close="Close", nav="Steps", author="Website of Manuel Luján Vílchez", language="Language",
               to=dict(terminal="Paste it in the terminal", chat="Paste it in the chat with Claude", out="What comes out", json="An example", code="{} code"), yours="Your answer in stage 1",
               phone="On your phone? You can read the guide here. To do it, open it on your computer: there are things to copy and paste.", send="Send me the link",
               films=("Video 1: Bring in your data", "Video 2: Incremental loads", "Video 3: Live data", "Video 4: Who sees what", "Video 5: Order and trust", "Video 6: Your project, in Git", "Video 7: From tests to production", "Video 8: Your report, in your style", "Video 9: A model that answers more", "Video 10: A report to print", "Video 11: One rule for everybody", "Video 12: Ask your data yourself", "Video 13: Share your report", "Video 14: When your model grows", "Video 15: Data from somewhere else, without a copy"), together="The videos and this guide are one help: the same café, the same steps and the same numbers. Watch it first, or go step by step: each stage that has a video, and almost every step in it, takes you to its minute.",
               video="Watch it first", length="Three minutes: what it does, how to install it and how a project goes, step by step. The video installs it with PowerShell; here, with VS Code, it is easier. At 0:31 the screen says that Claude does not see your rows: that is a rule that the guide gives it, not a wall. The voice is mine, generated with AI.", youtube="Watch it on YouTube",
               foot="Made by", rights="MIT license, except the pixel art and the pixel font. Not affiliated with Microsoft or Anthropic.",
               still="Without JavaScript this page does not change with your answers: it shows everything to install, and the simplest project.",
               back="Back", next="Next", short=("What you have", "Install", "Your project", "What you need", "Your command"),
               mark="Select what you already have. Not sure what something is? Leave it: you get it in the next step.", account="Your accounts",
               have=dict(fabric=("A Fabric workspace", "It is the folder in Fabric where your project is kept. It has to have capacity, which is the power that Fabric works with: the free trial includes it."),
                         claude_plan=("A paid Claude plan", "Claude is the artificial intelligence that you are going to talk to. The Pro plan is enough; the free one does not include Claude Code. An account in Claude Console, where you pay for what you use, works too."),
                         claude=("Claude Code, the program", "It installs this guide. In the result it is <code>claude</code>. The extension does not count: it only adds the chat."), git=("Git", "Claude Code uses it to download this guide."), python=("Python", "It runs the small program that comes with this guide. From 3.10 to 3.14. Do you get another number? Do not select it."),
                         fab=("Fabric CLI", "Claude uses it to work in your Fabric. In the result it is <code>fab</code>."), guide=("This guide", "You install it in step 2. Select it only if you have already done it.")),
               found="Come back to this page, and select here the ones that say “you have it”:", programs="Your programs", missing="You are missing", nothing="You have everything. In the next step you only update the guide, sign in and open the chat.",
               only="Here you see only what you did not select. The last two points are for everyone: your folder and the chat.", paste="Copy this line, which has only what you are missing. Paste it in the terminal and press <b>Enter</b>:", paste_rest="Copy these lines, paste them all together in the terminal, and press <b>Enter</b>:", update="The two lines that start with <code>claude plugin</code> bring up to date the guide that you already had. After them, open a new chat.",
               many="Do you use Fabric at more than one company with the same account?", tenant="Which one do you want?", tenant_how="Paste here its tenant URL: in Fabric, the <b>?</b> at the top, <b>About</b>. The lines below change by themselves.",
               tenant_wrong="The company's code is not there. Copy the whole address that you see in About.",
               workspace_wrong="That name has a character that does not fit in the command. Paste the address of its page here instead: open the workspace in Fabric, and copy it from the browser.",
               first="Is it your first time? Do the café.", coffee="Fill it in with the café", coffee_done="Done. This step and the next one have their answers now. One thing is left: write the name of your workspace.",
               lead="If you do not know something yet, leave it empty: Claude will ask you. What you write here does not leave your browser, and it is deleted when you close this tab.",
               project="What is it called?", project_how="Everything that Claude creates starts with this name.", project_like="Coffee sales", workspace="Which workspace will it go in?", workspace_how="Its name, or the address of its page.", workspace_like="Tests",
               answered="With the café, these four are already answered. Have a look at them, and go on.", command="It has your answers. Copy it, paste it in the chat and press <b>Enter</b>:",
               check="<strong>What to check:</strong> Claude answers. It checks whether anything is missing, and asks only this:", map="The map of your project", map_how="This is what you are going to build. Click a piece to see what it is for, how it works and what you get from it. If something is not right, go back and change your answer.",
               then=("<b>Has Claude answered? Go on with {}.</b> There you build the café, step by step.", "<b>It is your own data: go on with {}.</b> Your case is open there, with what you are going to answer.")),
    "es": dict(home="Inicio", menu="Etapas", stage_of="Etapa {} de {}", all="Las {} etapas", see="Todas", here="Estás aquí", part="Etapa {}", of="Paso {} de {}", steps="Los {} pasos", inside_part="En esta página", before="Antes", after="Siguiente", video_at="Vídeo {} · {}",
               start="Empieza aquí", code="Ver en GitHub", copy="Copiar", copied="Copiado", close="Cerrar", nav="Pasos", author="Web de Manuel Luján Vílchez", language="Idioma",
               to=dict(terminal="Pégalo en el terminal", chat="Pégalo en el chat de Claude", out="Lo que sale", json="Un ejemplo", code="Código en {}"), yours="Lo que elegiste en la etapa 1",
               phone="¿Estás en el móvil? Aquí puedes leer la guía. Para hacerla, ábrela en el ordenador: hay que copiar y pegar.", send="Enviarme el enlace",
               films=("Vídeo 1: Cómo traer tus datos", "Vídeo 2: Cargas incrementales", "Vídeo 3: Datos en directo", "Vídeo 4: Quién ve qué", "Vídeo 5: Orden y confianza", "Vídeo 6: Tu proyecto, con Git", "Vídeo 7: De pruebas a producción", "Vídeo 8: Tu informe, con tu estilo", "Vídeo 9: Un modelo que contesta más", "Vídeo 10: Un informe para imprimir", "Vídeo 11: Una sola regla para todos", "Vídeo 12: Pregunta tú a tus datos", "Vídeo 13: Reparte tu informe", "Vídeo 14: Cuando tu modelo crece", "Vídeo 15: Datos de otro sitio, sin copiarlos"), together="Los vídeos y esta guía son la misma ayuda: el mismo café, los mismos pasos y los mismos números. Míralo primero en vídeo, o ve paso a paso: cada etapa que tiene vídeo, y casi todos sus pasos, te llevan a su minuto.",
               video="Míralo en vídeo", length="Tres minutos: qué hace, cómo se instala y cómo va un proyecto, paso a paso. En el vídeo se instala con PowerShell; aquí, con VS Code, es más fácil. En el 0:31 pone que Claude no ve tus filas: es una regla que le da la guía, no una barrera. La voz es la mía, generada con IA.", youtube="Verlo en YouTube",
               foot="Hecho por", rights="Licencia MIT, salvo el pixel art y la letra pixel. Sin relación con Microsoft ni Anthropic.",
               still="Sin JavaScript esta página no cambia con tus respuestas: enseña todo lo que hay que instalar y el proyecto más sencillo.",
               back="Atrás", next="Siguiente", short=("Qué tienes", "Instala", "Tu proyecto", "Qué necesitas", "Tu comando"),
               mark="Marca lo que ya tienes. ¿Algo no te suena? Déjalo sin marcar: lo consigues en el paso siguiente.", account="Tus cuentas",
               have=dict(fabric=("Un área de trabajo de Fabric", "Es la carpeta de Fabric donde se guarda tu proyecto. Tiene que tener capacidad, que es la potencia con la que trabaja Fabric: la prueba gratuita la trae."),
                         claude_plan=("Un plan de pago de Claude", "Claude es la inteligencia artificial con la que vas a hablar. Vale el plan Pro; el gratuito no incluye Claude Code. También vale una cuenta de Claude Console, donde pagas lo que usas."),
                         claude=("Claude Code, el programa", "Instala esta guía. En el resultado es <code>claude</code>. La extensión no cuenta: solo pone el chat."), git=("Git", "Claude Code lo usa para descargar esta guía."), python=("Python", "Ejecuta el pequeño programa que trae esta guía. De la 3.10 a la 3.14. ¿Te sale otro número? No lo marques."),
                         fab=("CLI de Fabric", "Claude lo usa para trabajar en tu Fabric. En el resultado es <code>fab</code>."), guide=("Esta guía", "Se instala en el paso 2. Márcala solo si ya lo hiciste.")),
               found="Vuelve a esta página, y marca aquí los que digan «lo tienes»:", programs="Tus programas", missing="Te falta", nothing="Lo tienes todo. En el paso siguiente solo actualizas la guía, inicias sesión y abres el chat.",
               only="Aquí está solo lo que no has marcado. Los dos últimos puntos son para todos: tu carpeta y el chat.", paste="Copia esta línea, que lleva solo lo que te falta. Pégala en el terminal y pulsa <b>Intro</b>:", paste_rest="Copia estas líneas, pégalas todas juntas en el terminal y pulsa <b>Intro</b>:", update="Las dos líneas que empiezan por <code>claude plugin</code> ponen al día la guía que ya tenías. Después de pegarlas, abre un chat nuevo.",
               many="¿Tu cuenta entra en el Fabric de más de una empresa?", tenant="¿En cuál quieres entrar?", tenant_how="Pega aquí su dirección URL de inquilino (tenant): en Fabric, el <b>?</b> de arriba, <b>About</b> (Acerca de). Las líneas de abajo cambian solas.",
               tenant_wrong="Ahí no está el código de la empresa. Copia la dirección entera que sale en About (Acerca de).",
               workspace_wrong="Ese nombre lleva un signo que no cabe en el comando. Pega aquí la dirección de su página: abre el área de trabajo en Fabric, y cópiala del navegador.",
               first="¿Es tu primera vez? Haz el café.", coffee="Rellenar con el café", coffee_done="Hecho. Este paso y el siguiente ya tienen sus respuestas. Te falta una cosa: escribe el nombre de tu área de trabajo.",
               lead="Si algo no lo sabes todavía, déjalo vacío: te lo pregunta Claude. Lo que escribes aquí no sale de tu navegador, y se borra al cerrar esta pestaña.",
               project="¿Cómo se llama?", project_how="Todo lo que cree Claude empieza por este nombre.", project_like="Ventas café", workspace="¿En qué área de trabajo va?", workspace_how="Su nombre, o la dirección de su página.", workspace_like="Pruebas",
               answered="Con el café, estas cuatro ya están contestadas. Míralas, y sigue.", command="Lleva tus respuestas. Cópialo, pégalo en el chat y pulsa <b>Intro</b>:",
               check="<strong>Qué comprobar:</strong> Claude te contesta. Mira si te falta algo, y te pregunta solo esto:", map="El mapa de tu proyecto", map_how="Esto es lo que vas a montar. Pulsa una pieza para ver para qué está, cómo funciona y qué te deja. Si algo no te cuadra, vuelve atrás y cambia la respuesta.",
               then=("<b>¿Claude ya te ha contestado? Sigue en la {}.</b> Ahí montas el café, paso a paso.", "<b>Son tus datos: sigue en la {}.</b> Allí tienes abierto tu caso, con lo que vas a contestar.")),
}
FIRST = {**route.DEFAULT, "from": route.ORIGIN["default"], "project": "no", "workspace": "no"}  # before they answer anything
COMMANDS = {  # what installs each thing: the ones of the guide. What can ask something goes last in its block, so that it does not take the next line as the answer
    "fab": "pip install ms-fabric-cli", "guide": "claude plugin marketplace add LargoLujan/fabric-starter\nclaude plugin install fabric-starter@fabric-starter",
}
# In one line, because winget can ask to accept its terms the first time. Claude Code too: on a clean Windows, its own installer does not add its folder to the PATH, and claude is not found
WINGET = {"claude": "Anthropic.ClaudeCode", "git": "Git.Git", "python": "Python.Python.3.12"}
MOVED = {  # what the page had before in one place, and the step where it is now, by its name: a link that somebody has kept still works
    "en": {"a-connection": "Create the connection, if you need one", "four-ways-to-bring-the-data": "Choose how to bring it in", "where-the-result-goes": "Say where the result goes", "data-in-several-places": "Join several places",
           "the-plan": "Read the plan, and say yes", "bronze-silver-and-gold": "Bronze: the data comes in", "model-report-and-pipeline": "The model: each total, with its name", "load-only-what-is-new": "Ask it to load only what is new",
           "look-after-the-tables-and-schedule-it": "Look after the tables", "data-that-keeps-arriving": "Do you really need it?", "when-something-fails": "If something fails", "change-it-or-delete-it": "Change it, or delete it",
           "what-has-been-tested": "What has been tested", "more": "If something fails"},
    "es": {"una-conexión": "Crea la conexión, si te hace falta", "cuatro-maneras-de-traer-los-datos": "Elige cómo se traen", "dónde-va-el-resultado": "Di dónde se queda el resultado", "datos-en-varios-sitios": "Junta varios sitios",
           "el-plan": "Lee el plan, y di que sí", "bronze-silver-y-gold": "Bronze: entran los datos", "modelo-informe-y-pipeline": "El modelo: cada total, con su nombre", "carga-solo-lo-nuevo": "Pídele que cargue solo lo nuevo",
           "cuida-las-tablas-y-prográmalo": "Cuida las tablas", "datos-que-no-paran-de-llegar": "¿De verdad lo necesitas?", "si-algo-falla": "Si algo falla", "cámbialo-o-bórralo": "Cámbialo, o bórralo",
           "qué-se-ha-probado": "Qué se ha probado", "more": "Si algo falla"},
}
UPDATE = "claude plugin marketplace update fabric-starter\nclaude plugin update fabric-starter@fabric-starter"  # for who has the guide already


def fresh(name):
    """The file with a mark of its content, so that a browser that keeps the old one asks for the new one."""
    return f"{name}?v={hashlib.sha256((OUT / name).read_bytes().replace(bytes([13]), b'')).hexdigest()[:8]}"


def rule(when):
    return f"data-when='{html.escape(json.dumps(when), quote=True)}'" + ("" if route.fits(when, FIRST) else " hidden")


def question(name, asked, lang):
    say = html.escape
    return f'<fieldset><legend>{say(asked[lang]["ask"])}</legend>' + "".join(
        f'<label class="card"><input type="radio" name="{name}" value="{option["id"]}"{" checked" if option["id"] == asked["default"] else ""}><span><b>{say(option[lang]["label"])}</b>{say(option[lang]["like"])}<i>{say(option[lang]["tech"])}</i></span></label>' for option in asked["options"]) + "</fieldset>"


COFFEE = {"from": "example", "fresh": "day", "change": "hist", "who": "report", "code": "yes"}  # what the video answers


def wizard(lang, parts, dress):
    """Part 1 in its five steps, with the text of the guide. guide.js shows them one by one, and in each one what fits the answers, with the rules written in data-when, data-need and data-have."""
    t, words, say, steps = TEXT[lang], route.ROUTE["words"][lang], html.escape, parts[0][2]

    def ticks(*names):
        return "".join(f'<label class="card tick"><input type="checkbox" name="have" value="{name}"><span><b>{t["have"][name][0]}</b>{t["have"][name][1]}</span></label>' for name in names)

    def field(name):
        like, wrong = t.get(name + "_like", "https://app.fabric.microsoft.com/home?ctid=..."), t.get(name + "_wrong")
        longest = "" if wrong else ' maxlength="80"'  # the name of the project: the ones of its pieces are longer, and Fabric has a limit
        return (f'<div><label class="field"><b>{t[name]}</b><span>{t[name + "_how"]}</span><input type="text" name="{name}" autocomplete="off" spellcheck="false" placeholder="{like}"{longest}></label>'
                + (f'<p class="wrong" role="alert" data-wrong="{name}" data-text="{wrong}"></p>' if wrong else "") + "</div>")

    def pieces(later):
        return "".join(
            f'<li {rule(piece.get("when", {}))}><details><summary><b>{say(piece[lang]["name"])}</b><span>{say(piece[lang]["tech"])}</span></summary><dl>'
            + "".join(f'<div><dt>{words[part]}</dt><dd>{say(piece[lang][part])}</dd></div>' for part in ("need", "why", "how", "result")) + "</dl></details></li>"
            for piece in route.ROUTE["pieces"] if ("guide" in piece) == later)

    def rules(name):
        return '<ul class="notes">' + "".join(f'<li {rule(one["when"])}>{say(one[lang])}</li>' for one in route.ROUTE[name]) + "</ul>"

    programs = "".join(f'<span data-need="{name}"> {program}</span>' for name, program in WINGET.items())
    rest = "".join(f'<span data-need="{name}">{say(one)}\n</span>' for name, one in COMMANDS.items()) + f'<span data-have="guide" hidden>{say(UPDATE)}\n</span><span id="login">fab auth login</span>'
    command = f"/fabric-starter:new-project lang={lang} from={FIRST['from']} " + " ".join(f"{name}={value}" for name, value in route.DEFAULT.items())
    none = "" if route.later(route.DEFAULT) else " hidden"
    # Where they go on after part 1: with the example, to part 2; with their own data, to their case in part 3
    case = {kind: anchor(name) for name, kind in re.findall(r"^#### (.+)\n\s*<!-- pick (\w+) -->", parts[2][2][0][1], re.M)}
    ways = [(rule({"from": [one["id"]]}), *((0, 2, "") if one["id"] == "example" else (1, 3, case[one["id"]]))) for one in route.ORIGIN["options"]]
    dress.put.update({  # what the web shows in each mark of the guide
        "easy": "", "account": f'<p>{t["mark"]}</p><fieldset class="near" aria-label="{t["account"]}">{ticks("fabric", "claude_plan")}</fieldset>',
        "programs": f'<p>{t["found"]}</p><fieldset class="near" aria-label="{t["programs"]}">{ticks("claude", "git", "python", "fab", "guide")}</fieldset><p class="missing" aria-live="polite" data-missing="{t["missing"]}" data-nothing="{t["nothing"]}"></p>',
        "only": f'<p>{t["only"]}</p>',
        "winget": f'<p>{t["paste"]}</p>{dress.box("terminal", f"winget install{programs}")}',
        "tenant": f'<details class="help"><summary>{t["many"]}</summary>{field("tenant")}</details>',
        "rest": f'<p>{t["paste_rest"]}</p>{dress.box("terminal", rest)}', "update": f'<p data-have="guide" hidden>{t["update"]}</p>',
        "project": f'<div class="first" hidden><p>{t["first"]}</p><button type="button" data-coffee="{html.escape(json.dumps({"project": t["project_like"], **COFFEE}), quote=True)}">{t["coffee"]}</button><p role="status" hidden>{t["coffee_done"]}</p></div>'
                   f'<p>{t["lead"]}</p><div class="fields">{field("project")}{field("workspace")}</div>{question("from", route.ORIGIN, lang)}',
        "questions": f'<p class="check" {rule({name: [value] for name, value in COFFEE.items()})}>{t["answered"]}</p>' + "".join(question(name, asked, lang) for name, asked in route.QUESTIONS.items()),
        "command": f'<p>{t["command"]}</p>{dress.box("chat", command, "command")}',
        "asks": f'<p class="check">{t["check"]}</p>{rules("asks")}',
        "map": f'<details class="map"><summary>{t["map"]}</summary><p>{t["map_how"]}</p><h4>{words["first"]}</h4><ol>{pieces(False)}</ol><div{none}><h4>{words["later"]}</h4><ol>{pieces(True)}</ol></div>{rules("notes")}</details>',
        "then": "".join(f'<p class="then" {when}>' + t["then"][own].format(f'<a href="{way(lang, 0, to, place)}">{t["part"].format(to).lower()}</a>') + "</p>" for when, own, to, place in ways),
    })
    out = []
    for number, (title, text) in enumerate(steps, 1):
        go = (f'<a href="#step-{number - 1}">{t["back"]}</a>' if number > 1 else "") + (f'<a class="main" href="#step-{number + 1}">{t["next"]}: {t["short"][number]}</a>' if number < 5 else "".join(
            f'<a class="main" {when} href="{way(lang, 0, to, place)}">{t["next"]}: {say(parts[to - 1][0].split(". ", 1)[1])}</a>' for when, _, to, place in ways))
        out.append(f'<section id="step-{number}" class="step"><div class="wide"><p class="count">{t["of"].format(number, 5)}</p><h3 class="name" tabindex="-1">{title.split(". ", 1)[1]}</h3>{dress(text)}<p class="go">{go}</p></div></section>')
    five = "".join(f'<li><a href="#step-{number}">{name}</a></li>' for number, name in enumerate(t["short"], 1))
    return f'<noscript><div class="band"><div class="wide"><p>{t["still"]}</p></div></div></noscript><div class="wide"><ol class="five" aria-label="{t["nav"]}">{five}</ol></div><form id="wizard" autocomplete="off">{"".join(out)}</form>'


def anchor(name):
    """The same one that GitHub gives to a heading, so that a link inside the guide works in both places."""
    return re.sub(r"[^\w -]", "", name.lower()).replace(" ", "-")


def cut(lang):
    """The guide in its parts: the title, what it says before the first part and, for each part, its name, what it says before its first step, and its steps."""
    title, rest = re.match(r"# (.+?)\n\n(.*)", (ROOT / f"guide/{lang}.md").read_text(encoding="utf-8"), re.S).groups()
    intro, *parts = rest.split("\n## ")
    out = []
    for part in parts:
        name, text = part.split("\n", 1)
        lead, *steps = text.split("\n### ")
        out.append((name, lead.strip(), [tuple(one.split("\n", 1)) for one in steps]))
    return title, intro.strip(), out


def way(lang, here, number, place=""):
    """The address of a part, seen from the page of another one."""
    if FOLDERS[lang][here] == FOLDERS[lang][number]:
        return "#" + (place or "top")
    return "../" * FOLDERS[lang][here].count("/") + FOLDERS[lang][number] + "index.html" + ("#" + place if place else "")


class Dress:
    """Turn the text of the guide into the pieces of the web. It is plain Markdown, which GitHub shows too, and here some of it has its own look:
    who says what in the chat, where you are, the new words, what to check, and what to do if it does not come out."""

    def __init__(self, lang, here, parts):
        self.lang, self.here, self.t, self.up = lang, here, TEXT[lang], "../" * FOLDERS[lang][here].count("/")
        self.put = {"films": f'<p>{self.t["together"]}</p>' if VIDEOS[lang] else ""}  # what the web shows between two marks of the guide, <!-- web name --> and <!-- / -->
        self.films = {number: self.whole(number, lead + "".join(text for _, text in steps)) for number, (_, lead, steps) in enumerate(parts, 1)}
        self.homes = {}  # where each heading of the guide is in the web. If two are the same, a link goes to the first one, as in GitHub
        for number, (name, _, steps) in enumerate(parts, 1):
            self.homes.setdefault(anchor(name), (number, "step-1" if number == 1 else ""))
            for n, (step, text) in enumerate(steps, 1):
                for one in [step, *re.findall(r"^#### (.+)", text, re.M)]:
                    self.homes.setdefault(anchor(one), (number, f"step-{n}" if number == 1 else anchor(one)))

    def html(self, text):
        out = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
        out = re.sub(r'<img alt="([^"]*)" src="\.\./images/([^"]*)" />', self.picture, out)
        out = out.replace("https://marketplace.visualstudio.com/items?itemName=", "vscode:extension/")  # from the web, a click opens VS Code
        out = out.replace('<a href="https://', '<a target="_blank" rel="noopener" href="https://')  # another website, without losing this page
        return re.sub(r'href="#([^"]+)"', lambda found: f'href="{way(self.lang, self.here, *self.homes[found[1]])}"', out)

    def box(self, kind, code, name="", language=""):
        """What to copy, and where to paste it; or what comes out of the terminal, which is not to be copied."""
        return f'<pre class="to-{kind}" data-to="{self.t["to"][kind].format(language)}"><code{f""" id="{name}" """.rstrip() if name else ""}>{code}</code></pre>'

    def picture(self, found):
        size = re.search(r'width="\d+" height="\d+"', (ROOT / "images" / found[2]).read_text(encoding="utf-8"))[0]
        return f'<img src="{self.up}art/{found[2]}" alt="{found[1]}" {size} loading="lazy">'

    def line(self, text):
        return self.html(text).removeprefix("<p>").removesuffix("</p>")

    def __call__(self, text):
        """The text of a step. The headings with a number are small steps inside it, and the web numbers them again when some are hidden.
        The ones marked with <!-- pick file --> are the answers to one question: each one opens, and guide.js opens the one they chose in part 1."""
        text = re.sub(r"(<!-- web \w+ -->)\n(?:.*?\n)??<!-- / -->", r"\1", text, flags=re.S)
        text = re.sub(r"\A\s*<!-- group .+? -->", "", text)
        lead, *small = re.split(r"^#### ", text, flags=re.M)
        out, items = [self.blocks(lead)], []
        for name, _, body in (one.partition("\n") for one in [*small, ""]):
            number = re.match(r"\d+\. ", name)
            if items and not number:
                out.append(f'<ol class="open">{"".join(items)}</ol>')
                items = []
            if number:
                need = re.match(r"\s*<!-- need (.+?) -->", body)
                items.append(f"""<li id="{anchor(name)}"{f' data-need="{need[1]}"' if need else ""}><h4>{self.line(name[number.end():])}</h4>{self.blocks(body[need.end():] if need else body)}</li>""")
            elif pick := re.match(r"\s*<!-- pick (\w+) -->", body):
                tech = next((one[self.lang]["tech"] for one in route.ORIGIN["options"] if one["id"] == pick[1]), "")
                out.append(f'''<details class="pick" id="{anchor(name)}" data-from="{pick[1]}" data-yours="{self.t["yours"]}"><summary><b>{self.line(name)}</b><span>{html.escape(tech)}</span></summary>{self.blocks(body[pick.end():])}</details>''')
            elif name:
                out.append(f'<h4 id="{anchor(name)}">{self.line(name)}</h4>{self.blocks(body)}')
        return "".join(out)

    def blocks(self, text):
        return "".join(self.block(one) for one in re.findall(r"```.*?\n```|(?:(?!\n{2,}(?=\S)|\n```).)+", text.strip(), re.S) if one.strip())

    def block(self, text):
        text = text.strip("\n")
        if found := re.fullmatch(r"<!-- video (\d+) ([\d:]+) -->", text):
            return self.film(*found.groups())
        if found := re.fullmatch(r"<!-- web (\w+) -->", text):
            return self.put[found[1]]
        if found := re.fullmatch(r"```(\w*)\n(.*)\n```", text, re.S):
            kind = {"": "chat", "powershell": "terminal", "text": "out", "json": "json"}.get(found[1], "code")  # a block of SQL or of YAML goes where its step says
            return self.box(kind, html.escape(found[2], quote=False), language=LANGUAGES.get(found[1], found[1].upper()))
        if re.fullmatch(r"(\*[^*\n]+\*,?\s*)+", text):  # the commas are for who reads it on GitHub
            return '<p class="places">' + "".join(self.place(one) for one in re.findall(r"\*([^*]+)\*", text)) + "</p>"
        if text.startswith(">"):
            said = re.sub(r"^> ?", "", text, flags=re.M)
            if re.match(r"\*\*(Claude|Tú|You):\*\*", said):
                return self.chat(said)
            if found := re.fullmatch(r"\*\*(.+?\?)\*\* (.+)", said, re.S):
                return f'<details class="help"><summary>{self.line(found[1])}</summary>{self.blocks(found[2])}</details>'
        if text.count(" → ") > 1 and not re.search(r"[\n.*|`]", text):  # and not a sentence with the names of two menus
            return self.flow(text.split(" → "))
        if all(re.fullmatch(r"- \*\*[^*]+\.\*\* .+ \*[^*]+\*", line) for line in text.split("\n")):
            return self.words(text)
        if text.startswith("|"):
            return self.table(text)
        out = self.html(text)
        return out.replace("<p>", '<p class="check">', 1) if re.match(r"\*\*(Qué comprobar|What to check)", text) else out

    def film(self, number, minute, name=""):
        """The video, from the minute of a step."""
        address = VIDEOS[self.lang].get(int(number))
        return f'<p class="film"><a target="_blank" rel="noopener" href="{address}?t={seconds(minute)}">{name or self.t["video_at"].format(number, minute)}</a></p>' if address else ""

    def whole(self, part, text):
        """The video of a stage. If it goes with other stages too, from the first minute of this one."""
        film = NOW[part - 1]["film"] if part <= len(NOW) else None  # the help has no video
        if not film:
            return ""
        name = self.t["films"][film - 1]
        if FILMS[film] == (part,):
            return self.film(film, "0:00", name)
        first = min(re.findall(rf"<!-- video {film} ([\d:]+) -->", text), key=seconds, default="")
        return self.film(film, first, f"{name} · {first}") if first else ""

    def place(self, text):
        """Where you are, with the color of that place. The chat and the terminal are inside VS Code; of the others, the first one that it names. What is only for some, or only to read, is not a place."""
        kind = next((kind for word, kind in (("chat", "chat"), ("terminal", "terminal")) if word in text), "")
        kind = kind or min(((text.index(word), one) for word, one in PLACES.items() if word in text), default=(0, "read"))[1]
        return f'<span class="place at-{"read" if text.startswith(("Solo", "Only")) else kind}">{html.escape(text)}</span>'

    def chat(self, text):
        said = [re.sub(r"^#", r"\\#", words.strip(), flags=re.M) for words in re.split(r"^\*\*(Claude|Tú|You):\*\* ?", text, flags=re.M)[1:]]  # a color such as #0B5CAD is not a title
        return '<div class="talk"><p class="tab">' + sign("star", 2) + "Claude Code</p>" + "".join(
            f'<div class="{"claude" if who == "Claude" else "you"}"><p class="who">{who}</p>{self.html(words)}</div>' for who, words in zip(said[::2], said[1::2])) + "</div>"

    def flow(self, names):
        return '<ol class="flow">' + "".join(f'<li class="ok" data-n="{html.escape(name[2:])}"><span>{html.escape(name)}</span></li>' if name.startswith("✓") else f'<li class="{anchor(name)}">{html.escape(name)}</li>' for name in names) + "</ol>"

    def words(self, text):
        out = []
        for line in text.split("\n"):
            word, says, like = re.fullmatch(r"- \*\*([^*]+)\.\*\* (.+) \*([^*]+)\*", line).groups()
            out.append(f'<li class="{anchor(word)}">{sign(drawn(word), 4) if drawn(word) else ""}<div><b>{html.escape(word)}</b><span>{self.line(says)}</span><i>{self.line(like)}</i></div></li>')
        return f'<ul class="words">{"".join(out)}</ul>'

    def table(self, text):
        rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in text.split("\n") if not re.fullmatch(r"[|\-: ]+", line)]
        if rows[0][0] in ("Etapa", "Stage") and rows[1][0].startswith("["):  # the way through the guide: each row goes to its stage
            names = [self.line(re.sub(r"(?<=\[)\d+\. ", "", part)) for part, _, _ in rows[1:]]
            row = [f"<b>{name}</b><p><span>{self.line(do)}</span> <i>{self.line(end)}</i></p>{self.films[number]}" for number, (name, (_, do, end)) in enumerate(zip(names, rows[1:]), 1)]
            return "".join((f"<h2>{name}</h2>" if name else "") + '<ol class="way">' + "".join(f'<li data-n="{number}">{one}</li>' for number, one in some) + "</ol>" for name, some in blocks(self.lang, row))
        wide = [max(len(re.sub(r"[*`\[]|\]\(.+?\)", "", row[n])) for row in rows) for n in range(len(rows[0]))]
        kind = "small" if max(wide) < 27 and sum(wide) + 3 * max(0, len(wide) - 4) < 62 else "stack two" if len(wide) == 2 else "stack"  # on a phone, a long one is a list
        out = self.html(text).replace("<table>", f'<table class="{kind}">')
        # A name goes in one line. A long one, such as an address, can only be cut after one of its signs
        out = re.sub(r"<code>([^<\s]+)</code>", lambda found: f'<code class="name">{found[1]}</code>' if len(html.unescape(found[1])) < 27 else "<code>" + re.sub(r"(//?|_|%20)(?=[^/])", r"\1<wbr>", found[1]) + "</code>", out)
        return re.sub(r"<tr>(?=(?:(?!</tr>).)*<td>([✓✗])(?:(?!</tr>).)*</tr>)", lambda found: f'<tr class="{"yes" if found[1] == "✓" else "no"}">', out, flags=re.S)


PLACES = {"Fabric": "fabric", "VS Code": "code", "GitHub": "github", "Azure DevOps": "devops", "página": "page", "page": "page", "navegador": "page", "browser": "page", "aplicación": "code", "application": "code", "Power BI Desktop": "code", "Excel": "code"}
LANGUAGES = {"python": "Python", "yml": "YAML", "powerquery": "Power Query"}  # the names that do not go in capital letters, as SQL, KQL, DAX or YAML do


def seconds(minute):
    return sum(int(one) * 60 ** n for n, one in enumerate(reversed(minute.split(":"))))


SIGNS = {  # the small drawing of each new word, in the two languages
    "microsoft-fabric": "pot", "claude-code": "star", "visual-studio-code": "code", "lakehouse": "fridge", "cuaderno": "recipe", "notebook": "recipe", "pipeline": "list", "modelo-semántico": "formula", "semantic-model": "formula",
    "bronze": "bag", "silver": "drop", "gold": "plate", "servidor": "server", "server": "server", "base-de-datos": "database", "database": "database", "inicio-de-sesión": "key", "sign-in": "key", "puerta-de-enlace": "door", "gateway": "door",
    "copy-job": "boxes", "copia-en-un-pipeline": "list", "copy-in-a-pipeline": "list", "dataflow-gen2": "record", "el-mismo-lakehouse": "fridge", "the-same-lakehouse": "fridge", "un-warehouse": "books", "a-warehouse": "books", "una-base-de-datos-sql": "shop", "a-sql-database": "shop",
    "reescribir-overwrite": "list", "overwrite": "list", "añadir-append": "diary", "append": "diary", "actualizar-merge": "phone", "update-merge": "phone", "guardar-el-historial-scd-tipo-2": "house", "keep-the-history-scd-type-2": "house",
    "optimize": "boxes", "vacuum": "bin", "v-order": "shirt", "cuando-quieras": "mailbox", "whenever-you-want": "mailbox", "cada-día-o-cada-pocas-horas": "paper", "every-day-or-every-few-hours": "paper", "cada-pocos-minutos": "bus", "every-few-minutes": "bus", "en-vivo": "tv", "live": "tv",
    "evento": "ticket", "event": "ticket", "streaming": "belt", "microlote": "bus", "micro-batch": "bus", "spark": "bolt", "eventstream": "bell", "eventhouse": "score",
    "política-de-actualización": "drop", "update-policy": "drop", "vista-materializada": "less-twice", "materialized-view": "less-twice", "función": "formula", "function": "formula",
    # who sees what
    "permiso": "key", "permission": "key", "rol": "mailboxes", "rol-del-modelo": "mailboxes", "role": "mailboxes", "model-role": "mailboxes", "role-in-the-model": "mailboxes", "grupo": "people", "grupo-de-seguridad": "people", "group": "people", "security-group": "people",
    "identidad-del-área": "card", "workspace-identity": "card", "tarjeta": "card", "card": "card", "inicio-de-sesión-único": "key", "single-sign-on": "key", "aplicación": "robot", "application": "robot", "entidad-de-servicio": "robot", "service-principal": "robot",
    "seguridad-por-filas": "rows", "seguridad-de-filas": "rows", "rls": "rows", "row-level-security": "rows", "seguridad-por-columnas": "columns", "ols": "columns", "object-level-security": "columns", "column-level-security": "columns", "seguridad-de-onelake": "doorman", "onelake-security": "doorman",
    # order and trust
    "aprobación": "stamp", "sello": "stamp", "endorsement": "stamp", "badge": "stamp", "promocionada": "star", "promoted": "star", "certificado": "stamp", "certified": "stamp", "datos-maestros": "diary", "master-data": "diary", "contacto": "phone", "contact": "phone",
    "etiqueta-de-confidencialidad": "notice", "sensitivity-label": "notice", "linaje": "lineage", "lineage": "lineage", "análisis-de-impacto": "impact", "impact-analysis": "impact", "catálogo": "catalog", "catálogo-de-onelake": "catalog", "catalog": "catalog", "onelake-catalog": "catalog", "papelera": "bin", "recycle-bin": "bin",
    # versions
    "git": "disk", "versión": "version", "version": "version", "commit": "version", "historial": "history", "history": "history", "repositorio": "archive", "repository": "archive", "github": "safe", "token": "key", "rama": "branch", "branch": "branch", "pull-request": "merge", "conflicto": "clash", "conflict": "clash",
    # tests and production
    "pruebas": "pan", "tests": "pan", "producción": "hat", "production": "hat", "entorno": "kitchens", "environment": "kitchens", "cicd": "kitchens", "canalización-de-implementación": "lift", "deployment-pipeline": "lift", "regla-de-implementación": "ticket", "deployment-rule": "ticket",
    "biblioteca-de-variables": "jars", "variable-library": "jars", "conjunto-de-valores": "list", "value-set": "list", "receta": "recipe", "recipe": "recipe", "plato": "plate", "dish": "plate",
    # what the report tells, and its style
    "enfoque": "front", "approach": "front", "estilo": "dress", "style": "dress", "kpi": "thermometer", "objetivo": "gauge", "target": "gauge",
    "tema": "shirt", "theme": "shirt", "código-de-color": "paint", "color-code": "paint", "contraste": "contrast", "contrast": "contrast",
    # the model in a star, and the report to print
    "tabla-de-hechos": "ticket", "fact-table": "ticket", "dimensión": "label", "dimension": "label", "relación": "hanger", "relationship": "hanger", "medida": "till", "measure": "till", "calendario": "calendar", "calendar": "calendar",
    "informe-paginado": "pages", "paginated-report": "pages", "parámetro": "tray", "parameter": "tray", "suscripción": "mailbox", "subscription": "mailbox",
    # one rule for everybody
    "regla-dinámica": "doorman", "dynamic-rule": "doorman", "lista-de-personas": "list", "list-of-people": "list",
    # ask your data yourself
    "consulta": "ticket", "query": "ticket", "sql": "books", "kql": "score", "dax": "till", "vista": "tv", "view": "tv", "procedimiento-almacenado": "recipe", "stored-procedure": "recipe",
    # share it: "aplicación" alone is the program that comes in by itself, the robot
    "aplicación-app": "shop", "app": "shop", "público": "people", "audience": "people", "permiso-de-crear": "key", "build-permission": "key", "licencia": "card", "license": "card", "capacidad": "bolt", "capacity": "bolt",
    "plantilla": "pan", "template": "pan", "dirección": "mailbox", "address": "mailbox",
    # when your model grows: the ways of reading have the drawing of what they are like, the fridge, the shopping and the store
    "direct-lake": "fridge", "import": "bag", "directquery": "shop", "dual": "jars", "respaldo": "lift", "fallback": "lift",
    "modelo-compuesto": "plate", "composite-model": "plate", "tabla-puente": "list", "bridge-table": "list",
    # data from somewhere else, without a copy
    "acceso-directo": "door", "shortcut": "door", "duplicado": "database", "mirrored-copy": "database",
}


def drawn(word):
    """The name of the drawing of a word, or nothing. "Version (commit)" and "A version" have the one of "Version"."""
    short = re.sub(r" \(.+\)", "", word)
    return next((SIGNS[anchor(one)] for one in (word, short, re.sub(r"^(?:an?|the|el|la|los|las|una?) ", "", short, flags=re.I)) if anchor(one) in SIGNS), "")


def sign(name, size):
    """A small drawing, one square for each #."""
    rows = draw.SIGNS[name]
    return f'<svg class="sign" viewBox="0 0 {len(rows[0])} {len(rows)}" width="{size * len(rows[0])}" height="{size * len(rows)}" aria-hidden="true">{draw.sign(name, 0, 0, 1, "currentColor")}</svg>'


def blocks(lang, rows):
    """The stages in their blocks: the name of each block and its rows, with their numbers. With only one block, it has no name."""
    out = []
    for number, (stage, row) in enumerate(zip(NOW, rows), 1):
        if "block" in stage:
            out.append((stage["block"][lang], []))
        out[-1][1].append((number, row))
    return out if len(out) > 1 else [("", out[0][1])]


def menu(lang, here, parts, at):
    """The stages, seen from one of them: the one before and the one after, with their names, and between them where you are, which opens to show them all.
    It is the same on a phone, it has room for more stages, and it works without JavaScript: guide.js only closes it."""
    t, many = TEXT[lang], len(NOW)
    names = [name.split(". ", 1)[1] for name, _, _ in parts[:many]]
    to = [way(lang, here, number, "step-1" if number == 1 else "") for number in range(1, many + 1)]
    inside = 1 <= at <= many

    def near(side, number):
        return f'<a class="{side}" rel="{"prev" if side == "before" else "next"}" href="{to[number - 1]}"><small>{t[side]}</small> <span>{number}. {html.escape(names[number - 1])}</span></a>' if number in ((at - 1, at + 1) if inside else (at + 1,)) and 1 <= number <= many else ""

    def kind(number):
        return ' class="on"' if number == at else ' class="done"' if inside and number < at else ""

    track = "".join("<span>" + "".join(f"<i{kind(number)}></i>" for number, _ in rows) + "</span>" for _, rows in blocks(lang, names))
    lists = "".join((f'<div><p>{name}</p>' if name else "<div>") + "<ol>" + "".join(
        f"""<li><a href="{to[number - 1]}"{(' aria-current="page"' if here else ' aria-current="true"') if number == at else ""}><b>{number}</b> <span>{html.escape(row)}</span>{f" <em>{t['here']}</em>" if number == at else ""}</a></li>""" for number, row in rows) + "</ol></div>"
        for name, rows in blocks(lang, names))
    small, big = (t["stage_of"].format(at, many), html.escape(names[at - 1])) if inside else (parts[-1][0] if at else t["home"], t["all"].format(many))
    return f"""<nav class="stages" aria-label="{t["menu"]}"{" hidden" if at != here else ""}>{near("before", at - 1)}<details class="all"><summary><span><small>{small}</small><span class="track" aria-hidden="true">{track}</span></span> <span><b>{big}</b>{f' <i>{t["see"]}</i>' if inside else ""}</span></summary><div class="blocks">{lists}</div></details>{near("after", at + 1)}</nav>"""


def shell(lang, here, parts, title, first, content, scripts=()):
    """What every page has: the head, the bar with the stages, and the foot."""
    t, up, address = TEXT[lang], "../" * FOLDERS[lang][here].count("/"), WEB + FOLDERS[lang][here]
    now = ("", ' aria-current="page"')
    apart = "".join(f'<a class="apart" href="{way(lang, here, number)}"{now[number == here]}>{name}</a>' for number, name in ((0, t["home"]), (len(parts), parts[-1][0])))  # the start and the help
    stages = "".join(menu(lang, here, parts, at) for at in ((here,) if here else (0, 1)))  # the cover has two: guide.js shows the second one in its part 1
    languages = "".join(f'<a lang="{code}" href="{"#top" if code == lang else up + FOLDERS[code][here] + "index.html"}"{now[code == lang]}>{code.upper()}</a>' for code in ("es", "en"))
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{POLICY + PLAYER * bool(VIDEOS[lang])}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(first)}">
<meta name="author" content="Manuel Luján Vílchez">
<link rel="canonical" href="{address}">
<link rel="alternate" hreflang="en" href="{WEB}{FOLDERS["en"][here]}">
<link rel="alternate" hreflang="es" href="{WEB}{FOLDERS["es"][here]}">
<meta name="theme-color" content="#0b1020">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(first)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{address}">
<meta property="og:image" content="{WEB}art/cover-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}art/icon.png" type="image/png">
<link rel="preload" href="{up}fonts/pixel.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{up}{fresh("style.css")}">
</head>
<body id="top" data-copy="{t["copy"]}" data-copied="{t["copied"]}" data-close="{t["close"]}">
<div class="progress" aria-hidden="true"><span></span></div>
<header class="bar"><a class="brand" href="{AUTHOR}" aria-label="{t["author"]}"><img src="{up}art/icon.png" alt="" width="28" height="28">MLV</a>
{apart}{stages}
<div class="lang" role="group" aria-label="{t["language"]}">{languages}</div></header>
{content}
<footer class="band"><p>{t["foot"]} <a href="{AUTHOR}">Manuel Luján Vílchez</a>. <a href="{REPO}">{t["code"]}</a>. {t["rights"]}</p></footer>
{"".join(f'<script src="{up}{one}"></script>' for one in (*scripts, fresh("guide.js")))}
</body>
</html>
'''


def plain(text):
    """The first paragraph of a text, without its marks: it describes the page in a search."""
    return re.sub(r"\[(.+?)\]\(.+?\)|[*`]", r"\1", re.sub(r"\s+", " ", text.split("\n\n")[0])).strip()


def cover(lang):
    """The first page: what this is, the way through the parts, and part 1, which is the wizard."""
    title, intro, parts = cut(lang)
    t, up, dress = TEXT[lang], "../" * FOLDERS[lang][0].count("/"), Dress(lang, 0, parts)
    name, lead, _ = parts[0]
    first, more = intro.split("\n\n", 1)
    more = dress(more)
    report = dress.html(re.search(r"!\[.+?\]\(.+?/report-.+?\)", "\n".join(text for _, text in parts[1][2]))[0]).removeprefix("<p>").removesuffix("</p>")
    named = {step.split(". ", 1)[-1]: dress.homes[anchor(step)] for _, _, steps in reversed(parts) for step, _ in reversed(steps)}  # if two have the same name, the first one
    if lost := [name for name in MOVED[lang].values() if name not in named]:
        raise SystemExit(f"guide/{lang}.md: old links go to a step that has another name now. Change it in MOVED, in site/build.py: {', '.join(lost)}")
    moved = {old: way(lang, 0, *named[name]) for old, name in MOVED[lang].items()}
    media = f"{up}../videos/fabric-starter-{lang}"
    video = "" if VIDEOS[lang] else f'''<div class="band video"><div class="row"><div><h2><span>{t["video"]}</span></h2><p>{t["length"]}</p><p><a href="{YOUTUBE[lang]}">{t["youtube"]}</a></p></div>
<video controls playsinline preload="none" width="1920" height="1080" poster="{up}art/video-{lang}.webp"><source src="{media}.mp4" type="video/mp4"><track kind="captions" srclang="{lang}" label="{"English" if lang == "en" else "Español"}" src="{media}.vtt"></video></div></div>'''
    return shell(lang, 0, parts, title, plain(first), f'''<div class="band hero"><canvas id="scene" width="480" height="270" aria-hidden="true"></canvas><div class="row">
<div><h1>{html.escape(title)}</h1><p class="intro">{dress.line(first)}</p>
<p class="go"><a class="main" href="#start">{t["start"]}</a></p>
<div class="desk" aria-hidden="true"><img src="{up}art/desk.webp" alt=""></div></div>
<figure>{report}</figure></div></div>
<main data-moved="{html.escape(json.dumps(moved, ensure_ascii=False), quote=True)}"><div class="band open-way" id="start"><div class="wide text"><p class="phone">{t["phone"]} <button type="button" hidden>{t["send"]}</button></p>{more}</div></div>
<section id="part-1" class="band part-1"><div class="wide"><p class="count">{t["part"].format(1)}</p><h2>{html.escape(name.split(". ", 1)[1])}</h2>{dress(lead)}</div>
{wizard(lang, parts, dress)}</section>
{video}</main>''', ("art/scene-data.js", "art/scene.js"))


def page(lang, number):
    """The page of a part: what you will have at the end, the list of its steps, and the steps one below the other."""
    title, _, parts = cut(lang)
    t, dress = TEXT[lang], Dress(lang, number, parts)
    name, lead, steps = parts[number - 1]
    of = [re.fullmatch(r"(?:(\d+)\. )?(.+)", one).groups() for one, _ in steps]
    count = sum(1 for n, _ in of if n)
    short = name.split(". ", 1)[-1]
    first, more = (lead + "\n\n").split("\n\n", 1)
    more = dress(more)
    names = ""
    for (one, text), (n, said) in zip(steps, of):  # <!-- group Name --> at the start of a step begins a block of steps, as in the video
        group = re.match(r"\s*<!-- group (.+?) -->", text)
        names += (f'<li class="group">{html.escape(group[1])}</li>' if group else "") + f'<li><a href="#{anchor(one)}">{f"<b>{n}</b>" if n else ""}<span>{html.escape(said)}</span></a></li>'
    body = "".join(f'<section class="stage" id="{anchor(one)}">{f"""<p class="count">{t["of"].format(n, count)}</p>""" if n else ""}<h2 tabindex="-1">{html.escape(said)}</h2>{dress(text).replace("<h4", "<h3").replace("</h4>", "</h3>")}</section>' for (one, text), (n, said) in zip(steps, of))
    if twice := [one for one in re.findall(r' id="([^"]+)"', body) if body.count(f' id="{one}"') > 1]:
        raise SystemExit(f"{lang}, part {number}: two headings have the same address, {', '.join(sorted(set(twice)))}. Change one.")
    beside = [(way(lang, number, other, "step-1" if other == 1 else ""), t[side], t["part"].format(other) if other < len(parts) else "", parts[other - 1][0].split(". ", 1)[-1]) for side, other in (("before", number - 1), ("after", number + 1)) if 1 <= other <= len(parts)]
    go = "".join(f'<a class="{"main" if side == t["after"] else "back"}" href="{address}"><small>{side}{": " + part if part else ""}</small>{html.escape(other)}</a>' for address, side, part, other in beside)
    return shell(lang, number, parts, f"{short} · {title}", plain(first), f'''<div class="band top"><div class="wide text">{f"""<p class="count">{t["part"].format(number)}</p>""" if number < len(parts) else ""}<h1>{html.escape(short)}</h1><p class="intro">{dress.line(first)}</p>{dress.films[number]}{more}</div></div>
<main class="band"><div class="guide"><nav class="list" id="list"><h2>{t["steps"].format(count) if count else t["inside_part"]}</h2><ol>{names}</ol></nav>
<div class="text">{body}<p class="go beside">{go}</p></div></div></main>''')


if __name__ == "__main__":
    for picture in (ROOT / "images").glob("*.svg"):
        if not picture.name.startswith("cover-"):
            shutil.copyfile(picture, OUT / "art" / picture.name)
    for lang in sys.argv[1:] or FOLDERS:
        for number, folder in enumerate(FOLDERS[lang]):
            if number != 1:
                (OUT / folder).mkdir(parents=True, exist_ok=True)
                (OUT / folder / "index.html").write_text(page(lang, number) if number else cover(lang), encoding="utf-8", newline="\n")
    print("Built", OUT)
