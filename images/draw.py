"""Draw the pictures of the README, in English and in Spanish: python images/draw.py"""
import collections
import concurrent.futures
import csv
import pathlib
import re
import sys
import tempfile
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "skills/new-project/scripts"))
import build  # noqa: E402
import focus  # noqa: E402
import focus_drawing  # noqa: E402  the page of each approach, as the guide draws it for each person
import focus_plan  # noqa: E402
import pages as several  # noqa: E402  the words of the report with several pages
import paper  # noqa: E402
import practice  # noqa: E402
import rdl  # noqa: E402  the words and the colors of the report to print are the ones of its file
import sources  # noqa: E402
import style as looks  # noqa: E402  the report in each style is drawn here as the guide draws it for each person
INK, MUTED, LINE, NIGHT, PANEL = "#e9eef8", "#b8c3dc", "#4a5f96", "#0b1020", "#141c33"
GREEN, YELLOW, BLUE, ROSE = "#3ddc97", "#ffcc4d", "#7cb8ff", "#ff8fa3"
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
                   "tree": ["fabric-projects", "Coffee sales"], "command": ["/fabric-starter:new-project", 'lang=en project="Coffee sales" …'], "answer": ["This is the plan, with every name.", "Is this OK, or do you want others?"]},
        "window": {"closed": "closed", "open": "open", "late": "A sale from 9:03 arrives now", "mark": ("watermark", "9:06"), "newest": ("newest event", "9:16"), "wait": "10 minutes", "end": ["silver keeps it", "gold does not add it up"]},
        "cover": ("STEP BY STEP", "YOUR FIRST PROJECT", "IN MICROSOFT FABRIC", "From a source to a Power BI report", "> With Claude Code, for people starting with Fabric", ["Bronze", "Silver", "Gold", "Model", "Report", "Pipeline"]),
        "styles_label": "The report of the café in the twelve styles of the guide, two in each row: Corporate blue, Navy and gold, Forest green, Burgundy, Graphite and orange, Turquoise, Violet, Earth, One color, High contrast, Night and Clean. All of them have the same numbers: Sales, 19,004.1. Night is the only dark one, and Clean is white, with the colors of Microsoft.",
        "colors": [("Main color", "the band at the top, the line and the bars", [(580, 21), (450, 255)]), ("Accent color", "a thin line: it points at what matters", [(166, 62)]), ("Background and font", "light or dark, with one of eight fonts", [(580, 330)])],
        "focus_label": "The report of the café with the approach In-store sales, in the style Earth. At the top, two big numbers: Sales, 19,004, and Average daily sales, 207. Below, what is sold on each day of the week, the best sellers, and the sales of each month. A button says How to read it.",
        "four_label": "Four of the ten pages, in small: Workplace safety, Online sales, Finance and Students. Each one has other charts, in another order.",
        "approach_label": "The page of the approach {name}, with practice data.",
        "colors_label": "The report of the café in the style Earth, with three numbers. One, the main color, brown: the band at the top, the line and the bars. Two, the accent color, orange: a thin line next to each total. Three, the background and the font.",
        "star": (("ticket", "Sales", "{} rows: one for each sale", ("Product id", "Date"), "and its three totals"), ("label", "Products", "{} rows: one for each", ("Product id",), "product and category"), ("calendar", "Calendar", "{} rows: one a day", ("Date",), "month and year")),
        "star_label": "The three tables of the model. At the top, Sales, with one row for each sale: 370. It is joined to two more. Products, with 4 rows, by the product id. And Calendar, with 365 rows, by the date. In each line there is an asterisk on the side of Sales, and a 1 on the other side.",
        "summary": [("The latest month", "beside the same days of the month before", [(177, 93)]), ("Point at a bar", "and see how it has gone, month by month", [(277, 547)]), ("Choose a category", "and everything else follows it", [(578, 547)]), ("Go to another page", "the detail, and the profile of each product", [(345, 25)])],
        "summary_label": "The first page of the new report, with four numbers. One, a card for each total: Sales, 263.20 in the latest month, and 244.30 one month before. Two, the bars of the products: the croissant is first. Three, the bars of the categories: food is first. Four, the buttons that go to the other pages.",
        "paper_label": "The sheet of the café, for paper. At the top, the name of the project, what it has and its dates. Below, a table with the sales, the units and the sales lines of each product, in two parts: Drinks, 8,154.90, and Food, 10,849.20. At the end, the total of everything: 19,004.10. At the bottom, the day when it was made and the page number.",
        "report": (("Sales", "Units", "Sales lines"), ("Sales by day", "By product", "By category")),
        "report_label": "The report of the café. At the top, three numbers: Sales, 18,751.9; Units, 8,806; Sales lines, 364. Below, a line with the sales of each day. And two bar charts: by product, with the croissant first, and by category, with food first.",
        "screens": {  # what to click in a window, in order: its title, what it says for who cannot see it, and its rows
            "extension": ("VS Code", "The extensions of VS Code, in three steps. One: Extensions, the four squares on the left. Two: search for Claude Code. Three: Install, on the one by Anthropic.",
                          [(1, "sign", "squares", "Extensions", "the four squares, on the left"), (2, "field", "search", "Claude Code"), (3, "card", "star", "Claude Code", "Anthropic", "Install")]),
            "folder": ("VS Code", "Your folder, in three steps. One: the menu File, Open Folder. Two: New folder, and its name, fabric-projects. Three: Select Folder.",
                       [(1, "menu", "File", "Open Folder..."), (2, "new", "New folder", "fabric-projects"), (3, "main", "Select Folder")]),
            "create": ("Fabric", "A new connection, in five steps. One: the gear, Manage connections and gateways. Two: New, and Cloud. Three: its name, its type, the server and the database. Four: how you sign in, and the password. Five: Create.",
                       [(1, "sign", "gear", "The gear, at the top right", "Manage connections and gateways"), (2, "choice", "New", ("On-premises", "Cloud"), 1),
                        (3, "form", (("Connection name", "the one Claude gave you"), ("Connection type", "SQL Server"), ("Server", "server-cafe"), ("Database", "store"))),
                        (4, "form", (("Authentication method", "Basic"), ("Password", "* * * * * * * *"))), (5, "main", "Create")]),
            "email": ("Fabric", "The email that tells you about a failure, in two steps. One: Schedule, at the top of the pipeline. Two: Failure notifications, with who gets the email. It saves by itself.",
                      [(1, "sign", "clock", "Schedule", "at the top of the pipeline, in Home"), (2, "form", (("Failure notifications", "you, and someone else"),)), (0, "end", "It saves by itself", "as soon as you choose the person")]),
            # Stages 6 to 9. A name with a capital letter is in the portal, or in its documentation. The rest, in small letters, says what the thing is for:
            # the boxes of "share" and of SSO, and what goes in a field. The number of the card is only an example.
            "identity": ("Fabric", "The card of your workspace, in four steps. One: Workspace settings, inside your workspace. Two: Workspace identity. Three: the button with a plus sign, + Workspace identity. Four: copy its Application ID, a long number. The card has the same name as your workspace.",
                         [(1, "sign", "gear", "Workspace settings", "inside your workspace"), (2, "sign", "card", "Workspace identity"), (3, "main", "+ Workspace identity"), (4, "form", (("Application ID: copy it", "11112222-bbbb-3333-cccc-…"),)), (0, "end", "Its name is Tests", "the card is called the same as your workspace")]),
            "access": ("Fabric", "What the card can read, in six steps. One: Share, in your lakehouse. Two: the number of the card, and not its name, with no box checked. Three: Grant. Four: Manage OneLake security, and New. Five: a name for the role, Selected data with one table, gold.sales_summary, and the number of the card again. Six: Create.",
                       [(1, "menu", "Your lakehouse", "Share"), (2, "form", (("the number of the card, and not its name", "11112222-bbbb-3333-cccc-…"),)), (0, "empty", (("No box checked", "leave them all empty"),)), (3, "main", "Grant"), (4, "menu", "Manage OneLake security", "New"),
                        (5, "form", (("a name for the role, with no spaces", "ReportReader"), ("Selected data", "gold.sales_summary"), ("the number of the card again", "11112222-bbbb-3333-cccc-…"))), (6, "main", "Create")]),
            "role": ("Fabric", "Each person in their role, in four steps. One: the three dots of the model, and Security. Two: the role, such as Kitchen. Three: the group, and Add. Four: Save. Then, the same with each role.",
                     [(1, "dots", "The model", "Security"), (2, "chips", ("Kitchen", "Counter", "Accounting"), 0), (3, "card", "people", "Kitchen team", "a group, or an email", "Add"), (4, "main", "Save"), (0, "end", "The same with each role", "so that nobody is left without one")]),
            "model": ("Fabric", "The model uses the card, in eight steps. One: the three dots of the model, and Settings. Two: Gateway and cloud connections. Three: Maps to, and Create a connection. Four: a name, and Workspace identity as the authentication method. Five: the box of single sign-on, SSO, comes unchecked: leave it. Six: Create. Seven: in Maps to, choose the new connection. Eight: Apply.",
                      [(1, "dots", "The model", "Settings"), (2, "sign", "door", "Gateway and cloud connections"), (3, "menu", "Maps to", "Create a connection"), (4, "form", (("a name, the one that you like", "coffee_sales_card"), ("Authentication method", "Workspace identity"))),
                       (5, "empty", (("SSO", "it comes unchecked: leave it"),)), (6, "main", "Create"), (7, "menu", "Maps to", "coffee_sales_card"), (8, "main", "Apply")]),
            "share": ("Fabric", "Sharing the report, in six steps. One: Share, in the report. Two: Specific people, and not the whole organization. Three: the box to share it again comes checked: clear it. The one to build content comes unchecked: leave it. Four: Apply. Five: now, the group, or the emails. Six: Send, or Copy link.",
                      [(1, "menu", "The report", "Share"), (2, "pick", (("Specific people", "the ones that you choose"), ("People in your organization", "not this one: it is everybody")), 0), (3, "empty", (("Sharing it again", "it comes checked: clear it"), ("Building content", "it comes unchecked: leave it"))),
                       (4, "main", "Apply"), (5, "form", (("now, the group, or the emails", "Kitchen team"),)), (6, "sign", "send", "Send, or Copy link", "a group without an email gets nothing")]),
            "badge": ("Fabric", "The badge of the model, in five steps. One: the three dots of the model, and Settings. Two: Endorsement and discovery. Three: Promoted, which you can add yourself. Certified and Master data depend on an administrator. Four: the box Make discoverable gets checked by itself: clear it. Five: Apply. Then, the same in the report.",
                      [(1, "dots", "The model", "Settings"), (2, "sign", "stamp", "Endorsement and discovery"), (3, "pick", (("Promoted", "you can add this one yourself"), ("Certified", "it depends on an administrator"), ("Master data", "it depends on an administrator")), 0),
                       (4, "empty", (("Make discoverable", "it gets checked by itself: clear it"),)), (5, "main", "Apply"), (0, "end", "Then, the same in the report")]),
            "repository": ("GitHub", "A new repository on GitHub, in six steps. One: the plus sign, at the top right, and New repository. Two: its name, coffee-sales. Three: Private, and not Public. Four: no README, and nothing else, because it has to start empty. Five: Create repository. Six: copy the address of the page.",
                           [(1, "sign", "plus", "The plus sign, at the top right", "New repository"), (2, "form", (("its name", "coffee-sales"),)), (3, "pick", (("Public", "anyone can read it"), ("Private", "you, and the people that you invite")), 1),
                            (4, "empty", (("No README, and nothing else", "it has to start empty"),)), (5, "main", "Create repository"), (6, "form", (("the address of the page: copy it", "github.com/your-user/coffee-sales"),))]),
            "git": ("Fabric", "Your workspace and its repository, in eight steps. One: Workspace settings. Two: Git integration. Three: GitHub, and Add account. Four: a name, your token and the address of the repository. Five: Connect. Six: the branch, main, and the folder, workspace. Seven: Connect and sync. Eight: as the folder is new, Create and sync.",
                    [(1, "sign", "gear", "Workspace settings", "inside your workspace"), (2, "sign", "disk", "Git integration"), (3, "menu", "GitHub", "Add account"), (4, "form", (("Display name", "coffee-sales"), ("Personal access token", "* * * * * * * *"), ("Repository URL", "the address of your repository"))),
                     (5, "main", "Connect"), (6, "form", (("Branch", "main"), ("Folder", "workspace"))), (7, "main", "Connect and sync"), (8, "menu", "A new folder", "Create and sync")]),
            "workspace": ("Fabric", "A workspace for Production, in four steps. One: Workspaces, on the left, and New workspace. Two: its name, Production. Three: Advanced, with the same capacity as Tests. Four: Apply. Leave it empty: Claude puts the pieces in it.",
                          [(1, "sign", "boxes", "Workspaces", "on the left"), (0, "press", "New workspace"), (2, "form", (("its name", "Production"),)), (3, "form", (("Advanced", "the same capacity as Tests"),)), (4, "main", "Apply"), (0, "end", "Leave it empty", "Claude puts the pieces in it")]),
            "print": ("Fabric", "The questions of the sheet, and its PDF, in four steps. One: Parameters, at the top. Two: from November 1 to November 30, and only Drinks. Three: View report. Four: Export, and PDF. The total at the bottom says 2,895.30.",
                      [(1, "sign", "list", "Parameters", "at the top"), (2, "form", (("From", "11/1/2026"), ("To", "11/30/2026"), ("Category", "Drinks"))), (3, "main", "View report"), (4, "menu", "Export", "PDF"), (0, "end", "The total at the bottom", "2,895.30: November, only the drinks")]),
        },
        "chat_label": "A conversation: Claude asks where the data is, shows the plan with every name, builds bronze, shows that 371 rows came in and 371 arrived, and waits for a yes before silver.",
        "chat": [("claude", ["Where is the data?"]),
                 ("buttons", ["A file", "A connection", "A Fabric table", "The example"]),
                 ("you", ["The example"]),
                 ("claude", ["PLAN: Coffee sales, in Tests", "1. Bronze: coffee_sales_1_bronze", "2. Silver: coffee_sales_2_silver ...", "Is this OK, or do you want other names?"]),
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
        "window": {"closed": "cerrado", "open": "abierto", "late": "Llega ahora una venta de las 9:03", "mark": ("marca de agua", "9:06"), "newest": ("evento más nuevo", "9:16"), "wait": "10 minutos", "end": ["silver la guarda", "gold no la suma"]},
        "cover": ("PASO A PASO", "TU PRIMER PROYECTO", "EN MICROSOFT FABRIC", "De un origen a un informe de Power BI", "> Con Claude Code, para quien empieza con Fabric", ["Bronze", "Silver", "Gold", "Modelo", "Informe", "Pipeline"]),
        "styles_label": "El informe del café en los doce estilos de la guía, dos en cada fila: Azul corporativo, Marino y dorado, Verde bosque, Burdeos, Grafito y naranja, Turquesa, Violeta, Tierra, Un solo color, Alto contraste, Noche y Limpio. Todos llevan los mismos números: Ventas, 19.004,1. Noche es el único oscuro, y Limpio es blanco, con los colores de Microsoft.",
        "colors": [("Color principal", "la banda de arriba, la línea y las barras", [(580, 21), (450, 255)]), ("Color de acento", "una raya fina: señala lo importante", [(166, 62)]), ("Fondo y letra", "claro u oscuro, con una de ocho letras", [(580, 330)])],
        "focus_label": "El informe del café con el enfoque Ventas en tienda y el estilo Tierra. Arriba, dos números grandes: Ventas, 19.004, y Venta media por día, 207. Debajo, qué se vende cada día de la semana, lo que más se vende y las ventas de cada mes. Un botón dice Cómo se lee.",
        "four_label": "Cuatro de las diez páginas, en pequeño: Riesgos laborales, Venta por internet, Finanzas y Alumnado. Cada una lleva otros gráficos, en otro orden.",
        "approach_label": "La página del enfoque {name}, con datos inventados.",
        "colors_label": "El informe del café con el estilo Tierra, y tres números. Uno, el color principal, marrón: la banda de arriba, la línea y las barras. Dos, el color de acento, naranja: una raya fina al lado de cada total. Tres, el fondo y la letra.",
        "star": (("ticket", "Ventas", "{} filas: una por cada venta", ("Id producto", "Fecha"), "y sus tres totales"), ("label", "Productos", "{} filas: una por cada", ("Id producto",), "producto y categoría"), ("calendar", "Calendario", "{} filas: una por día", ("Fecha",), "mes y año")),
        "star_label": "Las tres tablas del modelo. Arriba, Ventas, con una fila por cada venta: 370. Se une a otras dos. Productos, con 4 filas, por el id del producto. Y Calendario, con 365 filas, por la fecha. En cada línea hay un asterisco en el lado de Ventas, y un 1 en el otro.",
        "summary": [("El último mes", "al lado de los mismos días del mes de antes", [(177, 93)]), ("Señala una barra", "y verás cómo le ha ido, mes a mes", [(277, 547)]), ("Elige una categoría", "y todo lo demás la sigue", [(578, 547)]), ("Ve a otra página", "el detalle, y la ficha de cada producto", [(345, 25)])],
        "summary_label": "La primera página del informe nuevo, con cuatro números. Uno, una tarjeta para cada total: Ventas, 263,20 en el último mes, y 244,30 un mes antes. Dos, las barras de los productos: el cruasán va el primero. Tres, las barras de las categorías: la comida va la primera. Cuatro, los botones que llevan a las otras páginas.",
        "paper_label": "La hoja del café, para el papel. Arriba, el nombre del proyecto, lo que lleva y sus fechas. Debajo, una tabla con las ventas, las unidades y las líneas de venta de cada producto, en dos partes: Bebida, 8.154,90, y Comida, 10.849,20. Al final, el total de todo: 19.004,10. Abajo, el día en que se hizo y el número de página.",
        "report": (("Ventas", "Unidades", "Líneas de venta"), ("Ventas por día", "Por producto", "Por categoría")),
        "report_label": "El informe del café. Arriba, tres números: Ventas, 18.751,9; Unidades, 8.806; Líneas de venta, 364. Debajo, una línea con las ventas de cada día. Y dos gráficos de barras: por producto, con el cruasán el primero, y por categoría, con la comida la primera.",
        "screens": {
            "extension": ("VS Code", "Las extensiones de VS Code, en tres pasos. Uno: Extensiones, los cuatro cuadrados de la izquierda. Dos: busca Claude Code. Tres: Instalar, en la de Anthropic.",
                          [(1, "sign", "squares", "Extensiones", "los cuatro cuadrados, a la izquierda"), (2, "field", "search", "Claude Code"), (3, "card", "star", "Claude Code", "Anthropic", "Instalar")]),
            "folder": ("VS Code", "Tu carpeta, en tres pasos. Uno: el menú Archivo, Abrir carpeta. Dos: Nueva carpeta, y su nombre, proyectos-fabric. Tres: Seleccionar carpeta.",
                       [(1, "menu", "Archivo", "Abrir carpeta..."), (2, "new", "Nueva carpeta", "proyectos-fabric"), (3, "main", "Seleccionar carpeta")]),
            "create": ("Fabric", "Una conexión nueva, en cinco pasos. Uno: el engranaje, Administrar conexiones y puertas de enlace. Dos: Nuevo, y Nube. Tres: su nombre, su tipo, el servidor y la base de datos. Cuatro: cómo entras, y la contraseña. Cinco: Crear.",
                       [(1, "sign", "gear", "El engranaje, arriba a la derecha", "Administrar conexiones", "y puertas de enlace"), (2, "choice", "Nuevo", ("Local", "Nube"), 1),
                        (3, "form", (("Nombre de la conexión", "el que te ha dado Claude"), ("Tipo de conexión", "SQL Server"), ("Servidor", "servidor-cafe"), ("Base de datos", "tienda"))),
                        (4, "form", (("Método de autenticación", "Básica"), ("Contraseña", "* * * * * * * *"))), (5, "main", "Crear")]),
            "email": ("Fabric", "El correo que te avisa de un fallo, en dos pasos. Uno: Programación, arriba en el pipeline. Dos: Notificaciones de error, con quién recibe el correo. Se guarda solo.",
                      [(1, "sign", "clock", "Programación", "arriba en el pipeline, en Inicio"), (2, "form", (("Notificaciones de error", "tú, y alguien más"),)), (0, "end", "Se guarda solo", "en cuanto eliges a la persona")]),
            # Las etapas 6 a 9. Cada botón, con su nombre en inglés, y debajo el español si la documentación lo da
            "identity": ("Fabric", "La tarjeta de tu área, en cuatro pasos. Uno: Configuración del área de trabajo, dentro de tu área. Dos: Identidad del área de trabajo. Tres: el botón con un más, + Identidad del área de trabajo. Cuatro: copia su Id. de aplicación, un número largo. La tarjeta se llama igual que tu área.",
                         [(1, "sign", "gear", "Workspace settings", "(Configuración del área de trabajo)", "dentro de tu área"), (2, "sign", "card", "Workspace identity", "(Identidad del área de trabajo)"), (3, "main", ("+ Workspace identity", "+ Identidad del área de trabajo")), (4, "form", (("Application ID (Id. de aplicación): cópialo", "11112222-bbbb-3333-cccc-…"),)), (0, "end", "Se llama Pruebas", "la tarjeta se llama igual que tu área")]),
            "access": ("Fabric", "Lo que puede leer la tarjeta, en seis pasos. Uno: Compartir, en tu lakehouse. Dos: el número de la tarjeta, y no su nombre, sin marcar ninguna casilla. Tres: Conceder. Cuatro: Administrar la seguridad de OneLake, y + Nuevo. Cinco: un nombre para el rol, Datos seleccionados con una sola tabla, gold.ventas_resumen, y otra vez el número de la tarjeta. Seis: Crear.",
                       [(1, "menu", "Tu lakehouse", ("Share", "Compartir")), (2, "form", (("el número de la tarjeta, y no su nombre", "11112222-bbbb-3333-cccc-…"),)), (0, "empty", (("Ninguna casilla", "déjalas todas sin marcar"),)), (3, "main", ("Grant", "Conceder")),
                        (4, "sign", "key", "Manage OneLake security", "(Administrar la seguridad de OneLake)"), (0, "press", ("New", "+ Nuevo")),
                        (5, "form", (("un nombre para el rol, sin espacios", "LecturaInforme"), ("Selected data (Datos seleccionados)", "gold.ventas_resumen"), ("otra vez el número de la tarjeta", "11112222-bbbb-3333-cccc-…"))), (6, "main", ("Create", "Crear"))]),
            "role": ("Fabric", "Cada persona en su rol, en cuatro pasos. Uno: los tres puntos del modelo, y Seguridad. Dos: el rol, como Cocina. Tres: el grupo, y Agregar. Cuatro: Guardar. Después, lo mismo con cada rol.",
                     [(1, "dots", "El modelo", ("Security", "Seguridad")), (2, "chips", ("Cocina", "Barra", "Gestoría"), 0), (3, "card", "people", "Equipo de cocina", "un grupo, o un correo", ("Add", "Agregar")), (4, "main", ("Save", "Guardar")), (0, "end", "Lo mismo con cada rol", "que no se quede nadie sin el suyo")]),
            "model": ("Fabric", "El modelo usa la tarjeta, en ocho pasos. Uno: los tres puntos del modelo, y Configuración. Dos: Conexiones de puerta de enlace y nube. Tres: Asignación, y Crear una conexión. Cuatro: un nombre, y la Identidad del área de trabajo como método de autenticación. Cinco: la casilla del inicio de sesión único, SSO, viene sin marcar: déjala así. Seis: Crear. Siete: en Asignación, elige la conexión nueva. Ocho: Aplicar.",
                      [(1, "dots", "El modelo", ("Settings", "Configuración")), (2, "sign", "door", "Gateway and cloud connections", "(Conexiones de puerta de enlace y nube)"), (3, "menu", ("Maps to", "Asignación"), ("Create a connection", "Crear una conexión")), (4, "form", (("un nombre, el que quieras", "ventas_cafe_tarjeta"), ("Authentication method (Método de autenticación)", "Workspace identity"))),
                       (5, "empty", (("SSO", "viene sin marcar: déjala así"),)), (6, "main", ("Create", "Crear")), (7, "menu", ("Maps to", "Asignación"), "ventas_cafe_tarjeta"), (8, "main", ("Apply", "Aplicar"))]),
            "share": ("Fabric", "Compartir el informe, en seis pasos. Uno: Compartir, en el informe. Dos: Personas específicas, y no toda la organización. Tres: la casilla de volver a compartirlo viene marcada: quítala. La de crear contenido viene sin marcar: déjala así. Cuatro: Aplicar. Cinco: ahora sí, el grupo, o los correos. Seis: Enviar, o Copiar vínculo.",
                      [(1, "menu", "El informe", ("Share", "Compartir")), (2, "pick", (("Specific people", "(Personas específicas)"), ("People in your organization", "(Personas de la organización): esta no")), 0), (3, "empty", (("Volver a compartirlo", "viene marcada: quítala"), ("Crear contenido", "viene sin marcar: déjala así"))),
                       (4, "main", ("Apply", "Aplicar")), (5, "form", (("ahora sí: el grupo, o los correos", "Equipo de cocina"),)), (6, "sign", "send", "Send, o Copy link", "(Enviar, o Copiar vínculo)", "a un grupo sin correo no le llega nada")]),
            "badge": ("Fabric", "El sello del modelo, en cinco pasos. Uno: los tres puntos del modelo, y Configuración. Dos: Aprobación y detección. Tres: Promocionada, que la puedes poner tú. Certificado y Datos maestros dependen de un administrador. Cuatro: la casilla Active la visibilidad se marca sola: quítala. Cinco: Aplicar. Después, lo mismo en el informe.",
                      [(1, "dots", "El modelo", ("Settings", "Configuración")), (2, "sign", "stamp", "Endorsement and discovery", "(Aprobación y detección)"), (3, "pick", (("Promoted (Promocionada)", "este lo puedes poner tú"), ("Certified (Certificado)", "depende de un administrador"), ("Master data (Datos maestros)", "depende de un administrador")), 0),
                       (4, "empty", (("Make discoverable", "(Active la visibilidad) se marca sola: quítala"),)), (5, "main", ("Apply", "Aplicar")), (0, "end", "Después, lo mismo en el informe")]),
            "repository": ("GitHub", "Un repositorio nuevo en GitHub, en seis pasos. Uno: el más, arriba a la derecha, y New repository. Dos: su nombre, ventas-cafe. Tres: Private, y no Public. Cuatro: sin README ni nada más, porque tiene que nacer vacío. Cinco: Create repository. Seis: copia la dirección de la página.",
                           [(1, "sign", "plus", "El más, arriba a la derecha", "New repository"), (2, "form", (("su nombre", "ventas-cafe"),)), (3, "pick", (("Public", "cualquiera puede leerlo"), ("Private", "tú, y las personas que invites")), 1),
                            (4, "empty", (("Sin README, ni nada más", "tiene que nacer vacío"),)), (5, "main", "Create repository"), (6, "form", (("la dirección de la página: cópiala", "github.com/tu-usuario/ventas-cafe"),))]),
            "git": ("Fabric", "Tu área y su repositorio, en ocho pasos. Uno: Configuración del área de trabajo. Dos: Integración con Git. Tres: GitHub, y Agregar cuenta. Cuatro: un nombre, tu token y la dirección del repositorio. Cinco: Connect. Seis: la rama, main, y la carpeta, workspace. Siete: Conectar y sincronizar. Ocho: como la carpeta es nueva, Create and sync.",
                    [(1, "sign", "gear", "Workspace settings", "(Configuración del área de trabajo)"), (2, "sign", "disk", "Git integration", "(Integración con Git)"), (3, "menu", "GitHub", ("Add account", "Agregar cuenta")), (4, "form", (("Display name (Nombre para mostrar)", "ventas-cafe"), ("Personal access token (Token de acceso personal)", "* * * * * * * *"), ("Repository URL (URL del repositorio)", "la dirección de tu repositorio"))),
                     (5, "main", "Connect"), (6, "form", (("Branch (Rama)", "main"), ("Folder (Carpeta)", "workspace"))), (7, "main", ("Connect and sync", "Conectar y sincronizar")), (8, "menu", "Carpeta nueva", "Create and sync")]),
            "workspace": ("Fabric", "Un área para Producción, en cuatro pasos. Uno: Áreas de trabajo, a la izquierda, y Nueva área de trabajo. Dos: su nombre, Producción. Tres: Avanzado, con la misma capacidad que Pruebas. Cuatro: Aplicar. Déjala vacía: las piezas las pone Claude.",
                          [(1, "sign", "boxes", "Workspaces", "(Áreas de trabajo), a la izquierda"), (0, "press", ("New workspace", "Nueva área de trabajo")), (2, "form", (("su nombre", "Producción"),)), (3, "form", (("Advanced (Avanzado)", "la misma capacidad que Pruebas"),)), (4, "main", ("Apply", "Aplicar")), (0, "end", "Déjala vacía", "las piezas las pone Claude")]),
            "print": ("Fabric", "Las preguntas de la hoja, y su PDF, en cuatro pasos. Uno: Parámetros, arriba. Dos: del 1 al 30 de noviembre, y solo Bebida. Tres: Ver informe. Cuatro: Exportar, y PDF. El total de abajo dice 2.895,30.",
                      [(1, "sign", "list", "Parameters", "(Parámetros), arriba"), (2, "form", (("Desde", "01/11/2026"), ("Hasta", "30/11/2026"), ("Categoría", "Bebida"))), (3, "main", ("View report", "Ver informe")), (4, "menu", ("Export", "Exportar"), "PDF"),
                       (0, "end", "El total de abajo", "2.895,30: noviembre, solo la bebida")]),
        },
        "chat_label": "Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.",
        "chat": [("claude", ["¿Dónde están los datos?"]),
                 ("buttons", ["Un fichero", "Una conexión", "Una tabla de Fabric", "El ejemplo"]),
                 ("you", ["El ejemplo"]),
                 ("claude", ["PLAN: Ventas café, en Pruebas", "1. Bronze: ventas_cafe_1_bronze", "2. Silver: ventas_cafe_2_silver ...", "¿Está bien, o quieres otros nombres?"]),
                 ("you", ["Sí, adelante con bronze"]),
                 ("claude", ["ventas: 371 filas en el origen,", "371 en bronze. Coinciden", "Siguiente: silver. ¿Sigo?"])],
    },
}
SIGNS = {  # the small signs, one square for each #. First, the ones of the new words, which the web uses
    "fridge": [".########.", "#........#", "#.#......#", "#.#......#", "#........#", "##########", "#........#", "#.#......#", "#.#......#", "#........#", ".########."],
    "recipe": ["##########", "#.#......#", "#.#.####.#", "#.#......#", "#.#.####.#", "#.#......#", "#.#.###..#", "#.#......#", "##########"],
    "list": ["###.......", "###.######", "###.......", "..........", "###.......", "###.######", "###.......", "..........", "###.......", "###.######", "###......."],
    "formula": ["#...#.......", ".#.#..#####.", "..#.........", ".#.#..#####.", "#...#......."],
    "bag": ["...####...", "..#....#..", "..#....#..", "##########", "#........#", "#.#....#.#", "#........#", "#........#", "#........#", "##########"],
    "drop": ["....#....", "...###...", "...###...", "..#####..", ".#######.", ".##.####.", ".##.####.", ".###..##.", "..#####.."],
    "plate": [".....##.....", "...######...", "..##.#####..", ".##.#######.", ".##########.", "............", "############", ".##########."],
    "pot": ["..#...#...#.", ".#...#...#..", "............", "############", ".##########.", "############", "############", ".##########.", "..########.."],
    "code": ["..#...#..", ".#.....#.", "#.......#", ".#.....#.", "..#...#.."],
    "star": ["#..#..#", ".#.#.#.", "..###..", "#######", "..###..", ".#.#.#.", "#..#..#"],
    # who sees what: the mailboxes of a building, the card of an employee, some rows and not others, a column that is not there, the doorman, a group
    "mailboxes": ["###########", "#....#....#", "#.##.#.##.#", "#....#....#", "###########", "#....######", "#.##.##..##", "#....######", "###########"],
    "card": ["....##....", "....##....", "##########", "#........#", "#...##...#", "#...##...#", "#..####..#", "#..####..#", "#........#", "#.######.#", "##########"],
    "rows": ["###########", "#.........#", "#.#######.#", "#.........#", "#.#.#.#.#.#", "#.........#", "#.#######.#", "#.........#", "###########"],
    "columns": ["###########", "#.........#", "#.##.#.##.#", "#.##...##.#", "#.##.#.##.#", "#.##...##.#", "#.##.#.##.#", "#.........#", "###########"],
    "doorman": ["..#####..", ".#######.", "..#...#..", "..#...#..", "...###...", ".........", ".#######.", "####.####", "#########", "####.####"],
    "people": [".###...###.", ".###...###.", ".###...###.", "...........", ".###...###.", "#####.#####", "#####.#####", "#####.#####"],
    "robot": [".....#.....", ".#########.", ".#.......#.", ".#.##.##.#.", "##.##.##.##", "##.......##", ".#.#####.#.", ".#.......#.", ".#########."],
    # order and trust: a stamp, a notice and not a lock, where each thing comes from, who it reaches, and a list to look things up in
    "stamp": ["...####...", "..######..", "..######..", "...####...", "....##....", "...####...", ".########.", "##########", "..........", "##########"],
    "notice": [".....##.....", "...##..##...", ".##......##.", "############", "#..........#", "#.########.#", "#..........#", "#.#####....#", "#..........#", "############"],
    "lineage": ["###........", "#######....", "###...#....", "......#.###", "......#####", "......#.###", "###...#....", "#######....", "###........"],
    "impact": ["........###", "....#######", "....#...###", "###.#......", "#####......", "###.#......", "....#...###", "....#######", "........###"],
    "catalog": ["#########...", "............", "####..###...", ".....#...#..", "###..#...#..", ".....#...#..", "####..####..", "..........#.", "#######....#"],
    # versions: a saved game, one of them, all of them in order, the box where they are, a safe that is not at home, a draft, and the draft that joins the good one
    "disk": ["#########.", "#.#...#.##", "#.#...#..#", "#.#####..#", "#........#", "#.######.#", "#.#....#.#", "#.#....#.#", "#.#....#.#", "##########"],
    "version": ["...#####...", "...#...#...", "####...####", "...#...#...", "...#####..."],
    "history": ["###.......", "###.######", "###.......", ".#........", "###.......", "###.######", "###.......", ".#........", "###.......", "###.######", "###......."],
    "archive": ["##########", "##########", ".#......#.", ".#.####.#.", ".#......#.", ".#......#.", ".#......#.", ".########."],
    "safe": ["##########", "#........#", "#..####..#", "#.#....#.#", "#.#.##.#.#", "#.#....#.#", "#..####..#", "#........#", "##########", ".##....##."],
    "branch": ["###....###", "#.#....#.#", "###....###", ".#......#.", ".#......#.", ".#.....##.", ".#######..", ".#........", "###.......", "#.#.......", "###......."],
    "merge": ["###...#....", "#.#..##....", "###.#####..", ".#...##..#.", ".#....#..#.", ".#.......#.", ".#.......#.", ".#.......#.", "###.....###", "#.#.....#.#", "###.....###"],
    "clash": ["..#.....#..", "..##...##..", "#####.#####", "..##...##..", "..#.....#.."],
    # tests and production: a pan to try a recipe, the hat of the cook who serves, the two kitchens, the lift between them, and the ingredients of each one
    "pan": ["..#...#.....", ".#...#......", "............", "############", "########....", ".######.....", "..####......"],
    "hat": ["...######...", ".###....###.", "#..........#", "#..........#", "##..#..#..##", ".#..#..#..#.", ".#..#..#..#.", ".##########.", ".#........#.", ".##########."],
    "kitchens": ["####....####", "#..#....#..#", "#..#.#..#..#", "#..#.##.#..#", "#..#.#..#..#", "#..#....#..#", "####....####"],
    "lift": ["########....", "#..##..#..#.", "#..##..#.###", "#.####.#..#.", "#.#..#.#..#.", "#.#..#.#..#.", "#.####.#..#.", "#......#..#.", "#......#....", "########...."],
    "jars": [".###...###.", "...........", "#####.#####", "#...#.#...#", "#...#.#####", "#...#.#####", "#####.#####", "#####.#####", "#####.#####"],
    # the style: a can of paint, and the same circle on dark and on light
    "paint": [".##########.", "############", ".####.###.#.", ".####.###.#.", ".####..#..#.", ".#.#......#.", ".#........#.", ".#........#.", ".##########."],
    "contrast": ["..#####..", ".####..#.", "#####...#", "#####...#", "#####...#", "#####...#", "#####...#", ".####..#.", "..#####.."],
    # and the ones of the windows
    "files": ["..#####", "..#...#", "###...#", "#.#...#", "#.#####", "#...#..", "#####.."],
    "search": [".###...", "#...#..", "#...#..", "#...#..", ".####..", "....##.", ".....##"],
    "squares": ["###.###", "###.###", "###.###", ".......", "###.###", "###.###", "###.###"],
    "folder": ["###....", "#######", "#.....#", "#.....#", "#######"],
    "sheet": ["####.", "#..##", "#...#", "#...#", "#####"],
    "send": ["...#...", "..###..", ".#####.", "...#...", "...#...", "...#..."],
    "gear": ["....#....", ".#.###.#.", "..#####..", ".##...##.", "###...###", ".##...##.", "..#####..", ".#.###.#.", "....#...."],
    "clock": ["..#####..", ".#.....#.", "#...#...#", "#...#...#", "#...###.#", "#.......#", "#.......#", ".#.....#.", "..#####.."],
    "server": ["##########", "#.##.....#", "##########", "..........", "##########", "#.##.....#", "##########", "..........", "##########", "#.##.....#", "##########"],
    "database": ["..######..", ".#......#.", "##......##", "#.######.#", "#........#", "##......##", "#.######.#", "#........#", "##......##", "..######.."],
    "key": [".###........", "#...#.......", "#...########", "#...#..#..#.", ".###...#..#."],
    "less-twice": ["######....", "#....#....", "#..#######", "#..#.....#", "####.###.#", "...#.....#", "...#.###.#", "...#.....#", "...#######"],
    "door": ["##########", "#........#", "#.######.#", "#.#....#.#", "#.#....#.#", "#.#....#.#", "#.#..#.#.#", "#.#....#.#", "#.#....#.#", "###....###"],
    "boxes": ["...####...", "...#..#...", "...####...", "..........", "####..####", "#..#..#..#", "#..#..#..#", "####..####"],
    "record": ["..#####..", ".#.....#.", "#..###..#", "#.#####.#", "#.#####.#", "#.#####.#", "#..###..#", ".#.....#.", "..#####.."],
    "books": ["##.....##.", "##.###.##.", "##.###.##.", "##.###.##.", "##.###.##.", "##.###.##.", "##.###.##.", "##########"],
    "shop": [".########.", "#.##..##.#", "#.##..##.#", "##########", ".#......#.", ".#.##.#.#.", ".#.##.#.#.", ".#....#.#.", ".########."],
    "diary": ["##########", "##.......#", "##.#####.#", "##.......#", "##.#####.#", "##.......#", "##.###...#", "##.......#", "##########"],
    "phone": [".######.", ".#....#.", ".#.##.#.", ".#....#.", ".#.##.#.", ".#....#.", ".#.##.#.", ".#....#.", ".######.", ".##..##.", ".######."],
    "house": ["....##....", "...####...", "..######..", ".########.", "##########", ".#......#.", ".#.##...#.", ".#.##.#.#.", ".#.##...#.", ".########."],
    "ticket": ["########", "#......#", "#.####.#", "#......#", "#.####.#", "#......#", "#.##...#", "#......#", "#.#..#.#", "##.##.##"],
    "label": ["......######", ".....#.....#", "....#...##.#", "...#....##.#", "..#........#", ".#........#.", "#........#..", ".#......#...", "..#....#....", "...#..#.....", "....##......"],
    "hanger": [".....##.....", "....#..#....", ".......#....", "......#.....", ".....##.....", "....#..#....", "..##....##..", ".#........#.", "############"],
    "till": ["..######....", "..#....#....", "..######....", "....##......", ".##########.", ".#.##.##.##.", ".##########.", ".#.##.##.##.", ".##########.", "############", "############"],
    "calendar": ["..#......#..", "############", "############", "#..........#", "#.##.##.##.#", "#..........#", "#.##.##.##.#", "#..........#", "#.##.##....#", "############"],
    "tray": [".....##.....", "...######...", "..########..", ".##########.", ".##########.", "............", "############", ".....##.....", "....####...."],
    "pages": ["...#######.", "...#.....##", "...#.###..#", ".###......#", ".#.#.####.#", ".#.#......#", ".#.#.####.#", ".#.#......#", ".#.########", ".#......#..", ".########.."],
    "belt": ["..###..###..", "..#.#..#.#..", "..###..###..", "############", "#.#.#.#.#.##", "############", "..##....##.."],
    "bus": [".##########.", "#..........#", "#.##.##.##.#", "#.##.##.##.#", "#..........#", "############", "############", "..##....##.."],
    "mailbox": [".#######.", "#.......#", "#.#####.#", "#.......#", "#########", "....#....", "....#....", "....#...."],
    "paper": ["##########", "#........#", "#.######.#", "#........#", "#.###.##.#", "#.###....#", "#.###.##.#", "#........#", "##########"],
    "tv": ["..#....#..", "...#..#...", "##########", "#........#", "#........#", "#........#", "#........#", "##########", "..##..##.."],
    "bell": ["....##....", "...####...", ".########.", ".########.", "##########", "##########", "..........", "##########"],
    "score": ["############", "#..........#", "#.##....#..#", "#..#.#.##..#", "#.##....#..#", "#.#..#..#..#", "#.##...###.#", "#..........#", "############"],
    "bolt": ["....###", "...###.", "..###..", ".######", "...###.", "..###..", ".###...", ".##....", "#......"],
    "bookmark": ["#######", "#.....#", "#.....#", "#.....#", "#.....#", "#..#..#", "#.#.#.#", "##...##"],
    "bin": ["...####...", "##########", "..........", ".########.", ".#.#..#.#.", ".#.#..#.#.", ".#.#..#.#.", ".#.#..#.#.", ".########."],
    "front": ["############", "#..........#", "#.###.####.#", "#.###......#", "#.###.####.#", "#..........#", "#.####.###.#", "#......###.#", "#.####.###.#", "#..........#", "############"],
    "dress": ["..##..##..", "..######..", "...####...", "...####...", "..######..", "..######..", ".########.", ".########.", "##########"],
    "thermometer": ["..##..", ".#..#.", ".#..#.", ".#.##.", ".#..#.", ".####.", ".####.", "######", "######", "######", ".####."], "gauge": ["...######...", ".##......##.", "#........#.#", "#.......#..#", "#......#...#", "#.....##...#", "############"],
    "shirt": [".##....##.", "####..####", "##########", "##.####.##", "...####...", "...####...", "...####..."],
    "less": [".....", ".....", "#####"], "more": ["#####", "#...#", "#...#", "#...#", "#####"], "close": ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "plus": ["...###...", "...###...", "...###...", "#########", "#########", "#########", "...###...", "...###...", "...###..."],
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


def svg(width, height, label, body, style=STYLE):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
            f'{style}<rect width="{width}" height="{height}" fill="{NIGHT}"/>{body}</svg>\n')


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
    """The windows of the example, from 9:00 to 9:20, and the sale that comes when its window is closed. Narrow, with big letters, to read it on a phone too."""
    words, minute, top = t["window"], 28, 118
    at = lambda minutes: 40 + minutes * minute
    middle = lambda x, y, said, kind="": text(x, y, said, kind).replace("<text", '<text text-anchor="middle"')
    bar = lambda x, y, w, h, fill: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
    parts = ['<style>text{font-size:25px}.strong{font-weight:700}.soft{font-size:22px;fill:#b8c3dc}</style>', text(40, 44, words["late"], "strong"), arrow_down(at(3), 58, 40, YELLOW)]
    for n in range(4):
        parts += [frame(at(5 * n) + 2, top, 5 * minute - 4, 84, LINE if n == 0 else GREEN, NIGHT if n == 0 else PANEL), middle(at(5 * n) + 5 * minute / 2, top + (70 if n == 0 else 51), words["open" if n else "closed"], "soft" if n == 0 else "")]
    parts += [bar(at(3) - 8, top + 18, 16, 16, YELLOW)] + [middle(at(5 * n), top + 114, f"9:{5 * n:02}", "soft") for n in range(5)]
    parts += [bar(at(minutes) - 2, top + 62, 4, 136, BLUE) for minutes in (6, 16)] + [bar(at(6), top + 194, 10 * minute, 4, BLUE), middle(at(11), top + 184, words["wait"])]
    for minutes, said in ((6, words["mark"]), (16, words["newest"])):
        parts += [middle(at(minutes), top + 230, said[0], "soft"), middle(at(minutes), top + 262, said[1], "strong")]
    parts += [tick(40, top + 300), text(80, top + 318, words["end"][0]), bar(44, top + 346, 20, 5, YELLOW), text(80, top + 357, words["end"][1])]
    return svg(640, top + 386, t["window_label"], "".join(parts))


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


