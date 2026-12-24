"""Draw the pictures of the README, in English and in Spanish: python images/draw.py"""
import pathlib
import re
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).parent
INK, MUTED, LINE, NIGHT, PANEL = "#e9eef8", "#b8c3dc", "#4a5f96", "#0b1020", "#141c33"
GREEN, YELLOW, BLUE = "#3ddc97", "#ffcc4d", "#7cb8ff"
STYLE = ('<style>text{font:600 19px "Segoe UI",system-ui,sans-serif;fill:#e9eef8}'
         '.big{font-size:26px;font-weight:700}.small{font-size:16px;fill:#b8c3dc}.on{fill:#1b1300}.dark{fill:#06281a}</style>')

TEXT = {
    "en": {
        "flow_label": "Claude asks a few questions and shows a plan. Then it builds bronze, silver, gold, the semantic model, the report and the pipeline, one step at a time: you say yes to each one, and each one shows its check.",
        "source": ("Your data", ["a file, a web address", "a database, an API", "a table in Fabric", "or the example"]),
        "steps": [("Bronze", "as it came", "371 = 371 rows"), ("Silver", "clean, with types", "371 - 7 = 364"),
                  ("Gold", "lakehouse, warehouse", "18,751.9 = silver"), ("Model", "names for the totals", "18,751.9 = gold"),
                  ("Report", "one page, its charts", None), ("Pipeline", "all again, one button", None)],
        "gold_more": "or SQL database",
        "yes": "yes",
        "you": ("You", ["say yes to each step", "and check it"]),
        "conn_label": "Connections step by step: Claude looks for yours, asks Fabric what the type needs, creates it if it has no password or gives you the steps if it does, and you choose the tables.",
        "conn": [("1", "Yours first", ["It looks for the", "connections you have"]),
                 ("2", "What it needs", ["Fabric says it, for", "each of 344 types"]),
                 ("3", "Create it", ["No password: Claude.", "With one: you, in Fabric."]),
                 ("4", "Choose", ["It shows the tables", "behind it"])],
        "never": "Passwords never go in the chat",
        "live_label": "Three ways. One: files in a folder, a Spark notebook and the tables of the lakehouse. Two: an application, an Eventstream that leaves the events in bronze, and the Spark notebook. Three: an application, an Eventstream and an Eventhouse, which cleans and adds up by itself.",
        "live": [[("Files", ["in a folder"]), ("Notebook", ["Spark: takes what is", "new and switches off"]), ("Lakehouse", ["bronze, silver, gold"])],
                 [("Application", ["sends each event"]), ("Eventstream", ["leaves it in bronze,", "without code"]), ("Notebook", ["Spark: cleans it", "and adds it up"]), ("Lakehouse", ["silver, gold"])],
                 [("Application", ["sends each event"]), ("Eventstream", ["leaves it in", "the database"]), ("Eventhouse", ["KQL: cleans it and", "adds it up by itself"])]],
        "window_label": "A timeline from 9:00 to 9:20. The newest event is from 9:16. Minus ten minutes, the watermark is at 9:06, and the window from 9:00 to 9:05 is closed. A sale from 9:03 arrives: it is saved in silver, and gold does not add it up.",
        "vscode_label": "A drawing of the VS Code window, with four places. One: your folders, on the left. Two: the chat with Claude, in the middle. Three: the terminal, at the bottom, only to install. Four: the Claude Code button, at the bottom right, which opens the chat.",
        "vscode": {"menus": ["File", "Edit", "Selection", "View", "Go", "Run", "Terminal", "Help"], "places": ["Your folders", "The chat with Claude", "The terminal", "Open the chat"], "only": "only to install",
                   "tree": ["fabric-projects", "Coffee sales"], "command": ["/fabric-starter:new-project", 'lang=en project="Coffee sales" …'], "answer": ["This is the plan, with every name.", "Do you want to change any?"]},
        "window": {"closed": "closed", "open": "open", "late": "A sale from 9:03 arrives now", "mark": "watermark 9:06", "newest": "newest event 9:16", "wait": "10 minutes of waiting", "end": ["silver keeps it", "gold does not add it up"]},
        "cover": ("STEP BY STEP", "YOUR FIRST PROJECT", "IN MICROSOFT FABRIC", "From a source to a Power BI report", "> With Claude Code, for people starting with Fabric", ["Bronze", "Silver", "Gold", "Model", "Report", "Pipeline"]),
        "chat_label": "A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.",
        "chat": [("claude", ["Where is the data?"]),
                 ("buttons", ["A file", "A connection", "A Fabric table", "The example"]),
                 ("you", ["The example"]),
                 ("claude", ["PLAN: Coffee, in your workspace", "1. Bronze: coffee_data, bronze.sales", "2. Silver: coffee_2_silver ...", "Do you want to change any?"]),
                 ("you", ["Yes, go on with bronze"]),
                 ("claude", ["sales: 371 rows in the source,", "371 in bronze. Match: yes", "Next: silver. Shall I go on?"])],
    },
    "es": {
        "flow_label": "Claude hace unas pocas preguntas y enseña un plan. Después monta bronze, silver, gold, el modelo semántico, el informe y el pipeline, paso a paso: dices que sí a cada uno, y cada uno enseña su comprobación.",
        "source": ("Tus datos", ["un fichero, una web", "una base, una API", "una tabla de Fabric", "o el ejemplo"]),
        "steps": [("Bronze", "tal como llegan", "371 = 371 filas"), ("Silver", "limpios, con tipos", "371 - 7 = 364"),
                  ("Gold", "lakehouse, warehouse", "18.751,9 = silver"), ("Modelo", "nombres de totales", "18.751,9 = gold"),
                  ("Informe", "una página, gráficos", None), ("Pipeline", "todo otra vez, un botón", None)],
        "gold_more": "o base de datos SQL",
        "yes": "sí",
        "you": ("Tú", ["dices sí a cada paso", "y miras sus números"]),
        "conn_label": "Las conexiones, paso a paso: Claude busca las tuyas, pregunta a Fabric qué pide el tipo, la crea si no lleva contraseña o te da los pasos si la lleva, y eliges las tablas.",
        "conn": [("1", "Las tuyas", ["Busca las conexiones", "que ya tienes"]),
                 ("2", "Qué pide", ["Lo dice Fabric, para", "cada uno de 344 tipos"]),
                 ("3", "Crearla", ["Sin contraseña: Claude.", "Con ella: tú, en Fabric."]),
                 ("4", "Elegir", ["Enseña las tablas", "que hay detrás"])],
        "never": "Las contraseñas nunca van al chat",
        "live_label": "Tres caminos. Uno: ficheros en una carpeta, un cuaderno de Spark y las tablas del lakehouse. Dos: una aplicación, un Eventstream que deja los eventos en bronze y el cuaderno de Spark. Tres: una aplicación, un Eventstream y un Eventhouse, que limpia y suma él solo.",
        "live": [[("Ficheros", ["en una carpeta"]), ("Cuaderno", ["Spark: recoge lo", "nuevo y se apaga"]), ("Lakehouse", ["bronze, silver, gold"])],
                 [("Aplicación", ["envía cada evento"]), ("Eventstream", ["lo deja en bronze,", "sin código"]), ("Cuaderno", ["Spark: lo limpia", "y lo suma"]), ("Lakehouse", ["silver, gold"])],
                 [("Aplicación", ["envía cada evento"]), ("Eventstream", ["lo deja en", "la base de datos"]), ("Eventhouse", ["KQL: lo limpia y", "lo suma él solo"])]],
        "window_label": "Una línea de tiempo de 9:00 a 9:20. El evento más nuevo es de las 9:16. Menos diez minutos, la marca de agua está en las 9:06, y el tramo de 9:00 a 9:05 está cerrado. Llega una venta de las 9:03: se guarda en silver, y gold no la suma.",
        "vscode_label": "Un dibujo de la ventana de VS Code, con cuatro sitios. Uno: tus carpetas, a la izquierda. Dos: el chat con Claude, en el centro. Tres: el terminal, abajo, solo para instalar. Cuatro: el botón Claude Code, abajo a la derecha, que abre el chat.",
        "vscode": {"menus": ["Archivo", "Editar", "Selección", "Ver", "Ir a", "Ejecutar", "Terminal", "Ayuda"], "places": ["Tus carpetas", "El chat con Claude", "El terminal", "Abre el chat"], "only": "solo para instalar",
                   "tree": ["proyectos-fabric", "Ventas café"], "command": ["/fabric-starter:new-project", 'lang=es project="Ventas café" …'], "answer": ["Este es el plan, con cada nombre.", "¿Está bien, o quieres otros?"]},
        "window": {"closed": "cerrado", "open": "abierto", "late": "Llega ahora una venta de las 9:03", "mark": "marca de agua 9:06", "newest": "evento más nuevo 9:16", "wait": "10 minutos de espera", "end": ["silver la guarda", "gold no la suma"]},
        "cover": ("PASO A PASO", "TU PRIMER PROYECTO", "EN MICROSOFT FABRIC", "De un origen a un informe de Power BI", "> Con Claude Code, para quien empieza con Fabric", ["Bronze", "Silver", "Gold", "Modelo", "Informe", "Pipeline"]),
        "chat_label": "Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.",
        "chat": [("claude", ["¿Dónde están los datos?"]),
                 ("buttons", ["Un fichero", "Una conexión", "Una tabla de Fabric", "El ejemplo"]),
                 ("you", ["El ejemplo"]),
                 ("claude", ["PLAN: Cafetería, en tu área de trabajo", "1. Bronze: cafeteria_data, bronze.ventas", "2. Silver: cafeteria_2_silver ...", "¿Está bien, o quieres otros nombres?"]),
                 ("you", ["Sí, adelante con bronze"]),
                 ("claude", ["ventas: 371 filas en el origen,", "371 en bronze. Coinciden", "Siguiente: silver. ¿Sigo?"])],
    },
}
SIGNS = {  # the small signs of the window of VS Code, one square for each #
    "code": ["..#...#..", ".#.....#.", "#.......#", ".#.....#.", "..#...#.."],
    "star": ["#..#..#", ".#.#.#.", "..###..", "#######", "..###..", ".#.#.#.", "#..#..#"],
    "files": ["..#####", "..#...#", "###...#", "#.#...#", "#.#####", "#...#..", "#####.."],
    "search": [".###...", "#...#..", "#...#..", "#...#..", ".####..", "....##.", ".....##"],
    "squares": ["###.###", "###.###", "###.###", ".......", "###.###", "###.###", "###.###"],
    "folder": ["###....", "#######", "#.....#", "#.....#", "#######"],
    "sheet": ["####.", "#..##", "#...#", "#...#", "#####"],
    "send": ["...#...", "..###..", ".#####.", "...#...", "...#...", "...#..."],
    "less": [".....", ".....", "#####"], "more": ["#####", "#...#", "#...#", "#...#", "#####"], "close": ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
}


