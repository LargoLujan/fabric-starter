"""Who sees what in a project made with new-project, and what each thing is: roles inside its model, and descriptions in the model and in its pieces.

  govern.py look FOLDER      who is in the workspace, what the report lets them see, if it says the same as gold, and what has no description yet (changes nothing)
  govern.py draft FOLDER --role "Kitchen: Category = Food" "Counter: Category = Drinks" "Accounting: all" [--hide "Counter: Sales"]
                             write the roles in plan.json, in its part "rules": all of them, each time. Several values: "Category = Food / Drinks". --no-roles: none
  govern.py draft FOLDER --by-person Category --list people.xlsx
                             one rule for everybody instead of the roles, and a list with two columns, a CSV or an Excel: the account of each person, and what they see (* is everything). See access.py
  govern.py draft FOLDER --export none   what can be taken out of the report, to Excel for example: none, shown (what is seen) or all (the rows below too)
  govern.py draft FOLDER --describe   write there a first description of each thing that has none
  govern.py plan FOLDER      check that part, and show what it will do and what each role would see (changes nothing)
  govern.py apply FOLDER     put the roles and the descriptions in Fabric. --replace: also over what somebody changed there
  govern.py people FOLDER --list people.xlsx   what would change in the list, without uploading the model (changes nothing). --yes: change it
  govern.py check FOLDER     ask the model as if it were each role, and compare (changes nothing)
  govern.py share FOLDER     the five steps in Fabric that only the person can do, with their links (changes nothing)
  govern.py closed FOLDER    is it really closed? Some questions, with a yes, a no, or where to look at it in Fabric (changes nothing)
"""
import argparse
import collections
import functools
import json
import re
import sys

import access
import build
import connections
import definitions
import incremental
import star
from fabric import api, caught, in_time, or_else, part_of, run_once, several, show, speak, stop, together
from sources import alike, all_columns, parse

FEW = 12  # the most values of a column that are said. With more, a role for each one is not the way
WHO = {"User": ("person", "people"), "Group": ("group", "groups"), "EntireTenant": ("whole organization", "whole organizations")}  # and any other one is an app
EVERYTHING, NOTHING = ("all", "everything", "todo", "todos"), ("none", "nothing", "nada")  # what can be said of a role instead of a column, and of what it hides
PERSONAL = re.compile(r"(^|_)(e_?mail|mail|correo|phone|telefono|movil|mobile|address|direccion|domicilio|(user|first|last|full)name|surname|apellido|birth\w*|nacimiento|dni|nif|nie|ssn|passport|pasaporte|iban|"
                      r"salary|salario|sueldo|nomina|person|people|user|usuari[oa]|contact|contacto|customer|client|member|soci[oa]|student|alumn[oa]|patient|paciente|guest|huesped|employee|emplead[oa]|staff|worker|trabajador|"
                      r"seller|vendedor|waiter|waitress|camarer[oa]|barista|cashier|cajer[oa]|agent|manager|supervisor|jef[ea]|encargad[oa]|responsable|owner|teacher|profesor|docente|tutor|author|autor|driver|conductor|doctor|"
                      r"medic[oa]|salesm[ae]n|buyer|comprador|repartidor|operari[oa]|asesor|propietari[oa]|titular|gerente|director|coordinador|cociner[oa]|(created|sold|served|made)_by|(cread|vendid|servid|hech|atendid)[oa]_por)[ae]?s?(_|$)")
THING = r"(product|producto|item|articulo|categor(y|ie|ia)|store|shop|tienda|brand|marca|compan(y|ie)|empresa|cit(y|ie)|ciudad|countr(y|ie)|pais|region|provinc(e|ia)|department|departamento|course|curso|project|proyecto)e?s?"
A_NAME, OF_A_THING = re.compile(r"(^|_)(name|nombre)s?(_|$)"), re.compile(rf"(\w+_)?{THING}\.(name|nombre)|\w*\.({THING}_name|nombre_(de_|del_|de_la_)?{THING})")  # table.column: products.name, or sales.store_name
READS = {"who": "with the account of whoever looks (single sign-on, SSO). Without a permission on the files, the report shows them no data",
         "card": "with the identity of the workspace, whoever looks: only the roles keep people apart", "fixed": "with one fixed account, whoever looks: only the roles keep people apart",
         None: "Fabric does not say it. It is in the settings of the model: Gateway and cloud connections, Maps to"}
