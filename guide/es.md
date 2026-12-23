# Tu primer proyecto en Microsoft Fabric, paso a paso

Pasa de un origen a un informe de Power BI, por bronze, silver y gold, con Claude Code a tu lado. Claude monta cada pieza, y tú das el sí a cada paso y lo compruebas. Para quien empieza con Fabric.

Cuando tu primer proyecto funcione y quieras usar Claude Code con Fabric en el trabajo, con producción protegida, la siguiente guía es [Claude Code para Microsoft Fabric](https://manuellujanvilchez.onrender.com/claude-code-fabric/es/).

## Antes de empezar

Necesitas:

- Un área de trabajo de Fabric con capacidad. Vale la [prueba gratuita](https://learn.microsoft.com/es-es/fabric/fundamentals/fabric-trial).
- Un plan de pago de Claude o una cuenta de Claude Console. El plan gratuito no incluye Claude Code.
- Si usas datos del trabajo, permiso de tu empresa. Claude ve los nombres de tus columnas y los recuentos, no tus filas. Para practicar, la guía trae sus propios datos.

## 1. Instala las herramientas

En PowerShell, en Windows:

```powershell
winget install Python.Python.3.12
irm https://claude.ai/install.ps1 | iex
```

Cierra el terminal, abre uno nuevo e instala la CLI de Fabric. El segundo comando abre el navegador para que entres con tu cuenta de Fabric:

```powershell
pip install ms-fabric-cli
fab auth login
```

| Herramienta | Para qué sirve aquí |
|---|---|
| Claude Code | Habla contigo y ejecuta cada paso |
| Python | Ejecuta el programa de la guía |
| CLI de Fabric (`fab`) | Crea, ejecuta y borra las piezas de tu área de trabajo |

## 2. Instala la guía

Abre Claude Code en cualquier carpeta, con `claude`, y escribe:

```
/plugin marketplace add LargoLujan/fabric-starter
/plugin install fabric-starter@fabric-starter
```

Después, arráncala:

```
/fabric-starter:new-project
```

La primera vez, Claude Code pide permiso para ejecutar el programa. Puedes darlo para toda la sesión. Tu proyecto es una carpeta nueva dentro de la que estás.

## 3. Di qué tienes y qué necesitas

Lo primero, el idioma: español o inglés. Te propone el de tu ordenador. Después, **dónde están los datos**: un fichero, una dirección web, una tabla de Fabric, una conexión, o el ejemplo, que son las ventas de un café pequeño, inventadas. Con el ejemplo casi no hay más preguntas.

Con tus datos, vienen cuatro preguntas juntas. No preguntan por tecnología: preguntan qué necesitas, y Claude te propone la tecnología y te dice por qué. En cada respuesta tienes una comparación de andar por casa y, al lado, su nombre técnico:

| **¿Cuánto puedes esperar para ver un dato nuevo?** | |
|---|---|
| Lo cargo yo cuando quiera | Como mirar el buzón cuando te apetece. *Carga a mano* |
| Cada día o cada pocas horas | Como el periódico: ya está cuando te levantas. *Carga por lotes con horario* |
| Unos minutos | Como un autobús: pasa cada pocos minutos y recoge a quien espera. *Microlotes con Spark Structured Streaming* |
| Lo quiero en vivo | Como un partido en la tele: lo ves mientras pasa. *Streaming con Eventstream y Eventhouse* |

| **¿Qué les pasa a tus datos con el tiempo?** | |
|---|---|
| Son pocos: que se carguen enteros | Como la lista de la compra: tiras la vieja y la escribes otra vez. *Carga completa (overwrite)* |
| Solo llegan filas nuevas | Como un diario: escribes al final, y lo escrito no se toca. *Carga incremental que añade (append)* |
| Lo de antes también cambia | Como la agenda del móvil: alguien cambia de número y te quedas solo con el bueno. *Carga incremental que actualiza (merge o upsert)* |
| Cambia, y quiero recordar cómo era | Como las casas donde has vivido: tienes la dirección de ahora, y las de antes con sus fechas. *Histórico de cambios (dimensión que cambia despacio, SCD tipo 2)* |

| **¿Quién va a usar el resultado?** | |
|---|---|
| Solo el informe de Power BI | Como tener la comida en tu nevera: a mano, y sin nada más que cuidar. *Lakehouse* |
| Gente que trabaja con SQL | Como una biblioteca: todos vienen a consultar, en un idioma que conocen. *Warehouse (almacén de datos)* |
| También una aplicación | Como el mostrador de una tienda: entran y salen cosas pequeñas todo el día. *Base de datos SQL* |

| **¿Quieres ver el código?** | |
|---|---|
| Sí, quiero aprenderlo | Como cocinar con la receta delante. *Cuaderno (notebook)* |
| Mejor sin código | Como pedir de la carta. *Copia o Dataflow Gen2* |

Con eso, Claude te enseña **el mapa**: el proyecto entero, pieza a pieza, con lo que hace falta, qué usa y por qué. Primero van los seis pasos de siempre. Después, lo que sale de tus respuestas: cargar solo lo nuevo, los datos en directo, un horario o el cuidado de las tablas. Puedes cambiar una respuesta y ver cómo cambia el mapa. En [la página web de esta guía](https://manuellujanvilchez.onrender.com/fabric-starter/es/#route) puedes probarlo antes de instalar nada.

Y lo que falta para montarlo:

| Pregunta | Qué significa |
|---|---|
| ¿Qué quieres saber? | Los totales, y por qué verlos: una fecha y uno o dos grupos |
| ¿Dónde lo montamos? | El área de trabajo |
| ¿Cómo se llama? | El nombre del proyecto. Cada pieza toma su nombre de él |

Para una tabla de Fabric valen los nombres, los códigos o la dirección de su página en el navegador.

Las cuatro formas de traer los datos dejan las mismas filas en bronze. Lo que cambia es cómo trabajas con ellas:

| | Cuándo elegirla | Desde dónde, en esta guía |
|---|---|---|
| Cuaderno | Quieres leer y cambiar el código, el origen es una API o más adelante querrás cargar solo lo nuevo | Todo |
| Copy job | Quieres las tablas de una base de datos tal como están, sin código | Bases de datos SQL |
| Copia en un pipeline | Ya trabajas con pipelines, o tienes ficheros y no quieres código | Ficheros, tablas de Fabric y bases de datos SQL |
| Dataflow Gen2 | Conoces Power Query de Excel o Power BI, o no quieres código | Cualquier conexión |

El Copy job y el Dataflow Gen2 necesitan una conexión más, con tu cuenta. Claude te da los pasos y la creas una sola vez.

![Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.](../images/conversation-es.svg)

## 4. Lee el plan

Antes de que exista nada, Claude te enseña una tabla con cada paso y cada nombre: el lakehouse, los cuadernos, las tablas, el modelo, el informe y el pipeline. Puedes cambiar cualquier nombre. Lo que sale de tus respuestas va al final de la tabla, sin nombres: tiene su propio plan cuando le toca.

Puede que te pregunte una cosa más: qué columna no se repite nunca, como el número de un pedido. Con ella, silver deja una fila por cada valor. Si no lo tienes claro, di que ninguna: entonces solo quita las filas que son iguales en todas las columnas.

**No se crea nada hasta que dices que sí al plan.**

## 5. Bronze, silver y gold

Son las tres capas de la arquitectura medallion. Cada paso se para, enseña su comprobación y espera tu sí.

| Capa | Qué hace | Qué comprobar |
|---|---|---|
| Bronze | Trae los datos tal como llegan | Las filas del origen y las de bronze son las mismas |
| Silver | Quita las filas repetidas y vacías, y da a cada columna su tipo | Filas leídas, menos las quitadas, es igual a filas guardadas |
| Gold | Suma los totales por lo que elegiste | Los totales son iguales en silver y en gold |

Cada paso te da un enlace. En el lakehouse, abre **Tables**, después el esquema y después la tabla.

![Claude hace unas pocas preguntas y enseña un plan. Después monta bronze, silver, gold, el modelo semántico, el informe y el pipeline, paso a paso: dices que sí a cada uno, y cada uno enseña su comprobación.](../images/flow-es.svg)

## 6. Modelo, informe y pipeline

- **Modelo semántico.** Pone nombre a cada total, para Power BI. Comprueba que los totales del modelo son los mismos que los de gold.
- **Informe.** Una página con los totales arriba y un gráfico por cada cosa que elegiste. Comprueba que los números grandes son los del modelo, con dos decimales si los tienen.
- **Pipeline.** Todos los pasos otra vez, con un botón. Comprueba que en su última ejecución todas las cajas están en verde.

El pipeline no tiene horario: se ejecuta cuando tú lo lanzas, hasta que le pones uno en el paso 11. Cuando lleguen datos nuevos, pulsa **Ejecutar** y el informe enseña los números nuevos.

## 7. Usa una conexión

Una conexión es la dirección de un origen junto con su inicio de sesión. Fabric guarda las dos cosas, y así lee una base de datos, SharePoint o una API. Es donde mucha gente se atasca, así que Claude lo hace contigo:

1. Busca las conexiones que ya tienes.
2. Si no hay ninguna, le pregunta a Fabric qué pide ese tipo y te explica cada campo.
3. Si el origen no pide contraseña, Claude crea la conexión. Si la pide, te da los pasos y la contraseña la escribes tú en Fabric: en el engranaje de arriba a la derecha, **Administrar conexiones y puertas de enlace**.
4. Te enseña las tablas que hay detrás de la conexión, y eliges.

![Las conexiones, paso a paso: Claude busca las tuyas, pregunta a Fabric qué pide el tipo, la crea si no lleva contraseña o te da los pasos si la lleva, y eliges las tablas.](../images/connection-es.svg)

Para practicar, pide el origen público. Es una tienda pequeña con pedidos, clientes y productos, y no pide contraseña.

> No escribas nunca una contraseña en el chat. Si se te escapa, cámbiala.

## 8. Elige dónde va el resultado

| Sitio | Para quién |
|---|---|
| El mismo lakehouse | Lo más sencillo: no hay nada más que cuidar |
| Un warehouse | Para quien trabaja con SQL |
| Una base de datos SQL | Para cuando una aplicación también la lea o escriba en ella |

Puede ser uno nuevo o uno que ya tengas en esa área de trabajo. En uno que ya tienes, solo añade su tabla, y si ya hay una con ese nombre, se para.

## 9. Carga solo lo nuevo

> Los pasos 9, 10 y 11 son las piezas del mapa que salen de tus respuestas. Si las pediste al principio, Claude sigue con ellas al terminar el pipeline y no repite las preguntas. Si no, puedes añadirlas cuando quieras, cada una con su comando.

Hasta aquí, cada ejecución lo carga todo otra vez. Mientras tus datos son pequeños, está bien así. Cuando crecen, o te llega un fichero cada día, este comando hace que entre solo lo que cambió:

```
/fabric-starter:new-data
```

Te pregunta, tabla por tabla, qué es lo nuevo, si una fila puede cambiar y si puede borrarse. Después te enseña el plan. Hay tres maneras de escribir en una tabla, y con el ejemplo se ven bien. Al café le llega un segundo día, con seis ventas nuevas y una del día anterior corregida:

| Manera | Qué hace | El total con el ejemplo |
|---|---|---|
| Actualizar (merge) | Añade las filas nuevas y cambia las corregidas | 19.004,1. Es el bueno |
| Añadir (append) | Pone las filas nuevas al final | 19.067,9. La venta corregida cuenta dos veces |
| Reescribir (overwrite) | Borra lo que había y deja solo lo que llegó | 316,0. Se pierde el primer día |

Por eso cada capa usa la suya: bronze añade, y así guarda la historia de lo que llegó; silver actualiza; y gold, mientras es pequeña, se reescribe a partir de silver.

**Qué comprobar:** pide la carga dos veces seguidas. La segunda no encuentra nada nuevo y no escribe nada.

## 10. Datos que no paran de llegar

Ventas, pedidos, sensores: hay datos que llegan a todas horas. Este comando les abre otra entrada en tu proyecto, sin cambiar la carga de siempre:

```
/fabric-starter:live-data
```

Una pregunta lo decide casi todo: **¿cuánto puedes esperar para ver un dato nuevo?** Si la contestaste al principio, no se repite.

| Si te vale | Lo que encaja |
|---|---|
| Cada día, o cada pocas horas | La carga de siempre, o el paso 9. Es lo más sencillo y lo más barato, y Claude te lo dice |
| Cada pocos minutos | Este paso: recoge lo que llegó desde la última vez y se apaga |
| En vivo, mientras lo miras | Este paso, encendido un rato. Mientras está encendido gasta capacidad, aunque no llegue nada |

Si sigues adelante, los eventos pueden llegar de tres maneras. Para aprender, empieza por los ficheros:

![Tres caminos. Uno: ficheros en una carpeta, un cuaderno de Spark y las tablas del lakehouse. Dos: una aplicación, un Eventstream que deja los eventos en bronze y el cuaderno de Spark. Tres: una aplicación, un Eventstream y un Eventhouse, que limpia y suma él solo.](../images/live-es.svg)

| | Cuándo elegirlo | Qué gasta |
|---|---|---|
| Ficheros | Para aprender, o si algo puede dejar un fichero en una carpeta | Nada mientras el cuaderno está apagado |
| Eventstream | Una aplicación envía cada evento cuando pasa, y quieres las tablas en tu lakehouse | Capacidad mientras llegan eventos |
| Eventstream y Eventhouse | Vas a hacer muchas preguntas sobre los últimos minutos, entre millones de eventos. Se pregunta en KQL | Capacidad mientras llegan eventos o alguien pregunta. Después se para solo |

La manera no se puede cambiar después, así que Claude te la pregunta antes de crear nada.

### El evento que llega tarde

Gold suma por tramos de tiempo: de 9:00 a 9:05, de 9:05 a 9:10. Pero una venta de las 9:03 puede llegar a las 9:16, porque la caja se quedó sin red. ¿Cuánto se la espera? Eso es la **marca de agua** (watermark): la hora del evento más nuevo, menos los minutos que tú digas. Los tramos que terminaron antes de esa hora están cerrados.

![Una línea de tiempo de 9:00 a 9:20. El evento más nuevo es de las 9:16. Menos diez minutos, la marca de agua está en las 9:06, y el tramo de 9:00 a 9:05 está cerrado. Llega una venta de las 9:03: se guarda en silver, y gold no la suma.](../images/window-es.svg)

En el ejemplo pasa justo eso. Al final, silver tiene 76,8 y gold 61,8: la diferencia es esa venta, de 15,0. No es un error, y Claude te dice cuántas son y de qué tramo. Con un Eventhouse no hay tramos cerrados, porque gold se suma cada vez que alguien pregunta, y da 76,8.

Hay otra palabra que verás mucho, **checkpoint**: la nota de hasta dónde se ha leído. Gracias a ella, apagarlo y encenderlo no pierde nada ni repite nada.

**Qué comprobar:** que lo que llegó sea igual a lo que entró en silver, más lo repetido, más lo apartado. Con el ejemplo: 16 = 14 + 1 + 1.

> Un Eventstream abierto sigue gastando mientras lleguen eventos. Cuando termines, pide a Claude que lo cierre. Lo que se envíe mientras está cerrado espera un día como mucho.

## 11. Cuida las tablas y prográmalo

Una tabla de Fabric es una carpeta de ficheros, y cada carga deja más. Nada se rompe, pero con los meses se lee más despacio y ocupa más. Este comando lo mira y, si hace falta, lo arregla:

```
/fabric-starter:table-care
```

| Palabra | Qué hace | Qué hay que saber |
|---|---|---|
| OPTIMIZE | Junta muchos ficheros pequeños en pocos grandes | Las filas no cambian. Gasta capacidad mientras trabaja |
| V-Order | Escribe los ficheros en el orden que mejor lee Power BI | Va en gold, que es lo que lee el informe |
| VACUUM | Borra los ficheros que ya no usa ninguna versión reciente | No tiene vuelta atrás. La guía guarda siete días como mínimo |

En un proyecto recién montado, lo normal es que te diga que todavía no hace falta. Vuelve cuando lleve unas semanas cargando.

**Para que se ejecute solo,** díselo a Claude: qué, cada cuánto y a qué hora. Puede programar el pipeline, los datos en directo (desde cada diez minutos) y este cuidado. Fabric no ve los ficheros de tu ordenador: si llega uno nuevo, súbelo antes de la hora. Antes de decir que sí, ten en cuenta tres cosas:

1. Se ejecuta con tu cuenta. Si te vas o cambias la contraseña, puede dejar de funcionar.
2. Tiene fecha de fin: un año, si no dices otra.
3. Si falla, nadie se entera hasta que tú pones un correo en Fabric. Claude te da el enlace y te dice dónde.

**Si algo ha fallado,** pregúntale qué ha pasado. Te dice qué pieza falla ahora, cuál falló y ya funciona, y el motivo que da Fabric.

**Qué comprobar:** las filas de antes y de después son las mismas, y hay menos ficheros o los mismos.

## 12. Cámbialo o bórralo

Tu proyecto es una carpeta con `plan.json`, que es lo que acordaste, y `fabric/`, los ficheros de cada pieza. Pídele a Claude otro total u otra forma de verlo, y vuelve a montar ese paso.

Para borrar el proyecto, pídeselo a Claude. Antes te enseña la lista, y solo borra lo que creó: nunca un origen, ni una tabla que ya estaba.

## Si algo falla

| Ves | Qué hacer |
|---|---|
| No has iniciado sesión en Fabric | Ejecuta `fab auth login` |
| El área de trabajo no tiene capacidad | Empieza la prueba gratuita, o asigna una capacidad en la configuración del área de trabajo |
| No hay ninguna tabla con ese nombre | Te dice dónde hay una con ese nombre, o cuáles hay |
| Falla una conexión con inicio de sesión | Vuelve a iniciar sesión en Fabric: **Administrar conexiones y puertas de enlace**, la conexión, **Editar credenciales** |
| Los datos en directo se han quedado a medias | No se pierde nada. Pídele a Claude que mire cómo está y repita el mismo paso |
| Una consulta de una conexión se corta a los pocos minutos | Cada consulta tiene unos cuatro minutos. Elige menos tablas, o una más pequeña |

## Qué se ha probado

De principio a fin, en un área de trabajo de verdad: el ejemplo en un lakehouse, un warehouse y una base de datos SQL, nuevos y ya existentes; el origen público por una conexión hasta un warehouse nuevo; una base de datos SQL con una cuenta de Microsoft, y otra con usuario y contraseña por una puerta de enlace; una lista de SharePoint; un CSV de una web por una conexión; y una tabla que ya estaba en Fabric. En cada uno, los totales fueron iguales en todas las capas y en el modelo.

También los pasos 9, 10 y 11 con el ejemplo: el segundo día del café, los datos en directo de las tres maneras, el cuidado de las tablas y las programaciones.

Sin probar todavía: Oracle, Snowflake, una aplicación con Kafka que envíe eventos, y los datos en directo cuando gold está en un warehouse o en una base de datos SQL. Si alguno falla, [abre una incidencia](https://github.com/LargoLujan/fabric-starter/issues).

Funciona mejor con Sonnet u Opus. Con Haiku, arráncala con `/fabric-starter:new-project`.