def screen(t, name):
    """What to click in a window, with a number for each thing. It is a drawing, with the words of that window, and not a picture of it.
    A button is its name, or a pair: its name in English, and the one in the other language, which goes below. The portal can be in either."""
    title, label, rows = t["screens"][name]
    box = lambda x, y, w, h, fill: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
    names = lambda words: (words[0], f"({words[1]})") if isinstance(words, tuple) else (words,)
    wide = lambda words: max(14 * len(names(words)[0]), 12 * len(names(words)[-1])) + 44
    high = lambda words: 22 + 30 * len(names(words))
    colour, icon = {"Fabric": (GREEN, ""), "VS Code": (BLUE, "code"), "GitHub": (ROSE, "archive")}[title]
    x, y, parts = 88, 88, []

    def button(x, y, words, main):
        first, *second = names(words)
        return (frame(x, y, wide(words), high(words), YELLOW if main else LINE, YELLOW if main else PANEL) + text(x + 22, y + 35, first, "strong on" if main else "strong")
                + "".join(text(x + 22, y + 64, one, "on" if main else "soft") for one in second))

    for number, kind, *words in rows:
        if number:
            parts.append(box(26, y + 5, 42, 42, GREEN) + text(47, y + 37, str(number), "number dark").replace("<text", '<text text-anchor="middle"'))
        if kind == "sign":
            parts += [sign(words[0], x, y + 6, 4, colour), text(x + 54, y + 24, words[1], "strong")] + [text(x + 54, y + 54 + 28 * n, line, "soft") for n, line in enumerate(words[2:])]
            y += 60 + 28 * len(words[2:])
        elif kind == "field":
            parts += [frame(x, y, 528, 54, LINE, NIGHT), sign(words[0], x + 18, y + 15, 4, MUTED), text(x + 60, y + 36, words[1])]
            y += 78
        elif kind == "card":
            size = 6 if len(SIGNS[words[0]][0]) < 10 else 4
            parts += [frame(x, y, 528, 94, YELLOW), sign(words[0], x + 22, y + 26, size, YELLOW), text(x + 86, y + 42, words[1], "strong"), text(x + 86, y + 72, words[2], "soft"), button(x + 510 - wide(words[3]), y + 47 - high(words[3]) // 2, words[3], True)]
            y += 118
        elif kind in ("menu", "dots"):  # something, the three dots that it has, and what they open
            first, *second = names(words[0])
            at = x + wide(words[0]) - 30
            parts += [text(x, y + 35, first, "strong")] + [text(x, y + 64, one, "soft") for one in second]
            if kind == "dots":
                parts += [frame(at, y, 52, 52, LINE)] + [box(at + 13 + 10 * n, y + 23, 6, 6, INK) for n in range(3)]
                at += 60
            parts += [arrow_right(at, y + 26, 22), button(at + 52, y, words[1], False)]
            y += 26 + max(map(high, words[:2]))
        elif kind == "new":
            parts += [button(x, y, words[0], False), sign("folder", x + 20, y + 76, 5, YELLOW), text(x + 70, y + 98, words[1], "strong")]
            y += 132
        elif kind == "choice":
            parts += [button(x, y, words[0], False), arrow_right(x + wide(words[0]) + 8, y + 26, 22)]
            at = x + wide(words[0]) + 56
            for n, one in enumerate(words[1]):
                parts.append(button(at, y, one, n == words[2]))
                at += wide(one) + 12
            y += 78
        elif kind == "form":
            for name_, value in words[0]:
                parts += [text(x, y + 22, name_, "soft"), frame(x, y + 34, 528, 50, LINE, NIGHT), text(x + 20, y + 67, value)]
                y += 98
            y += 10
        elif kind == "chips":  # the names of several things, with the one of the example marked
            at = x
            for n, one in enumerate(words[0]):
                parts.append(button(at, y, one, n == words[1]))
                at += wide(one) + 12
            y += 78
        elif kind == "pick":  # one of several: which one, and why
            for n, (one, why) in enumerate(words[0]):
                good = n == words[1]
                parts += [frame(x, y, 528, 84, YELLOW if good else LINE, "#2a2410" if good else NIGHT), frame(x + 18, y + 26, 32, 32, YELLOW if good else MUTED, NIGHT), text(x + 68, y + 38, one, "strong"), text(x + 68, y + 67, why, "soft")]
                parts += [box(x + 28, y + 36, 12, 12, YELLOW)] if good else []
                y += 94
            y += 16
        elif kind == "empty":  # boxes that stay without a check
            for one, why in words[0]:
                parts += [box(x, y + 9, 34, 34, MUTED), box(x + 4, y + 13, 26, 26, NIGHT), text(x + 54, y + 24, one, "strong"), text(x + 54, y + 54, why, "soft")]
                y += 78
            y += 10
        elif kind == "end":  # how it is when it has gone well
            parts += [tick(33, y + 14), text(x, y + 34, words[0], "strong")] + [text(x, y + 64, line, "soft") for line in words[1:]]
            y += 58 + 28 * len(words[1:])
        else:
            parts.append(button(x, y, words[0], kind == "main"))
            y += 26 + high(words[0])
    y += 2
    style = '<style>text{font-size:25px}.strong{font-weight:700}.number{font-size:32px;font-weight:700}.soft{font-size:22px;fill:#b8c3dc}</style>'
    top = frame(4, 4, 632, y - 8, LINE, NIGHT) + box(12, 7, 616, 50, PANEL) + box(7, 12, 626, 45, PANEL) + box(7, 57, 626, 3, LINE) + (sign(icon, 24, 22 if icon == "code" else 16, 4, colour) if icon else box(28, 20, 24, 24, colour)) + text(76, 41, title, "strong")
    return svg(640, y, label, style + top + "".join(parts))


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


def sales(lang):
    """The totals of the example, worked out from its files as the guide does: a sale once, and only the ones with units."""
    folder = HERE.parent / "skills/new-project/example" / lang
    number = lambda words: float(words.replace(",", "."))
    with open(folder / ("productos.csv" if lang == "es" else "products.csv"), encoding="utf-8-sig") as file:
        products = {row[0]: row[1:3] for row in list(csv.reader(file, delimiter=";" if lang == "es" else ","))[1:]}
    with open(folder / ("ventas.csv" if lang == "es" else "sales.csv"), encoding="utf-8-sig") as file:
        rows = {row[0]: row for row in list(csv.reader(file, delimiter=";" if lang == "es" else ","))[1:] if row[3]}
    by = {"day": collections.Counter(), "product": collections.Counter(), "category": collections.Counter()}
    for _, day, product, units, price in rows.values():
        for kind, name in (("day", day), ("product", products[product][0]), ("category", products[product][1])):
            by[kind][name] += int(units) * number(price)
    return sum(int(row[3]) * number(row[4]) for row in rows.values()), sum(int(row[3]) for row in rows.values()), len(rows), by


def report(t, lang):
    """The report of the example: the three totals, a line with each day, and the bars of each product and each category."""
    total, units, lines, by = sales(lang)
    write = lambda number, decimals=1: (f"{number:,.{decimals}f}".translate(str.maketrans(",.", ".,")) if lang == "es" else f"{number:,.{decimals}f}")
    names, titles = t["report"]
    parts = [f'<style>.n{{font:700 34px Consolas,"Courier New",monospace}}.t{{font-size:23px;font-weight:700}}.l{{font-size:22px;fill:{MUTED}}}</style>']
    for n, (name, value) in enumerate(zip(names, (write(total), write(units, 0), write(lines, 0)))):
        x = 16 + n * 205
        parts += [frame(x, 16, 197, 104, GREEN if n == 0 else LINE), text(x + 16, 62, value, "n"), text(x + 16, 98, name, "l")]
    days = list(by["day"].values())
    high, x, y, w, h = max(days) * 1.06, 34, 330, 572, 136
    points = "".join(f"{'L' if n else 'M'}{x + w * n / (len(days) - 1):.1f} {y - h * day / high:.1f}" for n, day in enumerate(days))
    parts += [frame(16, 136, 607, 212, LINE), text(34, 172, titles[0], "t"), f'<path d="M{x} {y}h{w}" stroke="{LINE}" stroke-width="3"/><path d="{points}" fill="none" stroke="{BLUE}" stroke-width="4"/>']
    for n, kind in enumerate(("product", "category")):
        x, rows = 16 + n * 308, by[kind].most_common()
        parts += [frame(x, 364, 299, 292, LINE), text(x + 18, 400, titles[n + 1], "t")]
        for k, (name, value) in enumerate(rows):
            y = 436 + k * 56
            parts += [text(x + 18, y, name, "l"), text(x + 281, y, write(value), "l").replace("<text", '<text text-anchor="end"'), f'<rect x="{x + 18}" y="{y + 10}" width="{263 * value / rows[0][1]:.0f}" height="14" fill="{BLUE}"/>']
    return svg(639, 672, t["report_label"], "".join(parts))


def dressed(name, lang, x, y, width):
    """The report of the example in one style, at a place of a picture: the same drawing that the report-style guide makes of the report of each person."""
    return re.sub(r'<svg viewBox="0 0 (\d+) (\d+)" role="img" aria-label="[^"]*"', lambda page: f'<svg x="{x}" y="{y}" width="{width}" height="{width * int(page[2]) / int(page[1]):g}" viewBox="0 0 {page[1]} {page[2]}"',
                  looks.drawing(looks.make(name), looks.coffee(lang), lang), count=1)


NAMES = '<style>.name{font:600 23px "Segoe UI",system-ui,sans-serif;fill:#e9eef8}.soft{font:600 21px "Segoe UI",system-ui,sans-serif;fill:#b8c3dc}.number{font:700 26px "Segoe UI",system-ui,sans-serif;fill:#06281a}</style>'  # only for the names: the letters of the report are of its style


def styles(t, lang):
    """The twelve styles of the report-style guide, on the report of the example. Two in each row, so that a phone shows them too."""
    parts = []
    for n, (name, about) in enumerate(looks.GALLERY.items()):
        x, y = 13 + n % 2 * 313, 13 + n // 2 * 224
        parts += [dressed(name, lang, x, y, 300), text(x, y + 197, about[lang]["name"], "name")]
    return svg(639, 13 + (len(looks.GALLERY) + 1) // 2 * 224, t["styles_label"], "".join(parts), NAMES)


def colors(t, lang):
    """Where each color of a style goes, with a number for each one."""
    parts, y = [dressed("earth", lang, 13, 13, 613), arrow_right(202, 79, 3, GREEN)], 384  # the arrow goes from the number to the thin line of the next total
    for number, (name, what, places) in enumerate(t["colors"], 1):
        for a, b in [*places, (13, y)]:
            parts += [f'<rect x="{a}" y="{b}" width="34" height="34" fill="{GREEN}" stroke="{NIGHT}" stroke-width="3"/>', text(a + 17, b + 26, str(number), "number").replace("<text", '<text text-anchor="middle"')]
        parts += [text(62, y + 18, name, "name"), text(62, y + 46, what, "soft")]
        y += 68
    return svg(639, y + 2, t["colors_label"], "".join(parts), NAMES)


def wide(drawn, label):
    """A page of the report as a picture of its own, as big as Power BI makes it. The web opens it with a click."""
    return re.sub(r'<svg viewBox="0 0 (\d+) (\d+)" role="img" aria-label="[^"]*"', lambda page: f'<svg xmlns="http://www.w3.org/2000/svg" width="{page[1]}" height="{page[2]}" viewBox="0 0 {page[1]} {page[2]}" role="img" aria-label="{escape(label)}"',
                  drawn, count=1) + "\n"


def told(t, lang):
    """The café with the approach for shops, after its second day, as the guide leaves it."""
    words, folder = looks.COFFEE[lang], build.EXAMPLE / lang
    plan, _ = build.only_files(["example"], lang)
    tables = {name: sources.clean([str(folder / file) for file in words["sales"]] if name == plan["gold"]["main"] else spec["from"], spec) for name, spec in plan["tables"].items()}
    rows = focus.rows_of(plan, tables)
    focus_plan.choose(plan, "shop", rows=rows)
    return wide(focus_drawing.drawing(plan | {"project": words["title"]}, focus.Numbers(plan, rows), looks.make("earth")), t["focus_label"])


def approach(one):
    """The page of an approach in a language, with its practice data and the style that goes well with it. It is done in another process: there are twenty, and some have thousands of rows."""
    name, lang = one
    with tempfile.TemporaryDirectory() as folder:
        plan, rows = build.only_files([str(practice.file(name, lang, pathlib.Path(folder)))], lang)
    focus_plan.choose(plan, name, rows=rows)
    title = focus.ALL[name][lang]["name"]
    return wide(focus_drawing.drawing(plan | {"project": title}, focus.Numbers(plan, rows), looks.make(plan["style"])), TEXT[lang]["approach_label"].format(name=title))


def four(t, pages):
    """Some of the pages side by side, to see at once that they are not the same one with other colors."""
    small = [re.sub(r'<svg xmlns="[^"]+" width="\d+" height="\d+" (viewBox="[^"]+") role="img" aria-label="[^"]*"', rf'<svg x="{12 + n % 2 * 634}" y="{12 + n // 2 * 364}" width="622" height="350" \1', page.strip(), count=1) for n, page in enumerate(pages)]
    return svg(1280, 738, t["four_label"], "".join(small), "")


def sold(lang):
    """Each sale of the example, once and corrected, as the guide has them after its second day: [(day, product, category, [sales, units, 1])]."""
    words, folder = looks.COFFEE[lang], HERE.parent / "skills/new-project/example" / lang
    date, code, units, price, product, category = words["columns"]
    files, products = [str(folder / file) for file in words["sales"]], str(folder / words["products"])
    names = {row[code]: row for row in sources.clean(products, {"key": [code], "required": [], "columns": sources.look(products)["columns"]})}
    rows = sources.clean(files, {"key": sources.look(files[0])["key"], "required": [units], "columns": sources.look(files[0])["columns"]})
    return [(row[date], names[row[code]][product], names[row[code]][category], [row[units] * row[price], row[units], 1]) for row in rows]


def added(rows, which):
    """The three totals of the sales for each value of something: {"Coffee": [sales, units, lines]}."""
    found = {}
    for row in rows:
        one = found.setdefault(which(row), [0, 0, 0])
        one[:] = [before + more for before, more in zip(one, row[3])]
    return found


def said(value, decimals, lang):
    """A number, as it is written in each language."""
    return f"{value:,.{decimals}f}".translate(str.maketrans(",.", ".,") if lang == "es" else {})


def letters(x, y, words, size, color, font, bold=False, end=False):
    """A text of the report, with the letter and the color of its style."""
    return f'<text x="{x:g}" y="{y:g}" style="font:{700 if bold else 400} {size}px \'{font}\',system-ui,sans-serif;fill:{color}"{" text-anchor=" + chr(34) + "end" + chr(34) if end else ""}>{escape(words)}</text>'


def sheet(t, lang):
    """The report to print of the example, on its sheet. The letter is bigger than on paper, so that it is read on a phone: that is why the sheet is cut before its end."""
    words, colors, spanish = rdl.WORDS[lang], paper.colors({"language": lang, "style": "earth"}), lang == "es"
    rows, names, by = sold(lang), t["report"][0], looks.COFFEE[lang]["by"]
    groups = {group: dict(sorted(added([row for row in rows if row[2] == group], lambda row: row[1]).items())) for group in sorted({row[2] for row in rows})}
    day = lambda one: f"{one:%d/%m/%Y}" if spanish else f"{one.month}/{one.day}/{one.year}"
    ends, parts, y = (355, 475, 598), [], 74  # where the numbers of each column end

    def put(x, words, color, size=22, bold=False, end=False):
        parts.append(letters(x, y, words, size, color, colors["font"], bold, end))

    def line(name, values, bold=False, color=None):
        put(41, name, color or colors["text"], bold=bold)
        for x, value, decimals in zip(ends, values, (2, 0, 0)):
            put(x, said(value, decimals, lang), colors["text"], bold=bold, end=True)
    put(41, looks.COFFEE[lang]["title"], colors["ink"], 36, True)
    y += 40
    put(41, words["by"].format(columns=f"{by[2].capitalize()} {words['and']} {by[1].capitalize()}") + ".", colors["soft"], 21)
    y += 30
    put(41, f"{words['period'][0]}{day(min(row[0] for row in rows))}{words['period'][1]}{day(max(row[0] for row in rows))}", colors["soft"], 21)
    parts.append(f'<rect x="41" y="{y + 14}" width="557" height="3" fill="{colors["accent"]}"/>')
    y += 52
    put(41, f"{by[2].capitalize()}: {words['all']}", colors["text"], 21)
    parts.append(f'<rect x="33" y="{y + 18}" width="573" height="70" fill="{colors["low"]}"/>')
    y += 46
    put(41, by[1].capitalize(), colors["ink"], 21, True)
    for x, name in zip(ends, names):
        start = y
        for piece in (name.split(" ", 1) if len(name) > 10 else [name]):
            put(x, piece, colors["ink"], 21, True, True)
            y += 28
        y = start
    y += 40
    whole = [0, 0, 0]
    for group, products in groups.items():
        y += 42
        put(41, group, colors["ink"], 25, True)
        parts.append(f'<rect x="33" y="{y + 12}" width="573" height="2" fill="{colors["accent"]}"/>')
        y += 4
        for name, values in products.items():
            y += 38
            line(name, values)
            parts.append(f'<rect x="33" y="{y + 12}" width="573" height="1" fill="{colors["line"]}"/>')
        part = [sum(column) for column in zip(*products.values())]
        whole = [one + other for one, other in zip(whole, part)]
        y += 40
        line(f"{words['total']} {group}", part, True)
        y += 8
    parts.append(f'<rect x="33" y="{y + 16}" width="573" height="50" fill="{colors["low"]}"/>')
    y += 49
    line(words["total"], whole, True, colors["ink"])
    y += 46
    cut = "".join(f"L{626 - 24.52 * n - 12.26:.1f} {y + 16} L{626 - 24.52 * (n + 1):.1f} {y}" for n in range(25))
    top = f'<path d="M13 13H626V{y}{cut}Z" fill="{colors["card"]}"/>'
    y += 26
    back = "".join(f"L{13 + 24.52 * n + 12.26:.1f} {y + 16} L{13 + 24.52 * (n + 1):.1f} {y}" for n in range(25))
    bottom = f'<path d="M13 {y}{back}V{y + 88}H13Z" fill="{colors["card"]}"/>'
    y += 58
    put(41, f"{words['made']}{'29/12/2026' if spanish else '12/29/2026'}", colors["soft"], 20)
    put(598, f"{words['page']}1{words['of']}1", colors["soft"], 20, end=True)
    return svg(639, y + 43, t["paper_label"], top + bottom + "".join(parts))


def star(t, lang):
    """The three tables of the model in a star, with what each one has and what joins them. The numbers of rows come from the files of the example."""
    rows = sold(lang)
    many = (len(rows), len({row[1] for row in rows}), sum(366 if year % 4 == 0 else 365 for year in {row[0].year for row in rows}))  # the calendar has whole years
    places = ((139, 13, 361), (13, 330, 298), (328, 330, 298))
    parts = ['<style>.head{font-size:28px;font-weight:700}.what{font-size:23px}.soft{font-size:21px;fill:#b8c3dc}.mark{font-size:26px;font-weight:700}</style>']
    for x, turn in ((162, 230), (477, 409)):  # from the bottom of the facts to the top of each of the others
        parts += [f'<path d="M{turn} 230V280H{x}V332" fill="none" stroke="{MUTED}" stroke-width="4"/>']
        parts += [frame(at - 19, y - 19, 38, 38, LINE) + text(at, y + (14 if mark == "*" else 9), mark, "mark").replace("<text", '<text text-anchor="middle"') for at, y, mark in ((turn, 254, "*"), (x, 306, "1"))]
    for (x, y, width), (drawing, name, about, key, others), count, color in zip(places, t["star"], many, (YELLOW, GREEN, BLUE)):
        parts += [frame(x, y, width, 212 if color == YELLOW else 174, color), sign(drawing, x + 20, y + 20, 4, color), text(x + 80, y + 43, name, "head"), text(x + 20, y + 84, about.format(count), "soft")]
        for n, one in enumerate((*key, others)):
            parts += [sign("key", x + 20, y + 106 + 33 * n, 2.5, color) if n < len(key) else "", text(x + (60 if n < len(key) else 20), y + 120 + 33 * n, one, "what" if n < len(key) else "soft")]
    return svg(639, 517, t["star_label"], "".join(parts))


def summary(t, lang):
    """The first page of the report of the model in a star, in the style of the café of stage 10, and what to do in it, with a number for each thing."""
    look, rows, words = looks.make("earth"), sold(lang), several.WORDS[lang]
    font, last = look["font"], max(row[0] for row in rows)
    before = last.replace(month=last.month - 1)
    put = lambda x, y, words, size, color="text", bold=False, end=False: letters(x, y, words, size, look[color], font, bold, end)
    box = lambda x, y, w, h, fill, more="": f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}"{more}/>'
    white = lambda x, y, w, h: box(x, y, w, h, look["card"], f' stroke="{look["line"]}" stroke-width="2" rx="7"')
    names, titles = looks.COFFEE[lang]["totals"], looks.COFFEE[lang]["by"]
    parts = [box(13, 13, 613, 583, look["page"]), box(13, 13, 370, 58, look["brand"]), put(30, 51, looks.COFFEE[lang]["title"], 28, "on_brand", True), box(13, 71, 613, 6, look["accent"])]
    for x, width, name, here in ((396, 112, words["summary"], True), (516, 100, words["detail"], False)):
        parts += [box(x, 24, width, 37, look["ink"] if here else look["page"], f' stroke="{look["ink"]}" stroke-width="2" rx="7"'), put(x + width / 2, 49, name, 19, "page" if here else "ink").replace("<text", '<text text-anchor="middle"')]
    now, then = added([row for row in rows if row[0] == last], lambda row: 0)[0], added([row for row in rows if row[0] == before], lambda row: 0)[0]
    for n, (name, value, old) in enumerate(zip(names, now, then)):
        x, change = 23 + 200 * n, (value - old) / old * 100
        parts += [white(x, 88, 193, 126), put(x + 13, 114, name, 19, bold=True), put(x + 13, 151, said(value, 0 if n else 2, lang), 32), put(x + 13, 178, f"{words['before']}:", 17, "soft"),
                  put(x + 13, 201, f"{said(old, 0 if n else 2, lang)} ({'+' if change > 0 else ''}{said(change, 1, lang)}{' %' if lang == 'es' else '%'})", 17, "soft")]
    days = [value[0] for _, value in sorted(added(rows, lambda row: row[0]).items())]
    points = "".join(f"{'L' if n else 'M'}{40 + 560 * n / (len(days) - 1):.1f} {338 - 74 * day / max(days):.1f}" for n, day in enumerate(days))
    parts += [white(23, 224, 593, 128), put(36, 250, words["day"].format(total=names[0]), 19, bold=True), box(40, 338, 560, 2, look["line"]), f'<path d="{points}" fill="none" stroke="{look["data"][0]}" stroke-width="3" stroke-linejoin="round"/>']
    for x, title, which in ((23, titles[1], 1), (324, titles[2], 2)):
        found = sorted(((name, value[0]) for name, value in added(rows, lambda row: row[which]).items()), key=lambda one: -one[1])
        step = 176 / len(found)
        parts += [white(x, 362, 292, 224), put(x + 13, 388, words["group"].format(total=names[0], group=title), 19, bold=True)]
        for n, (name, value) in enumerate(found):
            y = 398 + step * n
            parts += [put(x + 13, y + step / 2 + 7, name, 18, "soft"), box(x + 104, y + step * 0.14, 86 * value / found[0][1], step * 0.72, look["data"][0]), put(x + 110 + 86 * value / found[0][1], y + step / 2 + 7, said(value, 1, lang), 18)]
    y = 612
    for number, (name, what, places) in enumerate(t["summary"], 1):
        for a, b in [*places, (13, y)]:
            parts += [box(a, b, 34, 34, GREEN, f' stroke="{NIGHT}" stroke-width="3"'), text(a + 17, b + 26, str(number), "number").replace("<text", '<text text-anchor="middle"')]
        parts += [text(62, y + 18, name, "name"), text(62, y + 46, what, "soft")]
        y += 68
    return svg(639, y + 2, t["summary_label"], "".join(parts), NAMES)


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
    every = [(name, lang) for lang in TEXT for name in focus.ALL]
    with concurrent.futures.ProcessPoolExecutor() as pool:
        pages = dict(zip(every, pool.map(approach, every)))
    for (name, lang), page in pages.items():
        (HERE / f"approach-{name}-{lang}.svg").write_text(page, encoding="utf-8", newline="\n")
    for lang, words in TEXT.items():
        (HERE / f"approaches-{lang}.svg").write_text(four(words, [pages[name, lang] for name in ("safety", "online", "finance", "students")]), encoding="utf-8", newline="\n")
        for name, draw in (("flow", flow), ("connection", connection), ("live", live), ("window", window), ("vscode", vscode), ("conversation", conversation), ("cover", cover)):
            (HERE / f"{name}-{lang}.svg").write_text(draw(words), encoding="utf-8", newline="\n")
        for name, draw in (("report", report), ("styles", styles), ("colors", colors), ("focus", told), ("star", star), ("summary", summary), ("paper", sheet)):
            (HERE / f"{name}-{lang}.svg").write_text(draw(words, lang), encoding="utf-8", newline="\n")
        for name in words["screens"]:
            (HERE / f"{name}-{lang}.svg").write_text(screen(words, name), encoding="utf-8", newline="\n")
    print("done:", ", ".join(sorted(path.name for path in HERE.glob("*.svg"))))