WORDS = {
    "en": {"roles": "WHO SEES WHAT: {project}", "head": "| Role | What they see | {total} |", "all": "Everything", "without": "without", "hidden": "hidden", "none": "| Not in any role | Nothing | — |", "and": "and", "row": "row", "rows": "rows",
           "whole": "{roles} add up to the total: nothing is left out.", "left": "Something is left out: no role with a filter sees {number} of {total}, in {rows} of the table.", "twice": "Some rows are in more than one role. If that is what you want, it is fine.",
           "strange": "No row has {column} = {value}. Is it written as it is in the data?",
           "breaks": "{role} will not see {hidden}. In the report, this will give them an error: {charts}. The best thing is to make them another report, without it.", "card": "the totals at the top", "chart": "a chart without a title",
           "leaves": "{roles} goes away: whoever is only there will stop seeing data.",
           "nobody": "Whoever is not in a role should see nothing: leave nobody out. And each person, in only one role.",
           "keys": "Whoever has the Admin, Member or Contributor key of the workspace sees everything: the roles do not filter them.",
           "put": "With your yes, the roles go inside the model, {model}, and they are tested. They start empty: you put the people in them, in Fabric.",
           "again": "The model is uploaded again. After that, look in Fabric that each person is still in their role.", "stay": "The roles stay as they are: {roles}.",
           "goodbye": "TAKING THE ROLES AWAY: {project}\n\nWithout roles, whoever can open the report, and sees its data, sees **every** row. The order matters, and the first two steps are yours, in Fabric:\n\n"
                      "1. **First, the card.** In your workspace, {area}, the three dots of the model, {model}: **Settings** > **Gateway and cloud connections** > **Maps to**. Choose the option that was there before, the one for single sign-on, and click **Apply**. Then, in the same three dots, **Refresh now**.{card}\n"
                      "2. **Then, stop sharing the report.** The three dots of {report}: **Manage permissions**. Take the people out of **Direct access**, and delete the links in **Links**.\n"
                      "3. **And only then, the roles.** That is done here, with your yes.",
           "card is out": " It is done already: the model reads the data with the account of whoever looks.", "card is in": " It is still to do: the model reads the data with the card.",
           "texts": "WHAT EACH THING IS: {project}\n\n| Piece | Description |\n|---|---|", "total": "{name}, the total", "table": "{name}, the table", "column": "{name}, the column",
           "public": "A description can be read by people who cannot open the data: no names of people, and nothing sensitive.", "rest": "The other ones stay as they are.",
           "theirs": "Already with another description, written in Fabric: {names}. That one stays. If you prefer the new one, say so.", "taken": "Without a description from now on: {names}.",
           "items": {"lakehouse": "The tables of {project}, layer by layer: {layers}.", "destination": "The result of {project}: the table {table}, which the report reads.", "copy_job": "Brings the data of {project} as it is.", "dataflow": "Brings the data of {project} as it is.",
                     "pipeline": "Does the whole load of {project}, step by step.", "model": "The totals of {project} for the reports: {totals}. By {groups}.", "report": "{project}: {totals}, by {groups}.", "live_stream": "Receives the live data of {project}.",
                     "live_house": "Keeps the live data of {project}.", "live_base": "The tables with the live data of {project}.", "live_queries": "Questions about the live data of {project}, already written.",
                     "star_notebook": "Makes the tables of the model in a star of {project}, from silver.", "star_model": "{project}, in a star: compares {totals} with the months before. By {groups}.",
                     "star_report": "{project}, page by page: {totals}, by {groups}.", "paper": "{project}, to print or to keep as a PDF: {totals}, by {groups}."},
           "one row": "One row for each {groups}, with its totals.", "comes": "It comes from {column}, in {table}.", "month of": "The month of {column}.", "sum": "{what}, added up, from {table}.", "some rows": "{what}, from {table}.", "count": "How many rows there are in {table}."},
    "es": {"roles": "QUIÉN VE QUÉ: {project}", "head": "| Rol | Qué ve | {total} |", "all": "Todo", "without": "sin", "hidden": "oculto", "none": "| Sin ningún rol | Nada | — |", "and": "y", "row": "fila", "rows": "filas",
           "whole": "{roles} suman el total: no se queda nada fuera.", "left": "Se queda algo fuera: ningún rol con filtro ve {number} de {total}, en {rows} de la tabla.", "twice": "Hay filas que están en más de un rol. Si es lo que quieres, está bien.",
           "strange": "Ninguna fila tiene {column} = {value}. ¿Está escrito como en los datos?",
           "breaks": "{role} no verá {hidden}. En el informe, esto le dará un error: {charts}. Lo mejor es hacerle otro informe, sin eso.", "card": "los totales de arriba", "chart": "un gráfico sin título",
           "leaves": "Se quita {roles}: quien esté solo ahí dejará de ver datos.",
           "nobody": "Quien no esté en ningún rol no debería ver nada: que no se quede nadie fuera. Y cada persona, en un solo rol.",
           "keys": "Quien tiene la llave de Admin, de Member o de Contributor del área lo ve todo: los roles no le filtran.",
           "put": "Con tu sí, los roles van dentro del modelo, {model}, y se prueban. Nacen vacíos: a las personas las pones tú, en Fabric.",
           "again": "El modelo se vuelve a subir. Después, mira en Fabric que cada persona siga en su rol.", "stay": "Los roles se quedan como están: {roles}.",
           "goodbye": "QUITAR LOS ROLES: {project}\n\nSin roles, quien pueda abrir el informe, y vea sus datos, ve **todas** las filas. El orden importa, y los dos primeros pasos son tuyos, en Fabric:\n\n"
                      "1. **Primero, la tarjeta.** En tu área, {area}, los tres puntos del modelo, {model}: **Settings** (Configuración) > **Gateway and cloud connections** (Conexiones de puerta de enlace y nube) > **Maps to** (Asignación). Elige la opción que había antes, la del inicio de sesión único, y pulsa **Apply** (Aplicar). Después, en esos mismos tres puntos, **Refresh now** (Actualizar ahora).{card}\n"
                      "2. **Luego, deja de compartir el informe.** Los tres puntos de {report}: **Manage permissions** (Administrar permisos). Quita a las personas en **Direct access** (Acceso directo), y borra los enlaces en **Links** (Vínculos).\n"
                      "3. **Y solo entonces, los roles.** Eso se hace aquí, con tu sí.",
           "card is out": " Ya está: el modelo lee los datos con la cuenta de quien mira.", "card is in": " Falta por hacer: el modelo lee los datos con la tarjeta.",
           "texts": "QUÉ ES CADA COSA: {project}\n\n| Pieza | Descripción |\n|---|---|", "total": "{name}, el total", "table": "{name}, la tabla", "column": "{name}, la columna",
           "public": "Una descripción la puede leer gente que no puede abrir los datos: sin nombres de personas, ni nada delicado.", "rest": "Las demás se quedan como están.",
           "theirs": "Ya tienen otra descripción, escrita en Fabric: {names}. Esa se queda. Si prefieres la nueva, dilo.", "taken": "Se quedan sin descripción: {names}.",
           "items": {"lakehouse": "Las tablas de {project}, por capas: {layers}.", "destination": "El resultado de {project}: la tabla {table}, que es la que lee el informe.", "copy_job": "Trae los datos de {project} tal como están.", "dataflow": "Trae los datos de {project} tal como están.",
                     "pipeline": "Hace toda la carga de {project}, paso a paso.", "model": "Los totales de {project} para los informes: {totals}. Por {groups}.", "report": "{project}: {totals}, por {groups}.", "live_stream": "Recibe los datos en directo de {project}.",
                     "live_house": "Guarda los datos en directo de {project}.", "live_base": "Las tablas con los datos en directo de {project}.", "live_queries": "Preguntas ya escritas sobre los datos en directo de {project}.",
                     "star_notebook": "Hace las tablas del modelo en estrella de {project}, a partir de silver.", "star_model": "{project}, en estrella: compara {totals} con los meses de antes. Por {groups}.",
                     "star_report": "{project}, página a página: {totals}, por {groups}.", "paper": "{project}, para imprimir o guardar en PDF: {totals}, por {groups}."},
           "one row": "Una fila por cada {groups}, con sus totales.", "comes": "Viene de {column}, en {table}.", "month of": "El mes de {column}.", "sum": "La suma de {what}, de {table}.", "some rows": "{what}, de {table}.", "count": "Cuántas filas hay en {table}."},
}
SHARE = {  # the names of the buttons in Fabric, and how Fabric in Spanish calls the ones that are known
    "en": {"start": """THE FIVE STEPS, IN FABRIC: {project}

In this order. Only you can do them, on the Fabric website.

1. **Create the card of the workspace.** In Fabric, workspace identity: the model will read the data with it, no matter who is looking. Only an Admin of the workspace can create it.
   - Open your workspace: {area}
   - **Workspace settings** > **Workspace identity** > **+ Workspace identity**.
   - Copy its **Application ID**, a long number with letters and dashes: you need it in step 2.
   - It gets the same name as the workspace: {workspace}. Do not delete it: it cannot be recovered, and the report would stop working.
""", "lakehouse": """
2. **Say what it can read.** It is born without any permission. There are two parts, in the lakehouse, {place}: {place_link}
   - **Share**, at the top right: paste the number of the card, and not its name. {workspace} comes up, with that same number: choose it. Never choose one that has an email under it: it is a person. Check none of the boxes, and click **Grant**.
   - **Manage OneLake security** > **New**: name it {door}. **Read** comes already checked. In **Selected data**, only the table {table}. Paste the number of the card again, choose it, and click **Create**.
   - It needs both parts. If one is missing, every chart in the report will say that there is a problem with some fields, to you too.
""", "other": """
2. **Say what it can read.** It is born without any permission. The result is in {place}, which is not a lakehouse, and there are no OneLake roles there: {place_link}
   - **Share**: paste the number of the card, and not its name. {workspace} comes up, with that same number: choose it. Check only the box of reading all the data with Apache Spark, and click **Grant**.
   - If Share does not accept the card: in your workspace, **Manage access**, give the card, and only the card, the Contributor key.
""", "roles": """
3. **Put each person in their role.** In your workspace, the three dots of the model, {model}: **Security**.
   - Choose the role, type the group or the email, and click **Add** and then **Save**. The roles: {roles}.
   - A security group is best. Microsoft 365 groups do not work here.
   - Leave nobody without a role, and put each person in only one.
""", "one role": """
3. **Put everybody in the role.** In your workspace, the three dots of the model, {model}: **Security**.
   - Choose the role, {roles}, type the group or the emails, and click **Add** and then **Save**. It is the same one for everybody: the list says what each person sees.
   - A security group with all of them is best. Microsoft 365 groups do not work here.
   - In the role and not in the list, or in the list and not in the role: that person sees nothing.
""", "and the list": "{table}, and the one of the list, {listed}", "no roles": """
3. **There are no roles.** Whoever has the report will see every row. If that is not what you want, stop here, and say who has to see what.
""", "end": """
4. **Make the model use the card.** Only its owner can: whoever built it. In the three dots of the model, {model}: **Settings** > **Gateway and cloud connections**.
   - Do you get a button that says **Try free**? Your account is a free one, and you need the Power BI trial. It is free, it lasts 60 days, and it does not ask for a credit card.
   - In **Maps to**, choose **Create a connection**. Another page opens. Give it a name and, in **Authentication method**, choose **Workspace identity**. If a yellow message says that it is only for other pieces, that is normal.
   - The SSO box comes **unchecked**: leave it like that. If you check it, the others will still see no data.
   - Create the connection. Fabric takes you back to the settings, and the new one is not chosen yet: choose it in **Maps to**, and click **Apply**.
   - Refresh the model, in its three dots: **Refresh now**. And open the report. An error in every chart? Check that both parts of step 2 are there. Are they? Wait five minutes, and refresh again.

5. **Share the report.** Always the last one: {report}
   - **Share**. Does a menu open? Click **Share** again in there. In the first row, choose **Specific people**. Not the whole organization.
   - Clear the box that lets them share it again, which comes checked. Leave the one for building content unchecked. Click **Apply**.
   - Now, type the group or the emails, and click **Send**. Is it a group without an email address? Nothing will arrive: click **Copy link**, and pass it on yourself.
   - No key to the workspace. If you already gave them one, take it back in **Manage access**.
   - Had you shared it before? In the three dots of the report, **Manage permissions** > **Links**, delete the old links.
   - Sharing takes a paid license, such as Power BI Pro, or the free trial of Power BI. If your capacity is smaller than F64, whoever looks at the report needs one too. The capacity of the free trial of Fabric can be F4 or F64.

**Check it**
   - The filter: in **Security**, the three dots of each role > **Test as role**. It only works once the model uses the card: that is step 4.
   - And for real: ask somebody of each role to open the report with their own account, and to tell you which total they see. Yours is no good: it sees everything.""", "one check": """
   - Here there is only one role: ask one person of each kind in the list. And **Test as role** shows what the list says of you: if you are not in it, nothing.""", "door": "ReportReader"},
    "es": {"start": """LOS CINCO PASOS, EN FABRIC: {project}

En este orden. Solo puedes darlos tú, en la web de Fabric.

1. **Crea la tarjeta del área.** En Fabric, workspace identity (identidad del área): el modelo leerá los datos con ella, mire quien mire. Solo puede crearla un Admin del área.
   - Abre tu área: {area}
   - **Workspace settings** (Configuración del área de trabajo) > **Workspace identity** (Identidad del área de trabajo) > **+ Workspace identity**.
   - Copia su **Application ID** (Id. de aplicación), un número largo con letras y guiones: te hace falta en el paso 2.
   - Se llama igual que el área: {workspace}. No la borres: no se recupera, y el informe dejaría de funcionar.
""", "lakehouse": """
2. **Dile qué puede leer.** Nace sin ningún permiso. Son dos cosas, en el lakehouse, {place}: {place_link}
   - **Share** (Compartir), arriba a la derecha: pega el número de la tarjeta, y no su nombre. Sale {workspace}, con ese mismo número: elígela. Nunca elijas una que tenga un correo debajo: es una persona. No marques ninguna casilla, y pulsa **Grant** (Conceder).
   - **Manage OneLake security** (Administrar la seguridad de OneLake) > **New** (+ Nuevo): ponle de nombre {door}. **Read** (Leer) ya viene marcado. En **Selected data** (Datos seleccionados), solo la tabla {table}. Pega otra vez el número de la tarjeta, elígela, y pulsa **Create** (Crear).
   - Hacen falta las dos cosas. Si falta una, todos los gráficos del informe dirán «Hubo un problema con uno o más campos», también a ti.
""", "other": """
2. **Dile qué puede leer.** Nace sin ningún permiso. El resultado está en {place}, que no es un lakehouse, y ahí no hay roles de OneLake: {place_link}
   - **Share** (Compartir): pega el número de la tarjeta, y no su nombre. Sale {workspace}, con ese mismo número: elígela. Marca solo la casilla de leer todos los datos con Apache Spark, y pulsa **Grant**.
   - Si Share no acepta la tarjeta: en tu área, **Manage access** (Administrar acceso), dale a ella, y solo a ella, la llave de Contributor.
""", "roles": """
3. **Pon a cada persona en su rol.** En tu área, los tres puntos del modelo, {model}: **Security** (Seguridad).
   - Elige el rol, escribe el grupo o el correo, y pulsa **Add** (Agregar) y después **Save** (Guardar). Los roles: {roles}.
   - Lo mejor es un grupo de seguridad. Los de Microsoft 365 aquí no valen.
   - Que no se quede nadie sin rol, y cada persona en uno solo.
""", "one role": """
3. **Pon a todas las personas en el rol.** En tu área, los tres puntos del modelo, {model}: **Security** (Seguridad).
   - Elige el rol, {roles}, escribe el grupo o los correos, y pulsa **Add** (Agregar) y después **Save** (Guardar). Es el mismo para todas: la lista dice qué ve cada una.
   - Lo mejor es un grupo de seguridad con todas. Los de Microsoft 365 aquí no valen.
   - En el rol y no en la lista, o en la lista y no en el rol: esa persona no ve nada.
""", "and the list": "{table}, y la de la lista, {listed}", "no roles": """
3. **No hay roles.** Quien tenga el informe verá todas las filas. Si no es lo que quieres, para aquí, y di quién tiene que ver qué.
""", "end": """
4. **Haz que el modelo use la tarjeta.** Solo puede su dueño: quien lo montó. En los tres puntos del modelo, {model}: **Settings** (Configuración) > **Gateway and cloud connections** (Conexiones de puerta de enlace y nube).
   - ¿Te sale un botón que dice **Try free** (Probar gratis)? Tu cuenta es gratuita, y hace falta la prueba de Power BI. Es gratis, dura 60 días y no pide la tarjeta del banco.
   - En **Maps to** (Asignación), elige **Create a connection** (Crear una conexión). Se abre otra página. Ponle un nombre y, en **Authentication method** (Método de autenticación), elige **Workspace identity** (Identidad del área de trabajo). Si un aviso amarillo dice que solo vale para otras piezas, es normal.
   - La casilla de SSO viene **sin marcar**: déjala así. Si la marcas, los demás seguirán sin ver datos.
   - Crea la conexión. Fabric te devuelve a la configuración, y la nueva todavía no está elegida: elígela en **Maps to** (Asignación), y pulsa **Apply** (Aplicar).
   - Actualiza el modelo, en sus tres puntos: **Refresh now** (Actualizar ahora). Y abre el informe. ¿Da un error en todos los gráficos? Mira que estén las dos cosas del paso 2. ¿Están? Espera cinco minutos, y actualiza otra vez.

5. **Comparte el informe.** Siempre el último: {report}
   - **Share** (Compartir). ¿Se abre un menú? Pulsa ahí otra vez **Share** (Compartir). En la primera fila, elige **Specific people** (Personas específicas). Toda la organización, no.
   - Quita la casilla de volver a compartir, que viene marcada. La de crear contenido, déjala sin marcar. Pulsa **Apply** (Aplicar).
   - Ahora sí, escribe el grupo o los correos, y pulsa **Send** (Enviar). ¿Es un grupo sin correo? No le llegaría nada: pulsa **Copy link** (Copiar vínculo), y pásaselo tú.
   - Ninguna llave del área. Si ya se la diste, quítasela en **Manage access** (Administrar acceso).
   - ¿Ya lo habías compartido? En los tres puntos del informe, **Manage permissions** (Administrar permisos) > **Links** (Vínculos), borra los enlaces viejos.
   - Para compartir hace falta una licencia de pago, como Power BI Pro, o la prueba gratuita de Power BI. Si tu capacidad es menor de F64, quien lo mira también la necesita. La capacidad de la prueba gratuita de Fabric puede ser F4 o F64.

**Compruébalo**
   - El filtro: en **Security** (Seguridad), los tres puntos de cada rol > **Test as role** (Probar como rol). Solo funciona cuando el modelo ya usa la tarjeta: es el paso 4.
   - Y de verdad: pide a alguien de cada rol que abra el informe con su cuenta, y te diga qué total ve. Con la tuya no vale: lo ve todo.""", "one check": """
   - Aquí hay un solo rol: pídeselo a una persona de cada tipo de la lista. Y **Test as role** (Probar como rol) enseña lo que la lista dice de ti: si no estás en ella, nada.""", "door": "LecturaInforme"},
}
CHECK = '''
import json
import uuid

import sempy.fabric as semantic


def ask(role, query):
    """What the model answers to somebody of this role: its numbers, or why it does not answer."""
    try:
        return [float(value) for value in semantic.evaluate_dax(uuid.UUID(MODEL), query, workspace=uuid.UUID(WORKSPACE), role=role).iloc[0].tolist()]
    except Exception as error:  # said in the answer: of a notebook that fails, Fabric only says that it failed
        return f"{type(error).__name__}: {str(error)[:1000]}"


notebookutils.notebook.exit(json.dumps([ask(*one) for one in json.loads(QUESTIONS)]))'''
NOT_THERE = re.compile(r"(cannot|can't) (be found|find|be determined)|failed to resolve name|not a valid table|no se puede (determinar|encontrar)", re.IGNORECASE)  # what a model says of what somebody cannot see: that there is no such thing
ANOTHER = re.compile(r"time[d -]*out|cancel|memory|memoria|tiempo|too (long|many)|permission|permiso|capacity|capacidad|busy", re.IGNORECASE)  # and what it says when the problem is another one, even if it names it


