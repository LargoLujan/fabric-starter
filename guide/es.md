# Microsoft Fabric desde cero, paso a paso

De tus datos a un informe de Power BI que se actualiza solo. Tú dices qué quieres, Claude lo monta contigo y en cada paso compruebas los números. No hace falta saber programar.

- **Microsoft Fabric.** La página web de Microsoft donde queda todo: tus datos, ya limpios y sumados, y el informe, hecho con Power BI, su programa para informes. *Como una cocina con todo dentro.*
- **Claude Code.** Un chat con Claude, una inteligencia artificial. Le hablas con tus palabras, y hace el trabajo contigo. *Como un compañero que ya sabe Fabric.*
- **Visual Studio Code.** Un programa gratuito para tu ordenador, donde tienes ese chat y tus carpetas. Lo llamamos VS Code. *Como tu mesa de trabajo.*

**Qué necesitas:** un ordenador con Windows, una cuenta de Fabric (la prueba es gratuita, y dura 60 días) y un plan de pago de Claude. Los programas son gratuitos. Todo se consigue en la etapa 1.

Son cinco etapas, y van en orden. En la 2 montas un ejemplo: las ventas de un café. En la 3 haces lo mismo con tus datos: con un Excel los pasos son iguales, y con una base de datos hay uno más, la conexión. En la 4 y la 5 vuelves al café, para que se cargue solo y para verlo en directo.

<!-- web films -->
<!-- / -->

