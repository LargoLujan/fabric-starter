"""Build the web page of the guide from guide/en.md and guide/es.md, with the pictures of images/.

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
sys.path.insert(0, str(ROOT / "skills/new-project/scripts"))
import route  # noqa: E402  the questions and the pieces are the ones that the guide uses

OUT = ROOT / "site/public"
REPO = "https://github.com/LargoLujan/fabric-starter"
AUTHOR = "https://manuellujanvilchez.onrender.com/"
WEB = AUTHOR + "fabric-starter/"  # where site/public is published
# The videos live next to the published site, in videos/, so that cloning this repository stays small
YOUTUBE = {"en": "https://youtu.be/ljSnYqM11Oo", "es": "https://youtu.be/d8v23h_BSXk"}
# Only its own files: no inline scripts or styles, no other servers
POLICY = "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self'; media-src 'self'; base-uri 'none'; form-action 'none'"
TEXT = {
    "en": dict(start="Start: see what you have", code="See the code", copy="Copy", copied="Copied", nav="Steps", author="Website of Manuel Luján Vílchez", language="Language",
               video="Watch it first", length="Three minutes: what it does, how to install it and how a project goes, step by step. The voice is mine, generated with AI.", youtube="Watch it on YouTube",
               alt="A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.",
               foot="Made by", rights="MIT license, except the pixel art and the pixel font. Not affiliated with Microsoft or Anthropic.",
               more="To look things up", still="Without JavaScript this page does not change with your answers: it shows everything to install, and the simplest project.",
               step="Step {} of 5", back="Back", next="Next",
               short=("What you have", "Install", "Your project", "What you need", "Open it"),
               titles=("See what you have", "Install what is missing", "Say which project it is", "Say what you need", "Open your project"),
               account="In your account", computer="On your computer, with Windows",
               have=dict(fabric=("A Fabric workspace with capacity", "It is where everything is built. The free trial works."), claude_plan=("A paid Claude plan, or a Claude Console account", "The free plan does not include Claude Code."),
                         git=("Git", "Claude Code uses it to download this guide."), python=("Python", "It runs the script of the guide. 3.10 or newer."), claude=("Claude Code", "It talks with you and runs each step."), fab=("Fabric CLI", "It creates the pieces in your workspace."), guide=("This guide", "Only if you have used it before.")),
               mark="Tick what you already have. What you do not tick, you will install in the next step.",
               line="Open PowerShell (Start, and write <b>PowerShell</b>) and paste this line. It tells you which programs you have, and you tick them below:",
               missing="You are missing", nothing="You have everything. In the next step you only sign in.",
               only="Here is only what you did not tick. Paste each block in PowerShell and wait until it finishes. If it asks something, answer there.",
               trial='<b>The workspace.</b> Start the <a href="https://learn.microsoft.com/fabric/fundamentals/fabric-trial">free trial of Fabric</a>, and create a workspace at <a href="https://app.fabric.microsoft.com">app.fabric.microsoft.com</a>.',
               pay='<b>The Claude plan.</b> Choose one that includes Claude Code at <a href="https://claude.com/pricing">claude.com/pricing</a>.',
               programs="The programs", again="When it finishes, close the window and open a new one: until then, it does not find what you have just installed.",
               rest="The guide, and your sign-in to Fabric", signin="At the end it asks how to sign in. Choose <b>Interactive with a web browser</b>, and use the account of your company or of your trial.",
               tenant="Does your account work in the Fabric of more than one company?", tenant_how="If so, paste here the tenant URL of the one you want: in Fabric, the <b>?</b> at the top, <b>About</b>. If not, leave it empty.",
               lead="If you do not know something yet, leave it empty: Claude asks you. What you write here does not leave your browser.",
               project="What is it called?", project_how="Each piece takes its name from it.", project_like="Coffee sales", workspace="In which workspace does it go?", workspace_how="Its name, or the address of its page.", workspace_like="Tests",
               needs="Four questions, and none is about technology: that comes from your answers. If you are going to use the example, you can leave them as they are.",
               map="This is your project. Open a piece to see why it is there, how it works and what it leaves you. If something is not right, go back and change your answer.",
               one="Open Claude Code in a folder for your projects. In PowerShell:", folder="fabric-projects", two="Paste your command. The first time, before that, Claude Code asks you to sign in and to trust the folder:",
               then="From there, Claude goes on with you. It looks at whether something is missing, and asks only this:", yes="Then it shows you the plan, with every name. Nothing is created until you say yes."),
    "es": dict(start="Empezar: mira qué tienes", code="Ver el código", copy="Copiar", copied="Copiado", nav="Pasos", author="Web de Manuel Luján Vílchez", language="Idioma",
               video="Míralo en vídeo", length="Tres minutos: qué hace, cómo se instala y cómo va un proyecto, paso a paso. La voz es la mía, generada con IA.", youtube="Verlo en YouTube",
               alt="Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.",
               foot="Hecho por", rights="Licencia MIT, salvo el pixel art y la letra pixel. Sin relación con Microsoft ni Anthropic.",
               more="Para consultar", still="Sin JavaScript esta página no cambia con tus respuestas: enseña todo lo que hay que instalar y el proyecto más sencillo.",
               step="Paso {} de 5", back="Atrás", next="Siguiente",
               short=("Qué tienes", "Instala", "Tu proyecto", "Qué necesitas", "Ábrelo"),
               titles=("Mira qué tienes", "Instala lo que te falta", "Di cuál es tu proyecto", "Di qué necesitas", "Abre tu proyecto"),
               account="En tu cuenta", computer="En tu ordenador, con Windows",
               have=dict(fabric=("Un área de trabajo de Fabric con capacidad", "Es donde se monta todo. Vale la prueba gratuita."), claude_plan=("Un plan de pago de Claude, o una cuenta de Claude Console", "El plan gratuito no incluye Claude Code."),
                         git=("Git", "Claude Code lo usa para descargar esta guía."), python=("Python", "Ejecuta el programa de la guía. 3.10 o más nuevo."), claude=("Claude Code", "Habla contigo y ejecuta cada paso."), fab=("CLI de Fabric", "Crea las piezas en tu área de trabajo."), guide=("Esta guía", "Solo si ya la has usado antes.")),
               mark="Marca lo que ya tienes. Lo que no marques lo instalas en el paso siguiente.",
               line="Abre PowerShell (Inicio, y escribe <b>PowerShell</b>) y pega esta línea. Te dice qué programas tienes, y los marcas abajo:",
               missing="Te falta", nothing="Lo tienes todo. En el paso siguiente solo inicias sesión.",
               only="Aquí está solo lo que no has marcado. Pega cada bloque en PowerShell y espera a que termine. Si te pregunta algo, contesta ahí.",
               trial='<b>El área de trabajo.</b> Empieza la <a href="https://learn.microsoft.com/es-es/fabric/fundamentals/fabric-trial">prueba gratuita de Fabric</a> y crea un área de trabajo en <a href="https://app.fabric.microsoft.com">app.fabric.microsoft.com</a>.',
               pay='<b>El plan de Claude.</b> Elige uno que incluya Claude Code en <a href="https://claude.com/pricing">claude.com/pricing</a>.',
               programs="Los programas", again="Cuando termine, cierra la ventana y abre otra: hasta entonces no encuentra lo que acabas de instalar.",
               rest="La guía y tu inicio de sesión en Fabric", signin="Al final pregunta cómo entrar. Elige <b>Interactive with a web browser</b> y usa la cuenta de tu empresa o la de tu prueba.",
               tenant="¿Tu cuenta entra en el Fabric de más de una empresa?", tenant_how="Si es así, pega aquí la dirección URL de inquilino (tenant) de la que quieres: en Fabric, el <b>?</b> de arriba, <b>Acerca de</b>. Si no, déjalo vacío.",
               lead="Si algo no lo sabes todavía, déjalo vacío: te lo pregunta Claude. Lo que escribes aquí no sale de tu navegador.",
               project="¿Cómo se llama?", project_how="Cada pieza toma su nombre de él.", project_like="Ventas café", workspace="¿En qué área de trabajo va?", workspace_how="Su nombre, o la dirección de su página.", workspace_like="Pruebas",
               needs="Cuatro preguntas, y ninguna es de tecnología: esa sale de tus respuestas. Si vas a usar el ejemplo, puedes dejarlas como están.",
               map="Este es tu proyecto. Abre una pieza para ver por qué está, cómo funciona y qué te deja. Si algo no te cuadra, vuelve atrás y cambia la respuesta.",
               one="Abre Claude Code en una carpeta para tus proyectos. En PowerShell:", folder="proyectos-fabric", two="Pega tu comando. La primera vez, antes, Claude Code te pide iniciar sesión y confiar en la carpeta:",
               then="A partir de ahí, Claude sigue contigo. Mira si falta algo y te pregunta solo esto:", yes="Después te enseña el plan, con cada nombre. No se crea nada hasta que dices que sí."),
}
FIRST = {**route.DEFAULT, "from": route.ORIGIN["default"], "project": "no", "workspace": "no"}  # before they answer anything
COMMANDS = {  # what installs each thing: the ones of the guide. What can ask something goes last in its block, so that it does not take the next line as the answer
    "programs": [("claude", "irm https://claude.ai/install.ps1 | iex")],
    "rest": [("fab", "pip install ms-fabric-cli"), ("guide", "claude plugin marketplace add LargoLujan/fabric-starter\nclaude plugin install fabric-starter@fabric-starter")],
}
WINGET = {"git": "Git.Git", "python": "Python.Python.3.12"}  # in one line: winget can ask to accept its terms the first time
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


def wizard(lang, line):
    """The five steps. guide.js shows them one by one, and in each one what fits the answers, with the rules written in data-when, data-need and data-have."""
    t, words, say = TEXT[lang], route.ROUTE["words"][lang], html.escape

    def tick(name):
        label, how = t["have"][name]
        return f'<label class="card tick"><input type="checkbox" name="have" value="{name}"><span><b>{label}</b>{how}</span></label>'

    def lines(part):
        return "".join(f'<span data-need="{name}">{say(command)}\n</span>' for name, command in COMMANDS[part])

    def field(name):
        return f'<label class="field"><b>{t[name]}</b><span>{t[name + "_how"]}</span><input type="text" name="{name}" autocomplete="off" spellcheck="false"' + (f' placeholder="{t[name + "_like"]}"' if name + "_like" in t else ' placeholder="https://app.fabric.microsoft.com/home?ctid=..."') + "></label>"

    def pieces(later):
        return "".join(
            f'<li {rule(piece.get("when", {}))}><details><summary><b>{say(piece[lang]["name"])}</b><span>{say(piece[lang]["tech"])}</span></summary><dl>'
            + "".join(f'<div><dt>{words[part]}</dt><dd>{say(piece[lang][part])}</dd></div>' for part in ("need", "why", "how", "result")) + "</dl></details></li>"
            for piece in route.ROUTE["pieces"] if ("guide" in piece) == later)

    def rules(name):
        return "".join(f'<li {rule(one["when"])}>{say(one[lang])}</li>' for one in route.ROUTE[name])

    command = f"/fabric-starter:new-project lang={lang} from={FIRST['from']} " + " ".join(f"{name}={value}" for name, value in route.DEFAULT.items())
    none = "" if route.later(route.DEFAULT) else " hidden"
    steps = [
        f'''<p>{t["mark"]}</p>
<fieldset><legend>{t["account"]}</legend>{tick("fabric")}{tick("claude_plan")}</fieldset>
<h3>{t["computer"]}</h3><p>{t["line"]}</p><pre><code>{say(line)}</code></pre>
<fieldset class="near">{tick("claude")}{tick("git")}{tick("python")}{tick("fab")}{tick("guide")}</fieldset>
<p class="missing" aria-live="polite" data-missing="{t["missing"]}" data-nothing="{t["nothing"]}"></p>''',
        f'''<p>{t["only"]}</p>
<ul class="notes"><li data-need="fabric">{t["trial"]}</li><li data-need="claude_plan">{t["pay"]}</li></ul>
<div data-need="claude git python"><h3>{t["programs"]}</h3><pre><code>{lines("programs")}<span data-need="git python">winget install{"".join(f'<span data-need="{name}"> {program}</span>' for name, program in WINGET.items())}</span></code></pre><p>{t["again"]}</p></div>
<h3>{t["rest"]}</h3>{field("tenant")}
<pre><code>{lines("rest")}<span data-have="guide" hidden>{say(UPDATE)}\n</span><span id="login">fab auth login</span></code></pre><p>{t["signin"]}</p>''',
        f'''<p>{t["lead"]}</p><div class="fields">{field("project")}{field("workspace")}</div>{question("from", route.ORIGIN, lang)}''',
        f'''<p>{t["needs"]}</p>{"".join(question(name, asked, lang) for name, asked in route.QUESTIONS.items())}''',
        f'''<p>{t["map"]}</p>
<div class="map"><h3>{words["first"]}</h3><ol>{pieces(False)}</ol><div{none}><h3>{words["later"]}</h3><ol>{pieces(True)}</ol></div><ul class="notes">{rules("notes")}</ul></div>
<ol class="open"><li><p>{t["one"]}</p><pre><code>mkdir -Force "$HOME\\{t["folder"]}"; cd "$HOME\\{t["folder"]}"\nclaude</code></pre></li>
<li><p>{t["two"]}</p><pre class="long"><code id="command">{command}</code></pre></li>
<li><p>{t["then"]}</p><ul class="notes">{rules("asks")}</ul><p>{t["yes"]}</p></li></ol>''',
    ]
    out = []
    for number, (title, content) in enumerate(zip(t["titles"], steps), 1):
        go = (f'<a href="#step-{number - 1}">{t["back"]}</a>' if number > 1 else "") + (f'<a class="main" href="#step-{number + 1}">{t["next"]}: {t["short"][number]}</a>' if number < 5 else "")
        out.append(f'<section id="step-{number}" class="band step"><div class="wide"><p class="count">{t["step"].format(number)}</p><h2 tabindex="-1"><span>{title}</span></h2>{content}<p class="go">{go}</p></div></section>')
    return f'<noscript><div class="band"><div class="wide"><p>{t["still"]}</p></div></div></noscript><form id="wizard" autocomplete="off">{"".join(out)}</form>'


def anchor(name):
    """The same one that GitHub gives to a heading, so that a link inside the guide works in both places."""
    return re.sub(r"[^\w -]", "", name.lower()).replace(" ", "-")


def page(lang):
    t = TEXT[lang]
    up = "" if lang == "en" else "../"
    source = (ROOT / f"guide/{lang}.md").read_text(encoding="utf-8")
    source = source.replace("](../images/", f"]({up}art/")
    title, rest = re.match(r"# (.+?)\n\n(.*)", source, re.S).groups()
    intro, body = rest.split("\n## ", 1)
    line = re.search(r"```powershell\n('claude'.+)\n```", body)[1]
    nav = [f'<a href="#step-{number}">{number} · {html.escape(name)}</a>' for number, name in enumerate(t["short"], 1)] + [f'<a href="#more">{t["more"]}</a>']
    groups = []
    for part in body.split("\n## "):  # the five steps are the wizard; the rest is to look things up, and opens with a click
        heading, text = part.split("\n", 1)
        if re.match(r"\d+\. ", heading):
            continue
        entries = []
        for entry in text.split("\n### ")[1:]:
            name, content = entry.split("\n", 1)
            content = markdown.markdown(content, extensions=["tables", "fenced_code", "sane_lists"]).replace("<table>", '<table class="stack">')
            content = re.sub(r'<img alt="([^"]*)" src="([^"]*)" />', r'<img src="\2" alt="\1" loading="lazy">', content)
            entries.append(f'<details id="{anchor(name)}"><summary>{html.escape(name)}</summary><div class="text">{content}</div></details>')
        groups.append(f'<div class="row"><h3>{html.escape(heading)}</h3><div>{"".join(entries)}</div></div>')
    other = f'{up}{"es/" if lang == "en" else ""}index.html'
    here = ' aria-current="true"'
    languages = "".join(f'<a lang="{code}" href="{"#top" if code == lang else other}"{here if code == lang else ""}>{code.upper()}</a>' for code in ("es", "en"))
    media = f"{up}../videos/fabric-starter-{lang}"
    video = f'''<div class="band video"><div class="row"><div><h2><span>{t["video"]}</span></h2><p>{t["length"]}</p><p><a href="{YOUTUBE[lang]}">{t["youtube"]}</a></p></div>
<video controls playsinline preload="none" width="1920" height="1080" poster="{up}art/video-{lang}.webp"><source src="{media}.mp4" type="video/mp4"><track kind="captions" srclang="{lang}" label="{"English" if lang == "en" else "Español"}" src="{media}.vtt"></video></div></div>
'''
    lead, *more = intro.strip().split("\n\n")  # the first paragraph describes the page; the rest, such as a link to the other guide, goes below it
    first = re.sub(r"\s+", " ", lead).strip()
    also = markdown.markdown("\n\n".join(more)).replace("<p>", '<p class="intro">')
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{POLICY}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(first)}">
<meta name="author" content="Manuel Luján Vílchez">
<link rel="canonical" href="{WEB}{"es/" if lang == "es" else ""}">
<link rel="alternate" hreflang="en" href="{WEB}">
<link rel="alternate" hreflang="es" href="{WEB}es/">
<meta name="theme-color" content="#0b1020">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(first)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{WEB}{"es/" if lang == "es" else ""}">
<meta property="og:image" content="{WEB}art/cover-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}art/icon.png" type="image/png">
<link rel="preload" href="{up}fonts/pixel.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{up}{fresh("style.css")}">
</head>
<body id="top" data-copy="{t["copy"]}" data-copied="{t["copied"]}">
<div class="progress" aria-hidden="true"><span></span></div>
<header class="bar"><a class="brand" href="{AUTHOR}" aria-label="{t["author"]}"><img src="{up}art/icon.png" alt="" width="28" height="28">MLV</a>
<nav aria-label="{t["nav"]}">{"".join(nav)}</nav>
<div class="lang" role="group" aria-label="{t["language"]}">{languages}</div></header>
<div class="band hero"><canvas id="scene" width="480" height="270" aria-hidden="true"></canvas><div class="row">
<div><h1>{html.escape(title)}</h1><p class="intro">{html.escape(first)}</p>{also}
<p class="go"><a class="main" href="#step-1">{t["start"]}</a><a href="{REPO}">{t["code"]}</a></p>
<div class="desk" aria-hidden="true"><img src="{up}art/desk.webp" alt=""></div></div>
<figure><img src="{up}art/conversation-{lang}.svg" alt="{html.escape(t["alt"])}" width="804" height="560"></figure></div></div>
<main>{wizard(lang, line)}
{video}<section id="more" class="band"><div class="row"><h2><span>{t["more"]}</span></h2></div>{"".join(groups)}</section></main>
<footer class="band"><p>{t["foot"]} <a href="{AUTHOR}">Manuel Luján Vílchez</a>. {t["rights"]}</p></footer>
<script src="{up}art/scene-data.js"></script>
<script src="{up}art/scene.js"></script>
<script src="{up}{fresh("guide.js")}"></script>
</body>
</html>
'''


if __name__ == "__main__":
    (OUT / "es").mkdir(parents=True, exist_ok=True)
    for picture in (ROOT / "images").glob("*.svg"):
        if not picture.name.startswith("cover-"):
            shutil.copyfile(picture, OUT / "art" / picture.name)
    for lang, path in (("en", "index.html"), ("es", "es/index.html")):
        (OUT / path).write_text(page(lang), encoding="utf-8", newline="\n")
    print("Built", OUT)