# ---------------------------------------------------------------- what there is

def project_of(folder, asks=True):
    """The project, which needs its model: that is where the roles go. asks: if the model is going to be asked something, so it has to be there now."""
    project = incremental.project_of(folder)
    if "model" not in project.state["done"]:
        stop("this project has no semantic model yet, and that is where the roles go. Build it with the new-project guide, until its report. Nothing was changed.")
    if asks and "model" not in project.state["items"]:
        stop("the last command was cut while it was making the model again. Do apply again: it goes on from where it was.")
    return project


def roles_in(owner):
    """The roles that are wanted (the plan), or the ones that there are (state.json)."""
    return definitions.rules_in_model(owner).get("roles", [])


def part_in(owner, name):
    """A part of the rules. Somebody can have written it by hand in another way: that one counts as nothing here, and the plan says what is wrong with it."""
    found = owner.get(name)
    return found if isinstance(found, dict) else {}


def said(owner):
    """What each thing is, {(part, name): text}, in the plan or in state.json. The parts: items, measures, table and columns."""
    about = part_in(part_in(owner, "rules"), "describe")
    found = {("table", ""): about.get("table"), **{(part, name): text for part in ("items", "measures", "columns") for name, text in part_in(about, part).items()}}
    return {what: text for what, text in found.items() if text and isinstance(text, str)}


def things(project, words):
    """Everything that can have a description, in its order, and how to call it: {("measures", "Ventas"): "Ventas, el total"}."""
    plan = project.plan
    return {**{("items", kind): piece(project, kind) for kind in build.KINDS if kind in project.state["items"]}, **{("measures", one["name"]): words["total"].format(name=one["name"]) for one in plan["gold"]["measures"]},
            ("table", ""): words["table"].format(name=plan["gold"]["table"]), **{("columns", column): words["column"].format(name=definitions.label(plan, column)) for column in definitions.groups_of(plan)}}


def piece(project, kind):
    """How to call a piece. An Eventhouse and the database that is born with it have the same name."""
    return project.name(kind) + (f" ({project.type(kind)})" if kind in ("live_house", "live_base") else "")


