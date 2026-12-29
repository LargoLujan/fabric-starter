# Fabric starter

[English](README.md) · [![Tests](https://github.com/LargoLujan/fabric-starter/actions/workflows/tests.yml/badge.svg)](https://github.com/LargoLujan/fabric-starter/actions/workflows/tests.yml)

Monta un proyecto de datos pequeño en Microsoft Fabric con Claude Code, desde cero. Tú dices qué necesitas, con palabras corrientes. Claude te propone la tecnología y te dice por qué, te enseña un mapa del proyecto entero y lo monta paso a paso. Tú das el sí a cada paso y lo compruebas.

Funciona con tus datos. Si no tienes, trae las ventas de un café pequeño, que son inventadas.

**Empieza aquí: [la página web](https://manuellujanvilchez.onrender.com/fabric-starter/es/).** Va de principio a fin, en diecisiete etapas, y cada paso dice dónde estás, qué haces, qué contesta Claude y qué comprobar:

1. **Prepáralo todo.** Marcas lo que ya tienes, te da los comandos para instalar lo que te falta y te escribe el que abre tu proyecto.
2. **Tu primer proyecto**, con las ventas del café.
3. **Con tus datos**: ficheros, una base de datos, SharePoint o una API.
4. **Cargas que se hacen solas**: solo lo nuevo, con su horario y un correo si falla.
5. **Datos en directo**: las ventas, mientras llegan.
6. **Quién ve qué**: un solo informe, y cada persona ve su parte.
7. **Orden y confianza**: cuál es el informe bueno, de dónde sale y a quién preguntar.
8. **Tus versiones, con Git**: ver qué ha cambiado, y volver a lo que funcionaba.
9. **De pruebas a producción**: cambiar el informe sin que nadie se lo encuentre a medias.
10. **Un informe con tu estilo**: qué cuenta, con uno de diez enfoques, y cómo se ve, con uno de doce estilos, los colores de tu marca o los de tu logo.
11. **Un modelo que contesta más**: el mes anterior, el total del año y qué parte es de cada cosa, en un informe con varias páginas.
12. **Un informe para imprimir**: una hoja con tus totales, que sale igual cada vez, en PDF o en papel.
13. **Una sola regla para todos**: una lista dice qué ve cada persona, y cambiar la lista es todo lo que haces.
14. **Pregunta tú a tus datos**: la misma pregunta en SQL, en KQL y en DAX, y cómo guardarla con un nombre.
15. **Reparte tu informe**: una aplicación con un público para cada grupo, un correo que llega solo, y otra persona que hace su informe con tu modelo.
16. **Cuando tu modelo crece**: dónde están los datos cuando el informe pregunta, cómo se mide qué tarda, los remedios baratos y lo que no tiene vuelta atrás.
17. **Datos de otro sitio, sin copiarlos**: un acceso directo a otro lakehouse, quién puede leer lo que hay detrás, y una regla que te escribe cuando pasa algo.

La misma guía está [aquí en GitHub](guide/es.md).

¿Ya trabajas con Fabric? El siguiente paso es [Claude Code para Microsoft Fabric](https://github.com/LargoLujan/claude-code-for-fabric/blob/main/README.es.md): Claude en tu trabajo de cada día con Fabric, con producción protegida de los descuidos.

<img src="images/flow-es.svg" width="860" alt="Claude hace unas pocas preguntas y enseña un plan. Después monta bronze, silver, gold, el modelo semántico, el informe y el pipeline, paso a paso: dices que sí a cada uno, y cada uno enseña su comprobación.">

## Qué te pregunta

Lo primero, el idioma: español o inglés. Después, qué tienes y qué necesitas:

1. **¿Dónde están los datos?** Un fichero (CSV, Excel, JSON o Parquet, o varios que son la misma tabla, como uno por mes), una dirección web, una tabla que ya está en Fabric o cualquier cosa detrás de una conexión: una base de datos, SharePoint, una API... O el ejemplo, para verlo funcionar casi sin preguntas.
2. **¿Qué necesitas?** Cuatro preguntas en palabras corrientes: cuánto puedes esperar para ver un dato nuevo, qué les pasa a tus datos con el tiempo, quién va a usar el resultado y si quieres ver el código. Claude propone la tecnología, y te dice por qué esa y cómo funciona.
3. **El mapa.** El proyecto entero antes de crear nada. Puedes cambiar una respuesta y ver cómo cambia. La web también te lo enseña, en el [paso 5 de la etapa 1](https://manuellujanvilchez.onrender.com/fabric-starter/es/#step-5).
4. **¿Qué quieres saber, dónde lo montamos y cómo se llama?** Ves todos los nombres antes de que exista nada, y puedes cambiarlos.

Lo que ya has contestado no se vuelve a preguntar. Si vienes de la web, su comando trae tus respuestas y Claude pregunta solo lo que queda. Y cuando llega el turno de los datos en directo o de cargar solo lo nuevo, Claude sigue desde ahí.

Para una tabla de Fabric valen los nombres, los códigos o la dirección de su página en el navegador. Si la tabla está en otro esquema, te dice dónde.

Con varias tablas, une cada una a la principal o a otra ya unida (ventas → productos → categorías), también cuando las columnas se llaman distinto. Si dos tienen una columna con el mismo nombre, como nombre, te lo dice, y cada una puede llevar el de su tabla: nombre_producto y nombre_categoria.

<img src="images/conversation-es.svg" width="520" alt="Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.">

## Las conexiones, paso a paso

Una conexión es la dirección de un origen junto con su inicio de sesión, y Fabric guarda las dos cosas. Es donde mucha gente se atasca al empezar, así que Claude lo hace contigo:

<img src="images/connection-es.svg" width="860" alt="Las conexiones, paso a paso: Claude busca las tuyas, pregunta a Fabric qué pide el tipo, la crea si no lleva contraseña o te da los pasos si la lleva, y eliges las tablas.">

1. Busca las que ya tienes.
2. Si no hay ninguna, le pregunta a Fabric qué necesita ese tipo (hay más de 300) y te explica cada campo.
3. Si el origen no pide inicio de sesión, crea la conexión. Si lo pide, te da los pasos y la contraseña la escribes tú en Fabric, nunca en el chat.
4. Te enseña las tablas que hay detrás y eliges.

¿No tienes ningún origen para practicar? Hay uno público, sin contraseña, y Claude sabe su dirección.

Estos los abre solo: SQL Server, Azure SQL y base de datos SQL de Fabric, PostgreSQL, MySQL, Oracle, OData, web (CSV, Excel, JSON), SharePoint (ficheros y listas), Azure Blob y Data Lake, lakehouse y warehouse. Para los demás, Claude escribe la consulta y te la enseña. Lo que he probado de principio a fin es SQL Server y la base de datos SQL de Fabric (con mi propia cuenta, y con usuario y contraseña por una puerta de enlace), OData, la web (un CSV, y una API que responde en JSON) y una lista de SharePoint. Y, sin conexión, ficheros CSV, Excel, JSON y Parquet, un CSV de una web y tablas de Fabric. Los otros van por el mismo camino, pero no he tenido uno para probar: si alguno falla, [abre una incidencia](https://github.com/LargoLujan/fabric-starter/issues).

Una API que responde en JSON se lee con todas sus páginas. Si la respuesta trae la dirección de la página siguiente, la sigue sola. Si no, Claude escribe en la dirección la parte que cambia de una página a otra: `page={1+1}`, `offset={0+100}` o `cursor={next}`. Se leen todas sus páginas, por ejemplo, en estas API públicas: Northwind (OData), Rick and Morty, PokeAPI, JSONPlaceholder, GitLab y Bluesky. Si una página se repite, o hay más de 1000, se para y no guarda nada. Mira siempre cuántas filas entran: con solo la primera página faltan datos, y no sale ningún error.

## Qué te queda

| Paso | Qué es |
|---|---|
| Bronze | Los datos tal como llegaron |
| Silver | Los mismos datos, limpios: sin filas repetidas y cada columna con su tipo |
| Gold | Una tabla pequeña con la respuesta, en el sitio que elegiste |
| Modelo semántico | Los nombres de los totales, para Power BI |
| Informe | Una página con los totales y sus gráficos |
| Pipeline | Todo otra vez, con un botón |

Cada paso trae su comprobación: cuántas filas entraron, cuántas salieron y por qué, y si los totales son los mismos de una capa a la siguiente. Con ficheros, también los mismos que los calculados en tu ordenador, sin Fabric.

## Antes de empezar

- Un ordenador con Windows.
- Un área de trabajo de Fabric con capacidad. Vale la prueba gratuita.
- Para compartir el informe con otras personas, y para la hoja que se imprime, una licencia de Power BI: de pago, como Power BI Pro, o su prueba gratuita.
- Un plan de pago de Claude o una cuenta de Claude Console. El plan gratuito no incluye Claude Code.
- [Visual Studio Code](https://code.visualstudio.com/), gratuito, con [la extensión Claude Code](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code), de Anthropic. Ahí está el chat.
- El programa [Claude Code](https://code.claude.com/docs), que instala esta guía, y Git, que usa para descargarla.
- Python, de la 3.10 a la 3.14, y la CLI de Fabric: `pip install ms-fabric-cli` y después `fab auth login`.

¿Te falta algo? El [paso 2 de la página web](https://manuellujanvilchez.onrender.com/fabric-starter/es/#step-2) te da los comandos para instalarlo.

## Instalarlo

En el terminal de VS Code (menú **Terminal → New Terminal**, Nuevo terminal):

```
claude plugin marketplace add LargoLujan/fabric-starter
claude plugin install fabric-starter@fabric-starter
```

Abre una carpeta para tus proyectos (**File → Open Folder**, Archivo → Abrir carpeta), pulsa **Claude Code** abajo a la derecha y pega en el chat:

```
/fabric-starter:new-project
```

Es lo más seguro. También puedes decirle sin más «guíame para montar algo en Fabric», pero los modelos más pequeños no siempre se dan cuenta. Si te pide permiso para ejecutar el programa de la guía, dáselo para toda la sesión.

## Cargar solo lo nuevo

Cuando el proyecto está hecho, un segundo comando se ocupa de los datos que llegan después: lo cambia para que cada carga traiga solo lo nuevo (una carga incremental): un fichero nuevo, las filas añadidas o cambiadas, las filas borradas en el origen. Se pega en el chat con Claude:

```
/fabric-starter:new-data
```

Hace tres preguntas por tabla (qué es nuevo, si una fila puede cambiar, si se pueden borrar filas), enseña un plan, reescribe los cuadernos y el pipeline, y hace la primera carga, que es completa. A partir de ahí, cada carga enseña lo que tenía cada capa, lo que llegó y lo que hay ahora, y los mismos datos escritos de las tres formas:

| | Reescribir (overwrite) | Añadir (append) | Actualizar (merge, upsert) |
|---|---|---|---|
| Qué hace | Lo escribe todo otra vez | Añade las filas nuevas al final | Añade las nuevas, cambia las que cambiaron y puede borrar las que se fueron |
| Dónde | Gold, mientras es pequeña | Bronze: la historia de lo que llegó | Silver: una fila por clave, en su última versión |

Con una API, su dirección puede pedir además solo lo nuevo, como `updated_since=...`, para que solo viaje eso.

Una tabla cuyas filas cambian puede guardar además su historial (SCD tipo 2): un cambio cierra la versión que valía y abre otra nueva, con sus fechas, y no se borra nada. Gold une entonces cada fila con la versión que valía en su día: si un producto cambia hoy de categoría, las ventas de antes se quedan con la que tenían.

Con el ejemplo, el café tiene un segundo día: seis ventas nuevas y una venta del día anterior corregida. Merge deja el total bueno; append cuenta dos veces la venta corregida; reescribir solo con el fichero nuevo pierde el primer día. Una segunda ejecución no encuentra nada nuevo y no escribe nada. Gold puede estar en el lakehouse, en un warehouse o en una base de datos SQL: en los dos últimos, los días que cambiaron pasan por un `MERGE` en T-SQL.

## Datos que no paran de llegar

Hay datos que no llegan una vez al día: ventas, pedidos, sensores. Un tercer comando les abre una segunda entrada, con Spark Structured Streaming, sin cambiar la carga de siempre. También se pega en el chat:

```
/fabric-starter:live-data
```

Empieza por la pregunta que lo decide todo: ¿cuánto puedes esperar para ver un dato nuevo? (si la contestaste al empezar, no la repite). Si te basta con una vez al día, te lo dice, y no lo necesitas. Si no, pregunta cuándo pasó cada evento, qué dato no se repite nunca y con cuánto retraso puede llegar uno. Después añade un cuaderno con sus propias tablas, que funciona de dos maneras:

| | Ponerse al día (`run`) | Quedarse encendido (`on`) |
|---|---|---|
| Qué hace | Recoge lo que llegó desde la última vez y se apaga | Mira si hay ficheros nuevos cada pocos segundos |
| Cuándo se apaga | Al terminar | A los minutos que digas, o antes si no llega nada |
| Para qué sirve | Cada pocos minutos, o cada hora | Para mirarlo mientras pasa. Gasta capacidad todo ese rato |

Con el ejemplo, el café manda sus ventas poco a poco. Una llega tarde y todavía cuenta, otra llega cuando sus cinco minutos ya están cerrados, otra llega dos veces y otra viene sin su hora. Cada ejecución dice qué entró, qué no y por qué, y lo compara con los ficheros, sin Fabric. Por el camino ves qué es un punto de control (checkpoint), un tramo (window) y una marca de agua (watermark), con tus propios números.

<img src="images/live-es.svg" width="860" alt="Tres caminos. Uno: ficheros en una carpeta, un cuaderno de Spark y las tablas del lakehouse. Dos: una aplicación, un Eventstream que deja los eventos en bronze y el cuaderno de Spark. Tres: una aplicación, un Eventstream y un Eventhouse, que limpia y suma él solo.">

Los eventos pueden llegar de tres maneras. Como ficheros que algo deja en una carpeta, que es lo más sencillo. O por un **Eventstream**, cuando una aplicación, un dispositivo u otro servicio los envía uno a uno: los deja en bronze en unos segundos, sin código, y Spark sigue desde ahí. Mientras llegan eventos, gasta capacidad. `pause` lo cierra, y lo que se envíe espera, un día como mucho; si se sigue enviando, también gasta. O por ese Eventstream hasta un **Eventhouse**, una base de datos KQL: limpia cada evento al entrar, lo guarda una sola vez y suma los tramos cada vez que alguien pregunta, así que no hay cuaderno que encender, y un evento tardío siempre cuenta. Es para hacer muchas preguntas sobre los últimos minutos, entre millones de eventos.

## Cuando ya está montado

Cada carga deja más ficheros en las tablas. Con los meses se leen más despacio y ocupan más. Un cuarto comando las cuida, y va en el chat como los otros:

```
/fabric-starter:table-care
```

Mira cada tabla y dice cuántos ficheros tiene, cuántos son pequeños y cuánto ocupan los viejos. Si todavía no hace falta nada, te lo dice. Si hace falta, te enseña un plan y añade un cuaderno que junta los ficheros pequeños (`OPTIMIZE`), da a gold el orden que mejor lee Power BI (V-Order) y borra lo que ninguna versión de los últimos días usa (`VACUUM`), con los números de antes y de después. Las filas no cambian.

También puede hacer que Fabric ejecute esto, el pipeline o los datos en directo él solo, a la hora que digas, y contarte qué ha fallado en el proyecto, desde cuándo y por qué.

## Cuidarlo: permisos, versiones y producción

Cuando ya funciona, y lo miran otras personas, hay tres comandos más. Cada uno mira primero, y no cambia nada en Fabric hasta que se lo pides. **Están probados en Fabric,** menos lo que dice la guía al principio de cada etapa.

**Quién ve qué.** Un solo informe, y cada persona ve su parte. Se pega en el chat, como los otros:

```
/fabric-starter:data-rules
```

Claude pone los roles dentro del modelo, y le pregunta qué ve cada uno. Compartirlo lo haces tú en Fabric: te da los pasos, en orden y con sus enlaces. También le pone una descripción a cada pieza y a cada total.

**Tus versiones.** El código de cada pieza, guardado con Git en tu ordenador. También en el chat:

```
/fabric-starter:save-versions
```

Te enseña la línea que ha cambiado, y vuelve a la versión que funcionaba. Los datos no van en Git: después de volver, se repite la carga. Si quieres, sube una copia a un repositorio privado de GitHub.

**De pruebas a producción.** El mismo proyecto en otra área de trabajo, para la gente. Y también en el chat:

```
/fabric-starter:to-production
```

La primera vez monta Producción. Después lleva allí cada cambio, cuando ya lo has mirado. Compara los totales, y comprueba que ninguna pieza de Producción lea los datos de Pruebas.

## Mejorarlo: tu estilo, un modelo que contesta más, una hoja para imprimir, una sola regla para todos, tus propias preguntas, una aplicación para repartirlo, qué hacer cuando tu modelo crece y datos de otro sitio sin copiarlos

**Esto es nuevo, y todavía está sin probar en Fabric.** Lo que hace Claude funciona en mi ordenador, con un programa que imita a Fabric. Lo que se hace con botones sale de las páginas de Microsoft, y falta pulsarlos. Si algo no sale, [abre una incidencia](https://github.com/LargoLujan/fabric-starter/issues).

**Un informe con tu estilo.** Mira tus datos, y te dice qué números merece la pena sacar. Hay diez enfoques: ventas en tienda, venta por internet, marketing, finanzas, personas, riesgos laborales, alumnado, operaciones, atención al cliente y almacén. Cada uno trae sus gráficos. Después eliges cómo se ve: doce estilos, los colores de tu marca o los de tu logo. Se pega en el chat, como los otros:

```
/fabric-starter:report-style
```

Tus datos no cambian. ¿Falta algún número? Te dice qué dato necesita. Y mide que la letra se lea y que los colores se distingan, también con daltonismo.

<img src="images/approaches-es.svg" width="720" alt="Cuatro de las diez páginas, en pequeño: Riesgos laborales, Venta por internet, Finanzas y Alumnado. Cada una lleva otros gráficos, en otro orden.">

**Un modelo que contesta más.** ¿Vendes más que el mes pasado? ¿Qué parte es del café? Monta un segundo modelo, en estrella, y un informe con varias páginas que lo contesta. El de siempre se queda como está. Se pega en el chat:

```
/fabric-starter:better-model
```

Sus totales se comparan con los de tu modelo de siempre, y cada cuenta nueva se comprueba aparte.

**Un informe para imprimir.** Tus totales en una hoja, con las fechas que pides, y un PDF igual cada vez. En Fabric se llama informe paginado. Se pega en el chat:

```
/fabric-starter:print-report
```

Comprueba que la hoja suma lo mismo que tu modelo. Y te da el enlace de un PDF ya preparado: «el de noviembre, solo la bebida».

**Una sola regla para todos.** Con muchas personas, un rol para cada grupo no hay quien lo cuide. Aquí hay un solo rol, y una lista en un Excel dice qué ve cada una. No es un comando nuevo: se lo pides a `/fabric-starter:data-rules`. Los correos no salen en el chat, ni en tu proyecto. Y puedes preguntarle si tu informe está cerrado de verdad.

**Pregunta tú a tus datos.** Un día te preguntan algo que el informe no dice. Aquí escribes tú la pregunta, en los tres idiomas de Fabric: SQL para las tablas, KQL para lo que llega en directo y DAX para el modelo. Es la misma en los tres, con el número que tiene que salir. No hay comando nuevo. Claude te la escribe si quieres, y te explica cada línea antes de que la lances.

**Reparte tu informe.** Juntas el informe y la hoja en una aplicación: un solo enlace, y un público para cada grupo. Aquí no hay comando, porque son botones de Fabric y los pulsas tú. La guía te dice cuáles, qué licencia hace falta en cada caso y qué ve cada persona. También cómo pedir que el informe llegue por correo, qué es cada fichero de tu proyecto, y cómo dejar que otra persona haga su informe con tu modelo.

**Cuando tu modelo crece.** El café va rápido con 370 ventas. La guía te cuenta qué mirar cuando son millones: dónde están los datos, qué hace de verdad el botón de actualizar, cuánto cabe en tu capacidad y cómo se mide qué gráfico tarda. Aquí no hay comando, y con el café solo se mira. Después vienen cinco remedios baratos, la misma cuenta escrita de dos maneras, y tres cosas para modelos grandes: recargar solo los días nuevos, el formato grande y juntar tablas de dos sitios.

**Datos de otro sitio, sin copiarlos.** Haces un lakehouse que lee la lista de productos de otro, sin copiarla, y lo compruebas desde SQL y desde un cuaderno. Aquí no hay comando, porque son botones de Fabric y los pulsas tú. La guía te dice cuándo conviene copiar y cuándo no, qué pasa si alguien borra el original, quién puede leer lo que hay detrás y qué cuesta duplicar una base de datos entera. También cómo poner una regla que te escribe cuando acaba una carga.

## Conviene saber

- Tu proyecto no se monta hasta que dices que sí al plan.
- El programa no cambia ni borra piezas que no haya creado, y la guía se lo pide también a Claude.
- Para borrar el proyecto, pídeselo a Claude. La guía le dice que antes te enseñe la lista, y que espere a tu sí. Cada pieza se va entera, con todo lo que haya dentro, también lo que hayas puesto tú. Producción se borra aparte, y antes.
- En un lakehouse, un warehouse o una base de datos que ya tenías, solo añade su tabla. Si ya hay una con ese nombre, se para.
- El programa no pide contraseñas, y la guía le dice a Claude que tampoco las pida. No crea puertas de enlace, y solo hace una programación si se la pides. Para un servidor de dentro de tu empresa, alguien tiene que haber instalado la puerta de enlace.
- Para mirar detrás de una conexión, antes del plan, crea un cuaderno en tu área de trabajo, lo ejecuta y lo borra. Usa una parte de Fabric que todavía está en versión preliminar, y cada consulta tiene unos cuatro minutos.
- Es para aprender y para proyectos pequeños: hasta 100 MB por cada tabla que viene de ficheros. Cada ejecución lo carga todo de nuevo, hasta que usas `/fabric-starter:new-data`.
- El botón del pipeline lee los ficheros que ya están subidos. Si tienes uno nuevo, pídele a Claude que lo suba antes.
- Cargar solo lo nuevo necesita, en una tabla de Fabric o detrás de una conexión, una columna que crezca cuando una fila cambia, como la fecha de su último cambio. Sin ella se lee todo cada vez, y merge sigue escribiendo solo lo que cambió.
- Claude ve los nombres de tus columnas, sus tipos, los recuentos y los totales. Si algo falla, también el mensaje del error. Al repartir el informe, los valores de las columnas por las que puedes repartirlo, y cuántas personas entran en tu área de trabajo, pero no quiénes. El programa no enseña tus filas, y la guía le pide a Claude que no las lea: es una regla, no una barrera. No abras tus ficheros en VS Code ni los arrastres al chat. Y lo que Claude lee pasa por Anthropic: si son datos del trabajo, pide permiso antes.

Tu proyecto es una carpeta con `plan.json`, que es lo que acordaste, y `fabric/`, los ficheros de cada pieza. Puedes cambiarlos y pedir ese paso otra vez. Tus versiones están ahí mismo, y Producción tiene su propia carpeta, al lado.

## Para ir más lejos

Microsoft tiene la versión completa: [skills-for-fabric](https://github.com/microsoft/skills-for-fabric), con muchas más cargas de trabajo. Esta es la puerta de entrada.

Licencia MIT, salvo el pixel art y la letra pixel de `site/public`, que vienen de la web del autor. Proyecto independiente, sin relación con Microsoft ni Anthropic.