| Etapa | Qué haces | Con qué acabas |
|---|---|---|
| [1. Prepáralo todo](#1-prepáralo-todo) | Instalas lo que te falta y dices qué quieres montar | Un comando: la línea que pegas en el chat para que Claude empiece |
| [2. Tu primer proyecto](#2-tu-primer-proyecto) | Montas las ventas de un café, paso a paso | Un informe de Power BI |
| [3. Con tus datos](#3-con-tus-datos) | Traes un Excel, una base de datos, SharePoint o una API | Lo mismo, con lo tuyo |
| [4. Cargas que se hacen solas](#4-cargas-que-se-hacen-solas) | Lo nuevo entra cada noche, y te llega un correo si algo falla | Un informe que se pone al día cada noche |
| [5. Datos en directo](#5-datos-en-directo) | Recoges las ventas mientras llegan | Totales que cambian cada pocos minutos, o en vivo |

En cada paso verás qué haces, qué contesta Claude y qué tiene que salir. Y arriba, una etiqueta que te dice dónde estás:

*VS Code · el terminal*, *VS Code · el chat de Claude*, *Fabric*, *Esta página*

¿Algo no sale? Ve a la [ayuda](#ayuda).

## 1. Prepáralo todo

Instalas lo que te falta y dices qué quieres montar. Al terminar tienes un comando, listo para pegar en el chat de Claude. Los pasos 1 y 2 se hacen una sola vez. Los otros tres, una vez por proyecto.

### 1. Mira qué tienes

<!-- web easy -->
Lo más fácil es [la página web de esta guía](https://manuellujanvilchez.onrender.com/fabric-starter/es/): marcas lo que tienes, te da solo lo que te falta y al final te escribe tu comando. Aquí está lo mismo, en el mismo orden.
<!-- / -->

<!-- video 1 0:40 -->

Vas a trabajar en dos sitios. El primero es **Visual Studio Code** (VS Code), un programa gratuito. A la izquierda tienes tus carpetas. En el centro, el chat con Claude. Y abajo se abre el terminal, que es donde se pegan órdenes: solo lo usas para instalar.

![Un dibujo de la ventana de VS Code, con cuatro sitios. Uno: tus carpetas, a la izquierda. Dos: el chat con Claude, en el centro. Tres: el terminal, abajo, solo para instalar. Cuatro: el botón Claude Code, abajo a la derecha, que abre el chat.](../images/vscode-es.svg)

El segundo sitio es **Fabric**, la página web donde queda todo lo que montas. Las contraseñas de tus datos se escriben ahí, y en ningún otro sitio.

#### Tus cuentas

<!-- video 1 1:21 -->

<!-- web account -->
Necesitas dos cosas. Si no las tienes, las consigues en el paso 2:

- **Un área de trabajo de Fabric, con capacidad.** Es la carpeta de Fabric donde se guarda tu proyecto. La capacidad es la potencia con la que trabaja: la prueba gratuita la trae.
- **Un plan de pago de Claude, o una cuenta de Claude Console.** Vale el plan Pro; el gratuito no incluye Claude Code. Con Claude Console pagas lo que usas.
<!-- / -->

> **¿Vas a usar datos del trabajo?** Pide permiso a tu empresa antes de empezar. Con el ejemplo del café no hace falta.

#### En tu ordenador, con Windows

Primero, VS Code y su chat. Después, una línea que mira qué programas tienes ya.

#### 1. Descarga Visual Studio Code

<!-- video 1 1:55 -->

*Estás en: tu navegador*

Entra en [su página](https://code.visualstudio.com/) y pulsa **Download** (Descargar). Abre el fichero que baja, y sigue hasta el final. ¿Ya lo tienes? Ábrelo.

> **¿Te pide iniciar sesión?** Elige **Continue without Signing In** (Continuar sin iniciar sesión): aquí no hace falta.

> **¿Se abre una página de bienvenida?** Ciérrala: aquí no hace falta.

> **¿Te sale en inglés?** Si tu Windows está en español, VS Code te ofrece cambiarlo: di que sí, y se cierra y se abre solo. Si no te lo ofrece, sigue: aquí tienes el nombre de cada botón en los dos idiomas.

#### 2. Pon el chat de Claude

*Estás en: VS Code*

El chat es una extensión, un añadido de VS Code.

![Las extensiones de VS Code, en tres pasos. Uno: Extensiones, los cuatro cuadrados de la izquierda. Dos: busca Claude Code. Tres: Instalar, en la de Anthropic.](../images/extension-es.svg)

1. A la izquierda, pulsa **Extensions** (Extensiones). Son cuatro cuadrados.
2. Busca `Claude Code`.
3. En la de Anthropic, pulsa **Install** (Instalar).

También puedes [abrirla desde este enlace](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code).

> **¿Te pregunta si confías en «Anthropic»?** Es la empresa que hace Claude. Pulsa **Trust Publisher & Install** (Editor de confianza & instalar).

**Qué comprobar:** abajo a la derecha de la ventana pone **Claude Code**.

#### 3. Abre el terminal

*Estás en: VS Code*

Arriba, abre el menú **Terminal → New Terminal** (Nuevo terminal). Se abre en la parte de abajo.

**Qué comprobar:** abajo sale una línea que empieza por `PS`. Ahí es donde se pega.

> **¿No ves ese menú?** Está en los tres puntos de arriba.

#### 4. Mira qué programas tienes

*Estás en: VS Code · el terminal*

La guía usa cuatro programas. Esta línea mira cuáles tienes: no instala ni cambia nada. Cópiala, pégala en el terminal con **Ctrl+V** y pulsa **Intro**:

```powershell
'claude','git','python','fab' | ForEach-Object { $v = try { & $_ --version 2>$null | Select-Object -First 1 } catch {}; "{0}: {1}" -f $_, $(if ($v) { "lo tienes ($v)" } else { 'te falta' }) }
```

Sale algo así:

```text
claude: te falta
git: lo tienes (git version 2.45.2.windows.1)
python: te falta
fab: te falta
```

Si es la primera vez, lo normal es que te falten casi todos.

> **¿Dice que te falta «claude», y acabas de instalarlo?** Es normal. De momento solo has puesto el chat. El programa es otra cosa, y va en el paso 2.

<!-- web programs -->
| Programa | Para qué sirve aquí |
|---|---|
| Claude Code, el programa (`claude`) | Instala esta guía. La extensión no cuenta: solo pone el chat |
| Git (`git`) | Claude Code lo usa para descargar esta guía |
| Python, de la 3.10 a la 3.14 (`python`) | Ejecuta el programa de la guía |
| CLI de Fabric (`fab`) | Crea, ejecuta y borra las piezas de tu área de trabajo |
<!-- / -->

### 2. Instala lo que te falta

<!-- video 1 2:41 -->

<!-- web only -->
Haz solo lo que te falte. Si ya lo tienes todo, ve al punto 5.
<!-- / -->

#### 1. Empieza la prueba gratuita de Fabric

<!-- need fabric -->

*Estás en: Fabric*

Dura 60 días. Se entra con una cuenta de trabajo o de estudios.

1. Abre [app.fabric.microsoft.com](https://app.fabric.microsoft.com) y entra con tu cuenta.
2. Arriba a la derecha, pulsa tu foto. Después, **Start trial** (Iniciar prueba) o **Free trial** (Prueba gratuita).
3. Acepta las condiciones y pulsa **Activate** (Activar).

**Qué comprobar:** pulsa otra vez tu foto. Pone los días de prueba que te quedan.

> **¿Tu empresa ya usa Fabric?** Quizá no te haga falta la prueba. Pregunta si hay un área de trabajo con capacidad para ti.

> **¿No ves ese botón, o no te deja?** Puede que tu empresa lo tenga apagado: pregunta a quien lleva Fabric. Microsoft cuenta [todos los casos aquí](https://learn.microsoft.com/es-es/fabric/fundamentals/fabric-trial).

> **¿Solo tienes un correo personal?** Se puede, pero es más largo. Creas una cuenta de Azure, que puede pedirte un teléfono y una forma de pago. Dentro creas un usuario, y con ese entras en Fabric. [Estos son los pasos](https://learn.microsoft.com/es-es/fabric/fundamentals/free-trial-account-personal-email). Con una cuenta recién creada, Microsoft no asegura la prueba: espera a tenerla antes de pagar Claude.

#### 2. Crea tu área de trabajo

<!-- need fabric -->

*Estás en: Fabric*

1. A la izquierda, pulsa **Workspaces** (Áreas de trabajo), y después **New workspace** (Nueva área de trabajo).
2. Ponle un nombre, como `Pruebas`. Si ya lo usa alguien, añade el tuyo: `Pruebas Ana`. Acuérdate de él: se lo vas a decir a Claude.
3. Abre **Advanced** (Avanzado) y elige el tipo **Fabric Trial**, el de la prueba.
4. Pulsa **Apply** (Aplicar).

Quien tenga acceso a tu área de trabajo puede ver los datos que subas a ella. Para probar, lo mejor es una nueva, como esta.

#### 3. Instala los programas

<!-- need claude git python -->

*Estás en: VS Code · el terminal*

<!-- web winget -->
Si ya tienes alguno, quítalo de la línea. Pégala en el terminal y pulsa **Intro**:

```powershell
winget install Anthropic.ClaudeCode Git.Git Python.Python.3.12
```
<!-- / -->

- Si te pide aceptar unas condiciones, escribe `Y` y pulsa Intro.
- Si Windows pide permiso en otra ventana, di que sí.
- Si pide la contraseña de un administrador, avisa a informática.

**Qué comprobar:** ha terminado cuando vuelve a salir una línea que empieza por `PS`.

#### 4. Cierra VS Code, y ábrelo otra vez

<!-- need claude git python -->

*Estás en: VS Code*

Cierra VS Code del todo y ábrelo. Si no, no encuentra lo que acabas de instalar. Después, abre otra vez el terminal: **Terminal → New Terminal** (Nuevo terminal).

#### 5. Instala la guía, y entra en Fabric

*Estás en: VS Code · el terminal*

La guía, además de leerse, se instala: es un añadido de Claude Code, y con él Claude sabe hacer estos pasos.

<!-- web tenant -->
> **¿Tu cuenta entra en el Fabric de más de una empresa?** Di en cuál: `fab auth login --tenant <código>`. El código está en Fabric, en el **?** de arriba, **About** (Acerca de): es lo que va detrás de `ctid=`.
<!-- / -->

<!-- web rest -->
Pega estas líneas, todas juntas, y pulsa **Intro**:

```powershell
pip install ms-fabric-cli
claude plugin marketplace add LargoLujan/fabric-starter
claude plugin install fabric-starter@fabric-starter
fab auth login
```
<!-- / -->

> **¿VS Code avisa de que pegas varias líneas?** Pulsa **Paste** (Pegar), no **Paste as one line**.

La última es para entrar en Fabric. Te pregunta cómo:

```text
? How would you like to authenticate Fabric CLI?
> Interactive with a web browser
  Service principal authentication with secret
  ...
```

1. Con las flechas del teclado, elige **Interactive with a web browser**, y pulsa **Intro**.
2. Sale una ventana: elige la cuenta con la que entras en Fabric.

> **¿No ves esa ventana?** Mira detrás de VS Code.

<!-- web update -->
> **¿Ya tenías la guía?** Actualízala con dos líneas: `claude plugin marketplace update fabric-starter` y `claude plugin update fabric-starter@fabric-starter`. Después, abre un chat nuevo.
<!-- / -->

#### 6. Comprueba que está todo

*Estás en: VS Code · el terminal*

Pega otra vez la línea que mira tus programas. Lleva debajo otra, que mira si está la guía:

```powershell
'claude','git','python','fab' | ForEach-Object { $v = try { & $_ --version 2>$null | Select-Object -First 1 } catch {}; "{0}: {1}" -f $_, $(if ($v) { "lo tienes ($v)" } else { 'te falta' }) }
claude plugin list
```

**Qué comprobar:** los cuatro dicen «lo tienes», y en la lista sale `fabric-starter`.

> **¿Alguno sigue en «te falta»?** Cierra VS Code del todo, ábrelo y prueba otra vez. Si sigue igual, mira [Si algo falla](#si-algo-falla).

> **¿No sale `fabric-starter`?** Pega otra vez las dos líneas de antes que empiezan por `claude plugin`.

<!-- video 1 3:16 -->

> **¿Qué acabas de instalar?** Cuatro comandos, que se escriben en el chat de Claude. `new-project` monta el proyecto: es el del paso 5. `new-data` hace que cargue solo lo nuevo, y `table-care` le pone horario y cuida las tablas: los dos son de la [etapa 4](#4-cargas-que-se-hacen-solas). Y `live-data`, de la [etapa 5](#5-datos-en-directo), es para datos que no paran de llegar. No hace falta que te los aprendas: escribe `/` en el chat, y Claude te los enseña.

#### 7. Elige un plan de Claude

<!-- need claude_plan -->

*Estás en: tu navegador*

Es lo único que pagas para empezar. Por eso va ahora, cuando lo demás ya está.

1. Abre [claude.com/pricing](https://claude.com/pricing), que está en inglés.
2. Elige **Pro**. En diciembre de 2026 cuesta unos 20 dólares al mes, más impuestos.

> **¿Es para el trabajo?** Pregunta antes si tu empresa ya tiene Claude.

> **¿Prefieres pagar solo lo que uses?** Abre una cuenta de Claude Console, en vez de un plan.

#### 8. Crea tu carpeta

<!-- video 1 4:49 -->

*Estás en: VS Code*

![Tu carpeta, en tres pasos. Uno: el menú Archivo, Abrir carpeta. Dos: Nueva carpeta, y su nombre, proyectos-fabric. Tres: Seleccionar carpeta.](../images/folder-es.svg)

1. Abre el menú **File → Open Folder** (Archivo → Abrir carpeta).
2. Ve a un sitio que encuentres después, como Documentos.
3. Pulsa **Nueva carpeta** y llámala `proyectos-fabric`.
4. Pulsa **Seleccionar carpeta**.

> **¿Te pregunta si confías en los autores de los archivos?** Pulsa **Yes, I trust the authors** (Sí, confío en los autores): la carpeta la acabas de crear tú.

> **¿Ya tienes una carpeta de otro proyecto?** Vale la misma. Ábrela en **File → Open Recent** (Archivo → Abrir reciente).

**Qué comprobar:** tu carpeta sale a la izquierda.

#### 9. Abre el chat

*Estás en: VS Code*

1. Abajo a la derecha, pulsa **Claude Code**.
2. La primera vez te pide entrar en Claude. Elige **Claude.ai Subscription** si tienes un plan de pago, o **Anthropic Console** si tu cuenta es de Claude Console. Se abre el navegador: acepta, y vuelve a VS Code.
3. Cuando te pregunte si confías en la carpeta, pulsa **Trust folder**: la acabas de crear tú.

**Qué comprobar:** abajo hay una caja para escribir. Ahí le hablas a Claude.

> **¿Se ha abierto un chat de Copilot, a la derecha?** Ciérralo: no es ese.

> **¿Qué modelo elijo?** Deja el que viene. Si eliges tú, que sea Sonnet u Opus: con Haiku va peor.

> **¿Se queda en «Starting Claude Code…»?** Está esperando a que contestes si confías en la carpeta. Busca esa ventana, y pulsa **Trust folder**.

### 3. Di cuál es tu proyecto

<!-- video 1 5:25 -->

*Estás en: esta página*

<!-- web project -->
Aquí no tienes que escribir nada: lo rellenas en [la página web](https://manuellujanvilchez.onrender.com/fabric-starter/es/#step-3), o te lo pregunta Claude en el paso 5. Son tres cosas:

- **Cómo se llama.** Todo lo que cree Claude empieza por este nombre.
- **En qué área de trabajo va.** Vale su nombre, o la dirección de su página.
- **Dónde están ahora tus datos.** En un fichero, una base de datos, SharePoint, una dirección web, una API, una tabla que ya está en Fabric, o en ningún sitio: usas el ejemplo, las ventas inventadas de un café.

¿Es tu primera vez? Elige el ejemplo. Son las ventas de un café, y es lo que montas en la etapa 2.
<!-- / -->

- **¿Son datos del trabajo?** Pide permiso a tu empresa. La guía le pide a Claude que no lea tus filas: solo los nombres de las columnas, los recuentos y los totales.
- **¿Son tuyos, y no el ejemplo?** La [etapa 3](#3-con-tus-datos) te dice qué necesitas para cada sitio.

### 4. Di qué necesitas

<!-- video 1 5:33 -->

*Estás en: esta página*

Cuatro preguntas, y ninguna es de tecnología. Tú dices qué necesitas, y la tecnología sale de ahí. ¿Dudas en alguna? Deja la primera: es la más sencilla.

<!-- web questions -->
Tampoco aquí tienes que escribir nada: eliges en [la página web](https://manuellujanvilchez.onrender.com/fabric-starter/es/#step-4), o te lo pregunta Claude en el paso 5. Con el ejemplo no te lo pregunta: las respuestas del café van en el comando que tienes allí. Cada respuesta lleva una comparación, y detrás su nombre técnico:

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

El café contesta: cada día; cambia, y quiero recordar cómo era; solo el informe; y sí, quiero aprenderlo.
<!-- / -->

### 5. Pega tu comando

<!-- video 1 5:50 -->

*Estás en: VS Code · el chat de Claude*

<!-- web command -->
Lo escribe [la página web](https://manuellujanvilchez.onrender.com/fabric-starter/es/#step-5) con tus respuestas. El del café es este. Pégalo en el chat y pulsa **Intro**:

```
/fabric-starter:new-project lang=es project="Ventas café" workspace="Pruebas" from=example fresh=day change=hist who=report code=yes
```

Si prefieres contestarlo todo allí, escribe solo `/fabric-starter:new-project`.
<!-- / -->

Lo que le dices a Claude va en el chat. En el terminal, solo lo de instalar.

> **¿Has cerrado VS Code, o el chat?** Abre VS Code. Tu carpeta está en **File → Open Recent** (Archivo → Abrir reciente). Después pulsa **Claude Code**, abajo a la derecha.

> **¿Te pide permiso para ejecutar el programa de la guía?** Pulsa el botón que empieza por **Yes, allow**, o por **Yes, and don't ask again**. Así no te lo pregunta cada vez.

<!-- web asks -->
**Qué comprobar:** Claude te contesta. Mira tu ordenador y tu área de trabajo, te dice si falta algo, y pregunta solo lo que queda de tu proyecto.
<!-- / -->

<!-- web map -->
<!-- / -->

<!-- web then -->
¿Has elegido el ejemplo? Sigue en la [etapa 2](#2-tu-primer-proyecto), y lo montas paso a paso. ¿Son tus datos? En la [etapa 3](#3-con-tus-datos) ves qué contestar.
<!-- / -->

¿Lo dejas para otro día? Mira [cómo volver](#cuando-vuelvas-otro-día).

## 2. Tu primer proyecto

Vas a montar un proyecto pequeño y completo: las ventas de un café. Empiezas con dos ficheros y acabas con un informe de Power BI. Claude monta cada pieza, te enseña sus números y espera. Tú los miras y dices que sí.

Ficheros → Bronze → Silver → Gold → Modelo → Informe

Los datos son inventados y vienen con la guía, así que puedes probar sin miedo.

**Antes de empezar,** haz la [etapa 1](#1-prepáralo-todo). **¿Ya has pegado tu comando? No lo pegues otra vez:** Claude te está esperando. Si todavía no, lo tienes en [su último paso](#5-pega-tu-comando).

Aquí montas el café, y cada paso te dice qué número tiene que salir. ¿Has elegido tus datos? Ve a la [etapa 3](#3-con-tus-datos).

### 1. Cuatro palabras que vas a ver

<!-- video 1 3:51 -->

*Solo para leer*

Claude te espera: lee sin prisa los pasos 1 y 2, y contéstale en el 3.

Claude crea estas piezas por ti, en Fabric. No hace falta que las aprendas: te basta con reconocerlas.

- **Lakehouse.** Donde se guardan tus datos: ficheros y tablas. *Como tu nevera.*
- **Cuaderno.** Una página con código, que se ejecuta de arriba abajo. La escribe Claude. *Como una receta.*
- **Pipeline.** La lista de pasos, uno detrás de otro, con un solo botón. Si tienes Fabric en español, lo verás como «canalización». *Como una lista de tareas.*
- **Modelo semántico.** Tus fórmulas, cada una con su nombre, para que Power BI las entienda. *Por ejemplo: Ventas = unidades × precio.*

### 2. Las tres capas: bronze, silver y gold

<!-- video 1 4:26 -->

*Solo para leer*

Dentro del lakehouse, los datos pasan por tres capas. En cada una están un poco más listos.

- **Bronze.** Lo que llega, tal como llega. *Como la compra, sin sacar de la bolsa.*
- **Silver.** Lo mismo, sin filas repetidas ni vacías. *Como la verdura, ya lavada.*
- **Gold.** La respuesta, ya sumada. *Como el plato en la mesa.*

Míralo con cuatro filas del fichero del café:

| Id venta | Producto | Unidades | ¿Pasa a silver? |
|---|---|---|---|
| 17 | Café | 54 | ✓ sí |
| 18 | Té | 17 | ✓ sí |
| 18 | Té | 17 | ✗ repetida |
| 365 | Café | | ✗ sin unidades |

Bronze guarda las cuatro. Silver se queda con dos. Y gold suma las que quedan: cuánto se vendió cada día, de cada producto.

### 3. Dile a Claude qué quieres saber

<!-- video 1 6:02 -->

*Estás en: VS Code · el chat de Claude*

Ya has pegado tu comando. Claude comprueba que lo tienes todo, mira los ficheros del café y te pregunta solo lo que falta: qué totales quieres.

> **Claude:** Vamos a montar las ventas de tu café. Todavía no hay nada creado. ¿Qué quieres saber? Te propongo estos totales, por producto y por categoría:
>
> - Ventas: unidades × precio
> - Unidades
> - Líneas de venta: cuántas ventas hay
>
> **Tú:** Sí, esos totales, y por día

¿Prefieres otra cosa? Pídela con tus palabras, como «mejor por meses».

> **¿Te pregunta también el nombre, o el área de trabajo?** Es que los dejaste en blanco. Contesta «Ventas café», y el nombre de tu área.

Claude no dice siempre las mismas frases, así que las tuyas no serán iguales que estas. Los números, sí.

> **¿Te pide permiso para ejecutar un programa?** Es el de la guía, el que crea las piezas en Fabric. Pulsa el botón que empieza por **Yes, allow**, o por **Yes, and don't ask again**.

### 4. Lee el plan, y di que sí

<!-- video 1 6:11 -->

*Estás en: VS Code · el chat de Claude*

Antes de crear nada, Claude te enseña el plan: qué va a crear y cómo se va a llamar cada cosa.

**Tiene que salir una tabla como esta,** con algo más de detalle:

| Paso | Qué hace | Nombre |
|---|---|---|
| 1. Bronze | Trae los datos | `ventas_cafe_1_bronze` |
| 2. Silver | Los limpia | `ventas_cafe_2_silver` |
| 3. Gold | Une y suma | `ventas_cafe_3_gold` |
| 4. Modelo semántico | Pone nombre a los totales | `ventas_cafe_model` |
| 5. Informe | Los enseña en una página | `ventas_cafe_report` |
| 6. Pipeline | Lo repite todo con un botón | `ventas_cafe_pipeline` |
| 7, 8 y 9 | Solo lo nuevo, el horario y el cuidado de las tablas | Más adelante |

Mira tres cosas:

1. **Los nombres.** Si quieres cambiar alguno, dilo ahora. Cuando la pieza existe, ya no se puede.
2. **Cómo se calcula cada total.** Está debajo de la tabla: Ventas = unidades × precio.
3. **Los tres últimos pasos.** Salen de tus respuestas de la etapa 1, y los montas en la [etapa 4](#4-cargas-que-se-hacen-solas). ¿No te salen? No pasa nada: es que contestaste otra cosa, o pegaste el comando sin tus respuestas. Allí los montas igual.

> **Claude:** Este es el plan. Todavía no existe nada en Fabric. ¿Está bien así, o quieres otros nombres?
>
> **Tú:** Está bien, sí

Con ese sí empieza el primer paso.

### 5. Bronze: entran los datos

<!-- video 1 6:29 -->

*Estás en: VS Code · el chat de Claude*

Claude crea el lakehouse, sube los dos ficheros y los carga con el primer cuaderno. Cada paso tarda unos minutos, y es normal.

> **Claude:** Bronze ya está:
>
> - ventas: **371** filas en el fichero y **371** en bronze
> - productos: **4** filas en el fichero y **4** en bronze
>
> Ahora toca silver: quita lo repetido y lo vacío. ¿Sigo?
>
> **Tú:** Sí, sigue

**Qué comprobar:** que los dos números sean iguales. 371 y 371: ha entrado todo.

¿Quieres verlo? Abre el enlace que te da Claude: es tu lakehouse, en Fabric. Pulsa **Tables** (Tablas), después **bronze** y después **ventas**.

> **¿Claude se para a mitad?** Casi siempre basta con esperar, o con escribir «sigue». Si no, mira [Si algo falla](#si-algo-falla).

### 6. Silver: se limpian

<!-- video 1 6:43 -->

*Estás en: VS Code · el chat de Claude*

El segundo cuaderno quita las filas repetidas, las vacías y las que no se pueden sumar, como una venta sin unidades. Y da a cada columna su tipo: una fecha es una fecha, y un número es un número.

> **Claude:** Silver ya está:
>
> - ventas: **371** filas, menos **6** repetidas y **1** sin unidades, son **364**
> - productos: **4** filas, y ninguna repetida
>
> Ahora toca gold: une cada venta con su producto, y suma. ¿Sigo?
>
> **Tú:** Sí, sigue

**Qué comprobar:** la resta. 371 − 6 − 1 = 364.

### 7. Gold: se suman

<!-- video 1 6:49 -->

*Estás en: VS Code · el chat de Claude*

El tercer cuaderno une cada venta con su producto y suma. Así queda el primer día en la tabla `gold.ventas_resumen`:

| Fecha | Producto | Categoría | Ventas |
|---|---|---|---|
| 01/09/2026 | Café | Bebida | 43,5 |
| 01/09/2026 | Té | Bebida | 25,2 |
| 01/09/2026 | Cruasán | Comida | 57,2 |
| 01/09/2026 | Bocadillo | Comida | 54,0 |

> **Claude:** Gold ya está. El total de Ventas es el mismo en los tres sitios:
>
> - **18.751,9** en silver
> - **18.751,9** en gold
> - **18.751,9** en los ficheros, sumado aparte, sin Fabric
>
> Ahora toca el modelo: pone nombre a los totales. ¿Sigo?
>
> **Tú:** Sí, sigue

**Qué comprobar:** que los tres sean iguales. No te lo saltes: es tu seguro. Si un número no cuadra, Claude tiene que pararse y decírtelo. Pero míralos tú también.

### 8. El modelo: cada total, con su nombre

<!-- video 1 7:02 -->

*Estás en: VS Code · el chat de Claude*

El modelo semántico guarda las fórmulas. Se escriben una vez, y todos los informes suman igual.

> **Claude:** El modelo ya está, y suma lo mismo que gold:
>
> - Ventas: **18.751,9**
> - Unidades: **8.806**
> - Líneas de venta: **364**
>
> Ahora toca el informe. ¿Sigo?
>
> **Tú:** Sí, sigue

**Qué comprobar:** que Ventas siga siendo 18.751,9.

### 9. El informe: ábrelo

<!-- video 1 7:05 -->

*Estás en: Fabric*

Claude te da el enlace. Ábrelo: es una página de Power BI con los totales arriba y las ventas por día, por producto y por categoría.

![El informe del café. Arriba, tres números: Ventas, 18.751,9; Unidades, 8.806; Líneas de venta, 364. Debajo, una línea con las ventas de cada día. Y dos gráficos de barras: por producto, con el cruasán el primero, y por categoría, con la comida la primera.](../images/report-es.svg)

**Qué comprobar:** el número de arriba. Tiene que ser 18.751,9, el mismo que en gold.

¿Está bien? Vuelve al chat y dile que siga.

### 10. El pipeline: todo otra vez, con un botón

<!-- video 1 7:18 -->

*Estás en: VS Code · el chat de Claude*

Hasta aquí has ido paso a paso. El pipeline guarda esos pasos en orden, para repetirlos cuando haya datos nuevos. Claude lo crea y lo ejecuta entero una vez.

✓ Bronze → ✓ Silver → ✓ Gold

> **Claude:** El pipeline ya está, y ha terminado todos sus pasos. No tiene horario: se ejecuta cuando tú lo lanzas.

**Qué comprobar:** abre su enlace y pulsa **View run history** (Ver historial de ejecuciones). La última tiene que decir **Succeeded** (Correcto).

¿Quieres lanzarlo tú? En esa misma página, pulsa **Run** (Ejecutar). Cada caja se pone en verde cuando termina. Al acabar, el informe enseña los números nuevos.

> **¿Has cambiado un fichero de tu ordenador?** El botón no basta: Fabric no ve tu ordenador. Dile a Claude: «he cambiado el fichero, cárgalo otra vez».

Después, Claude te propone seguir con lo que falta: es la [etapa 4](#4-cargas-que-se-hacen-solas). Si vas en orden, escribe «ahora no»: antes viene la [etapa 3](#3-con-tus-datos), con tus datos. ¿Prefieres seguir ya con el café? Dile que sí, y ve al [paso 4 de la etapa 4](#4-pídele-que-cargue-solo-lo-nuevo).

### 11. Ya tienes tu primer proyecto

*Solo para leer*

En Fabric tienes un lakehouse, tres cuadernos, un modelo, un informe y un pipeline. Y en tu ordenador, una carpeta con el plan y el código de cada pieza.

| Si quieres… | Haz esto |
|---|---|
| Enseñárselo a alguien | Con **Share** (Compartir) no basta: el informe lee los datos con la cuenta de quien mira, y esa persona puede verlo vacío. Cómo darle acceso va en la etapa 6, «Quién ve qué», que estoy preparando: hasta entonces, enséñaselo tú en tu pantalla |
| Cambiar algo | Dile, por ejemplo: «añade un total con las ventas de cada mes» |
| Entender una pieza | Dile: «explícame qué hace el cuaderno de silver» |
| Borrarlo todo | Si vas a hacer las etapas 4 y 5, espera: siguen con este café. Si no, dile: «bórralo todo». La guía le pide a Claude que antes te enseñe la lista, y que espere a tu sí. Se va lo que creó, con [todo lo que haya dentro](#cámbialo-o-bórralo) |

#### Cuando vuelvas otro día

Abre VS Code: vuelven solas tu carpeta y tu conversación. No pegues otra vez el comando que empieza el proyecto: escribe en el chat qué quieres hacer.

> **¿No sale tu carpeta?** Abre el menú **File → Open Recent** (Archivo → Abrir reciente).

> **¿No sale el chat?** Pulsa **Claude Code**, abajo a la derecha.

> **¿El chat sale vacío?** Pulsa **Session history**, el reloj de arriba, y elige la última conversación. Si no está, mira abajo del todo, en **Archived sessions**: ahí van a los 14 días. ¿Tampoco? Abre un chat nuevo y escribe «sigue con mi proyecto», con su nombre: a los 30 días, las conversaciones se borran, y tu proyecto no.

#### ¿Por dónde sigo?

- ¿Quieres hacerlo **con tus datos**? Sigue con la [etapa 3](#3-con-tus-datos).
- ¿Quieres que el café **se cargue solo cada noche**? Ve a la [etapa 4](#4-cargas-que-se-hacen-solas).

## 3. Con tus datos

Ahora, con lo tuyo. Los pasos son los mismos que con el café. Solo cambia una cosa: de dónde vienen los datos.

Tus datos → Quién los trae → Bronze → Silver → Gold → Informe

**Antes de empezar,** monta el café de la [etapa 2](#2-tu-primer-proyecto): es la manera más rápida de entender lo demás. **¿Ya has pegado tu comando con tus datos?** Sigue aquí: Claude te está esperando. ¿Son datos del trabajo? Pide permiso a tu empresa. Y piensa en quién más tiene acceso a tu área de trabajo: puede ver los datos que subas a ella.

### 1. Di dónde están tus datos

<!-- video 1 7:40 -->

*Estás en: esta página*

Ese sitio se llama **origen**, y cada proyecto tiene uno. Varios ficheros o varias tablas del mismo sitio son un solo proyecto. Si están en dos sitios, son dos proyectos, y después [los juntas](#3-junta-varios-sitios).

**¿Ya has pegado tu comando, con tus datos elegidos?** Abre tu origen, más abajo. Si no:

1. Vuelve a la etapa 1, [paso 3](#3-di-cuál-es-tu-proyecto). Pon otro nombre y elige dónde están tus datos.
2. Contesta las [cuatro preguntas](#4-di-qué-necesitas), ahora pensando en tus datos.
3. En el [paso 5](#5-pega-tu-comando) tienes tu comando nuevo. Pégalo en el chat de Claude, en la misma carpeta de siempre. Vale el mismo chat.
4. Vuelve a esta página.

Claude te pregunta por tu origen. Abre aquí el tuyo, y verás qué contestar:

#### Un fichero de tu ordenador

<!-- pick file -->

<!-- video 1 8:09 -->

Es lo más fácil: no hace falta conexión. Vale un Excel (`.xlsx`) o un CSV, que es una tabla escrita como texto. También un JSON o un Parquet: si no los conoces, no te hacen falta.

1. Abre el fichero y mira que la primera fila sea la de los títulos, sin nada encima. Después, ciérralo.
2. Pulsa sobre él con el botón derecho, y elige **Copiar como ruta de acceso**. La ruta es la dirección del fichero dentro de tu ordenador.
3. Pégala en el chat:

> **Tú:** Mis ventas están en `C:\datos\ventas.xlsx`
>
> **Claude:** Es un Excel con dos hojas: Ventas y Notas. ¿Cuál es la buena?
>
> **Tú:** Ventas

Claude mira cuántas filas hay, si alguna está repetida o vacía, y qué columna no se repite nunca. Sigue en el [paso 5](#5-elige-cómo-se-traen). ¿Dijiste que sí a ver el código, y solo quieres el informe? Entonces no queda nada que elegir: ve al [paso 7](#7-lee-el-plan-y-móntalo).

> **¿No ves «Copiar como ruta de acceso»?** En Windows 10, pulsa también la tecla **Mayús** mientras usas el botón derecho.

> **¿Y cuando cambie mi Excel?** Guárdalo, ciérralo y escribe: «he cambiado el Excel, cárgalo otra vez».

> **¿Tienes un fichero por mes?** Dile: «tengo uno por mes: ventas_enero, ventas_febrero…». Si tienen las mismas columnas, los lee juntos, como una sola tabla. Lo verás escrito `ventas_*.csv`: el asterisco quiere decir «todos los que empiecen así».

> **¿Las ventas están en un fichero, y los productos en otro?** Dale los dos. Es un solo proyecto, igual que el café.

> **¿Pesa mucho?** Caben hasta 100 MB por tabla. Para empezar, guarda solo una parte, como el último año.

> **¿Va a ver Claude mis datos?** Ve la primera fila, la de los títulos, los recuentos y los totales. Si algo falla, también el mensaje del error. La guía le pide que no lea tus filas. Es una regla, no una barrera: no abras el fichero en VS Code ni lo arrastres al chat.

#### Una base de datos

<!-- pick db -->

<!-- video 1 9:11 -->

Es donde un programa de la empresa guarda sus datos. Hace falta una conexión: su dirección, y cómo entras. Pide estas tres cosas a quien la lleva, y pregúntale también si hace falta una [puerta de enlace](#3-pregunta-si-hace-falta-una-puerta-de-enlace):

- **Servidor.** El ordenador donde está la base de datos. *Como la dirección de un edificio.*
- **Base de datos.** Su nombre dentro de ese servidor. *Como el piso y la puerta.*
- **Inicio de sesión.** Tu cuenta, o un usuario y una contraseña. *Como la llave.*

Claude te lo pregunta de una en una:

> **Tú:** Tengo los datos en un SQL Server
>
> **Claude:** He mirado tus conexiones y no hay ninguna de ese tipo. La creamos. ¿Cómo se llama el servidor?
>
> **Tú:** servidor-cafe
>
> **Claude:** ¿Y la base de datos?
>
> **Tú:** tienda
>
> **Claude:** ¿Cómo entras en ella?
>
> - Con mi cuenta
> - Usuario y contraseña
>
> **Tú:** Usuario y contraseña

Aquí dices solo cómo entras. La contraseña no se escribe en el chat: se escribe en Fabric. Sigue en el [paso 2](#2-crea-la-conexión-si-te-hace-falta).

> **¿No es un SQL Server?** La guía también sabe abrir Azure SQL, PostgreSQL, MySQL y Oracle. Pero esas [no las he probado](#4-qué-he-probado-y-qué-no).

#### SharePoint

<!-- pick sharepoint -->

<!-- video 1 11:04 -->

Son los ficheros y las listas que comparte tu equipo. Una **lista** es una tabla que se rellena desde la web. Hace falta una conexión: la dirección del sitio, y tu cuenta.

1. Abre el sitio en tu navegador, y copia su dirección solo hasta el nombre del sitio.
2. Pégala en el chat, y di qué quieres. De un fichero, su carpeta, su nombre y, si es un Excel, la hoja. De una lista, su nombre.

| La dirección | ¿La copias? |
|---|---|
| `https://cafe.sharepoint.com/sites/ventas` | ✓ sí |
| `/Documentos%20compartidos/Forms/AllItems.aspx` | ✗ no |

Las listas las he probado. Los ficheros, todavía no: si usas uno, compara bien el número de filas.

Ahora crea la conexión, con tu cuenta de Microsoft: son los pasos del [paso 2](#2-crea-la-conexión-si-te-hace-falta).

¿No sabes cómo se llama la lista? Cuando tengas la conexión, pídele que te enseñe las que hay:

> **Tú:** Mis datos están en `https://cafe.sharepoint.com/sites/ventas`. Enséñame las listas que hay en ese sitio
>
> **Claude:** Hay tres listas: Pedidos, Productos y Tareas. ¿Cuál quieres?
>
> **Tú:** Pedidos

#### Una API

<!-- pick api -->

<!-- video 1 11:29 -->

Una API es una ventanilla donde un programa le pide datos a otro. Hace falta una conexión: su dirección y, si la pide, una clave. Si es pública, la conexión la crea Claude.

Dale a Claude la dirección sin ninguna clave dentro, y di qué quieres. A veces la clave va al final, detrás de algo como `api_key=`: quita ese trozo. Es como una contraseña, y se escribe en Fabric, nunca en el chat.

> **Tú:** Quiero los pedidos de `https://api.cafe.example/v2`
>
> **Claude:** Los da de cien en cien. He encontrado dónde está la página siguiente, así que los traigo todos.

Fíjate en eso: una API no te lo da todo de golpe. Te da cien pedidos, y te dice dónde están los cien siguientes. Eso son **páginas**. Si te quedas en la primera, te faltan datos, y no sale ningún error.

**Qué comprobar:** mira siempre cuántas filas entran, y si son las que debería haber. Si faltan, o si es un número redondo, como 100, puede ser solo la primera página.

Si pide una clave, sigue en el [paso 2](#2-crea-la-conexión-si-te-hace-falta). Si no, en el [paso 5](#5-elige-cómo-se-traen).

> **¿Faltan filas, o Claude te pregunta cómo cuenta páginas tu API?** Mira su documentación: puede contar páginas (1, 2, 3…), contar filas (0, 100, 200…) o dar un código para la siguiente. Dile a Claude lo que pone allí, y lo escribe él.

#### Una dirección web

<!-- pick web -->

<!-- video 1 8:40 -->

Vale un enlace que descarga un CSV, como los de las páginas de datos públicos. Si no pide contraseña, no hace falta conexión.

1. Pulsa el botón de descarga con el botón derecho, y elige **Copiar dirección de enlace**. En Edge se llama **Copiar vínculo**.
2. Pruébala: pégala en una pestaña nueva. Se tiene que descargar el fichero. Si se abre una página que no es el fichero, ese no es el enlace.
3. Pégala en el chat:

> **Tú:** Los datos están en `https://cafe.example/ventas.csv`

¿Pide contraseña? Entonces hace falta una conexión: sigue en el [paso 2](#2-crea-la-conexión-si-te-hace-falta). Si no la pide, la trae siempre un cuaderno, así que no hay nada que elegir: sigue en el [paso 6](#6-di-dónde-se-queda-el-resultado).

#### Una tabla que ya está en Fabric

<!-- pick fabric -->

<!-- video 1 12:01 -->

No hace falta conexión.

1. Abre su lakehouse en Fabric, y copia la dirección del navegador.
2. Pégala en el chat, con el nombre de la tabla:

> **Tú:** Está en Fabric: `https://app.fabric.microsoft.com/groups/.../lakehouses/...` La tabla se llama ventas
>
> **Claude:** Encontrada. Ya sé cuántas filas y qué columnas tiene.

Sigue en el [paso 5](#5-elige-cómo-se-traen).

#### Ninguno: quiero practicar con una conexión

<!-- pick practice -->

<!-- video 1 12:01 -->

Pide el origen público. Es Northwind, una tienda inventada de Microsoft, con pedidos, clientes y productos. No pide contraseña, así que es la mejor manera de perderles el miedo a las conexiones.

Para practicar no hace falta que vuelvas a la etapa 1. Pega esto en el chat de Claude:

```
/fabric-starter:new-project
```

Va sin tus respuestas, así que Claude te pregunta también el idioma y lo que contestaste en la etapa 1. Cuando te pregunte dónde están tus datos, dile:

> **Tú:** Quiero practicar con una conexión, pero no tengo base de datos
>
> **Claude:** Podemos usar Northwind, una tienda inventada. No pide contraseña, así que la conexión la creo yo. ¿Te parece?
>
> **Tú:** Sí, créala

El tipo de esa conexión es OData: una manera estándar de pedir tablas por la web. Después te pregunta qué tablas quieres: sigue en el [punto 5 del paso 2](#5-vuelve-al-chat-y-di-ya-está).

### 2. Crea la conexión, si te hace falta

<!-- video 1 8:47 -->

Una **conexión** es una dirección con su inicio de sesión, guardados juntos en Fabric. Es como dejarle a un vecino la dirección de tu casa y una llave: entra cuando hace falta, y no te llama cada vez. Se crea una vez, y te vale para otros proyectos.

¿Tus datos están en un fichero, en Fabric o en una dirección web que no pide contraseña? No te hace falta: salta al [paso 5, «Elige cómo se traen»](#5-elige-cómo-se-traen).

#### 1. Mira si ya la tienes

*Estás en: VS Code · el chat de Claude*

Lo hace Claude: busca entre tus conexiones. Si hay una que sirva, te pregunta si es esa. Di que sí, y salta al [punto 5 de este paso](#5-vuelve-al-chat-y-di-ya-está): Claude mira qué hay dentro.

#### 2. Di cómo entras

<!-- video 1 9:39 -->

*Estás en: VS Code · el chat de Claude*

Claude te enseña solo las maneras que valen para tu origen. En Fabric las verás con otro nombre:

| Tú entras con… | Fabric lo llama |
|---|---|
| Tu cuenta de Microsoft. Vale para SharePoint y para muchas bases de datos | OAuth 2.0, u Organizational account (la cuenta de tu organización) |
| Usuario y contraseña | Basic (Básica) |
| Una clave de acceso: un texto largo que te da el servicio | Key, o SAS |
| Una aplicación de tu empresa. Te la prepara quien lleva los permisos | Service principal (Entidad de servicio) |
| Nada, porque los datos son públicos | Anonymous (Anónimo) |

Con datos públicos, la conexión la crea Claude: salta también al punto 5. Con las demás, la creas tú, porque llevan tu cuenta o tu contraseña.

#### 3. Pregunta si hace falta una puerta de enlace

<!-- video 1 10:11 -->

*Solo si el servidor está dentro de tu empresa*

Fabric está en internet, y no puede entrar solo en la red de tu empresa. Hace falta una puerta de enlace.

- **Puerta de enlace.** Un programa, en un ordenador de tu empresa, que deja pasar los datos hasta Fabric. En inglés, gateway. *Como el portero de un edificio: baja lo que le pides.*

Normalmente ya hay una, y la lleva informática. Pregúntales: «¿tenemos una puerta de enlace para Fabric, y me das permiso para usarla?».

#### 4. Créala en Fabric

<!-- video 1 10:35 -->

*Estás en: Fabric*

Claude te da el nombre, el tipo y cada dato. Tú los copias aquí:

![Una conexión nueva, en cinco pasos. Uno: el engranaje, Administrar conexiones y puertas de enlace. Dos: Nuevo, y Nube. Tres: su nombre, su tipo, el servidor y la base de datos. Cuatro: cómo entras, y la contraseña. Cinco: Crear.](../images/create-es.svg)

1. Arriba a la derecha, pulsa el engranaje. Después, **Manage connections and gateways** (Administrar conexiones y puertas de enlace).
2. Pulsa **New** (Nuevo) y elige **Cloud** (Nube). Con una puerta de enlace, elige **On-premises** (Local) y cuál es.
3. Escribe el nombre que te ha dado Claude, el tipo, el servidor y la base de datos.
4. Elige cómo entras. Si es con tu cuenta, pulsa **Edit credentials** (Editar credenciales) e inicia sesión. Si es con una contraseña, se escribe aquí, y solo aquí.
5. Pulsa **Create** (Crear).

> **¿No se abre la ventana para iniciar sesión?** Puede que tu navegador la bloquee. Mira si sale un aviso en la barra de direcciones, y permite las ventanas emergentes de esa página.

> **¿Se te ha escapado la contraseña en el chat?** Cámbiala. Es lo más seguro.

#### 5. Vuelve al chat, y di «ya está»

*Estás en: VS Code · el chat de Claude*

> **Tú:** Ya está
>
> **Claude:** La he encontrado. Voy a mirar qué hay dentro: tarda unos dos minutos.
>
> **Claude:** Hay cuatro tablas: pedidos, clientes, productos y facturas. ¿Cuáles quieres?
>
> **Tú:** Pedidos y productos

Elige la tabla que tiene los importes, y las que ponen nombre a las cosas, como la de productos.

Para mirar dentro, Claude crea en tu área de trabajo un cuaderno temporal, y lo borra al terminar. No cambia nada en tu origen.

**Qué comprobar:** Claude te dice los nombres de tus tablas. Si los ves, la conexión funciona.

> **¿No la encuentra?** El nombre de la conexión tiene que ser el que te dio Claude, letra por letra.

> **¿Dice que no puede entrar?** Busca la conexión en Fabric, en esa misma lista. Abre su **Settings** (Configuración), pulsa **Edit credentials** (Editar credenciales) y vuelve a escribir cómo entras.

### 3. Junta varios sitios

<!-- video 1 12:28 -->

*Solo si tus datos están en más de un sitio*

Las ventas en un SQL Server, los precios en un Excel y los productos en una lista de SharePoint. Pasa mucho. Son tres proyectos, y uno más que los junta:

| Proyecto | De dónde salen sus datos | Con qué acaba |
|---|---|---|
| 1. Ventas | Un SQL Server | `silver.ventas` |
| 2. Precios | Un Excel | `silver.precios` |
| 3. Productos | Una lista de SharePoint | `silver.productos` |
| 4. El que las junta | Las tres tablas de antes | El informe |

> **Tú:** Las ventas están en un SQL Server, los precios en un Excel y los productos en una lista de SharePoint
>
> **Claude:** Son tres sitios. Te propongo un proyecto para cada uno, y otro que junta sus tablas ya limpias. El informe sale de ese. ¿Empezamos por las ventas?
>
> **Tú:** Sí

Los tres primeros no necesitan modelo ni informe: solo su tabla silver, que ya está limpia. El último no necesita ninguna conexión, porque todo está ya en Fabric. Claude te pregunta qué columna tienen en común, como el número de producto. Haz esta página una vez por cada proyecto, desde el [paso 1](#1-di-dónde-están-tus-datos).

> **¿Quieres que se carguen solos?** Entonces sigue en cada uno hasta el pipeline, también sin modelo ni informe. El último se carga siempre después de los otros.

### 4. Qué he probado, y qué no

<!-- video 1 12:59 -->

*Solo para leer*

**Probado de principio a fin, en Fabric:**

- Ficheros CSV, Excel, JSON y Parquet
- SQL Server, y la base de datos SQL de Fabric
- Listas de SharePoint
- Un CSV de una web, y API que contestan en JSON o en OData
- Tablas de Fabric

**Preparado, pero sin probar:**

- Ficheros de SharePoint
- Azure SQL, PostgreSQL, MySQL y Oracle
- Los almacenes de Azure: Blob Storage y Data Lake

Si usas uno de los que no he probado, compara bien el número de filas. Y si algo falla, [cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

> **¿Tu origen no está en la lista?** Claude puede escribir la consulta en Power Query, la herramienta de datos de Excel, y te la enseña antes de usarla. Eso tampoco lo he probado.

### 5. Elige cómo se traen

<!-- video 1 13:48 -->

*Estás en: VS Code · el chat de Claude*

Ya sabes de dónde vienen los datos. Ahora, quién los lleva a Fabric. Es como una mudanza: puedes cargar tú las cajas, o llamar a una empresa. Las cajas llegan igual.

- **Cuaderno.** Una página con código. Lo escribe Claude, y tú puedes leerlo. Es la del café. *Como cocinar con la receta delante.*
- **Copy job.** Una lista de tablas que se copian tal como están. Sin código. *Como la hoja de encargo de una mudanza.*
- **Copia en un pipeline.** Lo mismo, como un paso más del pipeline. Sin código. *Como apuntar una tarea más en la lista.*
- **Dataflow Gen2.** El Power Query de Excel, dentro de Fabric. Cambias tus datos con botones. *Como la grabadora de macros: cada clic queda apuntado.*

En la etapa 1 dijiste si quieres ver el código. Con eso, Claude te propone una:

> **Claude:** Tus datos están en un SQL Server, y prefieres no ver código. Te propongo un Copy job: copia las tablas tal como están. ¿Te parece bien?
>
> **Tú:** Sí

<!-- video 1 15:52 -->

> **¿Quieres elegir tú?** Busca tu origen:
>
> | Tu origen | Qué vale |
> |---|---|
> | Un fichero, o una tabla de Fabric | Cuaderno, o copia en un pipeline |
> | Una dirección web | Cuaderno |
> | SQL Server, o Azure SQL | Las cuatro |
> | Otra base de datos | Cuaderno, o Dataflow Gen2 |
> | SharePoint, o una API | Cuaderno, o Dataflow Gen2 |
> | Una base de datos, y más adelante solo lo nuevo | Cuaderno |
>
> Son los límites de esta guía: Fabric permite más. Y si valen varias, mira esto:
>
> | Manera | Elígela si… | Ten en cuenta |
> |---|---|---|
> | Cuaderno | Quieres aprender, o tu origen es una API | Es código, aunque lo escribe Claude |
> | Copy job | Son muchas tablas, y no quieres código | Lo trae todo cada vez, y necesita otra conexión |
> | Copia en un pipeline | Son ficheros, y no quieres código. O en tu trabajo ya usáis pipelines | Con cincuenta tablas son cincuenta cajas: mejor un Copy job |
> | Dataflow Gen2 | Vienes de Excel o de Power BI | Con muchos datos suele ser más lento y gastar más. Necesita otra conexión |

> **¿Te pide otra conexión?** El Copy job y el Dataflow Gen2 trabajan con tu permiso, y Fabric lo guarda en una conexión más. En el Dataflow, es la que deja escribir en tu lakehouse. Claude te da los pasos, iguales que los del [paso 2](#2-crea-la-conexión-si-te-hace-falta). Se crea una vez.

> **¿Qué es Spark?** El motor del cuaderno: reparte el trabajo entre varios ordenadores. Verás su nombre, pero no tienes que hacer nada con él.

### 6. Di dónde se queda el resultado

<!-- video 1 16:21 -->

*Estás en: VS Code · el chat de Claude*

El resultado es la tabla gold. Dónde va depende de quién la use. Lo contestaste en la etapa 1, así que Claude ya lo sabe:

- **El mismo lakehouse.** Solo para el informe de Power BI. No hay nada más que cuidar. *Como tu nevera: a mano.*
- **Un warehouse.** Para gente que consulta con SQL, que es el idioma para preguntar a las tablas. *Como una biblioteca: vienen muchos a consultar.*
- **Una base de datos SQL.** Para una aplicación, que lee y escribe cosas pequeñas todo el día. *Como el mostrador del café.*

Puede ser uno nuevo, o uno que ya tengas en esa área de trabajo. En uno que ya tienes, Claude solo añade su tabla. Si ya hay una con ese nombre, se para.

### 7. Lee el plan, y móntalo

*Estás en: VS Code · el chat de Claude*

Desde aquí es igual que con el café: el plan, bronze, silver, gold, el modelo, el informe y el pipeline. Sigue los pasos de la etapa 2, desde el [paso 3](#3-dile-a-claude-qué-quieres-saber). Con tus datos, Claude te pregunta una cosa más:

> **Claude:** ¿Qué columna no se repite nunca en ventas? Creo que es numero_factura.
>
> **Tú:** Sí, esa

Es la **clave**: sirve para reconocer cada fila, como la matrícula de un coche. No tiene nada que ver con una contraseña. Si un pedido tiene varias líneas, su número se repite, y no es la clave. ¿No lo tienes claro? Di que ninguna.

**Qué comprobar:** cuando tengas el informe, vuelve aquí y mira dos números. En bronze, las mismas filas que en tu origen. Y en el informe, un total que ya conozcas, como las ventas del mes pasado.

### 8. La chuleta

<!-- video 1 16:56 -->

*Solo para leer*

| Tu caso | Qué usar |
|---|---|
| Ficheros en tu ordenador | Un cuaderno, sin conexión |
| Tablas de un SQL Server, sin código | Un Copy job |
| SharePoint o una API, sin código | Un Dataflow Gen2 |
| Una base de datos, y luego solo lo nuevo | Un cuaderno |
| Un servidor dentro de la empresa | Lo mismo, con una puerta de enlace |

Ya tienes tus datos en Fabric. En la [etapa 4](#4-cargas-que-se-hacen-solas) vuelves al café, para que se cargue solo cada noche. Después, haz lo mismo con los tuyos.

## 4. Cargas que se hacen solas

Tu proyecto ya funciona, pero cada carga lo trae todo, y la lanzas tú. Al acabar esta etapa entra solo lo nuevo, cada noche, y te llega un correo si algo falla.

Llega lo nuevo → Se carga de noche → Te avisa si falla

**Antes de empezar,** necesitas un proyecto ya montado. Aquí seguimos con el café de la [etapa 2](#2-tu-primer-proyecto). Los tres primeros pasos son para entender lo que vas a contestar. ¿Prefieres hacerlo ya? Ve al [paso 4](#4-pídele-que-cargue-solo-lo-nuevo), y vuelve si te pierdes.

> **¿Tus datos son pocos, y vienen de una conexión?** Te basta con un horario: ve al [paso 10](#10-ponle-un-horario). No necesitas cargar solo lo nuevo.

### 1. Cuatro maneras de escribir en una tabla

<!-- group Escribirlos bien -->

<!-- video 2 1:06 -->

*Solo para leer*

Hasta ahora, cada carga lo trae todo, desde el principio. Es una **carga completa**: como fotocopiar el libro entero cada día. Una **carga incremental** trae solo lo que ha cambiado: como fotocopiar solo la página nueva. Es más rápida y gasta menos, pero hay que decidir cómo se escribe lo nuevo. Hay cuatro maneras:

- **Reescribir (overwrite).** Borra lo que había, y lo escribe todo otra vez. Úsala solo si llega todo cada vez: lo que no viene, se pierde. *Como la lista de la compra: tiras la vieja y haces otra.*
- **Añadir (append).** Pone lo nuevo al final, y no toca lo de antes. *Como un diario: cada día escribes debajo.*
- **Actualizar (merge).** Busca cada fila: si está, la cambia, y si no, la añade. También se llama upsert. *Como la agenda del móvil: cambias el número en su ficha.*
- **Guardar el historial (SCD tipo 2).** Deja lo de ahora, y también lo de antes con sus fechas. *Como tus direcciones: la de ahora, y las casas donde viviste.*

Para actualizar hace falta la **clave**: la columna que no se repite nunca. Es como la matrícula de un coche: aunque lo pintes de otro color, sigue siendo el mismo. En el café es el número de venta. Sin clave, no se puede actualizar.

<!-- video 2 3:43 -->

Míralo con el café. Al día siguiente llega un fichero con seis ventas nuevas, y una de ayer corregida: eran 29 cruasanes, y son 24.

| Manera | El total | Qué ha pasado |
|---|---|---|
| Actualizar (merge) | 19.004,1 | ✓ cada venta cuenta una vez |
| Añadir (append) | 19.067,9 | ✗ la corregida cuenta dos veces |
| Reescribir (overwrite) | 316,0 | ✗ se han perdido tres meses |

Ninguna de las tres da error. Por eso hay que mirar siempre el total. Cuando actualizas, Claude te enseña también estos tres totales con tus datos.

> **¿Merece la pena?** Si tu tabla se carga entera en unos minutos, no te compliques: reescribirla es sencillo, y casi no falla. El café es pequeño, y lo hacemos para aprender.

### 2. ¿Quieres recordar cómo era antes?

<!-- video 2 4:13 -->

*Solo para leer*

El 2 de diciembre, el café decide que el cruasán ya no es comida: ahora es bollería. Si solo actualizas la fila, los cruasanes de octubre también pasan a ser bollería. Y el informe de octubre, que ya habías enseñado, da otros números.

Para eso está el historial. La fila vieja no se borra: se cierra, y se abre una nueva.

<!-- video 2 5:11 -->

| Producto | Categoría | Desde | Hasta | ¿Vale hoy? |
|---|---|---|---|---|
| Cruasán | Comida | siempre | 2 dic | no |
| Cruasán | Bollería | 2 dic | | sí |

El cruasán tiene dos filas, y es lo correcto: son dos momentos del mismo producto. Cada venta busca la que valía en su fecha. Así, octubre se queda como estaba, y diciembre sale con la categoría nueva. La fecha la apunta la carga: es el día en que llega el cambio, o el que diga tu origen.

**¿Te hace falta?** Hazte esta pregunta: cuando alguien mire el año pasado, ¿quiere verlo como era entonces? Si es que sí, guarda el historial. Si te da igual, actualiza, que es más sencillo.

Este cambio del cruasán es solo para entenderlo: en la prueba del [paso 8](#8-llega-un-fichero-nuevo) no sale.

> **¿Qué quiere decir SCD?** Son las siglas en inglés de «dimensión que cambia despacio». Una **dimensión** es una tabla que describe cosas: productos, clientes, tiendas. El tipo 1 se queda solo con lo de ahora. El tipo 2 guarda también lo de antes.

### 3. Cada capa, a su manera

<!-- video 2 6:06 -->

*Solo para leer*

No eliges una para todo el proyecto: cada capa tiene la suya. Esto es lo que Claude te propone con el café. Con tus datos puede cambiar, y decides tú:

| Capa | Manera | Por qué |
|---|---|---|
| Bronze | Añadir | Guarda todo lo que llega, como un diario. Si algo va mal, lo demás se rehace desde aquí |
| Silver | Actualizar, o guardar el historial | Tiene la fila buena de cada cosa |
| Gold | Reescribir | Es la respuesta, y es pequeña. Si es muy grande, dile a Claude que actualice solo los días que han cambiado |

<!-- video 2 6:34 -->

¿Y con tus datos? Busca tu caso:

| Tus datos | La manera, en silver |
|---|---|
| Una lista pequeña, que siempre llega entera | Reescribir (overwrite) |
| Visitas o lecturas de un sensor, que nunca cambian | Añadir (append) |
| Pedidos o ventas que se corrigen | Actualizar (merge) |
| Clientes que se mudan, y quieres recordar dónde vivían | Guardar el historial (SCD tipo 2) |
| Una tabla sin clave | Reescribir, si llega entera. Añadir, solo si sus filas nunca cambian |

### 4. Pídele que cargue solo lo nuevo

<!-- group Cargar solo lo nuevo -->

<!-- video 2 7:12 -->

*Estás en: VS Code · el chat de Claude*

¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pega este comando. Si Claude no te pregunta con qué proyecto, díselo tú: «con Ventas café».

```
/fabric-starter:new-data
```

> **Claude:** ¿Con qué proyecto trabajamos?
>
> **Tú:** Ventas café
>
> **Claude:** He mirado tus tablas. ventas tiene clave: id_venta. productos también: id_producto. Te hago unas preguntas, de una en una.

Son tres preguntas: qué es nuevo, si puede cambiar y si se puede borrar. Lo que ya contestaste en la etapa 1 no te lo repite.

> **¿Acabas de montar el café, y sigues en el mismo chat?** No te hace falta el comando. Escribe: «sigue con lo que toca».

> **¿Elegiste el Copy job para traer los datos?** Entonces este comando no te vale. Con un Copy job, cargar solo lo nuevo se configura en su página de Fabric.

### 5. Contesta: ¿qué es nuevo?

<!-- video 2 7:51 -->

*Estás en: VS Code · el chat de Claude*

> **Claude:** Cada fichero de ventas que llegue, ¿trae solo lo nuevo o corregido, o trae todo otra vez?
>
> **Tú:** Solo lo nuevo o corregido

Con ficheros es fácil: lo nuevo es cada fichero que llega, y los que ya leyó no los repite. Con otros orígenes hace falta una pista:

| Tu origen | Cómo sabe qué es nuevo |
|---|---|
| Ficheros | Cada fichero que llega |
| Una base de datos, una API o una tabla de Fabric | Una columna que crece, como la fecha del último cambio. Tiene que traer los datos un cuaderno |
| No hay nada de eso | Lo lee todo cada vez, y compara. Con tablas pequeñas no pasa nada |

<!-- video 2 8:16 -->

> **¿Tus datos vienen de una base de datos?** Al terminar, la carga apunta la última fecha que ha leído. Eso es la **marca de agua** (watermark), y es como el punto de lectura de un libro: la próxima vez sigue desde ahí. Busca una columna que se llame «fecha de modificación», o algo parecido. Mejor si lleva la hora.
>
> <!-- video 2 8:44 -->
>
> **Cuidado:** no uses el número de pedido. Parece buena idea, porque siempre crece, pero solo crece con pedidos nuevos. Si hoy alguien corrige el pedido 101, su número sigue siendo 101, y la carga no lo mira. ¿Solo tienes el número? Díselo a Claude: mejor leerlo todo que perder cambios.

> **¿Tu origen es una API?** Muchas dejan pedir solo lo que ha cambiado desde una fecha. Está en su documentación, con un nombre como `updated_since`. Dile a Claude lo que pone allí, y él pone la última fecha en cada carga. Si tu API no lo tiene, lo trae todo y se queda solo con lo nuevo.

### 6. Contesta: ¿puede cambiar, o borrarse?

<!-- video 2 9:36 -->

*Estás en: VS Code · el chat de Claude*

> **Claude:** Dijiste que tus datos cambian, y que quieres recordar cómo eran. Te propongo esto:
>
> - ventas: la última versión de cada venta
> - productos: todas las versiones, con sus fechas
>
> ¿Está bien así?
>
> **Tú:** Sí
>
> **Claude:** ¿Se pueden borrar filas en el origen?
>
> **Tú:** No

> **¿No te lo propone, y te lo pregunta?** Es que en la etapa 1 contestaste otra cosa. Dile que tus datos cambian, y que quieres recordar cómo eran.

<!-- video 2 9:59 -->

En el café, no se borra nada. Con tus datos, piénsalo bien, porque la fila que falta no avisa:

| Cómo te llegan los datos | Qué pasa con una fila borrada |
|---|---|
| Solo lo nuevo | No se ve. Con una base de datos que todavía guarda lo antiguo, [cárgalo todo otra vez](#9-cárgalo-dos-veces-sin-miedo) de vez en cuando |
| Todo, cada vez | Si contestas que sí se pueden borrar, se borra también en tu tabla. Si contestas que no, se queda |
| Con una columna que dice cuáles están anuladas | Se usa esa columna. Es lo mejor: dile a Claude cuál es. Entiende «sí», «1», «x», «anulada», «cancelada» o «borrada». Otra palabra, no |

Con historial no se borra nada: si Claude ve el borrado, cierra la última versión, y sabes que existió. Si solo llega lo nuevo, no lo ve nunca: ahí te hace falta esa columna.

### 7. Lee el plan de carga, y di que sí

<!-- video 2 10:35 -->

*Estás en: VS Code · el chat de Claude*

Si te pregunta cómo escribir gold, contesta «reescribir». Después te enseña otro plan, con una fila por cada tabla:

| Tabla | Qué es nuevo | Bronze | Silver | Filas borradas |
|---|---|---|---|---|
| ventas | Cada fichero que llega | Añadir (append) | Actualizar por `id_venta` (merge) | No se ven |
| productos | Cada fichero que llega | Añadir (append) | Guardar el historial (SCD tipo 2) | No se ven |

Debajo dice qué hace con gold: reescribirla, pero solo cuando silver ha cambiado.

> **Claude:** Este es el plan. Todavía no ha cambiado nada. ¿Lo aplico?
>
> **Tú:** Sí, aplícalo

Con tu sí, vuelve a escribir los cuadernos y hace la primera carga, que es completa. Desde entonces, solo entra lo nuevo.

**Qué comprobar:** el total sigue siendo 18.751,9. Todavía no ha llegado nada nuevo.

### 8. Llega un fichero nuevo

<!-- video 2 11:06 -->

*Estás en: VS Code · el chat de Claude*

El café trae el fichero del día siguiente, para que pruebes. Pídeselo:

> **Tú:** Haz la prueba del segundo día
>
> **Claude:** He subido el fichero del segundo día, con **7** filas. Todavía no está cargado: ahora lanzo la carga.
>
> **Claude:** Ya está cargado:
>
> - Bronze: **7** filas añadidas
> - Silver: **6** añadidas, **1** cambiada y **0** borradas
> - Gold: el total es **19.004,1**

Subir no es cargar. El fichero espera en una carpeta de tu lakehouse hasta la próxima carga.

**Qué comprobar:** 19.004,1 en silver, en gold y en el informe. Es el total bueno del [paso 1](#1-cuatro-maneras-de-escribir-en-una-tabla). Claude te enseña también los otros dos, para que compares.

> **¿Y con tus datos?** Escribe «ha llegado un fichero de ventas», y pega su ruta.

### 9. Cárgalo dos veces, sin miedo

<!-- video 2 11:36 -->

*Estás en: VS Code · el chat de Claude*

> **Tú:** Lanza la carga otra vez
>
> **Claude:** No hay nada nuevo. Silver y gold se quedan como estaban.

El fichero ya está leído, así que no entra otra vez. A esto se le llama **idempotente**: hacerlo dos veces deja lo mismo que hacerlo una. Es como el botón del ascensor.

<!-- video 2 11:58 -->

¿Y si un día los números no cuadran, o tu origen ha cambiado mucho? Cárgalo todo otra vez, como el primer día:

> **Tú:** Hazlo todo otra vez, desde el principio
>
> **Claude:** Rehago silver y gold con todos los ficheros que guarda bronze. Tarda más que una carga normal. ¿Lo hago?
>
> **Tú:** Sí

**Qué comprobar:** de las dos maneras, el total sigue siendo 19.004,1.

**Cuidado:** no borres nunca bronze. Con ficheros, si tu plan dice «añadir» en bronze, ahí está todo lo que ha llegado: con eso se rehace lo demás, también el historial.

**¿Tus datos vienen de una base de datos?** Ahí, cargarlo todo otra vez rehace también bronze, con lo que haya hoy en el origen. Lo que ya no esté allí se pierde, salvo en las tablas con historial. Si tu base de datos borra lo antiguo, no lo hagas. Con una API, SharePoint o una tabla de Fabric pasa lo mismo.

> **¿Se puede hacer desde Fabric?** Sí. El pipeline tiene un interruptor que se llama `full`. Encendido (`true`), lo carga todo. Lo normal es que esté apagado (`false`).

### 10. Ponle un horario

<!-- group Que se haga solo -->

<!-- video 2 12:34 -->

*Estás en: VS Code · el chat de Claude*

Hasta ahora, la carga la lanzas tú. Ponle un despertador:

> **Tú:** Quiero que se cargue solo cada noche
>
> **Claude:** Te propongo que Fabric lance el pipeline cada día a las 03:00. ¿Lo programo así?
>
> **Tú:** Sí, a las 03:00
>
> **Claude:** Programado: cada día a las 03:00.

Funciona con tu ordenador apagado: trabaja Fabric, no tu portátil. También lo puedes pedir con su comando:

```
/fabric-starter:table-care
```

**¿Tus datos son ficheros?** El horario no los busca en tu ordenador. Cada tarde, dile a Claude «sube el fichero de hoy», y pega su ruta. De noche se carga. Si tus datos vienen de una conexión, no tienes que hacer nada.

**Qué comprobar:** mañana, el total sigue siendo 19.004,1. Es lo normal: al café ya no le llegan más ficheros. ¿Quieres saber si se ha cargado? [Pregúntaselo a Claude](#12-si-falla-pregunta-por-qué).

<!-- video 2 13:11 -->

**¿Cada cuánto?** Tan a menudo como cambie tu origen. Cada carga usa **capacidad**, la potencia de Fabric que paga tu empresa, y cargar más es gastar por gastar.

| Tu origen cambia… | Cárgalo |
|---|---|
| Una vez al día | Cada noche |
| Todo el día, y se mira a menudo | Cada pocas horas |
| Una vez a la semana | Una vez a la semana |
| Todo el día, y lo necesitas en minutos, o al momento | Con la [etapa 5](#5-datos-en-directo) |

<!-- video 2 13:44 -->

Un horario tiene cuatro sorpresas. Mejor saberlas hoy:

1. **Funciona con tu cuenta.** Si te vas, o cambia tu contraseña, puede dejar de funcionar.
2. **Tiene fecha de fin.** Si no dices otra, un año. Apúntala en tu calendario.
3. **Caduca si no entras.** Pasa cuando llevas 90 días sin abrir Fabric.
4. **Si falla, nadie te avisa.** Hasta que lo configures: es el paso siguiente.

### 11. Pide un correo si falla

<!-- video 2 14:08 -->

*Estás en: Fabric*

Este paso solo lo puedes hacer tú, y es un minuto. Claude te da el enlace del pipeline.

![El correo que te avisa de un fallo, en tres pasos. Uno: Programación, arriba en el pipeline. Dos: Notificaciones de error, con quién recibe el correo. Tres: Guardar.](../images/email-es.svg)

1. Abre el pipeline y pulsa **Schedule** (Programación). Está arriba, en la pestaña **Home** (Inicio).
2. En **Failure notifications** (Notificaciones de error), escribe quién recibe el correo: tú, y alguien más, por si estás de vacaciones. Tienen que ser personas o grupos que ya estén en tu organización.
3. Pulsa **Save** (Guardar).

Solo avisa de las cargas del horario. Si la lanzas tú a mano, no.

### 12. Si falla, pregunta por qué

<!-- video 2 14:33 -->

*Estás en: VS Code · el chat de Claude*

Un día te llega el correo. Tranquilidad: le pasa a todo el mundo. Abre VS Code, pulsa **Claude Code** y pregunta:

> **Tú:** ¿Ha fallado la carga de Ventas café?
>
> **Claude:** El pipeline se ha ejecutado 14 veces, y ha fallado 1. Falla ahora. El motivo: la capacidad de Fabric estaba llena. No había sitio para esta carga.
>
> Avisa a quien lleva la capacidad. Cuando haya sitio, lanzo la carga otra vez.

Te dice qué falla, por qué y quién puede arreglarlo. Si no sabe el motivo, la guía le pide que te lo diga, y que no se lo invente.

<!-- video 2 15:00 -->

Casi siempre es uno de estos cuatro:

| Qué ha pasado | Qué hacer |
|---|---|
| La conexión ha caducado | En Fabric, pulsa el engranaje, y **Manage connections and gateways** (Administrar conexiones y puertas de enlace). Busca la conexión, abre su **Settings** (Configuración), pulsa **Edit credentials** (Editar credenciales) e inicia sesión otra vez |
| El origen ha cambiado, por ejemplo una columna con otro nombre | Hay que cambiar el plan. Pídeselo a Claude |
| La capacidad está llena, o en pausa | Habla con quien la lleva, y prueba más tarde |
| La base de datos está apagada, o la puerta de enlace | Pide que la enciendan |

> **¿Ha fallado muchas veces seguidas?** Fabric apaga el horario. Cuando lo arregles, dile a Claude que lo encienda otra vez.

### 13. Cuida las tablas

<!-- video 2 15:31 -->

*Estás en: VS Code · el chat de Claude*

Pasan los meses, y el informe va más lento. Por dentro, una tabla de Fabric es una carpeta con ficheros, y cada carga deja alguno más. Es como un trastero: cada día metes una caja pequeña, y al final no encuentras nada. No se rompe nada, pero abrir mil ficheros pequeños cuesta más que abrir uno grande.

<!-- video 2 15:52 -->

Hay tres remedios. Los nombres asustan, pero son sencillos:

- **OPTIMIZE.** Junta muchos ficheros pequeños en unos pocos grandes. No cambia ninguna fila. *Como pasar de mil cajitas a diez cajas.*
- **VACUUM.** Borra los ficheros viejos que ya nadie usa. No tiene vuelta atrás, y por eso guarda siete días como mínimo. *Como vaciar la papelera.*
- **V-Order.** Ordena los ficheros como mejor los lee Power BI. Va en gold. *Como la ropa, doblada y por colores.*

<!-- video 2 16:21 -->

Los hace Claude, con el mismo comando del horario, `/fabric-starter:table-care`, o si se lo pides:

> **Tú:** Han pasado dos meses, y va lento. ¿Miras las tablas?
>
> **Claude:** Sí, ahora hace falta. Este es el plan: juntar los ficheros de silver.ventas, y guardar siete días. ¿Lo hago?
>
> **Tú:** Sí, y hazlo cada domingo

Con tu sí, añade un cuaderno a tu proyecto: es el que cuida las tablas. Una vez a la semana, de noche, es suficiente.

Con un proyecto recién montado, lo normal es que te diga que todavía no hace falta. Vuelve a preguntarle en unas semanas.

**Qué comprobar:** Claude te da los números de antes y de después. Hay menos ficheros, y las filas son las mismas.

> **¿Tu resultado va a un warehouse, o a una base de datos SQL?** Esos se cuidan solos.

### 14. Quita el horario, o bórralo todo

<!-- video 2 16:49 -->

*Estás en: VS Code · el chat de Claude*

¿Te gusta como está? No hagas nada: sigue entrando cada noche. Si ya no quieres que se cargue solo, escribe:

> **Tú:** Quita el horario
>
> **Claude:** Quitado. Las tablas y el informe siguen ahí.

¿Vas a hacer la [etapa 5](#5-datos-en-directo)? No borres el café todavía: allí sigues con él.

¿Ya has terminado, y era solo una prueba? Escribe: «bórralo todo». La guía le pide a Claude que te enseñe la lista de lo que creó, y que espere a tu sí. Es una regla, no una barrera: lee la lista antes de contestar. Claude solo borra lo suyo: lo que ya tenías no lo toca. Y si creaste tú una conexión, esa se queda.

**Cuidado:** lo suyo se va con todo lo que haya dentro. ¿Has guardado algo tuyo en ese lakehouse? Sácalo antes. Después, no cuentes con recuperarlo.

### 15. La chuleta

<!-- video 2 17:11 -->

*Solo para leer*

| Quieres… | Dilo con tus palabras | O con el comando |
|---|---|---|
| Empezar un proyecto | «Quiero un informe con los datos de mi SQL Server» | `/fabric-starter:new-project` |
| Cargar solo lo nuevo | «Que cargue solo lo nuevo» | `/fabric-starter:new-data` |
| Ponerle un horario | «Que se cargue solo cada noche» | `/fabric-starter:table-care` |
| Saber qué ha fallado | «¿Ha fallado la carga?» | `/fabric-starter:table-care` |
| Que vaya más rápido | «Va lento» | `/fabric-starter:table-care` |

¿No te acuerdas de ningún comando? Díselo con tus palabras. También te entiende.

¿Y si tus datos no paran de llegar, y los necesitas en minutos? Sigue con la [etapa 5](#5-datos-en-directo).

## 5. Datos en directo

Ventas, pedidos, sensores: hay datos que llegan a todas horas. Aquí los recoges mientras llegan, sin cambiar la carga de siempre.

La caja → Una venta → Bronze → Silver → Gold

**Antes de empezar,** necesitas un proyecto ya montado, como el café de la [etapa 2](#2-tu-primer-proyecto). Los tres primeros pasos te ayudan a decidir. ¿Ya lo tienes claro? Ve al [paso 4](#4-pídele-ver-las-ventas-en-directo).

### 1. ¿De verdad lo necesitas?

<!-- group Decide si te hace falta -->

<!-- video 3 1:13 -->

*Solo para leer*

La primera pregunta es cuánto puedes esperar para ver un dato nuevo:

- **Cuando quieras.** Lo cargas tú, a mano. *Como el buzón: lo miras cuando te apetece.*
- **Cada día, o cada pocas horas.** Es la carga de siempre, con su horario. *Como el periódico: ya está cuando te levantas.*
- **Cada pocos minutos.** Recoge lo que ha llegado, y se va. *Como el autobús: recoge a quien espera.*
- **En vivo.** Lo ves mientras pasa. *Como un partido en la tele.*

Para las dos primeras te basta con la [etapa 4](#4-cargas-que-se-hacen-solas). Las otras dos son **streaming**, y son lo que montas aquí.

<!-- video 3 1:35 -->

Quererlo en vivo no es lo mismo que necesitarlo. ¿Qué harías distinto con el dato de hace un minuto? Si ves que se acaban los cruasanes y horneas más, cambia algo. Si lo vas a mirar mañana en una reunión, no: quédate con la carga de siempre, que es más sencilla y más barata.

<!-- video 3 1:53 -->

Más barata, porque lo que está en directo gasta **capacidad**: la potencia de cálculo que tienes en Fabric. Es como la potencia de la luz: si lo enchufas todo a la vez, saltan los plomos. Aquí no se va la luz: Fabric va más lento, o no acepta lo siguiente que le pides.

**¿Tienes una capacidad de pago nueva?** Viene con el exceso de capacidad encendido (*Capacity overage*): lo que te pasas se cobra al triple, hasta un tope. Se apaga en los ajustes de la capacidad.

### 2. Tres palabras que vas a ver

<!-- video 3 2:19 -->

*Solo para leer*

- **Evento.** Algo que ha pasado, con su hora. Aquí, cada venta. *Como un ticket.*
- **Streaming.** Tratar los eventos según llegan. *Como una cinta que no para.*
- **Microlote.** Recoger de una vez lo que ha llegado desde la última vez. *Como el autobús.*

### 3. Los tres caminos

<!-- video 3 2:38 -->

*Solo para leer*

Las ventas pueden llegar a tus tablas de tres maneras. Se montan con estas piezas:

- **Spark.** El motor del cuaderno. Mira qué hay nuevo, lo trata y apunta hasta dónde ha leído. *Como leer un libro con un punto de lectura.*
- **Eventstream.** La puerta de entrada. Recibe las ventas de una en una, y las deja en una tabla, sin código. *Como la recepción de un hotel: siempre hay alguien.*
- **Eventhouse.** Una base de datos hecha para eventos. Contesta rápido, entre millones de ellos. *Como preguntar cómo va el partido: te dicen el marcador.*

#### 1. Ficheros y Spark

<!-- video 3 3:08 -->

Algo deja ficheros → Cuaderno con Spark → Tus tablas

Es el mejor para aprender, y el del ejemplo. Vale si un programa puede dejar ficheros en una carpeta de tu lakehouse, o si los envías tú. Con el cuaderno apagado no gasta nada. Y no pierde nada de lo que llega entero: una línea rota se aparta.

#### 2. Eventstream y Spark

<!-- video 3 3:57 -->

Tu aplicación → Eventstream → Cuaderno con Spark → Tus tablas

Es para cuando una aplicación, como el programa de la caja, envía cada venta al momento, y quieres las tablas en tu lakehouse. Gasta mientras llegan ventas, y hasta dos horas después. También mientras el cuaderno está encendido. Y lo que llega mal escrito puede perderse: lo ves en el [paso 11](#11-conecta-tu-aplicación).

#### 3. Eventstream y Eventhouse

<!-- video 3 4:41 -->

Tu aplicación → Eventstream → Eventhouse

Es para verlo en vivo, y preguntar mucho por los últimos minutos. No hay cuaderno: el Eventhouse limpia y suma él solo. Gasta mientras llegan ventas, y hasta dos horas después. También mientras alguien pregunta. Luego se para solo. No dejes abierto un informe que se actualice solo: pregunta sin parar.

#### ¿Cuál elijo?

<!-- video 3 5:06 -->

| Tu caso | Tu camino |
|---|---|
| Estás aprendiendo, o algo deja ficheros | 1. Ficheros y Spark |
| Una aplicación envía cada venta, y quieres las tablas en tu lakehouse | 2. Eventstream y Spark |
| Vas a preguntar mucho por los últimos minutos | 3. Eventstream y Eventhouse |
| Una venta que llega tarde tiene que sumar siempre | 3. Eventstream y Eventhouse |

Elige con calma: en ese proyecto ya no se cambia. Si dudas, empieza por los ficheros. Los pasos que siguen son con ficheros, y con el ejemplo del café.

### 4. Pídele ver las ventas en directo

<!-- group Montarlo con el café -->

<!-- video 3 5:38 -->

*Estás en: VS Code · el chat de Claude*

Abre tu carpeta y tu chat, [como siempre](#cuando-vuelvas-otro-día). Escríbelo con tus palabras, o pega el comando:

```
/fabric-starter:live-data
```

> **Tú:** Quiero ver las ventas en directo
>
> **Claude:** ¿Con qué proyecto trabajamos?
>
> **Tú:** Ventas café

> **¿Empiezas un proyecto de cero?** En la etapa 1, contesta que puedes esperar «Unos minutos». Cuando termine el pipeline, Claude sigue con esto. Si también has pedido cargar solo lo nuevo, eso va antes.

### 5. Contesta a sus preguntas

<!-- video 3 6:03 -->

*Estás en: VS Code · el chat de Claude*

Van de una en una. Con el ejemplo, contesta así:

> **Claude:** ¿Cada cuánto necesitas ver una venta nueva?
>
> **Tú:** Cada pocos minutos
>
> **Claude:** ¿Tienes un fichero con algunas ventas, como van a llegar?
>
> **Tú:** Usa el del ejemplo
>
> **Claude:** He mirado el fichero: 8 ventas. Cuándo pasó: Momento. Qué no se repite: Id venta. ¿Tramos de cuántos minutos, y cuánto puede tardar en llegar una venta? Te propongo 5, y 10.
>
> **Tú:** Vale
>
> **Claude:** ¿Cómo llegan las ventas?
>
> **Tú:** Ficheros en una carpeta
>
> **Claude:** ¿Las guardo primero tal como llegan, o las limpio directamente?
>
> **Tú:** Tal como llegan, y luego limpiar

Puede que te pregunte menos: lo que ya sabe, te lo propone. Con tus datos, esto es lo que hay detrás de cada pregunta:

| Te pregunta por… | Qué quiere decir |
|---|---|
| Un fichero de muestra | Unas ventas como las que van a llegar. Mejor si las escribe tu aplicación: así se ve cómo pone la hora y los decimales |
| Cuándo pasó | La hora de la venta, no la hora en que llega |
| Qué no se repite | El número de venta. Si una llega dos veces, cuenta una |
| Los tramos | Un **tramo** (window) es un rato que se suma aparte: de 9:00 a 9:05, uno. Como hacer caja cada cinco minutos |
| La espera | Los minutos que se espera a una venta tardía. Después el tramo se cierra, y su total ya no cambia. Si esperas más, entran más, pero se cierra más tarde |
| Cómo llegan | Es uno de los tres caminos |
| Si las guarda tal como llegan | Di que sí. Es como guardar el ticket: si mañana ves un error, vuelves al original |

> **¿Quieres probar otro camino?** Haz otro proyecto de prueba, y elige ese. No te hace falta una aplicación: Claude envía las ventas del ejemplo.

### 6. Lee el plan, y móntalo en directo

<!-- video 3 7:32 -->

*Estás en: VS Code · el chat de Claude*

Todavía no ha creado nada. Te enseña esto:

| Paso | Qué hace | Nombre |
|---|---|---|
| 1. Bronze | Guarda cada venta como llegó | `bronze.ventas_directo` |
| 2. Silver | Cada venta, una sola vez | `silver.ventas_directo` |
| 3. Gold | Suma cada tramo de 5 minutos, por categoría | `gold.ventas_directo_tramos` |
| 4. Spark | El cuaderno que lo hace | `ventas_cafe_4_directo` |

Debajo de la tabla te dice algo importante: la carga de siempre, sus tablas y su informe no cambian.

> **Claude:** Este es el plan. ¿Lo monto?
>
> **Tú:** Sí, está bien. Adelante
>
> **Claude:** Ya está. He subido el cuaderno, he enviado el primer fichero y lo he puesto al día:
>
> - Bronze: **8** ventas
> - Silver: **8**, ninguna repetida
> - Gold: **32,1**, en tres tramos

<!-- video 3 7:52 -->

**Qué comprobar:** 8, 8 y 32,1. Los tres tramos suman 9,2 + 10,5 + 12,4.

**Cuidado:** lo que entra se queda. En tu proyecto, usa ventas de verdad, no inventadas.

> **¿Has elegido un Eventhouse?** El plan dice cuánto tiempo guarda las ventas: un año, y se borran solas. ¿Quieres otro? Díselo a Claude, ahora o más adelante.

### 7. Envía más ventas, y ponte al día

<!-- video 3 8:13 -->

*Estás en: VS Code · el chat de Claude*

> **Tú:** Envía las siguientes ventas del ejemplo
>
> **Claude:** Enviadas. Están en la carpeta, sin cargar.
>
> **Tú:** Ponte al día
>
> **Claude:** Al día, y apagado. Con las **8** de antes, han llegado **12** ventas: **11** distintas, y **1** repetida, porque la caja la envió dos veces. Total: **51,6**

Enviar no es cargar. Es como echar una carta: falta que alguien abra el buzón. Con «ponte al día», el cuaderno se enciende, lee lo nuevo y se apaga.

¿Cómo sabe qué es nuevo? Por el **checkpoint**, su punto de lectura. No repite nada, ni se salta nada. No lo borres nunca.

**Qué comprobar:** 51,6. Hazlo de uno en uno: un envío, y ponte al día. Las cuatro ventas que quedan son para el [paso 9](#9-una-venta-llega-tarde).

> **¿Y con tus ficheros?** Escribe «envía este fichero», y pega su ruta.

> **¿Los deja un programa?** Tiene que dejarlos en la carpeta `Files/landing/live` de tu lakehouse: en [JSON](#2-envía-cada-venta-en-json), una venta en cada línea, y cada fichero con un nombre nuevo. Mientras sube uno, su nombre tiene que empezar por `_`; al terminar, se lo quita. Así nadie lee un fichero a medias.

### 8. Enciéndelo un rato

<!-- video 3 8:33 -->

*Estás en: VS Code · el chat de Claude*

Con el ejemplo no hace falta: es para que sepas que existe. Puedes dejarlo encendido, y lo que envíes entra solo:

> **Tú:** Enciéndelo cinco minutos
>
> **Claude:** Mientras esté encendido gasta capacidad, aunque no llegue nada. ¿Lo enciendo?
>
> **Tú:** Sí
>
> **Claude:** Encendido. Se apaga solo en cinco minutos.

Tarda más o menos un minuto en empezar. Después mira cada diez segundos si hay algo nuevo. Se apaga solo al acabar, o antes si no llega nada: una hora, como mucho. ¿Ya has visto bastante? Escribe: «apágalo».

> **¿Usas un Eventhouse?** Este paso no existe: no hay cuaderno que encender.

### 9. Una venta llega tarde

<!-- group Lo que siempre pasa -->

<!-- video 3 9:05 -->

*Estás en: VS Code · el chat de Claude*

La caja se quedó un rato sin red, y una venta de las 9:03 va a llegar tarde. ¿Se sumará? Así lo decide Spark:

![Una línea de tiempo de 9:00 a 9:20. El evento más nuevo es de las 9:16. Menos diez minutos, la marca de agua está en las 9:06, y el tramo de 9:00 a 9:05 está cerrado. Llega una venta de las 9:03: se guarda en silver, y gold no la suma.](../images/window-es.svg)

No mira el reloj de la pared: mira la hora de las ventas. De las que ya tiene, la más nueva es de las 9:16. Le quita los diez minutos de espera, y quedan las 9:06. Esa es la **marca de agua** (watermark). El tramo de 9:00 a 9:05 acabó antes, así que está cerrado.

> **¿La marca de agua no era otra cosa?** En la etapa 4, con una base de datos, decía hasta dónde habías leído. Aquí dice qué tramos se cierran.

<!-- video 3 9:30 -->

Ahora envíala, y compruébalo:

> **Tú:** Envía las siguientes ventas, y ponte al día
>
> **Claude:** Han llegado **4** más. Una viene sin hora, y la he apartado. Otra es de las 9:03, y su tramo ya estaba cerrado: está en silver, pero gold no la suma. Total: **61,8**

No es un error. Con un Eventhouse, esa venta sí suma:

| Con… | Total | Por qué |
|---|---|---|
| El cuaderno | 61,8 | Escribe el total y, al cerrar el tramo, ya no lo toca. Como pegar solo los valores en Excel |
| Un Eventhouse | 76,8 | Suma otra vez cada vez que preguntas. Como dejar la fórmula |

La diferencia es 15,0: justo lo que vale esa venta.

<!-- video 3 9:55 -->

¿Quieres que entre también con el cuaderno? Escribe: «haz lo directo otra vez, desde el principio». Al leerlo todo junto, la tardía puede entrar.

### 10. Cuenta lo que ha llegado

<!-- video 3 10:19 -->

*Estás en: VS Code · el chat de Claude*

Claude te da esta cuenta cada vez que se pone al día. ¿Quieres verla otra vez? Pregunta: «¿cómo va lo directo?».

| Ventas | Cuántas |
|---|---|
| Han llegado, en tres envíos: 8, 4 y 4 | 16 |
| Están en silver | 14 |
| Repetida: cuenta una sola vez | 1 |
| Apartada: no tenía hora | 1 |

La que no tiene hora no se tira: se queda en bronze, apartada.

**Qué comprobar:** 16 = 14 + 1 + 1. Si algo no cuadra, Claude te lo dice.

### 11. Conecta tu aplicación

<!-- group Con Eventstream y Eventhouse -->

<!-- video 3 10:51 -->

*Solo con Eventstream*

En los caminos 2 y 3, las ventas las envía tu aplicación. ¿Usas ficheros? Salta al [paso 13](#13-que-se-ponga-al-día-solo). ¿No programas? Haz este paso con quien lleva la aplicación.

#### 1. Copia la dirección y la clave

*Estás en: Fabric*

1. En el chat, pregunta «¿cómo va lo directo?», y abre el enlace del Eventstream.
2. Pulsa el origen, que se llama **app**. Es la caja de la izquierda del dibujo.
3. Abajo, en **Details** (Detalles), abre la pestaña **Event Hub** (Centro de eventos), y en ella la página de la clave SAS.
4. Copia en tu aplicación la **cadena de conexión** de la clave principal. Lleva juntas la dirección y la clave.

**Cuidado:** esa clave es una contraseña. No la pegues en el chat: quien la tenga puede enviar ventas.

#### 2. Envía cada venta en JSON

<!-- video 3 11:15 -->

*Estás en: tu aplicación*

JSON es una manera de escribir datos: cada nombre, con su valor, como un formulario relleno. Los nombres son los de tu fichero de muestra:

```json
{
  "Id venta": "1016",
  "Momento": "01/12/2026 09:21",
  "Id producto": "1",
  "Unidades": "2",
  "Precio": "1,5"
}
```

Escribe la hora y los decimales igual que en ese fichero: `1,5`, y no `1.5`. Si no, la venta puede quedarse apartada, o sumar mal.

**Qué comprobar:** en el chat, escribe «ponte al día», y Claude te dice cuántas ventas han entrado. Compáralas con las que envías: lo que no es JSON se pierde, y nadie avisa.

> **¿Por qué los números van entre comillas?** En bronze todo entra como texto, para no perder una venta por un valor raro. En silver, el «2» vuelve a ser un número.

#### 3. Cierra la puerta, y ábrela

<!-- video 3 11:43 -->

*Estás en: VS Code · el chat de Claude*

Para parar un rato, escribe «pausa el Eventstream». Tarda de uno a tres minutos. Lo que envíe tu aplicación espera en una cola, un día como mucho: lo que lleve más tiempo se pierde. Para seguir, escribe «reanúdalo».

**Cuidado:** en pausa sigue gastando si tu aplicación sigue enviando. Para no gastar, párala también.

### 12. Mira las consultas del Eventhouse

<!-- video 3 12:03 -->

*Solo con Eventhouse*

En el camino 3 no hay cuaderno. Limpian y suman tres piezas, que crea Claude:

- **Política de actualización.** Una regla que limpia cada venta al entrar. *Como lavar la verdura nada más llegar.*
- **Vista materializada.** Deja cada venta una sola vez. *Como «Quitar duplicados» de Excel, siempre al día.*
- **Función.** Es gold: una consulta con nombre, que suma cuando miras. *Como una fórmula de Excel.*

<!-- video 3 12:29 -->

Para verlas, en Fabric:

1. En el chat, pregunta «¿cómo va lo directo?», y abre el enlace de las consultas.
2. Cada pestaña es una consulta ya hecha. Elige una, y pulsa **Run** (Ejecutar).
3. ¿Han pasado unos minutos? Pulsa otra vez, y están al día.

| Pestaña | Qué enseña |
|---|---|
| Últimos eventos | Las veinte últimas ventas que llegaron |
| Apartados | Las que no se pudieron leer: cuándo, por qué y de dónde. El motivo sale en inglés |
| Tramos | El total de cada cinco minutos, sumado ahora mismo |
| Gráfico | Cuántas ventas hay en cada tramo |

Hay dos más, por si tienes curiosidad: **Ventana deslizante** y **Dónde se va el espacio**.

Están escritas en **KQL**, el idioma de los Eventhouse. Se lee de arriba abajo, y la barra `|` quiere decir «y después».

<!-- video 3 13:17 -->

> **¿Cuánto tiempo se guardan las ventas?** Un año, y se borran solas: eso es la **retención**. Las del último mes están más a mano, para contestar rápido: eso es la **caché**. Los dos números salen en [el plan](#6-lee-el-plan-y-móntalo-en-directo): si quieres otros, díselo a Claude.

> **¿De dónde sale la categoría?** No viene en la venta: está en la tabla de productos de tu lakehouse. Una **tabla externa** la mira allí, sin copiarla. Es como mirar en la nevera sin sacar nada.

### 13. Que se ponga al día solo

<!-- group En el día a día -->

<!-- video 3 13:52 -->

*Estás en: VS Code · el chat de Claude*

Con el ejemplo no hace falta: ya han llegado todas sus ventas. Con las tuyas, pídelo así:

> **Tú:** Que lo directo se ponga al día cada diez minutos
>
> **Claude:** Te propongo programar el cuaderno cada 10 minutos. Cada vez se enciende, recoge lo que ha llegado y se apaga. ¿Lo hago?
>
> **Tú:** Sí

Diez minutos es lo mínimo en esta guía. Si una carga tarda más, sepáralas más. Y [pide un correo si falla](#11-pide-un-correo-si-falla), como en la etapa 4, pero en la página de ese cuaderno: el correo del pipeline no avisa de lo directo. Con un Eventhouse no hace falta horario: siempre está al día.

> **¿Y encendido todo el día?** La guía lo evita a propósito: gasta siempre, y alguien tiene que vigilarlo. Para eso, Microsoft recomienda otra pieza, la **definición de trabajo de Spark**: con los reintentos activados, vuelve a arrancar sola si se cae. La guía no la monta.

### 14. Mira el resultado

<!-- video 3 14:19 -->

*Estás en: Fabric*

Tu informe sigue con la carga de siempre. Los datos en directo tienen sus propias tablas, y si algo falla ahí, el informe de cada mañana sigue bien.

| Con… | Dónde lo ves |
|---|---|
| El cuaderno | En tu lakehouse: **Tables** (Tablas), **gold** y `ventas_directo_tramos` |
| Un Eventhouse | En sus consultas, pulsando **Run** (Ejecutar) |

> **¿Quieres una pantalla que se mueva sola?** La guía no la hace. Puedes hacer tú un informe nuevo, y encender en él **Page refresh** (Actualización de página): Microsoft cuenta [cómo se hace](https://learn.microsoft.com/es-es/power-bi/create-reports/desktop-automatic-page-refresh). Mientras esté abierto, pregunta sin parar, y gasta.

### 15. Si se corta, o si quieres borrarlo

<!-- video 3 14:43 -->

*Estás en: VS Code · el chat de Claude*

> **Tú:** ¿Cómo va lo directo?
>
> **Claude:** Está apagado. La última vez no acabó.
>
> **Tú:** Ponte al día otra vez
>
> **Claude:** Al día. He seguido por donde iba.

El checkpoint sabe por dónde iba: no se repite ni se pierde nada.

¿No quieres gastar más? Escribe «quita el horario de lo directo». Con un Eventstream, páusalo, y para tu aplicación.

**Cuidado:** los datos en directo no se borran sueltos. Con «bórralo todo» se va el proyecto entero: el informe, el lakehouse y, si lo tienes, el Eventhouse, con todo lo que haya dentro. La guía le pide a Claude que antes te enseñe la lista, y que espere a tu sí. Después, no cuentes con recuperarlo.

### 16. La chuleta

<!-- video 3 15:07 -->

*Solo para leer*

| Tu caso | Qué usar |
|---|---|
| Me basta con una vez al día | La carga de siempre, de la [etapa 4](#4-cargas-que-se-hacen-solas) |
| Lo quiero cada pocos minutos, y tengo ficheros | Ficheros y Spark, con un horario |
| Una aplicación envía, y quiero las tablas en el lakehouse | Eventstream y Spark |
| En vivo, con muchas preguntas | Eventstream y Eventhouse |
| Llegan tarde, y tienen que sumar siempre | Eventstream y Eventhouse |
| El cuaderno, encendido todo el día | Una definición de trabajo de Spark |

Los tres caminos están probados con el ejemplo del café.

Ya has hecho el camino entero: traer los datos, que se carguen solos, y verlos en directo. Próximamente, dos temas más: **gobernanza**, que es quién puede ver cada dato y de dónde viene, y **CI/CD**, que es pasar los cambios de pruebas a producción sin romper nada.

## Ayuda

Busca aquí lo que necesites. No hace falta leerla entera.

### Si algo falla

Lo primero, pregúntale a Claude: «¿qué ha pasado?». Lee el aviso, te dice el motivo y qué puedes hacer tú. Si no lo sabe, la guía le pide que te lo diga.

#### Al instalar

| Ves | Qué hacer |
|---|---|
| El terminal no conoce `claude`, `git` o `python` | Cierra VS Code del todo y ábrelo otra vez. Si sigue igual, repite el [paso 2](#2-instala-lo-que-te-falta) |
| El terminal no conoce `fab` | Pega `python -m pip install ms-fabric-cli`, y cierra y abre VS Code |
| `Command 'git' not found` al instalar la guía | Falta Git. Pega `winget install Git.Git`, cierra y abre VS Code, e instala la guía otra vez |
| Escribes `/` en el chat, y no salen los comandos de la guía | La guía no está instalada. [Instálala](#5-instala-la-guía-y-entra-en-fabric), y después cierra VS Code y ábrelo |
| Falta `openpyxl` o `pyarrow` | Es para leer un Excel o un Parquet. Claude te da una línea: pégala en el terminal |

#### Al montar o cargar

| Ves | Qué hacer |
|---|---|
| Fabric no acepta tu inicio de sesión | Pega `fab auth login` en el terminal, y repite el paso |
| No hay conexión con Fabric | No se pierde nada. Cuando vuelva la red, pide otra vez el mismo paso |
| El área de trabajo no tiene capacidad | Empieza la prueba gratuita, o asigna una capacidad en la configuración del área de trabajo |
| `NOT FINISHED YET` | Es normal: Fabric tarda más. Claude repite lo mismo, y sigue donde estaba |
| Claude se para, y habla de un límite (`limit`) | Has llegado al límite de tu plan de Claude. No has roto nada. Espera a la hora que pone, y escribe: «mira cómo está el proyecto, y sigue». Si te ofrece pagar más, puedes decir que no |
| Se cerró la ventana, o se apagó el ordenador, a mitad de un paso | No se crea nada dos veces. Escribe: «mira cómo está el proyecto, y sigue» |
| Cambiaste en Fabric el informe o el modelo, y Claude se para | No se pierde nada. Te pregunta si te quedas con el tuyo o si lo escribe otra vez. Si cambiaste un cuaderno, lo guarda y sigue: solo pregunta si tiene que escribirlo de nuevo |
| No encuentra la tabla | Mira el nombre. Claude te dice las que hay |

#### Con una conexión

| Ves | Qué hacer |
|---|---|
| Fabric no puede entrar | Busca la conexión donde [la creaste](#4-créala-en-fabric). Abre su **Settings** (Configuración), pulsa **Edit credentials** (Editar credenciales) e inicia sesión otra vez |
| La consulta se corta a los pocos minutos | Cada consulta tiene unos cuatro minutos, y tres si pasa por una puerta de enlace. Elige una tabla más pequeña, o dile a Claude que traiga menos filas, como las del último año |
| La capacidad está llena, o en pausa | Habla con quien la lleva, y prueba más tarde |

¿Sigue sin salir? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues), con el aviso que ves y sin datos tuyos.

### Qué decirle a Claude

Escribe `/` en el chat, y te enseña los cuatro comandos de la guía:

| Comando | Para qué |
|---|---|
| `/fabric-starter:new-project` | Empezar un proyecto |
| `/fabric-starter:new-data` | Cargar solo lo nuevo |
| `/fabric-starter:table-care` | Ponerle un horario, cuidar las tablas y saber qué ha fallado |
| `/fabric-starter:live-data` | Ver los datos en directo |

No hace falta que te los aprendas. Con tus palabras también te entiende:

#### Mientras lo montas

| Quieres… | Escribe |
|---|---|
| Pasar al paso siguiente | «sigue» |
| Decir que has creado la conexión | «ya está» |
| Ver las listas de un SharePoint | «enséñame las listas que hay en ese sitio» |
| Entender una pieza | «explícame qué hace el cuaderno de silver» |
| Volver otro día, en un chat nuevo | «sigue con mi proyecto Ventas café» |

#### Con las cargas

| Quieres… | Escribe |
|---|---|
| Seguir con las cargas, nada más montar el proyecto | «sigue con lo que toca» |
| Probarlo con el café | «haz la prueba del segundo día» |
| Cargar un fichero nuevo | «ha llegado un fichero de ventas», y su ruta |
| Dejarlo subido para la noche | «sube el fichero de hoy», y su ruta |
| Rehacerlo, si los números no cuadran. Con una base de datos, [mira antes esto](#9-cárgalo-dos-veces-sin-miedo) | «hazlo todo otra vez, desde el principio» |
| Ponerle un horario | «que se cargue solo cada noche» |
| Saber qué ha pasado | «¿ha fallado la carga de Ventas café?» |
| Cuidar las tablas | «mira si las tablas necesitan cuidado», y «hazlo cada domingo» |
| Parar el horario | «quita el horario», y di cuál si tienes varios |
| Borrarlo todo, con [lo que haya dentro](#cámbialo-o-bórralo) | «bórralo todo» |

#### En directo

| Quieres… | Escribe |
|---|---|
| Empezar | «quiero ver las ventas en directo» |
| Enviar ventas del café | «envía las siguientes ventas del ejemplo» |
| Enviar un fichero tuyo | «envía este fichero», y su ruta |
| Recoger lo que ha llegado | «ponte al día» |
| Dejarlo un rato | «enciéndelo cinco minutos» |
| Parar | «apágalo» |
| Que sea automático | «que lo directo se ponga al día cada diez minutos» |
| Quitarle ese horario | «quita el horario de lo directo» |
| Saber cómo está, y sus enlaces | «¿cómo va lo directo?» |
| Cerrar la entrada, y abrirla | «pausa el Eventstream», y «reanúdalo» |
| Sumar también las que llegaron tarde | «haz lo directo otra vez, desde el principio» |

### Las palabras

Por orden alfabético. Las que tienen enlace están contadas con un ejemplo.

| Palabra | Qué es |
|---|---|
| [API](#una-api) | Una ventanilla donde un programa le pide datos a otro |
| [Área de trabajo](#1-mira-qué-tienes) | La carpeta de Fabric donde está tu proyecto |
| [Bronze, silver y gold](#2-las-tres-capas-bronze-silver-y-gold) | Las tres capas: lo que llega, lo limpio y lo sumado. También se llama arquitectura medallion |
| Capacidad | La potencia de cálculo que tienes en Fabric. Como la potencia de la luz |
| [Carga completa](#1-cuatro-maneras-de-escribir-en-una-tabla) | Traerlo todo cada vez. Como fotocopiar el libro entero |
| [Carga incremental](#1-cuatro-maneras-de-escribir-en-una-tabla) | Traer solo lo nuevo. Como fotocopiar la página nueva |
| [Checkpoint](#7-envía-más-ventas-y-ponte-al-día) | El punto de lectura del cuaderno, en los datos en directo |
| CI/CD | Pasar los cambios de pruebas a producción sin romper nada. Próximamente |
| [Clave](#1-cuatro-maneras-de-escribir-en-una-tabla) | La columna que no se repite nunca. Como la matrícula de un coche |
| CLI de Fabric | El programa del terminal que habla con Fabric. Se escribe `fab` |
| [Conexión](#2-crea-la-conexión-si-te-hace-falta) | Una dirección con su inicio de sesión, guardados en Fabric |
| [Copy job](#5-elige-cómo-se-traen) | Una lista de tablas que se copian tal como están |
| CSV | Una tabla escrita como texto. Se abre con Excel |
| [Cuaderno (notebook)](#1-cuatro-palabras-que-vas-a-ver) | Una página con código, que se ejecuta de arriba abajo |
| [Dataflow Gen2](#5-elige-cómo-se-traen) | El Power Query de Excel, dentro de Fabric |
| [Dimensión](#2-quieres-recordar-cómo-era-antes) | Una tabla que describe cosas: productos, clientes, tiendas |
| [Evento](#2-tres-palabras-que-vas-a-ver) | Algo que ha pasado, con su hora. Como un ticket |
| [Eventhouse](#3-los-tres-caminos) | Una base de datos hecha para eventos, que contesta rápido |
| [Eventstream](#3-los-tres-caminos) | La puerta de entrada de los eventos. Los recibe de uno en uno |
| Git | El programa con el que Claude Code descarga esta guía |
| Gobernanza | Quién puede ver cada dato, y de dónde viene. Próximamente |
| Inquilino (tenant) | El espacio de tu empresa en Microsoft. Si trabajas para dos, tienes dos |
| [JSON](#2-envía-cada-venta-en-json) | Una manera de escribir datos: cada nombre, con su valor |
| Kafka y AMQP | Otras dos maneras de enviar eventos a un Eventstream |
| [KQL](#12-mira-las-consultas-del-eventhouse) | El idioma para preguntar a un Eventhouse |
| [Lakehouse](#1-cuatro-palabras-que-vas-a-ver) | Donde se guardan tus ficheros y tus tablas. Como tu nevera |
| [Marca de agua (watermark)](#9-una-venta-llega-tarde) | Hasta dónde se ha leído. En directo, la hora desde la que ya no se espera a nadie |
| [Microlote](#2-tres-palabras-que-vas-a-ver) | Recoger de una vez lo que ha llegado. Como el autobús |
| [Modelo semántico](#1-cuatro-palabras-que-vas-a-ver) | Tus fórmulas, cada una con su nombre |
| [OData](#ninguno-quiero-practicar-con-una-conexión) | Una manera estándar de pedir tablas por la web |
| Parquet | Un fichero que guarda una tabla en poco sitio. No se abre con Excel |
| [Pipeline](#1-cuatro-palabras-que-vas-a-ver) | La lista de pasos, con un solo botón. En español, canalización |
| Power BI | El programa de Microsoft que hace los informes. Está dentro de Fabric |
| Power Query | La herramienta de Excel para traer y cambiar datos con botones |
| [Puerta de enlace (gateway)](#3-pregunta-si-hace-falta-una-puerta-de-enlace) | El programa que deja pasar los datos de tu empresa hasta Fabric |
| Python | El idioma en que está escrita la guía. Solo hay que instalarlo |
| [SCD tipo 2](#2-quieres-recordar-cómo-era-antes) | Guardar el historial: lo de ahora, y lo de antes con sus fechas |
| [Spark](#3-los-tres-caminos) | El motor de los cuadernos |
| [SQL](#6-di-dónde-se-queda-el-resultado) | El idioma para preguntar a las tablas |
| [Streaming](#2-tres-palabras-que-vas-a-ver) | Tratar los eventos según llegan. Como una cinta que no para |
| Terminal | La ventana donde se pegan órdenes. Aquí, solo para instalar |
| [Tramo (window)](#5-contesta-a-sus-preguntas) | Un rato que se suma aparte. Como hacer caja cada cinco minutos |
| [Warehouse](#6-di-dónde-se-queda-el-resultado) | Un almacén de datos, para quien consulta con SQL. Como una biblioteca |

### Tus datos y tus contraseñas

- **Las contraseñas se escriben en Fabric,** nunca en el chat. ¿Se te ha escapado una? Cámbiala.
- **Claude ve los nombres de las columnas, sus tipos, los recuentos y los totales.** En un fichero, los nombres son su primera fila. Si algo falla, ve también el mensaje del error. El programa no enseña tus filas, y la guía le pide a Claude que no las lea. Es una regla, no una barrera: no abras tus ficheros en VS Code ni los arrastres al chat.
- **Lo que escribes en el chat, y lo que Claude lee, pasa por Anthropic,** la empresa que lo hace. Por eso, si son datos del trabajo, pide permiso antes.
- **Tus ficheros van a tu lakehouse,** en tu Fabric. Quien tenga acceso a tu área de trabajo puede ver esos datos. De los que cargas más adelante queda también una copia en la carpeta de tu proyecto, en tu ordenador.
- **Lo que escribes en la página web de la guía** no sale de tu navegador, y se borra al cerrar la pestaña.

### Qué cuesta, y qué gasta

VS Code, Git, Python, la CLI de Fabric y esta guía son gratuitos. Se pagan dos cosas:

- **Claude.** Un plan de pago, o una cuenta de Claude Console. El plan Pro cuesta unos 20 dólares al mes, más impuestos, en diciembre de 2026.
- **Fabric.** La prueba gratuita dura 60 días. Después, lo que no es de Power BI deja de abrirse, y se guarda 14 días más. Para seguir hace falta una capacidad de pago, que normalmente pone tu empresa.

**Cuidado:** una capacidad de pago nueva viene con el exceso de capacidad encendido (*Capacity overage*). Lo que te pasas se cobra al triple, hasta un tope. Se apaga en sus ajustes.

Cada carga gasta capacidad mientras trabaja. Al terminar, no. Con los datos en directo, mira esto:

| Pieza | Cuándo gasta |
|---|---|
| El cuaderno de los datos en directo | Mientras está encendido, aunque no llegue nada |
| Un Eventstream | Mientras llegan ventas, y hasta dos horas después. En pausa también, si tu aplicación sigue enviando |
| Un Eventhouse | Mientras llegan ventas, o alguien pregunta. Después se para solo |

### Cámbialo, o bórralo

Tu proyecto es una carpeta de tu ordenador, dentro de `proyectos-fabric`. Tiene `plan.json`, que es lo que acordaste, y `fabric`, con los ficheros de cada pieza.

**Para cambiarlo,** díselo a Claude: otro total, otra manera de verlo u otro gráfico. Cambia el plan, y vuelve a montar solo los pasos que hacen falta.

**Para borrarlo,** escribe «bórralo todo». La guía le pide a Claude que antes te enseñe la lista, y que espere a tu sí. Solo borra las piezas que creó el proyecto: nunca tu origen, ni una tabla que ya estaba.

**Lo que haya dentro también se va.** Si el proyecto creó un lakehouse, un warehouse, una base de datos SQL o un Eventhouse, se borra entero, también lo que hayas puesto tú. Saca antes lo que quieras guardar.

**Cuidado:** no borres por tu cuenta la carpeta del proyecto. En ella está la lista de lo que Claude creó. Sin ella no reconoce sus piezas, y tendrías que borrarlas tú en Fabric, una a una.

### Qué se ha probado

**De principio a fin, en Fabric:**

- El café, con el resultado en un lakehouse, en un warehouse y en una base de datos SQL
- Los orígenes de [esta lista](#4-qué-he-probado-y-qué-no)
- Las cargas de la etapa 4, con el segundo día del café, y el horario, que arranca solo. Ahí, gold se actualizó (merge): no se reescribió entera
- El cuidado de las tablas: juntar ficheros (OPTIMIZE), borrar los viejos (VACUUM), y su horario
- Preguntar cómo han ido las cargas, cuando todas habían ido bien
- Los tres caminos de la etapa 5
- Lo que se puede torcer: un paso a medias, quedarse sin red, y una pieza que alguien cambió en Fabric

Con cada origen, los totales eran iguales en silver, en gold y en el modelo.

**Sin probar todavía:**

- Los orígenes marcados así en [esa misma lista](#4-qué-he-probado-y-qué-no)
- Reescribir gold entera en una carga normal, cuando llega algo nuevo. Es lo que contestas en el [paso 7 de la etapa 4](#7-lee-el-plan-de-carga-y-di-que-sí): compara bien el total en silver, en gold y en el informe
- Silver con añadir (append) o con reescribir (overwrite), cuando llegan datos nuevos
- Las cargas de la etapa 4, si tus datos son una tabla de Fabric y la traes con una copia en un pipeline
- Las cargas de la etapa 4, si el resultado va a un sitio que ya tenías: tu lakehouse, tu warehouse o tu base de datos SQL
- Que Claude explique un fallo de verdad: cuando le he preguntado por las cargas, no había fallado ninguna
- Volver a encender un horario que Fabric apagó
- Una aplicación que envíe ventas con Kafka o con AMQP
- Los datos en directo con un cuaderno, si el resultado está en un warehouse. Y de cualquier manera, si está en una base de datos SQL

Funciona mejor con Sonnet o con Opus. Con Haiku, empieza siempre con el comando `/fabric-starter:new-project`.

### Lo que viene

Faltan dos etapas, y las estoy preparando:

- **Gobernanza.** Quién puede ver cada dato, y de dónde viene.
- **CI/CD.** Cómo pasar los cambios de pruebas a producción sin romper nada.