def text(x, y, words, kind=""):
    return f'<text x="{x}" y="{y}"{f" class={chr(34)}{kind}{chr(34)}" if kind else ""}>{escape(words)}</text>'


def frame(x, y, w, h, border, fill=PANEL):
    """A box with the corners cut in steps, like a pixel drawing."""
    def path(a, b, c, d, step):
        return (f'M{a + step} {b}H{a + c - step}V{b + step}H{a + c}V{b + d - step}H{a + c - step}V{b + d}'
                f'H{a + step}V{b + d - step}H{a}V{b + step}H{a + step}Z')
    return f'<path d="{path(x, y, w, h, 5)}" fill="{border}"/><path d="{path(x + 3, y + 3, w - 6, h - 6, 5)}" fill="{fill}"/>'


def arrow_right(x, y, length, colour=MUTED):
    head = "".join(f'<rect x="{x + length + 5 * column}" y="{y - 10 + 5 * row}" width="5" height="5" fill="{colour}"/>'
                   for column, rows in enumerate([range(5), range(1, 4), range(2, 3)]) for row in rows)
    return f'<rect x="{x}" y="{y - 2}" width="{length}" height="4" fill="{colour}"/>' + head


def arrow_down(x, y, length, colour=MUTED):
    head = "".join(f'<rect x="{x - 10 + 5 * column}" y="{y + length + 5 * row}" width="5" height="5" fill="{colour}"/>'
                   for row, columns in enumerate([range(5), range(1, 4), range(2, 3)]) for column in columns)
    return f'<rect x="{x - 2}" y="{y}" width="4" height="{length}" fill="{colour}"/>' + head


