"""Draw the pictures of the README, in English and in Spanish: python images/draw.py"""
import pathlib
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
        "cover": ("STEP BY STEP", "YOUR FIRST PROJECT", "IN MICROSOFT FABRIC", "From a source to a Power BI report", "> With Claude Code, for people starting with Fabric", ["Bronze", "Silver", "Gold", "Model", "Report", "Pipeline"]),
        "chat_label": "A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.",
        "chat": [("claude", ["Where is the data?"]),
                 ("buttons", ["A file", "A connection", "A Fabric table", "The example"]),
                 ("you", ["The example"]),
                 ("claude", ["PLAN: Coffee, in your workspace", "1. Bronze: coffee_data, bronze.sales", "2. Silver: coffee_2_silver ...", "Is it right, or other names?"]),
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
        for name, draw in (("flow", flow), ("connection", connection), ("conversation", conversation), ("cover", cover)):
            (HERE / f"{name}-{lang}.svg").write_text(draw(words), encoding="utf-8", newline="\n")
    print("done:", ", ".join(sorted(path.name for path in HERE.glob("*.svg"))))
