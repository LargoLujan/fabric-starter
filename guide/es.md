# Tu primer proyecto en Microsoft Fabric, paso a paso

Pasa de un origen a un informe de Power BI, por bronze, silver y gold, con Claude Code a tu lado. Claude monta cada pieza, y tú das el sí a cada paso y lo compruebas. Para quien empieza con Fabric.

Cuando tu primer proyecto funcione y quieras usar Claude Code con Fabric en el trabajo, con producción protegida, la siguiente guía es [Claude Code para Microsoft Fabric](https://manuellujanvilchez.onrender.com/claude-code-fabric/es/).


## 1. Mira qué tienes

Lo más fácil es [la página web de esta guía](https://manuellujanvilchez.onrender.com/fabric-starter/es/): marcas lo que tienes, te da solo lo que te falta y al final te escribe el comando que arranca tu proyecto. Aquí está lo mismo, en el mismo orden.

Todo se hace en **Visual Studio Code** (VS Code), un programa gratuito. Tus carpetas están a la izquierda, el chat con Claude en el centro y, abajo, un terminal para pegar lo que haya que instalar.

![Un dibujo de la ventana de VS Code, con cuatro sitios. Uno: tus carpetas, a la izquierda. Dos: el chat con Claude, en el centro. Tres: el terminal, abajo, solo para instalar. Cuatro: el botón Claude Code, abajo a la derecha, que abre el chat.](../images/vscode-es.svg)

- **Visual Studio Code.** Si no lo tienes, [descárgalo](https://code.visualstudio.com/), instálalo y ábrelo. Si te sale en inglés, te ofrecerá ponerlo en español: di que sí. Si te pide iniciar sesión, elige **Continue without Signing In** (Continuar sin iniciar sesión): aquí no hace falta.
- **El chat de Claude.** Es una extensión, un añadido de VS Code. A la izquierda, pulsa **Extensions** (Extensiones), que son cuatro cuadrados. Busca `Claude Code` y pulsa **Install** (Instalar) en [la de Anthropic](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code). Si ya la tienes, abajo a la derecha pone **Claude Code**. Si te pregunta si confías en el editor «Anthropic», que es quien la publica, di que sí. El programa Claude Code es otra cosa, y va en el paso 2.
- **Un área de trabajo de Fabric con capacidad.** Es donde se monta todo. La capacidad es la potencia con la que trabaja Fabric, y la [prueba gratuita](https://learn.microsoft.com/es-es/fabric/fundamentals/fabric-trial) la trae. Dura 60 días, y se entra con una cuenta de trabajo o de estudios. ¿Solo tienes un correo personal? [Empieza por aquí](https://learn.microsoft.com/es-es/fabric/fundamentals/free-trial-account-personal-email). Si no te deja empezar la prueba, pregunta a quien lleva Fabric en tu empresa.
- **¿No tienes el área de trabajo? Créala.** En [app.fabric.microsoft.com](https://app.fabric.microsoft.com), pulsa **Workspaces** (Áreas de trabajo) y después **New workspace** (Nueva área de trabajo). Ponle un nombre y, en **Advanced** (Avanzado), elige el tipo **Fabric Trial** (Prueba de Fabric). Termina con **Apply** (Aplicar).
- **Un plan de pago de Claude o una cuenta de Claude Console.** Claude es un asistente de inteligencia artificial, de la empresa Anthropic. Vale el plan Pro; el gratuito no incluye Claude Code. Con Claude Console pagas lo que usas.
- **Si usas datos del trabajo, permiso de tu empresa.** Claude ve los nombres de tus columnas y los recuentos, no tus filas. Para practicar, la guía trae sus propios datos.
- **Cuatro programas, en Windows.** En VS Code, abre el menú **Terminal → New Terminal** (Nuevo terminal). Si no ves ese menú, está en los tres puntos de arriba. Pega ahí esta línea y pulsa Intro. Te dice cuáles tienes:

```powershell
'claude','git','python','fab' | ForEach-Object { $v = try { & $_ --version 2>$null | Select-Object -First 1 } catch {}; "{0}: {1}" -f $_, $(if ($v) { "lo tienes ($v)" } else { 'te falta' }) }
```

| Programa | Para qué sirve aquí |
|---|---|
| Claude Code, el programa (`claude`) | Instala esta guía. La extensión no cuenta: solo pone el chat |
| Git (`git`) | Claude Code lo usa para descargar esta guía |
| Python, 3.10 o más nuevo (`python`) | Ejecuta el programa de la guía |
| CLI de Fabric (`fab`) | Crea, ejecuta y borra las piezas de tu área de trabajo |

La guía, además de leerse, se instala: es un añadido de Claude Code, y con él Claude sabe hacer estos pasos.

## 2. Instala lo que te falta

Pega cada bloque en el terminal de VS Code con **Ctrl+V**, pulsa **Intro** y espera. Ha terminado cuando vuelve a salir la línea que empieza por `PS`. Si VS Code avisa de que pegas varias líneas, pulsa **Paste** (Pegar), no **Paste as one line**.

Primero, los programas. Si ya tienes alguno, quítalo de la línea:

```powershell
winget install Anthropic.ClaudeCode Git.Git Python.Python.3.12
```

- Si te pide aceptar unas condiciones, escribe `Y` y pulsa Intro.
- Si Windows pide permiso en otra ventana, di que sí. Si pide la contraseña de un administrador, avisa a informática.
- Cuando termine, cierra VS Code del todo y ábrelo otra vez: hasta entonces no encuentra lo que acabas de instalar. Abre otro terminal y sigue.

Después, la CLI de Fabric, esta guía y tu inicio de sesión en Fabric:

```powershell
pip install ms-fabric-cli
claude plugin marketplace add LargoLujan/fabric-starter
claude plugin install fabric-starter@fabric-starter
fab auth login
```

- Al final te pregunta cómo entrar en Fabric: con las flechas, elige **Interactive with a web browser** y pulsa Intro.
- Sale una ventana para elegir tu cuenta: usa la cuenta con la que entras en Fabric. ¿No la ves? Mira detrás de VS Code.
- Si no sale un error, ya has entrado.

Para comprobarlo, pega otra vez la línea del paso 1: los cuatro tienen que decir «lo tienes».

¿Tu cuenta entra en el Fabric de más de una empresa? Di en cuál con el código de su inquilino (tenant): `fab auth login --tenant <código>`. Está en Fabric, en el **?** de arriba, **Acerca de** (About): es lo que va detrás de `ctid=`.

## 3. Di cuál es tu proyecto

No tienes que escribir nada todavía: lo rellenas en [la página web](https://manuellujanvilchez.onrender.com/fabric-starter/es/#step-3), o te lo pregunta Claude en el paso 5.

Son tres cosas: su **nombre**, el **área de trabajo** donde va y **dónde están ahora tus datos**: un fichero (de hasta 100 MB), una base de datos, SharePoint, una dirección web, una API, una tabla que ya está en Fabric, o el ejemplo, que son las ventas de un café pequeño, inventadas.

Si algo no lo sabes todavía, déjalo vacío.

## 4. Di qué necesitas

Cuatro preguntas, y ninguna es de tecnología: tú dices qué necesitas, y la tecnología sale de ahí. Tampoco aquí tienes que escribir nada: eliges en [la página web](https://manuellujanvilchez.onrender.com/fabric-starter/es/#step-4), o te lo pregunta Claude en el paso 5.

Cada respuesta tiene una comparación de andar por casa y su nombre técnico:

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

## 5. Ábrelo

De tus respuestas sale **el mapa**: el proyecto entero, pieza a pieza, con lo que hace falta, qué usa y por qué. Todavía no hay nada creado. Primero van los seis pasos de siempre. Después, lo que añaden tus respuestas: cargar solo lo nuevo, los datos en directo, un horario o el cuidado de las tablas.

1. **Tu carpeta.** En VS Code, abre el menú **File → Open Folder** (Archivo → Abrir carpeta). La ventana sale en tu carpeta de usuario: pulsa **Nueva carpeta**, llámala `proyectos-fabric` y pulsa **Seleccionar carpeta**. Si VS Code te pregunta si confías en los autores de los archivos, pulsa **Yes, I trust the authors** (Sí, confío en los autores): la acabas de crear tú.
2. **El chat.** Abajo a la derecha, pulsa **Claude Code**. La primera vez te pregunta cómo entrar: **Claude.ai Subscription** si tienes un plan de pago, o **Anthropic Console**. Se abre el navegador: acepta, y vuelve a VS Code. Después te pregunta si confías en la carpeta: pulsa **Trust folder**. Si a la derecha se abre el chat de Copilot, ciérralo: no es ese.
3. **Tu comando.** Pega en el chat el comando que [la página web](https://manuellujanvilchez.onrender.com/fabric-starter/es/#step-5) ha escrito con tus respuestas, como este, y pulsa Intro:

```
/fabric-starter:new-project lang=es project="Ventas café" workspace="Pruebas" from=file fresh=day change=fix who=report code=yes
```

Lo que empieza por `/` va en el chat. Lo demás, en el terminal.

Claude mira tu ordenador y tu área de trabajo, te dice si falta algo y pregunta solo lo que queda de tu proyecto: qué fichero es, qué quieres saber, qué columna no se repite. Si prefieres contestarlo todo allí, escribe solo `/fabric-starter:new-project`.

Si te pide permiso para ejecutar el programa de la guía, dáselo para toda la sesión. Tu proyecto sale a la izquierda, en una carpeta nueva dentro de la que has abierto, con el plan (`plan.json`) y el código de cada pieza (`fabric`).

![Una conversación: Claude pregunta dónde están los datos, enseña el plan con cada nombre, monta bronze, enseña que entraron 371 filas y llegaron 371, y espera un sí antes de silver.](../images/conversation-es.svg)

**Otro día**, abre VS Code: vuelven solas tu carpeta y tu conversación. No pegues otra vez el comando. Si no sale tu carpeta, **File → Open Recent** (Archivo → Abrir reciente). Si el chat sale vacío, pulsa **Session history**, el reloj de arriba, y elige la última conversación.

¿Prefieres el terminal? También vale: `cd "$HOME\proyectos-fabric"` y después `claude`.

## Mientras lo montas

### Una conexión

Una conexión es la dirección de un origen junto con su inicio de sesión. Fabric guarda las dos cosas, y así lee una base de datos, SharePoint o una API. Es donde mucha gente se atasca, así que Claude lo hace contigo:

1. Busca las conexiones que ya tienes.
2. Si no hay ninguna, le pregunta a Fabric qué pide ese tipo y te explica cada campo.
3. Si el origen no pide contraseña, Claude crea la conexión. Si la pide, te da los pasos y la contraseña la escribes tú en Fabric: en el engranaje de arriba a la derecha, **Administrar conexiones y puertas de enlace**, y luego **Nuevo**.
4. Te enseña las tablas que hay detrás de la conexión, y eliges.

![Las conexiones, paso a paso: Claude busca las tuyas, pregunta a Fabric qué pide el tipo, la crea si no lleva contraseña o te da los pasos si la lleva, y eliges las tablas.](../images/connection-es.svg)

Si la base de datos está en un servidor de tu empresa, hace falta una puerta de enlace (gateway): pregunta a informática.

Para practicar, pide el origen público. Es una tienda pequeña con pedidos, clientes y productos, y no pide contraseña.

> No escribas nunca una contraseña en el chat. Si se te escapa, cámbiala.

### Cuatro maneras de traer los datos

Todas dejan las mismas filas en bronze. Lo que cambia es cómo trabajas con ellas:

| | Cuándo elegirla | Desde dónde, en esta guía |
|---|---|---|
| Cuaderno | Quieres leer y cambiar el código, el origen es una API o más adelante querrás cargar solo lo nuevo | Todo |
| Copy job | Quieres las tablas de una base de datos tal como están, sin código | Bases de datos SQL |
| Copia en un pipeline | Ya trabajas con pipelines, o tienes ficheros y no quieres código | Ficheros, tablas de Fabric y bases de datos SQL |
| Dataflow Gen2 | Conoces Power Query de Excel o Power BI, o no quieres código | Cualquier conexión |

El Copy job y el Dataflow Gen2 necesitan una conexión más, con tu cuenta. Claude te da los pasos y la creas una sola vez.

### Datos en varios sitios

Cada proyecto tiene un solo origen. Si tienes las ventas en una base de datos, los precios en un Excel y otra lista en SharePoint, haz un proyecto para cada sitio. Después haz uno más y dale las tablas silver de los otros. Ya están en Fabric, así que no necesita ninguna conexión. Cada una se escribe así: `área de trabajo/lakehouse/silver/tabla`.

El informe sale de ese último proyecto. Los otros no lo necesitan. Si los cargas a mano, puedes parar en silver. Si quieres que se carguen solos, sigue hasta el pipeline, sin el modelo ni el informe. El último proyecto se carga siempre después de los otros.

### Dónde va el resultado

| Sitio | Para quién |
|---|---|
| El mismo lakehouse | Lo más sencillo: no hay nada más que cuidar |
| Un warehouse | Para quien trabaja con SQL |
| Una base de datos SQL | Para cuando una aplicación también la lea o escriba en ella |

Puede ser uno nuevo o uno que ya tengas en esa área de trabajo. En uno que ya tienes, solo añade su tabla, y si ya hay una con ese nombre, se para.

### El plan

Antes de que exista nada, Claude te enseña una tabla con cada paso y cada nombre: el lakehouse, los cuadernos, las tablas, el modelo, el informe y el pipeline. Puedes cambiar cualquier nombre. Lo que sale de tus respuestas va al final de la tabla, sin nombres: tiene su propio plan cuando le toca.

Puede que te pregunte una cosa más: qué columna no se repite nunca, como el número de un pedido. Con ella, silver deja una fila por cada valor. Si no lo tienes claro, di que ninguna: entonces solo quita las filas que son iguales en todas las columnas.

**No se crea nada hasta que dices que sí al plan.**

### Bronze, silver y gold

Son las tres capas de la arquitectura medallion. Cada paso tarda unos minutos. Después se para, enseña su comprobación y espera tu sí.

| Capa | Qué hace | Qué comprobar |
|---|---|---|
| Bronze | Trae los datos tal como llegan | Las filas del origen y las de bronze son las mismas |
| Silver | Quita las filas repetidas y vacías, y da a cada columna su tipo | Filas leídas, menos las quitadas, es igual a filas guardadas |
| Gold | Suma los totales por lo que elegiste | Los totales son iguales en silver y en gold |

Cada paso te da un enlace. Un lakehouse es donde Fabric guarda tus ficheros y tus tablas; un esquema, una carpeta de tablas. En el lakehouse, abre **Tables**, después el esquema y después la tabla.

![Claude hace unas pocas preguntas y enseña un plan. Después monta bronze, silver, gold, el modelo semántico, el informe y el pipeline, paso a paso: dices que sí a cada uno, y cada uno enseña su comprobación.](../images/flow-es.svg)

### Modelo, informe y pipeline

- **Modelo semántico.** Pone nombre a cada total, para Power BI. Comprueba que los totales del modelo son los mismos que los de gold.
- **Informe.** Una página con los totales arriba y un gráfico por cada cosa que elegiste. Comprueba que los números grandes son los del modelo, con dos decimales si los tienen.
- **Pipeline.** Todos los pasos otra vez, con un botón. Con Fabric en español lo verás como *canalización*. Comprueba que en su última ejecución todas las cajas están en verde.

El pipeline no tiene horario: se ejecuta cuando tú lo lanzas, hasta que le [pones uno](#cuida-las-tablas-y-prográmalo).

¿Llegan datos nuevos? Si están en un fichero, pide antes a Claude que lo suba. Después, abre el pipeline con el enlace que te dio, pulsa **Run** (Ejecutar), y el informe enseña los números nuevos.

## Cuando ya funciona

### Carga solo lo nuevo

> Esto, los datos en directo y el cuidado de las tablas son las piezas del mapa que añaden tus respuestas. Si las pediste al principio, Claude sigue con ellas al terminar el pipeline y no repite las preguntas. Si no, puedes añadirlas cuando quieras, cada una con su comando.

Hasta aquí, cada ejecución lo carga todo otra vez. Mientras tus datos son pequeños, está bien así. Cuando crecen, o te llega un fichero cada día, este comando hace que entre solo lo que cambió. Pégalo en el chat con Claude:

```
/fabric-starter:new-data
```

Te pregunta, tabla por tabla, qué es lo nuevo, si una fila puede cambiar y si puede borrarse. Después te enseña el plan. Con tu sí, vuelve a escribir los cuadernos, en unos dos minutos, y hace la primera carga, que es completa. A partir de ahí, entra solo lo nuevo.

Hay tres maneras de escribir en una tabla, y con el ejemplo se ven bien. Al café le llega un segundo día, con seis ventas nuevas y una del día anterior corregida:

| Manera | Qué hace | El total con el ejemplo |
|---|---|---|
| Actualizar (merge) | Añade las filas nuevas y cambia las corregidas | 19.004,1. Es el bueno |
| Añadir (append) | Pone las filas nuevas al final | 19.067,9. La venta corregida cuenta dos veces |
| Reescribir (overwrite) | Borra lo que había y deja solo lo que llegó | 316,0. Se pierde el primer día |

Por eso cada capa usa la suya: bronze añade, y así guarda la historia de lo que llegó; silver actualiza; y gold, mientras es pequeña, se reescribe a partir de silver.

**Qué comprobar:** pide la carga dos veces seguidas. La segunda no encuentra nada nuevo y no escribe nada.

### Datos que no paran de llegar

Ventas, pedidos, sensores: hay datos que llegan a todas horas. Este comando les abre otra entrada en tu proyecto, sin cambiar la carga de siempre. Pégalo en el chat con Claude:

```
/fabric-starter:live-data
```

Una pregunta lo decide casi todo: **¿cuánto puedes esperar para ver un dato nuevo?** Si la contestaste al principio, no se repite.

| Si te vale | Lo que encaja |
|---|---|
| Cada día, o cada pocas horas | La carga de siempre, o [solo lo nuevo](#carga-solo-lo-nuevo). Es lo más sencillo y lo más barato, y Claude te lo dice |
| Cada pocos minutos | Esto: recoge lo que llegó desde la última vez y se apaga |
| En vivo, mientras lo miras | Esto, encendido un rato. Mientras está encendido gasta capacidad, aunque no llegue nada |

Si sigues adelante, los eventos pueden llegar de tres maneras. Para aprender, empieza por los ficheros:

![Tres caminos. Uno: ficheros en una carpeta, un cuaderno de Spark y las tablas del lakehouse. Dos: una aplicación, un Eventstream que deja los eventos en bronze y el cuaderno de Spark. Tres: una aplicación, un Eventstream y un Eventhouse, que limpia y suma él solo.](../images/live-es.svg)

| | Cuándo elegirlo | Qué gasta |
|---|---|---|
| Ficheros | Para aprender, o si algo puede dejar un fichero en una carpeta | Nada mientras el cuaderno está apagado |
| Eventstream | Una aplicación envía cada evento cuando pasa, y quieres las tablas en tu lakehouse | Capacidad mientras llegan eventos, y hasta dos horas después del último |
| Eventstream y Eventhouse | Vas a hacer muchas preguntas sobre los últimos minutos, entre millones de eventos. Se pregunta en KQL | Capacidad mientras llegan eventos o alguien pregunta, y hasta dos horas más. Después se para solo |

La manera no se puede cambiar después, así que Claude te la pregunta antes de crear nada.

#### El evento que llega tarde

Gold suma por tramos de tiempo: de 9:00 a 9:05, de 9:05 a 9:10. Pero una venta de las 9:03 puede llegar a las 9:16, porque la caja se quedó sin red. ¿Cuánto se la espera? Eso es la **marca de agua** (watermark): la hora del evento más nuevo, menos los minutos que tú digas. Los tramos que terminaron antes de esa hora están cerrados.

![Una línea de tiempo de 9:00 a 9:20. El evento más nuevo es de las 9:16. Menos diez minutos, la marca de agua está en las 9:06, y el tramo de 9:00 a 9:05 está cerrado. Llega una venta de las 9:03: se guarda en silver, y gold no la suma.](../images/window-es.svg)

En el ejemplo pasa justo eso. Al final, silver tiene 76,8 y gold 61,8: la diferencia es esa venta, de 15,0. No es un error, y Claude te dice cuántas son y de qué tramo. Con un Eventhouse no hay tramos cerrados, porque gold se suma cada vez que alguien pregunta, y da 76,8.

Hay otra palabra que verás mucho, **checkpoint**: la nota de hasta dónde se ha leído. Gracias a ella, apagarlo y encenderlo no pierde nada ni repite nada.

**Qué comprobar:** que lo que llegó sea igual a lo que entró en silver, más lo repetido, más lo apartado. Con el ejemplo: 16 = 14 + 1 + 1.

> Un Eventstream abierto sigue gastando mientras lleguen eventos. Cuando termines, pide a Claude que lo cierre. Lo que se envíe mientras está cerrado espera un día como mucho.

### Cuida las tablas y prográmalo

Una tabla de Fabric es una carpeta de ficheros, y cada carga deja más. Nada se rompe, pero con los meses se lee más despacio y ocupa más. Este comando lo mira y, si hace falta, lo arregla. Pégalo en el chat con Claude:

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
3. Si falla, nadie se entera hasta que tú pones un correo en Fabric. Claude te da el enlace y te dice dónde: el botón **Programación**, y dentro, **Notificaciones de error**.

**Si algo ha fallado,** pregúntale qué ha pasado. Te dice qué pieza falla ahora, cuál falló y ya funciona, y el motivo que da Fabric.

**Qué comprobar:** las filas de antes y de después son las mismas, y hay menos ficheros o los mismos.

### Cámbialo o bórralo

Tu proyecto es una carpeta con `plan.json`, que es lo que acordaste, y `fabric/`, los ficheros de cada pieza. Pídele a Claude otro total u otra forma de verlo, y vuelve a montar ese paso.

Para borrar el proyecto, pídeselo a Claude. Antes te enseña la lista, y solo borra lo que creó: nunca un origen, ni una tabla que ya estaba.

## Por si hace falta

### Si algo falla

| Ves | Qué hacer |
|---|---|
| `Command 'git' not found` al instalar la guía | Pega `winget install Git.Git` en el terminal de VS Code, cierra VS Code y ábrelo otra vez, e instala la guía otra vez |
| `claude` no se reconoce | Cierra VS Code del todo y ábrelo otra vez. Si sigue igual, pega `winget install Anthropic.ClaudeCode` en el terminal de VS Code, y cierra y abre VS Code otra vez |
| No has iniciado sesión en Fabric, o tu sesión ya no vale | Ejecuta `fab auth login` en el terminal de VS Code |
| No hay conexión con Fabric | No se pierde nada. Cuando vuelva la red, pide otra vez el mismo paso |
| El área de trabajo no tiene capacidad | Empieza la prueba gratuita, o asigna una capacidad en la configuración del área de trabajo |
| No hay ninguna tabla con ese nombre | Te dice dónde hay una con ese nombre, o cuáles hay |
| Falla una conexión con inicio de sesión | Vuelve a iniciar sesión en Fabric: **Administrar conexiones y puertas de enlace**, la conexión, **Editar credenciales** |
| `NOT FINISHED YET` | No pasa nada: Fabric está tardando más. Claude repite lo mismo y sigue donde estaba |
| Un paso se ha quedado a medias, porque se cerró la ventana o se apagó el ordenador | No se pierde nada ni se crea nada dos veces. Pídele a Claude que mire cómo está el proyecto y repita el mismo paso |
| Cambiaste el informe o el modelo en Fabric, y ese paso se para | No se pierde nada. Claude te pregunta si te quedas con el tuyo o si la guía lo escribe otra vez. Si lo escribe, guarda antes una copia del tuyo |
| Una consulta de una conexión se corta a los pocos minutos | Cada consulta tiene unos cuatro minutos. Elige menos tablas, o una más pequeña |

### Qué se ha probado

De principio a fin, en un área de trabajo de verdad: el ejemplo en un lakehouse, un warehouse y una base de datos SQL, nuevos y ya existentes; el origen público por una conexión hasta un warehouse nuevo; una base de datos SQL con una cuenta de Microsoft, y otra con usuario y contraseña por una puerta de enlace; una lista de SharePoint; un CSV de una web, y una API que responde en JSON con sus páginas, por una conexión; un Excel; y una tabla que ya estaba en Fabric. En cada uno, los totales fueron iguales en todas las capas y en el modelo.

También lo que viene después, con el ejemplo: el segundo día del café, los datos en directo de las tres maneras (con un Eventhouse, también cuando gold está en un warehouse), el cuidado de las tablas y las programaciones. Y lo que puede torcerse: un paso cortado a medias, quedarse sin red, y una pieza que alguien cambió en Fabric o a la que puso otro nombre.

Sin probar todavía: Oracle, Snowflake, una aplicación que envíe eventos con Kafka o AMQP, y los datos en directo que suma un cuaderno cuando gold está en un warehouse, o cualquiera de las tres maneras cuando gold está en una base de datos SQL. Si alguno falla, [abre una incidencia](https://github.com/LargoLujan/fabric-starter/issues).

Funciona mejor con Sonnet u Opus. Con Haiku, arráncala con `/fabric-starter:new-project`.