def tick(x, y, colour=GREEN):
    """A check mark of seven squares."""
    return "".join(f'<rect x="{x + 4 * a}" y="{y + 4 * b}" width="4" height="4" fill="{colour}"/>' for a, b in [(0, 2), (1, 3), (2, 4), (3, 3), (4, 2), (5, 1), (6, 0)])


def chip(x, y, words, colour=YELLOW):
    width = 12 + 10 * len(words)
    return f'<rect x="{x - width / 2}" y="{y - 13}" width="{width}" height="24" fill="{colour}"/>' + f'<text x="{x}" y="{y + 5}" class="on" text-anchor="middle" style="font-size:16px">{escape(words)}</text>'


def bars(x, y):
    """The small charts inside the report box."""
    heights = [18, 30, 24, 38, 28, 44, 34]
    return "".join(f'<rect x="{x + 14 * n}" y="{y - h}" width="10" height="{h}" fill="{[GREEN, YELLOW, BLUE][n % 3]}"/>' for n, h in enumerate(heights)) + f'<rect x="{x - 4}" y="{y}" width="104" height="3" fill="{LINE}"/>'


def svg(width, height, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
            f'{STYLE}<rect width="{width}" height="{height}" fill="{NIGHT}"/>{body}</svg>\n')


def flow(t):
    parts, w, h = [], 214, 150
    columns = [24, 296, 568, 840]
    name, lines = t["source"]
    parts += [frame(columns[0], 24, w, h, GREEN), text(columns[0] + 18, 62, name, "big")]
    parts += [text(columns[0] + 18, 92 + 22 * n, line, "small") for n, line in enumerate(lines)]
    places = [(columns[1], 24), (columns[2], 24), (columns[3], 24), (columns[0], 254), (columns[1], 254), (columns[2], 254)]
    for (title, what, check), (x, y) in zip(t["steps"], places):
        parts += [frame(x, y, w, h, BLUE if title in ("Gold",) else LINE), text(x + 18, y + 38, title, "big"), text(x + 18, y + 66, what, "small")]
        if title == "Gold":
            parts.append(text(x + 18, y + 88, t["gold_more"], "small"))
        if check:
            parts += [tick(x + 18, y + 112), text(x + 54, y + 128, check)]
        elif title in ("Report", "Informe"):
            parts.append(bars(x + 22, y + 134))
        else:
            parts += [f'<rect x="{x + 18 + 34 * n}" y="{y + 108}" width="26" height="26" fill="{[GREEN, BLUE, YELLOW, GREEN, BLUE][n]}"/>' for n in range(5)]
    for x in columns[:3]:
        parts += [arrow_right(x + w + 6, 99, 36), chip(x + w + 30, 72, t["yes"])]
    gold_x = columns[3] + w / 2
    parts += [f'<rect x="{gold_x - 2}" y="176" width="4" height="40" fill="{MUTED}"/>', f'<rect x="{columns[0] + w / 2 - 2}" y="214" width="{gold_x - columns[0] - w / 2 + 4}" height="4" fill="{MUTED}"/>',
              arrow_down(columns[0] + w / 2, 214, 22), chip(gold_x - 120, 214, t["yes"])]
    for x in columns[:2]:
        parts += [arrow_right(x + w + 6, 329, 36), chip(x + w + 30, 302, t["yes"])]
    name, lines = t["you"]
    parts += [frame(columns[3], 254, w, h, YELLOW, "#2a2410"), text(columns[3] + 18, 298, name, "big")]
    parts += [text(columns[3] + 18, 330 + 24 * n, line) for n, line in enumerate(lines)]
    return svg(1078, 428, t["flow_label"], "".join(parts))


