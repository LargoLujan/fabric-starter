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
               have=dict(fabric=("A Fabric workspace with capacity", "It is where everything is built. Capacity is the power that Fabric works with: the free trial includes it."), claude_plan=("A paid Claude plan, or a Claude Console account", "Claude is an AI assistant, made by a company called Anthropic. The Pro plan is enough; the free one does not include Claude Code. With Claude Console, you pay for what you use."),
                         git=("Git", "Claude Code uses it to download this guide."), python=("Python", "It runs the script of the guide. 3.10 or newer."), claude=("Claude Code, the program", "It installs this guide. In the result it shows up as <code>claude</code>. The extension does not count: it only adds the chat."), fab=("Fabric CLI", "It creates the pieces in your workspace. In the result it shows up as <code>fab</code>."), guide=("This guide", "It is not only for reading: you also install it. It is an add-on for Claude Code, and with it Claude knows how to do these steps. Tick it only if you have already installed it on this computer.")),
               mark="Tick what you already have. What you do not tick, you will install in the next step.",
               inside="Everything happens in <b>Visual Studio Code</b> (VS Code), a free program. Your folders are on the left, the chat with Claude is in the middle and, at the bottom, there is a terminal, where you paste the install commands.",
               vscode=('<b>Visual Studio Code.</b> If you do not have it, <a href="https://code.visualstudio.com/">download it</a>, install it and open it. If it asks you to sign in, choose <b>Continue without Signing In</b>: you do not need it here.',
                       '<b>The chat with Claude.</b> It is an extension, an add-on for VS Code. On the left, click <b>Extensions</b>, the four squares. Search for <b>Claude Code</b>, and click <b>Install</b> on the one by Anthropic. You can also <a href="vscode:extension/anthropic.claude-code">open it in VS Code from here</a>. If you have it already, the bottom right says <b>Claude Code</b>. If it asks whether you trust the publisher “Anthropic”, say yes. The Claude Code program is something else: it comes in step 2.',
                       "<b>The terminal.</b> Open the menu <b>Terminal → New Terminal</b>. If you do not see that menu, it is in the three dots at the top."),
               line="Paste this line there and press Enter:", found="It tells you which programs you have. Come back to this page, and tick here the ones that say “you have it”:",
               missing="You are missing", nothing="You have everything. In the next step you only sign in.",
               only="Here is only what you did not tick.",
               account_steps=(("fabric", '<b>The free trial of Fabric.</b> It lasts 60 days. <a href="https://learn.microsoft.com/fabric/fundamentals/fabric-trial">This is how to start it</a>, with a work or school account. Only have a personal email? <a href="https://learn.microsoft.com/en-us/fabric/fundamentals/free-trial-account-personal-email">Start here</a>. If it does not let you start the trial, ask whoever looks after Fabric at your company.'),
                              ("fabric", '<b>The workspace.</b> At <a href="https://app.fabric.microsoft.com">app.fabric.microsoft.com</a>, click <b>Workspaces</b> and then <b>New workspace</b>. Give it a name and, in <b>Advanced</b>, choose the type <b>Fabric Trial</b>. Finish with <b>Apply</b>.'),
                              ("claude_plan", '<b>The Claude plan.</b> Choose one that includes Claude Code, such as Pro, at <a href="https://claude.com/pricing">claude.com/pricing</a>.')),
               paste="Paste each block in the terminal of VS Code with <b>Ctrl+V</b>, press <b>Enter</b> and wait. It has finished when the line that starts with <b>PS</b> comes back. If VS Code warns you that you are pasting several lines, click <b>Paste</b>, not <b>Paste as one line</b>.",
               programs="The programs", winget=("If it asks you to accept some terms, type <b>Y</b> and press Enter.",
                                                "If Windows asks for permission in another window, say yes. If it asks for an administrator password, tell your IT team.",
                                                "When it finishes, close VS Code completely and open it again: until then, it does not find what you have just installed. Open another terminal, and go on."),
               rest="The guide, and your sign-in to Fabric", signin=("At the end it asks how to sign in to Fabric: with the arrow keys, choose <b>Interactive with a web browser</b> and press Enter.",
                                                                     "A window opens to choose your account: use the one you use in Fabric. If you do not see the window, look behind VS Code.",
                                                                     "If there is no error, you are signed in."),
               check='To check it, paste the line from <a href="#step-1">step 1</a> again: all four have to say “you have it”.',
               tenant="Does your account work in the Fabric of more than one company?", tenant_how="If so, paste here the tenant URL of the one you want: in Fabric, the <b>?</b> at the top, <b>About</b>. If not, leave it empty.",
               lead="If you do not know something yet, leave it empty: Claude asks you. What you write here does not leave your browser, and it is deleted when you close this tab.",
               project="What is it called?", project_how="Each piece takes its name from it.", project_like="Coffee sales", workspace="In which workspace does it go?", workspace_how="Its name, or the address of its page.", workspace_like="Tests",
               data=("<b>Data from work?</b> Ask your company for permission. Claude sees the names of your columns and the counts, not your rows.",
                     "<b>A file?</b> Up to 100 MB each.",
                     "<b>A database on one of your company's servers?</b> It needs a gateway: ask your IT team."),
               needs="Four questions, and none is about technology: that comes from your answers. If you are going to use the example, you can leave them as they are.",
               map="This is the map of your project: nothing has been created yet. Click a piece to see why it is there, how it works and what you get from it. If something is not right, go back and change your answer.",
               open=("<b>Your folder.</b> In VS Code, open the menu <b>File → Open Folder</b>. The window opens in your user folder: click <b>New folder</b>, call it <code>fabric-projects</code>, and click <b>Select Folder</b>. If VS Code asks whether you trust the authors of the files, click <b>Yes, I trust the authors</b>: you have just created it.",
                     "<b>The chat.</b> At the bottom right, click <b>Claude Code</b>. The first time, it asks how to sign in: <b>Claude.ai Subscription</b> if you have a paid plan, or <b>Anthropic Console</b>. Your browser opens: accept, and go back to VS Code. Then it asks whether you trust the folder: click <b>Trust folder</b>. If the Copilot chat opens on the right, close it: it is not that one.",
                     "<b>Your command.</b> Paste this command in the chat: it has your answers. Then press Enter:"),
               slash="What starts with <code>/</code> goes in the chat. Everything else goes in the terminal.", allow="If it asks for permission to run the script of the guide, allow it for the whole session.",
               then="From there, Claude goes on with you. It looks at whether something is missing, and asks only this:", yes="Then it shows you the plan, with every name. Nothing is created until you say yes. Your project shows up on the left, in a new folder.",
               another="<b>Another day</b>, open VS Code: your folder and your conversation come back by themselves. Do not paste the command again. If your folder is not there, <b>File → Open Recent</b>. If the chat is empty, click <b>Session history</b>, the clock at the top, and choose the last conversation."),
    "es": dict(start="Empezar: mira qué tienes", code="Ver el código", copy="Copiar", copied="Copiado", nav="Pasos", author="Web de Manuel Luján Vílchez", language="Idioma",
               video="Míralo en vídeo", length="Tres minutos: qué hace, cómo se instala y cómo va un proyecto, paso a paso. En el vídeo se instala con PowerShell; aquí, con VS Code, es más fácil. La voz es la mía, generada con IA.", youtube="Verlo en YouTube",
               alt="Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.",
               foot="Hecho por", rights="Licencia MIT, salvo el pixel art y la letra pixel. Sin relación con Microsoft ni Anthropic.",
               more="Para consultar", still="Sin JavaScript esta página no cambia con tus respuestas: enseña todo lo que hay que instalar y el proyecto más sencillo.",
               step="Paso {} de 5", back="Atrás", next="Siguiente",
               short=("Qué tienes", "Instala", "Tu proyecto", "Qué necesitas", "Ábrelo"),
               titles=("Mira qué tienes", "Instala lo que te falta", "Di cuál es tu proyecto", "Di qué necesitas", "Abre tu proyecto"),
               account="En tu cuenta", computer="En tu ordenador, con Windows",
               have=dict(fabric=("Un área de trabajo de Fabric con capacidad", "Es donde se monta todo. La capacidad es la potencia con la que trabaja Fabric: la prueba gratuita la trae."), claude_plan=("Un plan de pago de Claude, o una cuenta de Claude Console", "Claude es un asistente de inteligencia artificial, de la empresa Anthropic. Vale el plan Pro; el gratuito no incluye Claude Code. Con Claude Console pagas lo que usas."),
                         git=("Git", "Claude Code lo usa para descargar esta guía."), python=("Python", "Ejecuta el programa de la guía. 3.10 o más nuevo."), claude=("Claude Code, el programa", "Instala esta guía. En el resultado sale como <code>claude</code>. La extensión no cuenta: solo pone el chat."), fab=("CLI de Fabric", "Crea las piezas en tu área de trabajo. En el resultado sale como <code>fab</code>."), guide=("Esta guía", "Además de leerse, se instala: es un añadido de Claude Code, y con él Claude sabe hacer estos pasos. Márcala solo si ya la instalaste en este ordenador.")),
               mark="Marca lo que ya tienes. Lo que no marques lo instalas en el paso siguiente.",
               inside="Todo se hace en <b>Visual Studio Code</b> (VS Code), un programa gratuito. Tus carpetas están a la izquierda, el chat con Claude en el centro y, abajo, un terminal para pegar lo que haya que instalar.",
               vscode=('<b>Visual Studio Code.</b> Si no lo tienes, <a href="https://code.visualstudio.com/">descárgalo</a>, instálalo y ábrelo. Si te sale en inglés, te ofrecerá ponerlo en español: di que sí. Si te pide iniciar sesión, elige <b>Continue without Signing In</b> (Continuar sin iniciar sesión): aquí no hace falta.',
                       '<b>El chat de Claude.</b> Es una extensión, un añadido de VS Code. A la izquierda, pulsa <b>Extensions</b> (Extensiones), que son cuatro cuadrados. Busca <b>Claude Code</b> y pulsa <b>Install</b> (Instalar) en la de Anthropic. También puedes <a href="vscode:extension/anthropic.claude-code">abrirla en VS Code desde aquí</a>. Si ya la tienes, abajo a la derecha pone <b>Claude Code</b>. Si te pregunta si confías en el editor «Anthropic», que es quien la publica, di que sí. El programa Claude Code es otra cosa, y va en el paso 2.',
                       "<b>El terminal.</b> Abre el menú <b>Terminal → New Terminal</b> (Nuevo terminal). Si no ves ese menú, está en los tres puntos de arriba."),
               line="Pega ahí esta línea y pulsa Intro:", found="Te dice qué programas tienes. Vuelve a esta página y marca aquí los que digan «lo tienes»:",
               missing="Te falta", nothing="Lo tienes todo. En el paso siguiente solo inicias sesión.",
               only="Aquí está solo lo que no has marcado.",
               account_steps=(("fabric", '<b>La prueba gratuita de Fabric.</b> Dura 60 días. <a href="https://learn.microsoft.com/es-es/fabric/fundamentals/fabric-trial">Así se empieza</a>, con una cuenta de trabajo o de estudios. ¿Solo tienes un correo personal? <a href="https://learn.microsoft.com/es-es/fabric/fundamentals/free-trial-account-personal-email">Empieza por aquí</a>. Si no te deja empezar la prueba, pregunta a quien lleva Fabric en tu empresa.'),
                              ("fabric", '<b>El área de trabajo.</b> En <a href="https://app.fabric.microsoft.com">app.fabric.microsoft.com</a>, pulsa <b>Workspaces</b> (Áreas de trabajo) y después <b>New workspace</b> (Nueva área de trabajo). Ponle un nombre y, en <b>Advanced</b> (Avanzado), elige el tipo <b>Fabric Trial</b> (Prueba de Fabric). Termina con <b>Apply</b> (Aplicar).'),
                              ("claude_plan", '<b>El plan de Claude.</b> Elige uno que incluya Claude Code, como el Pro, en <a href="https://claude.com/pricing">claude.com/pricing</a>.')),
               paste="Pega cada bloque en el terminal de VS Code con <b>Ctrl+V</b>, pulsa <b>Intro</b> y espera. Ha terminado cuando vuelve a salir la línea que empieza por <b>PS</b>. Si VS Code avisa de que pegas varias líneas, pulsa <b>Paste</b> (Pegar), no <b>Paste as one line</b>.",
               programs="Los programas", winget=("Si te pide aceptar unas condiciones, escribe <b>Y</b> y pulsa Intro.",
                                                 "Si Windows pide permiso en otra ventana, di que sí. Si pide la contraseña de un administrador, avisa a informática.",
                                                 "Cuando termine, cierra VS Code del todo y ábrelo otra vez: hasta entonces no encuentra lo que acabas de instalar. Abre otro terminal y sigue."),
               rest="La guía y tu inicio de sesión en Fabric", signin=("Al final te pregunta cómo entrar en Fabric: con las flechas, elige <b>Interactive with a web browser</b> y pulsa Intro.",
                                                                       "Sale una ventana para elegir tu cuenta: usa la cuenta con la que entras en Fabric. ¿No la ves? Mira detrás de VS Code.",
                                                                       "Si no sale un error, ya has entrado."),
               check='Para comprobarlo, pega otra vez la línea del <a href="#step-1">paso 1</a>: los cuatro tienen que decir «lo tienes».',
               tenant="¿Tu cuenta entra en el Fabric de más de una empresa?", tenant_how="Si es así, pega aquí la dirección URL de inquilino (tenant) de la que quieres: en Fabric, el <b>?</b> de arriba, <b>Acerca de</b>. Si no, déjalo vacío.",
               lead="Si algo no lo sabes todavía, déjalo vacío: te lo pregunta Claude. Lo que escribes aquí no sale de tu navegador, y se borra al cerrar esta pestaña.",
               project="¿Cómo se llama?", project_how="Cada pieza toma su nombre de él.", project_like="Ventas café", workspace="¿En qué área de trabajo va?", workspace_how="Su nombre, o la dirección de su página.", workspace_like="Pruebas",
               data=("<b>¿Son datos del trabajo?</b> Pide permiso a tu empresa. Claude ve los nombres de tus columnas y los recuentos, no tus filas.",
                     "<b>¿Un fichero?</b> Hasta 100 MB cada uno.",
                     "<b>¿Una base de datos en un servidor de tu empresa?</b> Hace falta una puerta de enlace (gateway): pregunta a informática."),
               needs="Cuatro preguntas, y ninguna es de tecnología: esa sale de tus respuestas. Si vas a usar el ejemplo, puedes dejarlas como están.",
               map="Este es el mapa de tu proyecto: todavía no hay nada creado. Pulsa una pieza para ver por qué está, cómo funciona y qué te deja. Si algo no te cuadra, vuelve atrás y cambia la respuesta.",
               open=("<b>Tu carpeta.</b> En VS Code, abre el menú <b>File → Open Folder</b> (Archivo → Abrir carpeta). La ventana sale en tu carpeta de usuario: pulsa <b>Nueva carpeta</b>, llámala <code>proyectos-fabric</code> y pulsa <b>Seleccionar carpeta</b>. Si VS Code te pregunta si confías en los autores de los archivos, pulsa <b>Yes, I trust the authors</b> (Sí, confío en los autores): la acabas de crear tú.",
                     "<b>El chat.</b> Abajo a la derecha, pulsa <b>Claude Code</b>. La primera vez te pregunta cómo entrar: <b>Claude.ai Subscription</b> si tienes un plan de pago, o <b>Anthropic Console</b>. Se abre el navegador: acepta, y vuelve a VS Code. Después te pregunta si confías en la carpeta: pulsa <b>Trust folder</b>. Si a la derecha se abre el chat de Copilot, ciérralo: no es ese.",
                     "<b>Tu comando.</b> Pega en el chat este comando, que lleva tus respuestas, y pulsa Intro:"),
               slash="Lo que empieza por <code>/</code> va en el chat. Lo demás, en el terminal.", allow="Si te pide permiso para ejecutar el programa de la guía, dáselo para toda la sesión.",
               then="A partir de ahí, Claude sigue contigo. Mira si falta algo y te pregunta solo esto:", yes="Después te enseña el plan, con cada nombre. No se crea nada hasta que dices que sí. Tu proyecto sale a la izquierda, en una carpeta nueva.",
               another="<b>Otro día</b>, abre VS Code: vuelven solas tu carpeta y tu conversación. No pegues otra vez el comando. Si no sale tu carpeta, <b>File → Open Recent</b> (Archivo → Abrir reciente). Si el chat sale vacío, pulsa <b>Session history</b>, el reloj de arriba, y elige la última conversación."),
}
FIRST = {**route.DEFAULT, "from": route.ORIGIN["default"], "project": "no", "workspace": "no"}  # before they answer anything
COMMANDS = {  # what installs each thing: the ones of the guide. What can ask something goes last in its block, so that it does not take the next line as the answer
    "fab": "pip install ms-fabric-cli", "guide": "claude plugin marketplace add LargoLujan/fabric-starter\nclaude plugin install fabric-starter@fabric-starter",
}
# In one line, because winget can ask to accept its terms the first time. Claude Code too: on a clean Windows, its own installer does not add its folder to the PATH, and claude is not found
WINGET = {"claude": "Anthropic.ClaudeCode", "git": "Git.Git", "python": "Python.Python.3.12"}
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

    def field(name):
        return f'<label class="field"><b>{t[name]}</b><span>{t[name + "_how"]}</span><input type="text" name="{name}" autocomplete="off" spellcheck="false"' + (f' placeholder="{t[name + "_like"]}"' if name + "_like" in t else ' placeholder="https://app.fabric.microsoft.com/home?ctid=..."') + "></label>"

    def pieces(later):
        return "".join(
            f'<li {rule(piece.get("when", {}))}><details><summary><b>{say(piece[lang]["name"])}</b><span>{say(piece[lang]["tech"])}</span></summary><dl>'
            + "".join(f'<div><dt>{words[part]}</dt><dd>{say(piece[lang][part])}</dd></div>' for part in ("need", "why", "how", "result")) + "</dl></details></li>"
            for piece in route.ROUTE["pieces"] if ("guide" in piece) == later)

    def rules(name):
        return "".join(f'<li {rule(one["when"])}>{say(one[lang])}</li>' for one in route.ROUTE[name])

    programs = "".join(f'<span data-need="{name}"> {program}</span>' for name, program in WINGET.items())
    rest = "".join(f'<span data-need="{name}">{say(one)}\n</span>' for name, one in COMMANDS.items())
    def notes(texts):
        return f'<ul class="notes">{"".join(f"<li>{one}</li>" for one in texts)}</ul>'

    command = f"/fabric-starter:new-project lang={lang} from={FIRST['from']} " + " ".join(f"{name}={value}" for name, value in route.DEFAULT.items())
    none = "" if route.later(route.DEFAULT) else " hidden"
    steps = [
        f'''<p>{t["mark"]}</p>
<fieldset><legend>{t["account"]}</legend>{tick("fabric")}{tick("claude_plan")}</fieldset>
<h3>{t["computer"]}</h3><p>{t["inside"]}</p>{picture}
{notes(t["vscode"])}
<p>{t["line"]}</p><pre><code>{say(line)}</code></pre><p>{t["found"]}</p>
<fieldset class="near">{tick("claude")}{tick("git")}{tick("python")}{tick("fab")}{tick("guide")}</fieldset>
<p class="missing" aria-live="polite" data-missing="{t["missing"]}" data-nothing="{t["nothing"]}"></p>''',
        f'''<p>{t["only"]}</p>
<ul class="notes" data-need="fabric claude_plan">{"".join(f'<li data-need="{name}">{one}</li>' for name, one in t["account_steps"])}</ul>
<p>{t["paste"]}</p>
<div data-need="claude git python"><h3>{t["programs"]}</h3><pre><code>winget install{programs}</code></pre>{notes(t["winget"])}</div>
<h3>{t["rest"]}</h3>{field("tenant")}
<pre><code>{rest}<span data-have="guide" hidden>{say(UPDATE)}\n</span><span id="login">fab auth login</span></code></pre>{notes(t["signin"])}
<p>{t["check"]}</p>''',
        f'''<p>{t["lead"]}</p><div class="fields">{field("project")}{field("workspace")}</div>{question("from", route.ORIGIN, lang)}{notes(t["data"])}''',
        f'''<p>{t["needs"]}</p>{"".join(question(name, asked, lang) for name, asked in route.QUESTIONS.items())}''',
        f'''<p>{t["map"]}</p>
<div class="map"><h3>{words["first"]}</h3><ol>{pieces(False)}</ol><div{none}><h3>{words["later"]}</h3><ol>{pieces(True)}</ol></div><ul class="notes">{rules("notes")}</ul></div>
<ol class="open">{"".join(f"<li><p>{one}</p></li>" for one in t["open"][:2])}
<li><p>{t["open"][2]}</p><pre class="long"><code id="command">{command}</code></pre><p>{t["slash"]}</p><p>{t["allow"]}</p></li></ol>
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