def table_of(plan, column):
    """The table that brings a column of gold. The month is of none: it comes from the date."""
    gold = plan["gold"]
    return next((name for name in [gold["main"], *(join["table"] for join in gold["joins"])] if column in plan["tables"][name]["columns"]), "")


def personal(table, column):
    """If a column looks like it says who somebody is. Only by its name: nobody has looked at its rows. A name is of somebody, unless it is clearly the one of a thing."""
    return bool(PERSONAL.search(column) or A_NAME.search(column) and (PERSONAL.search(table) or not OF_A_THING.fullmatch(f"{table}.{column}")))


def in_words(names, words):
    names = list(names)
    return f"{', '.join(names[:-1])} {words['and']} {names[-1]}" if len(names) > 1 else "".join(names)


def number(value, language):
    """A number as the report shows it, with two decimals at most: 19.004,1 in Spanish, and 19,004.1 in English."""
    text = f"{round(value or 0, 2) or 0:,.2f}".rstrip("0").rstrip(".")
    return text.translate(str.maketrans(",.", ".,")) if language == "es" else text


def why(error):
    """What went wrong, in one line. The address of a person can be in it, and it is not said."""
    return re.sub(r"[^\s'\"]+@[^\s'\"]+", "(an email address)", " ".join(str(error).removeprefix("STOPPED: ").split()))[:500]


def rows(project, query):
    """What the model answers. It is asked with the account of the person, and the roles do not filter whoever can write in the workspace."""
    answer = api("powerbi", f"groups/{project.state['workspace_id']}/datasets/{project.state['items']['model']}/executeQueries", {"queries": [{"query": query}]})
    return answer["results"][0]["tables"][0]["rows"]


def numbers(project, roles):
    """What each role would see, asked to the model without its roles: {("role", name): {total: number}}, and how many rows, in "". With ("all",), which is everything, ("out",), what no role
    with a filter sees, and ("value", column, value), what there is of each value."""
    plan = project.plan
    facts = {"": f"COUNTROWS({definitions.quote(plan['gold']['table'])})", **{one["name"]: f"[{one['name']}]" for one in plan["gold"]["measures"]}}
    filters = {role["name"]: definitions.dax_filter(plan, role["column"], role["values"]) for role in roles if role["column"]}
    wanted = {("all",): None, **{("role", role["name"]): filters.get(role["name"]) for role in roles}, **({("out",): f"NOT ({' || '.join(f'({one})' for one in filters.values())})"} if filters else {}),
              **{("value", role["column"], value): definitions.dax_filter(plan, role["column"], [value]) for role in roles for value in role["values"]}}
    asked = [(who, name, f"CALCULATE({fact}, {condition})" if condition else fact) for who, condition in wanted.items() for name, fact in facts.items()]
    row, found = rows(project, "EVALUATE ROW(" + ", ".join(f'"c{place}", {dax}' for place, (_, _, dax) in enumerate(asked)) + ")")[0], {who: {} for who in wanted}
    for place, (who, name, _) in enumerate(asked):
        found[who][name] = row.get(f"[c{place}]") or 0  # an empty one does not come in the answer
    return found


def shared_out(project, roles, found, words):
    """If the roles with a filter, all together, have each row once: what a person checks by adding up."""
    filtered, language, total = [role["name"] for role in roles if role["column"]], project.plan["language"], project.plan["gold"]["measures"][0]["name"]
    if not filtered:
        return []
    out = found["out",]
    twice = sum(found["role", name][""] for name in filtered) + out[""] > found["all",][""]
    return ([words["left"].format(rows=f"{number(out[''], language)} {words['row' if out[''] == 1 else 'rows']}", number=number(out[total], language), total=total)] if out[""] else []) + ([words["twice"]] if twice else []) \
        + ([words["whole"].format(roles=in_words(filtered, words))] if len(filtered) > 1 and not out[""] and not twice else [])


def sees(plan, role, words):
    """What somebody of a role sees: Categoría = Comida, sin Ventas."""
    if role.get("list"):
        return f"{definitions.label(plan, role['column']) if role['column'] in definitions.groups_of(plan) else role['column']} = what the list of people says, in the table {role['list']}"
    what = f"{definitions.label(plan, role['column'])} = {' / '.join(map(str, role['values']))}" if role["column"] else words["all"]
    return what + (f", {words['without']} {in_words(hidden_by(plan, role), words)}" if role["hide"] else "")


def hidden_by(plan, role):
    """The names, for the person, of what a role hides."""
    return [definitions.label(plan, name) if name in definitions.groups_of(plan) else name for name in role["hide"]]


def descriptions_there(project):
    """The description that each piece has in Fabric now, {kind: text}. A piece that is not there any more is not here."""
    there = {one["id"]: one.get("description") or "" for one in connections.pages(f"workspaces/{project.state['workspace_id']}/items")}
    return {kind: there[number] for kind, number in project.state["items"].items() if number in there}


def reads_with(project):
    """Whose account the model reads the data with: who (whoever looks), card (the identity of the workspace), fixed (another one), or None if Fabric does not say it."""
    def of(one):
        if one["connectivityType"] == "Automatic":  # the one that Fabric makes by itself
            return "who"
        found = or_else(lambda: api("fabric", f"connections/{one['id']}"), {}).get("credentialDetails") if one.get("id") else None
        if not found or "singleSignOnType" not in found:
            return None
        return "who" if found["singleSignOnType"] != "None" else "card" if found.get("credentialType") == "WorkspaceIdentity" else "fixed"
    kinds = {of(one) for one in or_else(lambda: connections.pages(f"{project.item('model')}/connections"), [])}
    return kinds.pop() if len(kinds) == 1 else None


# ---------------------------------------------------------------- look

def look(folder):
    project = project_of(folder)
    plan, state = project.plan, project.state
    groups = definitions.groups_of(plan)
    keys, how, there, now, gold, model, *values = together(lambda: caught(lambda: connections.pages(f"workspaces/{state['workspace_id']}/roleAssignments")), lambda: reads_with(project), lambda: descriptions_there(project),
                                                           lambda: project.in_fabric("model"), lambda: caught(lambda: totals_in_gold(project)), lambda: caught(lambda: totals_in_model(project)),
                                                           *[functools.partial(values_of, project, column) for column in groups])
    print(f"Project {plan['project']}, in the workspace {state['workspace']}. Language: {plan['language']}" + (". This is the copy in Production: its roles change in Tests, and come with deploy" if plan.get("copy_of") else ""))
    print("\nWHO IS IN THE WORKSPACE")
    print_keys(keys)
    print(f"who they are, in the button Manage access: {page_of(project)}")
    print("\nWHAT THE REPORT LETS THEM SEE")
    if "model" not in there:
        stop(f"the model is not in Fabric any more: somebody deleted it. Do {'deploy, of the to-production guide (/fabric-starter:to-production),' if plan.get('copy_of') else 'the steps model and report of the new-project guide'} again. "
             "Its roles come back empty, and without the card. Nothing was changed.")
    there_are = print_roles_there(project, now)
    print(f"how the model reads the data: {READS[how]}")
    if how in ("card", "fixed") and not there_are:
        print("WARNING: whoever has the report sees every row, whatever other permissions they have")
    print("\nHOW THE ROWS CAN BE SHARED OUT")
    print("\n".join(f"- by {definitions.label(plan, column)}: {found}" for column, found in zip(groups, values)))
    theirs = [f"{table}.{column}" for table, spec in plan["tables"].items() for column in spec["columns"] if personal(table, column)]
    print("\nCOLUMNS THAT LOOK PERSONAL, only by their names: " + (f"{', '.join(theirs)}. In gold, and so in the report: {', '.join(column for column in groups if personal(table_of(plan, column), column)) or 'none'}" if theirs else "none"))
    print_totals(project, gold, model)
    missing, about = collections.defaultdict(list), said(state)
    for part, name in things(project, WORDS["en"]):
        if not (there.get(name, "") if part == "items" else about.get((part, name))):
            missing[part].append({"items": functools.partial(piece, project), "columns": functools.partial(definitions.label, plan)}.get(part, str)(name or plan["gold"]["table"]))
    print("\nWITHOUT A DESCRIPTION: " + ("; ".join(f"{called} {', '.join(missing[part])}" for part, called in (("items", "the pieces"), ("measures", "the totals"), ("table", "the table"), ("columns", "the columns")) if missing[part]) or "none, everything has one"))
    if tables := access.left_over(project):
        print(f"\nNOTE: {', '.join(tables)} has a list of people that nothing uses any more. apply deletes it")
    if waiting := project.rules_wait():
        print(f"\nNOTE: {waiting}")
    elif access.rule_of(plan) and not access.problems_of(project) and access.is_other(project):
        print("\nNOTE: the list of people of this computer is not the one that Fabric has. Show it with people, and put it with people --yes after their yes")
    elif not there_are and not plan.get("copy_of"):
        print("\nASK: who is going to look at the report, and what does each one have to see?")


def write_again(project):
    """The command that writes the model over what somebody changed in it. In the copy in Production, only deploy can."""
    return ("deploy, with the to-production guide (/fabric-starter:to-production)," if project.plan.get("copy_of") else "apply") + " with --replace"