def connection(t):
    parts, w = [], 236
    for n, (number, title, lines) in enumerate(t["conn"]):
        x = 24 + n * (w + 36)
        parts += [frame(x, 24, w, 160, GREEN if n == 2 else LINE), f'<rect x="{x + 18}" y="44" width="34" height="34" fill="{GREEN}"/>',
                  text(x + 35, 69, number, "big dark") .replace("<text", '<text text-anchor="middle"'), text(x + 66, 70, title, "big")]
        parts += [text(x + 18, 120 + 26 * k, line) for k, line in enumerate(lines)]
        if n < 3:
            parts.append(arrow_right(x + w + 4, 104, 16))
    lock = "".join(f'<rect x="{30 + 6 * a}" y="{214 + 6 * b}" width="6" height="6" fill="{YELLOW}"/>' for a, b in
                   [(1, 0), (2, 0), (3, 0), (0, 1), (4, 1), (0, 2), (4, 2)] + [(a, b) for a in range(5) for b in range(3, 7) if (a, b) != (2, 4)])
    parts += [lock, text(76, 240, t["never"])]
    return svg(1100, 270, t["conn_label"], "".join(parts))


def live(t):
    """The three ways in of the live data, one in each row."""
    parts, w, h = [], 226, 118
    for row, boxes in enumerate(t["live"]):
        y = 24 + row * (h + 24)
        parts += [f'<rect x="24" y="{y + 42}" width="34" height="34" fill="{GREEN}"/>', text(41, y + 67, str(row + 1), "big dark").replace("<text", '<text text-anchor="middle"')]
        for n, (title, lines) in enumerate(boxes):
            x = 80 + n * (w + 40)
            parts += [frame(x, y, w, h, BLUE if n == len(boxes) - 1 else LINE), text(x + 18, y + 38, title, "big")]
            parts += [text(x + 18, y + 68 + 25 * k, line) for k, line in enumerate(lines)]
            if n < len(boxes) - 1:
                parts.append(arrow_right(x + w + 4, y + h / 2, 18))
    return svg(1128, 24 + 3 * (h + 24), t["live_label"], "".join(parts))


