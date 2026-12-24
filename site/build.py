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
               video="Watch it first", length="Three minutes: what it does, how to install it and how a project goes, step by step. The video installs it with PowerShell; here, with VS Code, it is easier. The voice is mine, generated with AI.", youtube="Watch it on YouTube",
               alt="A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.",
               foot="Made by", rights="MIT license, except the pixel art and the pixel font. Not affiliated with Microsoft or Anthropic.",
               more="To look things up", still="Without JavaScript this page does not change with your answers: it shows everything to install, and the simplest project.",
               step="Step {} of 5", back="Back", next="Next",
               short=("What you have", "Install", "Your project", "What you need", "Open it"),
               titles=("See what you have", "Install what is missing", "Say which project it is", "Say what you need", "Open your project"),
               account="In your account", computer="On your computer, with Windows",
               have=dict(fabric=("A Fabric workspace with capacity", "It is where everything is built. The free trial works."), claude_plan=("A paid Claude plan, or a Claude Console account", "The free plan does not include Claude Code."),
                         git=("Git", "Claude Code uses it to download this guide."), python=("Python", "It runs the script of the guide. 3.10 or newer."), claude=("Claude Code, the program", "It installs this guide. In the line it shows up as <code>claude</code>. The extension does not count: it only adds the chat."), fab=("Fabric CLI", "It creates the pieces in your workspace."), guide=("This guide", "Only if you have used it before.")),
               mark="Tick what you already have. What you do not tick, you will install in the next step.",
               inside="Everything happens in <b>Visual Studio Code</b> (VS Code), a free program. Your folders are on the left, the chat with Claude is in the middle and, at the bottom, there is a terminal to paste what you have to install.",
               vscode=('<b>Visual Studio Code.</b> If you do not have it, <a href="https://code.visualstudio.com/">download it</a>, install it and open it. If it asks you to sign in, choose <b>Continue without Signing In</b>: you do not need it here.',
                       '<b>The chat with Claude.</b> On the left, click <b>Extensions</b>, the four squares. Search for <b>Claude Code</b>, and click <b>Install</b> on the one by Anthropic. You can also <a href="vscode:extension/anthropic.claude-code">open it in VS Code from here</a>. If you have it already, the bottom right says <b>Claude Code</b>. If it asks whether you trust the publisher “Anthropic”, say yes.',
                       "<b>The terminal.</b> Open the menu <b>Terminal → New Terminal</b>. If you do not see that menu, it is in the three dots at the top."),
               line="Paste this line there and press Enter. It tells you which programs you have, and you tick them below:",
               missing="You are missing", nothing="You have everything. In the next step you only sign in.",
               only="Here is only what you did not tick. Paste each block in the terminal of VS Code and wait until it finishes. If it asks something, answer there.",
               trial='<b>The workspace.</b> Start the <a href="https://learn.microsoft.com/fabric/fundamentals/fabric-trial">free trial of Fabric</a>, and create a workspace at <a href="https://app.fabric.microsoft.com">app.fabric.microsoft.com</a>. You sign in with a work or school account. Only have a personal email? <a href="https://learn.microsoft.com/en-us/fabric/fundamentals/free-trial-account-personal-email">This is how to start</a>.',
               pay='<b>The Claude plan.</b> Choose one that includes Claude Code at <a href="https://claude.com/pricing">claude.com/pricing</a>.',
               programs="The programs", again="When it finishes, close VS Code completely and open it again: until then, it does not find what you have just installed. Open another terminal, and go on.",
               rest="The guide, and your sign-in to Fabric", signin="At the end it asks how to sign in: with the arrow keys, choose <b>Interactive with a web browser</b> and press Enter. Use the account you use in Fabric.",
               tenant="Does your account work in the Fabric of more than one company?", tenant_how="If so, paste here the tenant URL of the one you want: in Fabric, the <b>?</b> at the top, <b>About</b>. If not, leave it empty.",
               lead="If you do not know something yet, leave it empty: Claude asks you. What you write here does not leave your browser.",
               project="What is it called?", project_how="Each piece takes its name from it.", project_like="Coffee sales", workspace="In which workspace does it go?", workspace_how="Its name, or the address of its page.", workspace_like="Tests",
               needs="Four questions, and none is about technology: that comes from your answers. If you are going to use the example, you can leave them as they are.",
               map="This is your project. Open a piece to see why it is there, how it works and what it leaves you. If something is not right, go back and change your answer.",
               open=("<b>Your folder.</b> In VS Code, open the menu <b>File → Open Folder</b>. The window opens in your user folder: click <b>New folder</b>, call it <code>fabric-projects</code>, and click <b>Select Folder</b>. If VS Code asks whether you trust the authors of the files, click <b>Yes, I trust the authors</b>: you have just created it.",
                     "<b>The chat.</b> At the bottom right, click <b>Claude Code</b>. The first time, it asks you to sign in with your Claude account, and whether you trust the folder: <b>Trust folder</b>. If another chat opens on the right, the one of Copilot, close it with its X: it is not that one.",
                     "<b>Your command.</b> Paste in the chat this command, which has your answers, and press Enter:"),
               then="From there, Claude goes on with you. It looks at whether something is missing, and asks only this:", yes="Then it shows you the plan, with every name. Nothing is created until you say yes.",
               another="<b>Another day</b>, open VS Code: it goes back to your folder by itself. If not, <b>File → Open Recent</b>. Click <b>Claude Code</b> and go on."),
    "es": dict(start="Empezar: mira qué tienes", code="Ver el código", copy="Copiar", copied="Copiado", nav="Pasos", author="Web de Manuel Luján Vílchez", language="Idioma",
               video="Míralo en vídeo", length="Tres minutos: qué hace, cómo se instala y cómo va un proyecto, paso a paso. En el vídeo se instala con PowerShell; aquí, con VS Code, es más fácil. La voz es la mía, generada con IA.", youtube="Verlo en YouTube",
               alt="Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.",
               foot="Hecho por", rights="Licencia MIT, salvo el pixel art y la letra pixel. Sin relación con Microsoft ni Anthropic.",
               more="Para consultar", still="Sin JavaScript esta página no cambia con tus respuestas: enseña todo lo que hay que instalar y el proyecto más sencillo.",
               step="Paso {} de 5", back="Atrás", next="Siguiente",
               short=("Qué tienes", "Instala", "Tu proyecto", "Qué necesitas", "Ábrelo"),
               titles=("Mira qué tienes", "Instala lo que te falta", "Di cuál es tu proyecto", "Di qué necesitas", "Abre tu proyecto"),
               account="En tu cuenta", computer="En tu ordenador, con Windows",
               have=dict(fabric=("Un área de trabajo de Fabric con capacidad", "Es donde se monta todo. Vale la prueba gratuita."), claude_plan=("Un plan de pago de Claude, o una cuenta de Claude Console", "El plan gratuito no incluye Claude Code."),
                         git=("Git", "Claude Code lo usa para descargar esta guía."), python=("Python", "Ejecuta el programa de la guía. 3.10 o más nuevo."), claude=("Claude Code, el programa", "Instala esta guía. En la línea sale como <code>claude</code>. La extensión no cuenta: solo pone el chat."), fab=("CLI de Fabric", "Crea las piezas en tu área de trabajo."), guide=("Esta guía", "Solo si ya la has usado antes.")),
               mark="Marca lo que ya tienes. Lo que no marques lo instalas en el paso siguiente.",
               inside="Todo se hace en <b>Visual Studio Code</b> (VS Code), un programa gratuito. Tus carpetas están a la izquierda, el chat con Claude en el centro y, abajo, un terminal para pegar lo que haya que instalar.",
               vscode=('<b>Visual Studio Code.</b> Si no lo tienes, <a href="https://code.visualstudio.com/">descárgalo</a>, instálalo y ábrelo. Si te sale en inglés, te ofrecerá ponerlo en español: di que sí. Si te pide iniciar sesión, elige <b>Continue without Signing In</b> (Continuar sin iniciar sesión): aquí no hace falta.',
                       '<b>El chat de Claude.</b> A la izquierda, pulsa <b>Extensions</b> (Extensiones), que son cuatro cuadrados. Busca <b>Claude Code</b> y pulsa <b>Install</b> (Instalar) en la de Anthropic. También puedes <a href="vscode:extension/anthropic.claude-code">abrirla en VS Code desde aquí</a>. Si ya la tienes, abajo a la derecha pone <b>Claude Code</b>. Si te pregunta si confías en el editor «Anthropic», que es quien la publica, di que sí.',
                       "<b>El terminal.</b> Abre el menú <b>Terminal → New Terminal</b> (Nuevo terminal). Si no ves ese menú, está en los tres puntos de arriba."),
               line="Pega ahí esta línea y pulsa Intro. Te dice qué programas tienes, y los marcas abajo:",
               missing="Te falta", nothing="Lo tienes todo. En el paso siguiente solo inicias sesión.",
               only="Aquí está solo lo que no has marcado. Pega cada bloque en el terminal de VS Code y espera a que termine. Si te pregunta algo, contesta ahí.",
               trial='<b>El área de trabajo.</b> Empieza la <a href="https://learn.microsoft.com/es-es/fabric/fundamentals/fabric-trial">prueba gratuita de Fabric</a> y crea un área de trabajo en <a href="https://app.fabric.microsoft.com">app.fabric.microsoft.com</a>. Se entra con una cuenta de trabajo o de estudios. ¿Solo tienes un correo personal? <a href="https://learn.microsoft.com/es-es/fabric/fundamentals/free-trial-account-personal-email">Así se empieza</a>.',
               pay='<b>El plan de Claude.</b> Elige uno que incluya Claude Code en <a href="https://claude.com/pricing">claude.com/pricing</a>.',
               programs="Los programas", again="Cuando termine, cierra VS Code del todo y ábrelo otra vez: hasta entonces no encuentra lo que acabas de instalar. Abre otro terminal y sigue.",
               rest="La guía y tu inicio de sesión en Fabric", signin="Al final pregunta cómo entrar: con las flechas, elige <b>Interactive with a web browser</b> y pulsa Intro. Usa la cuenta con la que entras en Fabric.",
               tenant="¿Tu cuenta entra en el Fabric de más de una empresa?", tenant_how="Si es así, pega aquí la dirección URL de inquilino (tenant) de la que quieres: en Fabric, el <b>?</b> de arriba, <b>Acerca de</b>. Si no, déjalo vacío.",
               lead="Si algo no lo sabes todavía, déjalo vacío: te lo pregunta Claude. Lo que escribes aquí no sale de tu navegador.",
               project="¿Cómo se llama?", project_how="Cada pieza toma su nombre de él.", project_like="Ventas café", workspace="¿En qué área de trabajo va?", workspace_how="Su nombre, o la dirección de su página.", workspace_like="Pruebas",
               needs="Cuatro preguntas, y ninguna es de tecnología: esa sale de tus respuestas. Si vas a usar el ejemplo, puedes dejarlas como están.",
               map="Este es tu proyecto. Abre una pieza para ver por qué está, cómo funciona y qué te deja. Si algo no te cuadra, vuelve atrás y cambia la respuesta.",
               open=("<b>Tu carpeta.</b> En VS Code, abre el menú <b>File → Open Folder</b> (Archivo → Abrir carpeta). La ventana sale en tu carpeta de usuario: pulsa <b>Nueva carpeta</b>, llámala <code>proyectos-fabric</code> y pulsa <b>Seleccionar carpeta</b>. Si VS Code te pregunta si confías en los autores de los archivos, pulsa <b>Yes, I trust the authors</b> (Sí, confío en los autores): la acabas de crear tú.",
                     "<b>El chat.</b> Abajo a la derecha, pulsa <b>Claude Code</b>. La primera vez te pide entrar con tu cuenta de Claude y te pregunta si confías en la carpeta: <b>Trust folder</b>. Si a la derecha sale otro chat, el de Copilot, ciérralo con su X: no es ese.",
                     "<b>Tu comando.</b> Pega en el chat este comando, que lleva tus respuestas, y pulsa Intro:"),
               then="A partir de ahí, Claude sigue contigo. Mira si falta algo y te pregunta solo esto:", yes="Después te enseña el plan, con cada nombre. No se crea nada hasta que dices que sí.",
               another="<b>Otro día</b>, abre VS Code: vuelve él solo a tu carpeta. Si no, <b>File → Open Recent</b> (Archivo → Abrir reciente). Pulsa <b>Claude Code</b> y sigue."),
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


def wizard(lang, line, picture):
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
<h3>{t["computer"]}</h3><p>{t["inside"]}</p>{picture}
<ul class="notes">{"".join(f"<li>{one}</li>" for one in t["vscode"])}</ul>
<p>{t["line"]}</p><pre><code>{say(line)}</code></pre>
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
<ol class="open">{"".join(f"<li><p>{one}</p></li>" for one in t["open"][:2])}
<li><p>{t["open"][2]}</p><pre class="long"><code id="command">{command}</code></pre></li></ol>
<p>{t["then"]}</p><ul class="notes">{rules("asks")}</ul><p>{t["yes"]}</p>
<p>{t["another"]}</p>''',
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
    alt, src = re.search(r"!\[(.+?)\]\((.+?/vscode-.+?)\)", body).groups()
    size = re.search(r'width="\d+" height="\d+"', (ROOT / f"images/vscode-{lang}.svg").read_text(encoding="utf-8"))[0]
    picture = f'<img src="{src}" alt="{html.escape(alt)}" {size} loading="lazy">'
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
<main>{wizard(lang, line, picture)}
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