def goes_now(project, step):
    """What brings to Fabric a change of the plan that it does not have yet. To the copy in Production, only deploy brings it."""
    return "What goes now is " + ("deploy, with the to-production guide (/fabric-starter:to-production)" if project.plan.get("copy_of") else f"the step {step}, of the new-project guide (/fabric-starter:new-project)")


def page_of(project):
    return f"https://app.fabric.microsoft.com/groups/{project.state['workspace_id']}/list"


def print_keys(found):
    """How many people, groups and apps have each key of the workspace. Only how many: who they are is not said here."""
    if isinstance(found, SystemExit):
        return print("not known: " + ("only a Member or an Admin of the workspace can see it" if "answered 403" in str(found) else why(found)))
    count = collections.Counter((one["role"], WHO.get(one["principal"]["type"], ("app", "apps"))) for one in found)
    for key in ("Admin", "Member", "Contributor", "Viewer"):
        if have := [several(count[role, who], *who) for role, who in count if role == key]:
            print(f"- {key}: {', '.join(have)}")
    if len(found) == 1 and found[0]["principal"]["type"] == "User":
        print("nobody else is in it")
    if any(role == "Viewer" and who != ("app", "apps") for role, who in count):
        print("WARNING: a Viewer can read every table through SQL, bronze too, and open the notebooks. Whoever only looks at the report needs the report shared with them, and no key")


def print_roles_there(project, now):
    """The roles that the model has in Fabric, and if they are the ones that this guide put. now: how the model is there, or None if it could not be read."""
    mine = {role["name"]: role for role in roles_in(project.state)}
    files = "\n".join(content.decode("utf-8", "replace") for path, content in now[1].items() if path.startswith("definition/roles/")) if now else ""
    there = [quoted.replace("''", "'") or plain for quoted, plain in re.findall(r"^role (?:'((?:[^']|'')+)'|(.+?))\s*$", files, re.MULTILINE)] if now else list(mine)
    for name in sorted(there, key=[*mine, *there].index):
        print(f"- the role {name}: " + (sees(project.plan, mine[name], WORDS["en"]) if name in mine else "somebody made it in Fabric, and not this guide"))
    if not there:
        print("- it has no roles: whoever sees its data sees every row")
    if gone := [name for name in mine if name not in there]:
        print(f"WARNING: {', '.join(gone)}: this guide put it, and it is not in the model any more. To put it back: {write_again(project)}")
    elif mine and now and project.would_lose("model", now) == "ask":
        print("WARNING: somebody changed the model in Fabric after this guide wrote it. What its roles let them see now, check says it")
    return there


def values_of(project, column):
    """The values of a column of gold, if they are few and they do not say who somebody is."""
    plan = project.plan
    if definitions.groups_of(plan)[column] == "date":
        return "dates, written as YYYY-MM-DD"
    if personal(table_of(plan, column), column):
        return "its values are not shown, because by its name it looks personal"
    name = definitions.dax_column(plan, column)
    found = caught(lambda: rows(project, f"EVALUATE TOPN({FEW + 1}, DISTINCT({name}), {name}, ASC)"))
    if isinstance(found, SystemExit):
        return f"its values are not known now. {why(found)}"
    values = sorted(str(value) for one in found for value in one.values() if value is not None)
    return "its values are not shown, because there are email addresses in them" if any("@" in value for value in values) else ", ".join(values) if len(found) <= FEW else f"it has more than {FEW} values"


def totals_in_gold(project):
    """What each total of the gold table adds up to, {name: number}, as the notebook of its last load left it in the lakehouse: only the ones that gold has. None if its numbers are not there, because
    that load has not ended. They are not kept in state.json, as incremental.totals_now does: look changes nothing."""
    try:
        found = (incremental.read_checks(project, ["gold"])["gold"] or {}).get("totals_in_gold")
    except ValueError:  # the notebook is writing it at this moment
        found = None
    return found and {measure["name"]: found[column] for column, measure in definitions.totals_of(project.plan).items() if column in found}


def totals_in_model(project):
    """What each total adds up to in the model, {name: number}, which is what the report shows. Not the ones that gold does not have yet: the model does not know them either, and with one of those in the
    question it answers none."""
    lacks = project.not_in_gold()
    names = [measure["name"] for measure in project.plan["gold"]["measures"] if measure["name"] not in lacks]
    row = rows(project, "EVALUATE ROW(" + ", ".join(f'"c{place}", [{name}]' for place, name in enumerate(names)) + ")")[0] if names else {}
    return {name: row.get(f"[c{place}]") for place, name in enumerate(names)}  # an empty one does not come in the answer


def print_totals(project, gold, model):
    """If the report says the same as the gold table, total by total. What is not known is said, with its reason: nothing of this stops look."""
    plan, known, matches = project.plan, [found if isinstance(found, dict) else {} for found in (gold, model)], set()
    names = [measure["name"] for measure in plan["gold"]["measures"]]
    print("\nWHAT IT ADDS UP TO, read in Fabric now")
    for name in names:
        in_gold, in_report = (number(found[name], plan["language"]) if name in found else "not known" for found in known)
        match = "not known" if any(name not in found for found in known) else "yes" if build.equal(*(found[name] for found in known)) else "NO"
        print(f"- {name}: {in_gold} in gold, and {in_report} in the report. Match: {match}")
        matches.add(match)
    if "NO" in matches:
        print(f"WARNING: the report does not say the same as gold. If a load is running, wait for it to end, some minutes. If not, refresh the model, {project.name('model')}, in its three dots: Refresh now. Then do look again. "
              f"It is here: {page_of(project)}")
    if isinstance(gold, SystemExit):
        print(f"NOTE: the numbers of gold could not be read now. {why(gold)}")
    elif gold is None:
        print("NOTE: the last load has not left the numbers of gold. If it is running, wait for it to end, some minutes, and do look again. If not, it did not end well: the table-care guide (/fabric-starter:table-care) says why")
    for where, found in (("gold", gold), ("the model", model)):
        if isinstance(found, dict) and (lacks := [name for name in names if name not in found]):
            print(f"NOTE: {where} is not as plan.json says: it does not have {', '.join(lacks)}. {goes_now(project, 'gold')}")
            break  # one thing at a time: gold goes first, and the model after it
    if isinstance(model, SystemExit):
        step, again = project.following()
        print("NOTE: the model did not answer now, and that is why its numbers are missing. "
              + (f"This project is in the middle of a change. {goes_now(project, step)}" if again and step in ("gold", "model") else why(model)))


# ---------------------------------------------------------------- the plan

def draft(folder, roles=None, hide=None, no_roles=False, describe=False, by_person=None, people=None, export=None):
    project = project_of(folder)
    project.stop_if_production()
    plan = project.plan
    if not (roles or hide or no_roles or describe or by_person or people or export):
        stop('draft needs to know what to write: --role "Kitchen: Category = Food" "Accounting: all", --hide "Counter: Sales", --no-roles, --by-person Category --list people.xlsx, --export none or --describe. Nothing was changed.')
    if bool(by_person) != bool(people):
        stop("one rule for everybody needs two things: --by-person, with the column that says what each person sees, and --list, with the file of the people. To change only the people of a list that is in Fabric already, it is people, and not draft. Nothing was changed.")
    rules = access.draft(project, by_person, people) if by_person else dict(part_in(plan, "rules"))
    if no_roles or roles:
        rules.pop("by_person", None)  # roles, or a list: the plan says what goes away
    if no_roles:
        rules.pop("roles", None)
    if roles:
        rules["roles"] = [read_role(plan, text, by_name(rules)) for text in roles]
    if export:
        rules["export"] = export
    if hide and rules.get("by_person"):
        stop("with a list of people, everybody sees the same totals and columns, so --hide does not go with it: it goes with roles. Nothing was changed.")
    known = by_name(rules)
    for text in hide or []:
        name, _, what = text.partition(":")
        if alike(name) not in known or not what.strip():
            stop(f"'{text}' does not say what to hide, and from which role. Write it like this: --hide \"Counter: Sales / Units\", or \"Counter: none\". The roles: {', '.join(role['name'] for role in known.values()) or 'none yet'}. Nothing was changed.")
        known[alike(name)]["hide"] = [] if what.strip().casefold() in NOTHING else [called(plan, one) for one in parts_of(what)]
    if describe:
        rules["describe"] = first_words(project)
    plan["rules"] = rules
    if not rules:
        del plan["rules"]
    definitions.write(project.folder / "plan.json", plan)
    show(plan_written_in=project.folder / "plan.json")
    if describe:
        print("These are only first words, taken from the plan, and only for what had none. Make each one better in plan.json, in rules.describe: what it is, where it comes from, and how often it changes ("
              + ("the load has a schedule" if "pipeline" in project.state.get("schedules", {}) else "the load has no schedule: it runs when somebody starts it") + "). A piece takes 256 letters at most. No names of people, and nothing sensitive.\nNext: plan, and show it to the person. Nothing has been changed in Fabric.")
    elif rules or project.state.get("rules") or access.left_over(project):
        print_plan(project)
    else:
        print("There are no roles and no descriptions now, in the plan or in Fabric.")