def window(t):
    """The windows of the example, from 9:00 to 9:20, and the sale that comes when its window is closed."""
    words, start, minute, top = t["window"], 60, 48, 150
    at = lambda minutes: start + minutes * minute
    parts = []
    for n in range(4):
        closed = n == 0
        parts += [frame(at(5 * n) + 3, top, 5 * minute - 6, 84, LINE if closed else GREEN, NIGHT if closed else PANEL),
                  text(at(5 * n) + 5 * minute / 2, top + (66 if closed else 50), words["closed" if closed else "open"], "small" if closed else "").replace("<text", '<text text-anchor="middle"')]
    parts += [text(at(5 * n), top + 112, f"9:{5 * n:02}", "small").replace("<text", '<text text-anchor="middle"') for n in range(5)]
    parts += [f'<rect x="{at(3) - 7}" y="{top + 18}" width="14" height="14" fill="{YELLOW}"/>', arrow_down(at(3), 62, 74, YELLOW), text(start, 48, words["late"])]
    parts += [f'<rect x="{at(6) - 2}" y="{top - 22}" width="4" height="150" fill="{BLUE}"/>', f'<rect x="{at(16) - 2}" y="{top - 22}" width="4" height="150" fill="{BLUE}"/>',
              text(at(6), top - 34, words["mark"]).replace("<text", '<text text-anchor="middle"'), text(at(16), top - 34, words["newest"]).replace("<text", '<text text-anchor="middle"'),
              f'<rect x="{at(6)}" y="{top + 126}" width="{10 * minute}" height="4" fill="{BLUE}"/>', text(at(11), top + 154, words["wait"], "small").replace("<text", '<text text-anchor="middle"')]
    keeps, not_added = words["end"]
    parts += [tick(start, top + 172), text(start + 38, top + 188, keeps), f'<rect x="{start + 4}" y="{top + 214}" width="20" height="4" fill="{YELLOW}"/>', text(start + 38, top + 222, not_added)]
    return svg(1080, top + 248, t["window_label"], "".join(parts))


