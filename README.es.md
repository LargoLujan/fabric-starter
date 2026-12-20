# Fabric starter

[English](README.md) · [![Tests](https://github.com/LargoLujan/fabric-starter/actions/workflows/tests.yml/badge.svg)](https://github.com/LargoLujan/fabric-starter/actions/workflows/tests.yml)

Monta un proyecto de datos pequeño en Microsoft Fabric con Claude Code, desde cero. Claude te hace unas pocas preguntas, te enseña un plan con todos los nombres y lo monta paso a paso. Tú das el sí a cada paso y lo compruebas.

Funciona con tus datos. Si no tienes, trae las ventas de un café pequeño, que son inventadas.

**Lee la guía paso a paso: [en la web](https://manuellujanvilchez.onrender.com/fabric-starter/es/) o [aquí en GitHub](guide/es.md)**

¿Ya trabajas con Fabric? El siguiente paso es [Claude Code para Microsoft Fabric](https://github.com/LargoLujan/claude-code-for-fabric/blob/main/README.es.md): Claude en VS Code, con producción protegida.

<img src="images/flow-es.svg" width="860" alt="Claude hace unas pocas preguntas y enseña un plan. Después monta bronze, silver, gold, el modelo semántico, el informe y el pipeline, paso a paso: dices que sí a cada uno, y cada uno enseña su comprobación.">

## Qué te pregunta

Lo primero, el idioma: español o inglés. Te propone el de tu ordenador. Y después:

1. ¿Dónde están los datos? Un fichero CSV o Excel, una dirección web, una tabla que ya está en Fabric o cualquier cosa detrás de una conexión: una base de datos, SharePoint, una API...
2. ¿Cómo los traemos? Con un cuaderno o con una copia dentro de un pipeline.
3. ¿Qué quieres saber? Los totales, y por qué verlos.
4. ¿Dónde lo montamos? El área de trabajo.
5. ¿Dónde dejamos el resultado? En un lakehouse, un warehouse o una base de datos SQL. Nuevo, o uno que ya tengas.
6. ¿Cómo se llama? Ves todos los nombres antes de que exista nada, y puedes cambiarlos.

Para una tabla de Fabric valen los nombres, los códigos o la dirección de su página en el navegador. Si la tabla está en otro esquema, te dice dónde.

<img src="images/conversation-es.svg" width="520" alt="Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.">

## Las conexiones, paso a paso

Una conexión es la dirección de un origen junto con su inicio de sesión, y Fabric guarda las dos cosas. Es donde mucha gente se atasca al empezar, así que Claude lo hace contigo:

<img src="images/connection-es.svg" width="860" alt="Las conexiones, paso a paso: Claude busca las tuyas, pregunta a Fabric qué pide el tipo, la crea si no lleva contraseña o te da los pasos si la lleva, y eliges las tablas.">

1. Busca las que ya tienes.
2. Si no hay ninguna, le pregunta a Fabric qué necesita ese tipo (hay más de 300) y te explica cada campo.
3. Si el origen no pide inicio de sesión, crea la conexión. Si lo pide, te da los pasos y la contraseña la escribes tú en Fabric, nunca en el chat.
4. Te enseña las tablas que hay detrás y eliges.

¿No tienes ningún origen para practicar? Hay uno público, sin contraseña, y Claude sabe su dirección.

Estos los abre solo: SQL Server, Azure SQL y base de datos SQL de Fabric, PostgreSQL, MySQL, Oracle, OData, web (CSV, Excel, JSON), SharePoint, Azure Blob y Data Lake, lakehouse y warehouse. Para los demás, Claude escribe la consulta y te la enseña. Lo que he probado de principio a fin es base de datos SQL con mi propia cuenta, OData y web. Los otros van por el mismo camino, pero no he tenido uno para probar: si alguno falla, [abre una incidencia](https://github.com/LargoLujan/fabric-starter/issues).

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

- Un área de trabajo de Fabric con capacidad. Vale la prueba gratuita.
- [Claude Code](https://code.claude.com/docs).
- Python 3.10 o más nuevo, y la CLI de Fabric: `pip install ms-fabric-cli` y después `fab auth login`.

## Instalarlo

Dentro de Claude Code:

```
/plugin marketplace add LargoLujan/fabric-starter
/plugin install fabric-starter@fabric-starter
```

Y después, desde cualquier carpeta:

```
/fabric-starter:new-project
```

Es lo más seguro. También puedes decirle sin más «guíame para montar algo en Fabric», pero los modelos más pequeños no siempre se dan cuenta. La primera vez, Claude Code pide permiso para usar el programa: puedes dárselo para toda la sesión.

## Conviene saber

- No se crea nada hasta que dices que sí al plan.
- Nunca toca algo que no haya creado. Para borrar el proyecto, pídeselo a Claude: antes te enseña la lista.
- En un lakehouse, un warehouse o una base de datos que ya tenías, solo añade su tabla. Si ya hay una con ese nombre, se para.
- No pide contraseñas, y no crea programaciones ni puertas de enlace. Para un servidor de dentro de tu empresa, alguien tiene que haber instalado la puerta de enlace.
- Para mirar detrás de una conexión crea un cuaderno en tu área de trabajo, lo ejecuta y lo borra. Usa una parte de Fabric que todavía está en versión preliminar, y cada consulta tiene unos cuatro minutos.
- Es para aprender y para proyectos pequeños: ficheros de hasta 100 MB, y cada ejecución lo carga todo de nuevo.
- El botón del pipeline lee los ficheros que ya están subidos. Si tienes uno nuevo, pídele a Claude que lo suba antes.
- Claude ve los nombres de tus columnas, los tipos y los recuentos. El programa no enseña tus filas.

Tu proyecto es una carpeta con `plan.json`, que es lo que acordaste, y `fabric/`, los ficheros de cada pieza. Puedes cambiarlos y pedir ese paso otra vez.

## Para ir más lejos

Microsoft tiene la versión completa: [skills-for-fabric](https://github.com/microsoft/skills-for-fabric), con muchas más cargas de trabajo. Esta es la puerta de entrada.

Licencia MIT, salvo el pixel art y la letra pixel de `site/public`, que vienen de la web del autor. Proyecto independiente, sin relación con Microsoft ni Anthropic.