def by_name(rules):
    """The roles that are written, {name: role}. One without a name is not here, and the plan says it."""
    roles = rules.get("roles")
    return {alike(role["name"]): role for role in (roles if isinstance(roles, list) else []) if isinstance(role, dict) and isinstance(role.get("name"), str)}


def parts_of(text):
    return [one.strip() for one in re.split(r"\s/\s", text) if one.strip()]


def called(plan, name):
    """A column or a total of gold, as the plan calls it: people say it with accents and capitals, or without them. What is not there stays as it is, and the plan says it."""
    known = {**{alike(definitions.label(plan, column)): column for column in definitions.groups_of(plan)}, **{column: column for column in definitions.groups_of(plan)}, **{alike(one["name"]): one["name"] for one in plan["gold"]["measures"]}}
    return known.get(alike(name), name.strip())


def read_role(plan, text, before):
    """A role, written as "Kitchen: Category = Food / Drinks", or "Accounting: all". One that was there keeps what it hides: nothing is opened without saying it."""
    name, _, what = (part.strip() for part in text.partition(":"))
    column, equal, values = (part.strip() for part in what.partition("="))
    if not name or not (equal and column and values or what.casefold() in EVERYTHING):
        stop(f"'{text}' does not say what a role sees. Write it like this: \"Kitchen: Category = Food\", \"Kitchen: Category = Food / Drinks\" for several values, or \"Accounting: all\". Nothing was changed.")
    return {"name": name, "column": called(plan, column) if equal else None, "values": parts_of(values), "hide": before.get(alike(name), {}).get("hide") or []}


def first_words_of(plan, measure, words):
    """The description of a total: what it adds up, as the plan says it. One with a condition, or with dates, goes in words."""
    calculation, table = measure.get("sum"), plan["gold"]["main"]
    what = calculation if "count" in measure else build.calculation(plan, measure)
    if what == calculation:  # also one that is wrong: the plan says what is wrong in it
        return words["count" if "count" in measure else "sum"].format(what=what, table=table)
    text = words["some rows" if definitions.counts_rows(parse(calculation, all_columns(plan))) else "sum"].format(what=f"({what})" if what.startswith(("if ", "si ")) else what, table=table)
    return text[0].upper() + text[1:]


def first_words(project):
    """A description of each thing that has none, from what the plan says. Whoever knows what the data are makes them better."""
    plan = project.plan
    gold, words, layers = plan["gold"], WORDS[plan["language"]], plan["layers"]
    groups = in_words([definitions.label(plan, column) for column in gold["by"]], words)
    facts = {"project": plan["project"], "groups": groups, "totals": in_words([one["name"] for one in gold["measures"]], words), "table": f"{layers['gold']}.{gold['table']}",
             "layers": in_words([name for layer, name in layers.items() if layer != "gold" or plan["destination"]["type"] == "Lakehouse" and not plan["destination"]["existing"]], words)}
    found = {("table", ""): words["one row"].format(**facts)}
    for kind in project.state["items"]:
        found["items", kind] = words["items"][kind].format(**facts) if kind in words["items"] else definitions.TEXTS[plan["language"]][kind.removesuffix("_notebook")][1]
    for column in definitions.groups_of(plan):
        table = table_of(plan, column)
        day = next((one for one in gold["by"] if definitions.gold_columns(plan)[one] == "date"), "")
        found["columns", column] = words["comes"].format(column=all_columns(plan)[column].get("original", column), table=table) if table else words["month of"].format(column=definitions.label(plan, day))
    for one in gold["measures"]:
        found["measures", one["name"]] = first_words_of(plan, one, words)
    describe = {"items": {}, "table": "", "columns": {}, "measures": {}}
    for (part, name), text in {**{what: text[:256] for what, text in found.items()}, **said(plan)}.items():
        if part == "table":
            describe[part] = text
        else:
            describe[part][name] = text
    return describe


def wrong(project):
    """What has to be corrected in the rules before showing them."""
    if not project.plan.get("rules") and not project.state.get("rules") and not access.left_over(project):  # a list that did not get to the model has to be deleted too
        return ["plan.json has no rules: its part with who sees what, and what each thing is. Run draft first."]
    return build.validate(project.plan) or [f"rules.describe.items has '{kind}', and this project has no such piece in Fabric. Take it out, or make the piece first with its guide."
                                            for part, kind in said(project.plan) if part == "items" and kind not in {"model", *project.state["items"]}] or access.problems_of(project)  # apply makes the model again, if it is not there


def news(project, there, replace=False):
    """What changes in the descriptions, {(part, name): text}, with nothing in it for one that goes away, and the pieces that have another one, which somebody wrote in Fabric: it stays, unless they
    said yes to writing over it. there: the ones that Fabric has now. A piece that is not there any more has no news."""
    wanted, mine, changed, theirs = said(project.plan), said(project.state), {}, []
    for part, name in {**wanted, **mine}:
        now, before, text = there.get(name) if part == "items" else mine.get((part, name), ""), mine.get((part, name), ""), wanted.get((part, name), "")
        if now is None or now == text:
            continue
        if part == "items" and now and now != before and not replace:
            theirs.append(name)
        else:
            changed[part, name] = text
    return changed, theirs


def print_plan(project):
    """What apply will do, for the person to read it before their yes."""
    if problems := wrong(project):
        print("\n" + "\n".join(f"FIX: {problem}" for problem in problems))
        return False
    plan, state = project.plan, project.state
    words, wanted, had, (there, now) = WORDS[plan["language"]], roles_in(plan), roles_in(state), together(lambda: descriptions_there(project), lambda: project.in_fabric("model"))
    (changed, theirs), touched = news(project, there), project.would_lose("model", now) == "ask"
    names, texts, more, lines = things(project, words), said(plan), access.print_export(project), []
    other, gone = access.is_other(project), access.gone_with_it(project)  # the list of people: another one in its file, or a table that nothing uses any more
    same = wanted == had and not changed and not other and not more and not gone
    again = [words["again"]] if had and wanted and definitions.rules_in_model(plan) != definitions.rules_in_model(state) else []
    if access.listed(wanted) and (wanted != had or same or other):
        access.print_rule(project, had, again)
    elif wanted and (wanted != had or same):
        print_roles(project, wanted, had, words, [*again, *gone])
    elif wanted != had:
        how = reads_with(project)
        print("\n" + words["goodbye"].format(project=plan["project"], area=page_of(project), model=project.name("model"), report=project.name("report") if "report" in state["items"] else "", card=words["card is out"] if how == "who" else words["card is in"] if how else ""))
        lines += gone
    else:
        lines += [*([words["stay"].format(roles=in_words([role["name"] for role in had], words))] if had else []), *again, *gone]
    if shown := {what: text for what, text in (texts if same else changed).items() if text}:
        print("\n" + words["texts"].format(project=plan["project"]))
        print("\n".join(f"| {cell(name)} | {cell(shown[what])} |" for what, name in names.items() if what in shown))
        lines = [words["public"], *([words["rest"]] if len(shown) < len(texts) else []), *lines]
    lines += more
    if taken := [names.get(what, what[1]) for what, text in changed.items() if not text]:
        lines.append(words["taken"].format(names=", ".join(taken)))
    if theirs := [piece(project, kind) for kind in theirs if ("items", kind) in texts]:
        lines.append(words["theirs"].format(names=", ".join(theirs)))
    if lines:
        print("\n" + "\n".join(f"- {line}" for line in lines))
    if had and not wanted:
        print("\nWARNING: without roles, whoever can open the report, and sees its data, sees every row\nASK: have they done the first two steps, in that order? apply goes only after they say so")
    if "model" not in there:
        print("\nNOTE: the model is not in Fabric any more: somebody deleted it. apply makes it again, with its roles empty. After it, the step report of the new-project guide goes again")
    elif touched:
        print("\nWARNING: somebody changed the model in Fabric, after this guide wrote it, so what its roles let them see can be another thing now\nASK: can that change go? Only then, apply with --replace: it writes the model as this plan says, and saves first a copy of how it was"
              + (f". It also writes over the description of {', '.join(theirs)}: say it" if theirs else ""))
    print("\nIt is already like this in Fabric: there is nothing to apply." if same and now and not touched
          else "\nThe plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right.")
    return True


def cell(text):
    return " ".join(str(text).split()).replace("|", "\\|")