def sign(name, x, y, size, colour):
    rows = "".join(f"M{x + size * run.start()} {y + size * row}h{size * len(run[0])}v{size}h-{size * len(run[0])}z" for row, line in enumerate(SIGNS[name]) for run in re.finditer("#+", line))
    return f'<path d="{rows}" fill="{colour}"/>'


def vscode(t):
    """The window of VS Code, with the four places that the guide names. It is a drawing: a star for Claude and two brackets for VS Code, and not their logos."""
    words = t["vscode"]
    box = lambda x, y, w, h, fill: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'

    def place(number, x, y, more=""):
        name = text(x + 50, y + 30, words["places"][number - 1], "name")
        return (box(x, y, 38, 38, GREEN) + text(x + 19, y + 30, str(number), "name dark").replace("<text", '<text text-anchor="middle"')
                + (name.replace("</text>", f'<tspan class="soft" dx="14">{escape(more)}</tspan></text>') if more else name))

    parts = ['<style>text{font-size:24px}.name{font-size:32px;font-weight:700}.menu{font-size:20px}.soft{font-size:24px;font-weight:600;fill:#b8c3dc}.mono{font-family:Consolas,"Courier New",monospace;font-size:21px}</style>',
             frame(8, 8, 844, 561, LINE, NIGHT)]
    # The bar at the top and the one at the bottom keep the cut corners of the window
    parts += [box(16, 11, 828, 48, PANEL), box(11, 16, 838, 43, PANEL), box(11, 59, 56, 451, PANEL), box(11, 510, 838, 51, PANEL), box(16, 510, 828, 56, PANEL)]
    parts += [box(11, 59, 838, 3, LINE), box(67, 59, 3, 451, LINE), box(334, 59, 3, 451, LINE), box(337, 400, 512, 3, LINE), box(11, 507, 838, 3, LINE)]
    menus = "".join(f'<tspan fill="{INK if name == "Terminal" else MUTED}" dx="{16 if n else 0}">{name}</tspan>' for n, name in enumerate(words["menus"]))
    parts += [sign("code", 26, 25, 4, BLUE), f'<text x="82" y="42" class="menu">{menus}</text>'] + [sign(name, 760 + 30 * n, 27, 3, MUTED) for n, name in enumerate(("less", "more", "close"))]
    parts += [box(11, 74, 4, 44, BLUE)] + [sign(name, 25, 82 + 58 * n, 4, MUTED if n else INK) for n, name in enumerate(("files", "search", "squares"))]
    parts.append(place(1, 84, 76))
    for n, (level, kind, name) in enumerate([(0, "folder", words["tree"][0]), (1, "folder", words["tree"][1]), (2, "folder", "fabric"), (2, "sheet", "plan.json")]):
        parts += [sign(kind, 84 + 24 * level, 141 + 42 * n, 4, YELLOW if kind == "folder" else BLUE), text(122 + 24 * level, 160 + 42 * n, name)]
    parts += [box(337, 62, 512, 42, PANEL), box(337, 62, 226, 42, NIGHT), box(337, 62, 226, 4, YELLOW), sign("star", 351, 74, 3, YELLOW), text(382, 93, "Claude Code"), sign("close", 540, 79, 2, MUTED)]
    parts += [place(2, 353, 118), frame(400, 170, 433, 80, LINE)] + [text(418, 203 + 28 * n, line, "mono") for n, line in enumerate(words["command"])]
    parts += [sign("star", 353, 268, 4, YELLOW)] + [text(395, 287 + 31 * n, line) for n, line in enumerate(words["answer"])]
    parts += [frame(353, 334, 480, 52, LINE), text(373, 368, "Ask Claude", "soft"), box(787, 343, 34, 34, YELLOW), sign("send", 794, 351, 3, "#1b1300")]
    parts += [place(3, 353, 416, words["only"]), text(353, 490, ">", "soft mono"), text(376, 490, "winget install Git.Git", "mono")]
    parts += [place(4, 284, 519), arrow_right(576, 538, 24), frame(628, 516, 208, 44, YELLOW, "#2a2410"), sign("star", 644, 528, 3, YELLOW), text(676, 546, "Claude Code")]
    return svg(860, 577, t["vscode_label"], "".join(parts))