def print_roles(project, roles, had, words, again):
    """The table of the roles, with the total that each one would see now, and what the person has to know before their yes. had: the ones that there are. again: what to say of them, if the model is written again."""
    plan, total, found, lines = project.plan, project.plan["gold"]["measures"][0]["name"], caught(lambda: numbers(project, roles)), []
    known = not isinstance(found, SystemExit)
    print("\n" + words["roles"].format(project=plan["project"]) + "\n\n" + words["head"].format(total=cell(total)) + "\n|---|---|---|")
    for role in roles:
        print(f"| {cell(role['name'])} | {cell(sees(plan, role, words))} | {words['hidden'] if total in role['hide'] else number(found['role', role['name']][total], plan['language']) if known else '?'} |")
    print(words["none"])
    if known:
        lines += [words["strange"].format(column=definitions.label(plan, column), value=value) for (_, column, value), seen in ((what, seen) for what, seen in found.items() if what[0] == "value") if not seen[""]]
        lines += shared_out(project, roles, found, words)
    if hiding := [role for role in roles if role["hide"]]:
        charts = charts_of(project, words)
        for role in hiding:
            if broken := [title for title, uses in charts if uses & {*role["hide"], *hidden_by(plan, role), *(definitions.to_hide(plan, name) for name in role["hide"])}]:
                lines.append(words["breaks"].format(role=role["name"], hidden=in_words(hidden_by(plan, role), words), charts=", ".join(broken)))
    if gone := [role["name"] for role in had if role["name"] not in [other["name"] for other in roles]]:
        lines.append(words["leaves"].format(roles=in_words(gone, words)))
    lines += [words["nobody"], words["keys"], *again, *([] if had else [words["put"].format(model=project.name("model"))])]
    print("\n" + "\n".join(f"- {line}" for line in lines))
    if not known:
        print(f"\nNOTE: the model did not answer now, and that is why its numbers are missing. {why(found)}")


def behind(project):
    """What each measure of an approach is made of, {name: the totals, the columns and the other measures of its formula}: who cannot see one of them cannot see the measure either. And the names of its KPIs."""
    if not project.plan.get("focus"):
        return {}, ()
    import focus
    import focus_page
    found = {one["name"]: set(re.findall(r"\[([^\[\]]+)\]", one["formula"])) for one in focus_page.measures(project.plan, project.state.get("days"))}
    for _ in range(len(found)):  # a KPI is in the formula of the line under its card, and its totals in its own
        more = {name: uses.union(*(found.get(one, ()) for one in uses)) for name, uses in found.items()}
        if more == found:
            break
        found = more
    return found, [kpi["measure"] for kpi in focus.kpis(project.plan)]


def charts_of(project, words):
    """The charts of the report, as it is in Fabric or, if it cannot be read, on this computer: the title of each one, and the names of the columns and of the totals that it uses, also inside its KPIs. The cards of
    an approach have no title: each KPI in them is one of these."""
    if "report" not in project.state["items"]:
        return []
    (made, kpis), now, found = behind(project), project.in_fabric("report"), []
    for path, content in sorted((now[1] if now else build.files_of(project.files("report"))).items()):
        if path.endswith("/visual.json"):
            chart = json.loads(content)
            title, uses = re.search(r'"title": \[\{"properties": \{.*?"text": \{"expr": \{"Literal": \{"Value": ("(?:[^"\\]|\\.)*")', json.dumps(chart)), used_in(chart)
            if not title and (inside := [name for name in kpis if name in uses]):
                found += [(name, {name}) for name in inside]
            else:
                found.append((json.loads(title.group(1)).strip("'").replace("''", "'") if title else words["card" if chart.get("name") == "totals" else "chart"], uses))
    return [(title, uses.union(*(made.get(name, ()) for name in uses))) for title, uses in found]


def used_in(part):
    """The names of the columns and of the totals that a part of a report uses."""
    if isinstance(part, dict):
        return ({part["Property"]} if isinstance(part.get("Property"), str) else set()).union(*map(used_in, part.values()))
    return set().union(*map(used_in, part)) if isinstance(part, list) else set()


# ---------------------------------------------------------------- in Fabric

def apply(folder, replace=False):
    project = access.project_of(folder)
    project.stop_if_production()
    with incremental.one_at_a_time(project, "apply"):
        if problems := wrong(project):
            stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
        project.begin()
        project.replace, had, was, wrote = replace, roles_in(project.state), project.state["items"].get("model"), False
        cut = (project.state.get("running") or {}).get("step") == "model"  # the last apply wrote the model, and did not see its totals
        if not access.before_the_model(project):
            return
        if definitions.rules_in_model(project.plan) or definitions.rules_in_model(project.state):
            now = None if cut or not was or project.rules_wait() else project.in_fabric("model")
            touched = project.would_lose("model", now) == "ask"
            if wrote := not now or touched and replace:  # there is something to write in it, or somebody deleted it
                with part_of("apply"), access.with_its_list(project):
                    build.step(project, "model")
                if "report" in project.state["items"] and (report := project.in_fabric("report")) and not project.reads_its_model("report", report):
                    print("NOTE: the model was not in Fabric any more, and now there is another one. The report still looks for the old one: do the step report of the new-project guide again. "
                          "The roles of the new one are empty, and it does not use the card yet: those are steps of share")
            elif touched:
                print(f"WARNING: somebody changed {project.name('model')} in Fabric, after this guide wrote it. It was not touched, so its roles may not be the ones of the plan. ASK if that change can go. Only then: apply with --replace, which saves first a copy of how it is")
            else:
                print(f"{project.name('model')} already has its part of the plan")
        access.settle(project)
        if project.of_another_plan("model") and not project.of_another_plan("gold") and not project.rules_wait():  # an apply before this one wrote it, and the model could not read a new table yet. Without its totals, that step did not end, and nothing that comes after it would begin
            with part_of("apply"), access.with_its_list(project):
                build.step(project, "model")
        access.clear(project)
        access.carry_export(project, replace)
        describe(project, replace)
    roles = roles_in(project.state)
    if roles and (roles != had or cut or wrote and (replace or project.state["items"]["model"] != was)):  # with other words in it, and the same roles, there is nothing new to ask
        print(f"The model has its roles: {', '.join(role['name'] for role in roles)}")
        show(next_step="check. It asks the model as if it were each role, and it needs no other yes")
    elif had and not roles:
        print("WARNING: the model has no roles now. Whoever can open the report, and sees its data, sees every row")
    if old := star.changed_roles(project):
        print(old)


def describe(project, replace=False):
    """Put in Fabric what each piece is, one by one, and write down each one when Fabric has it: if this is cut, the next time it goes on with the others.
    In the copy in Production only deploy can do it, as everything there: inside build.deploying."""
    project.stop_if_production()
    wanted, mine, there, gone, failed, done = said(project.plan), said(project.state), descriptions_there(project), [], {}, []
    changed, theirs = news(project, there, replace)
    for kind in [name for part, name in {**wanted, **mine} if part == "items"]:
        text = wanted.get(("items", kind), "")
        if ("items", kind) in changed:
            in_time()
            if there[kind] not in ("", mine.get(("items", kind), "")):  # somebody wrote it in Fabric, and they said yes to writing over it
                project.keep_copy(kind, {"description.txt": there[kind].encode("utf-8")}, f"{piece(project, kind)} had another description in Fabric.")
            answer = caught(lambda: api("fabric", project.item(kind), {"description": text}, method="patch"))
            if isinstance(answer, SystemExit) or ((answer or {}).get("description") or "") != text:
                failed.setdefault(why(answer) if isinstance(answer, SystemExit) else "Fabric did not keep it.", []).append(piece(project, kind))
                continue
            done.append(text)
            print(f"  {piece(project, kind)}: {'its description is in Fabric' if text else 'without a description'}", flush=True)
        elif text and kind not in there:
            gone.append(piece(project, kind))
            continue
        elif kind in theirs and text:
            continue
        if mine.get(("items", kind), "") != text:
            write_down(project, kind, text)
    if gone:
        print(f"WARNING: not in Fabric any more, because somebody deleted it: {', '.join(gone)}. The guide that made it can make it again. Then, apply")
    if theirs := [piece(project, kind) for kind in theirs if ("items", kind) in wanted]:
        print(f"NOTE: not touched, because somebody wrote another description in Fabric: {', '.join(theirs)}. If the person prefers the one of the plan: apply with --replace")
    if failed:
        stop("could not write the description of " + "\n".join(f"{', '.join(names)}. {problem}" for problem, names in failed.items()) + "\nThe other ones are written. Do apply again: it goes on with the ones that are missing.")
    if written := [text for text in done if text]:
        print(f"{several(len(written), 'description')} written in Fabric")
    elif wanted and not (done or theirs or gone):
        print("The pieces already have their descriptions")


def write_down(project, kind, text):
    """What a piece is, now that Fabric has it. Without empty parts: status looks at them to know what the project has."""
    rules = project.state.pop("rules", None) or {}
    items = {**((rules.get("describe") or {}).get("items") or {}), kind: text}
    about = {**(rules.get("describe") or {}), "items": {name: one for name, one in items.items() if one}}
    rules = {**rules, "describe": {part: one for part, one in about.items() if one}}
    if rules := {part: one for part, one in rules.items() if one}:
        project.state["rules"] = rules
    project.save()


def is_hidden(names, query, answer, everybody):
    """If a role cannot see something, by what the model answers to its question: True, False or, if nobody knows, why. An error is not enough: without time, or without a permission, there is one too.
    It has to say that there is no such thing or, in other words or in another language, name it and no other problem. And whoever has no role has to see it.
    names: the ones that it can have in the model. everybody: the answer to the same question without a role."""
    if not isinstance(answer, str):
        return False
    if isinstance(everybody, str):
        return everybody
    told = answer.replace(query, "").replace("''", "'").replace("]]", "]").casefold()
    named = any(one in told for name in names for one in (f"'{name.casefold()}'", f"[{name.casefold()}]"))
    return True if NOT_THERE.search(told) or named and not ANOTHER.search(told) else answer


def check(folder):
    """Ask the model as if it were each role, in a temporary notebook, and compare with what the plan said."""
    project = project_of(folder)
    plan, roles, language = project.plan, roles_in(project.state), project.plan["language"]
    if not roles:
        stop("the model has no roles, so there is nothing to check. Nothing was changed.")
    if waiting := project.rules_wait():
        print(f"NOTE: {waiting}. This checks the ones that the model has now")
    if one := access.listed(roles):
        return access.check(project, one)
    if problems := build.wrong_rules({**plan, "rules": {"roles": roles}}):  # the columns or the totals of the plan are not the ones of these roles
        stop(f"plan.json has changed since these roles were put in the model, so there is nothing to compare with. {problems[0]} Nothing was changed. Do plan: it says what goes now.")
    found = caught(lambda: numbers(project, roles))
    if isinstance(found, SystemExit):
        step, again = project.following()
        stop("the model did not say its numbers, so there is nothing to compare with. Nothing was changed. "
             + (f"This project is in the middle of a change: its step {step} is missing. Finish it, and do this again." if again and step in ("gold", "model") and not plan.get("copy_of") else why(found)))
    totals, visible, questions = definitions.totals_of(plan), {}, {}
    for role in roles:
        hidden = dict.fromkeys(definitions.to_hide(plan, name) for name in role["hide"])
        visible[role["name"]] = [measure["name"] for column, measure in totals.items() if column not in hidden]
        asked = {"rows": f"COUNTROWS({definitions.quote(plan['gold']['table'])})", **{f"m{place}": f"[{name}]" for place, name in enumerate(visible[role["name"]])}}
        questions[role["name"], ""] = "EVALUATE ROW(" + ", ".join(f'"{name}", {dax} + 0' for name, dax in asked.items()) + ")"  # + 0: nothing is a zero, and not an empty one
        for column in hidden:
            asked = f"[{totals[column]['name']}]" if column in totals else f"COUNTROWS(DISTINCT({definitions.dax_column(plan, column)}))"
            questions[role["name"], column] = questions[None, column] = f'EVALUATE ROW("hidden", {asked} + 0)'  # also without a role: whoever has none has to see it
    print(f"A temporary notebook asks {project.name('model')} as if it were each role. It takes about two minutes...", flush=True)
    code = (f"# The model as it was written the last time: {project.sent('model')}\n"  # after another apply this is another question, and nobody takes the answer to the one of before
            f"MODEL, WORKSPACE = {json.dumps(project.state['items']['model'])}, {json.dumps(project.state['workspace_id'])}\nQUESTIONS = {json.dumps(json.dumps([[role, query] for (role, _), query in questions.items()]))}\n{CHECK}")
    answers = dict(zip(questions, run_once(project.state["workspace"], code)))
    by_hand = f"by hand, once the model uses the card (step 4 of share: before that, Fabric does not test a role): in the workspace, the three dots of {project.name('model')}, Security, the three dots of each role, Test as role. It is here: {page_of(project)}"
    if all(isinstance(answers[role["name"], ""], str) for role in roles):
        stop(f"the model could not be asked as if it were a role, so nobody has checked the filter yet. {why(answers[roles[0]['name'], ''])}\nIt can be that this account is not an Admin of the workspace: anybody else can only ask like the roles that they are in. "
             "Or that the capacity does not let anybody ask it from outside (its XMLA endpoint), which only its administrator changes. Or that the workspace has an old runtime of Spark. "
             f"To check it {by_hand}")
    matches = set()
    for role in roles:
        answer, names, closed = answers[role["name"], ""], visible[role["name"]], {}
        if isinstance(answer, str):
            print(f"{role['name']}: it could not be asked ({why(answer)}). Match: not known")
            matches.add("not known")
            continue
        for name, called_so in zip(role["hide"], hidden_by(plan, role)):
            column = definitions.to_hide(plan, name)
            closed[called_so] = is_hidden({called_so, definitions.name_in_model(plan, column)}, questions[None, column], answers[role["name"], column], answers[None, column])
        expected = [found["role", role["name"]][name] for name in ["", *names]]
        same = len(answer) == len(expected) and all(map(build.equal, answer, expected))
        seen = [f"{name} {number(one, language)}" + ("" if build.equal(one, other) else f", and it has to be {number(other, language)}") for name, one, other in zip(names, answer[1:], expected[1:])]
        seen += [f"{', '.join(those)} {what}" for state, what in ((True, "hidden, as it has to be"), (False, "has to be hidden, and it is not")) if (those := [name for name, one in closed.items() if one is state])]
        seen += [f"it is not known if {name} is hidden ({why(one)})" for name, one in closed.items() if isinstance(one, str)]
        match = "NO, something is wrong" if not same or False in closed.values() else "yes" if all(one is True for one in closed.values()) else "not known"
        print(f"{role['name']}: {', '.join(seen)}. Match: {match}")
        matches.add(match)
    if matches != {"yes"}:
        sure, touched = "NO, something is wrong" in matches, project.would_lose("model", project.in_fabric("model")) == "ask"
        stop(("some role does not see what it has to" if sure else "the model did not answer everything, so nobody knows yet if each role sees what it has to") + ". Do not share the report yet. "
             + (f"Somebody changed the model in Fabric, after this guide wrote it. ASK if that change can go. Only then: {write_again(project)}, and check." if touched
                else "Do check again, in case the data was loading at the same time. If it says the same, nobody should use the report until it is right." if sure else f"Do check again. If it says the same, check it {by_hand}"))
    for line in shared_out(project, roles, found, WORDS["en"]):
        print(line)
    print("This checks the filter. That each person can open the report is another matter: the steps of share")
    show(next_step="share. It gives the five steps that only they can do, with their links")


def share(folder):
    """The steps that nobody can do from here, in their order: the people go in their roles before the model begins to show its data to everybody."""
    project = project_of(folder)
    plan, state, words = project.plan, project.state, SHARE[project.plan["language"]]
    if roles_in(plan) != roles_in(state):
        stop("the roles of the plan are not in the model yet. Show them with plan, and put them with apply after their yes. Nothing was changed.")
    if "report" not in state["items"]:
        stop("this project has no report in Fabric yet. Do the step report of the new-project guide first. Nothing was changed.")
    roles, lakehouse = roles_in(state), state["destination"]["type"] == "Lakehouse"
    facts = {"project": plan["project"], "area": page_of(project), "workspace": state["workspace"], "place": state["destination"]["name"], "place_link": project.link("lakehouse" if lakehouse and state["destination"]["ours"] else "destination"),
             "table": f"{plan['layers']['gold']}.{plan['gold']['table']}", "door": words["door"], "model": project.name("model"), "report": project.link("report"), "roles": ", ".join(role["name"] for role in roles)}
    if one := access.listed(roles):  # the card reads the list too: without it, the rule cannot work
        facts["table"] = words["and the list"].format(table=facts["table"], listed=access.table_in(plan, one["list"]))
    print("\n" + "".join(words[part] for part in ("start", "lakehouse" if lakehouse else "other", "one role" if one else "roles" if roles else "no roles", "end", *(["one check"] if one else []))).format(**facts))
    print("\nNothing was changed. Next: copy the steps to the person word for word. This guide cannot see if they are done: look says how the model reads the data now")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("look", "draft", "plan", "apply", "people", "check", "share", "closed"):
        commands.add_parser(name).add_argument("folder")
    one = commands.choices["draft"].add_mutually_exclusive_group()
    one.add_argument("--role", nargs="+")
    one.add_argument("--no-roles", action="store_true")
    one.add_argument("--by-person")
    for name in ("draft", "people"):
        commands.choices[name].add_argument("--list")
    commands.choices["people"].add_argument("--yes", action="store_true")
    commands.choices["draft"].add_argument("--hide", nargs="+")
    commands.choices["draft"].add_argument("--export", choices=list(definitions.EXPORT))
    commands.choices["draft"].add_argument("--describe", action="store_true")
    commands.choices["apply"].add_argument("--replace", action="store_true")
    args = parser.parse_args()
    if args.command == "draft":
        draft(args.folder, args.role, args.hide, args.no_roles, args.describe, args.by_person, args.list, args.export)
    elif args.command == "plan":
        project = project_of(args.folder)
        project.stop_if_production()
        sys.exit(not print_plan(project))
    elif args.command == "apply":
        apply(args.folder, args.replace)
    elif args.command == "people":
        access.people(args.folder, args.list, args.yes)
    else:
        {"look": look, "check": check, "share": share, "closed": access.closed}[args.command](args.folder)


if __name__ == "__main__":
    speak()
    main()