def conversation(t):
    parts, y = [], 24
    for who, lines in t["chat"]:
        if who == "buttons":
            x = 60
            for n, words in enumerate(lines):
                width = 24 + 10.5 * len(words)
                parts += [frame(x, y, width, 40, GREEN if n == 3 else LINE), text(x + 12, y + 27, words, "" if n == 3 else "small")]
                x += width + 12
            y += 58
            continue
        height = 22 + 28 * len(lines)
        x, width = (60, 600) if who == "claude" else (420, 360)
        parts.append(frame(x, y, width, height, LINE if who == "claude" else YELLOW, PANEL if who == "claude" else "#2a2410"))
        parts += [text(x + 18, y + 34 + 28 * n, line) for n, line in enumerate(lines)]
        if who == "claude":
            parts.append(f'<rect x="24" y="{y + 6}" width="24" height="24" fill="{GREEN}"/>')
            if lines[-1].endswith(("yes", "Coinciden")) or "Match" in " ".join(lines) or "Coinciden" in " ".join(lines):
                parts.append(tick(x + width - 48, y + 20))
        y += height + 16
    return svg(804, y + 8, t["chat_label"], "".join(parts))


def cover(t):
    """The picture for social networks and for the card on the author's website, with the night scene of his website.
    It is turned into site/public/art/cover-<lang>.png by hand, with a browser: see site/README.md."""
    label, one, two, line, more, steps = t["cover"]
    art = "../site/public/art"
    parts = [f'<style>@font-face{{font-family:Pixel;src:url(../site/public/fonts/pixel.ttf)}}.px{{font-family:Pixel,"Courier New",monospace;letter-spacing:3px}}'
             f'.title{{font-size:54px;fill:#e9eef8}}.label{{font-size:22px;fill:{GREEN}}}.shadow{{fill:#000;fill-opacity:.5}}.mono{{font:20px Consolas,monospace;fill:{GREEN}}}image{{image-rendering:pixelated}}</style>',
             f'<image href="{art}/scene.webp" x="0" y="-22" width="1200" height="675" preserveAspectRatio="none"/>', f'<rect width="1200" height="630" fill="{NIGHT}" fill-opacity=".62"/>',
             text(64, 118, label, "px label")]
    for y, words in ((190, one), (256, two)):
        parts += [text(68, y + 4, words, "px title shadow"), text(64, y, words, "px title")]
    parts += [text(64, 318, line).replace("<text", '<text style="font-size:28px;font-weight:700"'), text(64, 358, more, "mono"),
              f'<svg x="64" y="400" width="186" height="186" viewBox="0 0 142 142"><image href="{art}/desk.webp" width="1136" height="142"/></svg>']
    for n, name in enumerate(steps):
        y = 64 + n * 86
        parts += [frame(820, y, 316, 62, BLUE if n == 2 else LINE), text(842, y + 40, name, "big"), tick(1082, y + 22)]
        if n < 5:
            parts.append(arrow_down(978, y + 64, 6))
    return svg(1200, 630, f"{one} {two}. {line}", "".join(parts))


if __name__ == "__main__":
    for lang, words in TEXT.items():
        for name, draw in (("flow", flow), ("connection", connection), ("live", live), ("window", window), ("vscode", vscode), ("conversation", conversation), ("cover", cover)):
            (HERE / f"{name}-{lang}.svg").write_text(draw(words), encoding="utf-8", newline="\n")
    print("done:", ", ".join(sorted(path.name for path in HERE.glob("*.svg"))))
