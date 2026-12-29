# Microsoft Fabric desde cero, paso a paso

De tus datos a un informe de Power BI que se actualiza solo. Tú dices qué quieres, Claude lo monta contigo y en cada paso compruebas los números. No hace falta saber programar.

- **Microsoft Fabric.** La página web de Microsoft donde queda todo: tus datos, ya limpios y sumados, y el informe, hecho con Power BI, su programa para informes. *Como una cocina con todo dentro.*
- **Claude Code.** Un chat con Claude, una inteligencia artificial. Le hablas con tus palabras, y hace el trabajo contigo. *Como un compañero que ya sabe Fabric.*
- **Visual Studio Code.** Un programa gratuito para tu ordenador, donde tienes ese chat y tus carpetas. Lo llamamos VS Code. *Como tu mesa de trabajo.*

**Qué necesitas:** un ordenador con Windows, una cuenta de Fabric (la prueba es gratuita, y dura 60 días) y un plan de pago de Claude. Los programas son gratuitos. Todo se consigue en la etapa 1. Para compartir el informe, en la etapa 6, y para la hoja que se imprime, en la 12, hace falta también una licencia de Power BI: de pago, o [su prueba gratuita](#2-crea-tu-área-de-trabajo).

Son diecisiete etapas. Las nueve primeras van en orden. En las cinco primeras lo montas. En la 2, un ejemplo: las ventas de un café. En la 3 haces lo mismo con tus datos: con un Excel los pasos son iguales, y con una base de datos hay uno más, la conexión. En la 4 y la 5 vuelves al café, para que se cargue solo y para verlo en directo.

En las cuatro siguientes lo cuidas, cuando ya lo miran otras personas: quién ve qué, cuál es el bueno, cómo volver atrás, y cómo cambiar algo sin que nadie se lo encuentre a medias.

Y en las ocho últimas lo mejoras: haces que el informe cuente lo tuyo, con tus colores, haces que conteste más preguntas, sacas uno para imprimir, haces una sola regla para todos, le preguntas tú a tus datos, lo repartes todo con una aplicación, sabes qué mirar cuando tu modelo crece y lees datos de otro sitio sin copiarlos. Estas no van en orden: haz solo la que te haga falta. La 15 necesita la 6. Y no juntes la 11 con la 13: el segundo modelo todavía no sabe leer la lista. Son nuevas, y cada una dice al principio qué está probado en Fabric.

<!-- web films -->
<!-- / -->

| Etapa | Qué haces | Con qué acabas |
|---|---|---|
| [1. Prepáralo todo](#1-prepáralo-todo) | Instalas lo que te falta y dices qué quieres montar | Un comando: la línea que pegas en el chat para que Claude empiece |
| [2. Tu primer proyecto](#2-tu-primer-proyecto) | Montas las ventas de un café, paso a paso | Un informe de Power BI |
| [3. Con tus datos](#3-con-tus-datos) | Traes un Excel, una base de datos, SharePoint o una API | Lo mismo, con lo tuyo |
| [4. Cargas que se hacen solas](#4-cargas-que-se-hacen-solas) | Lo nuevo entra cada noche, y te llega un correo si algo falla | Un informe que se pone al día cada noche |
| [5. Datos en directo](#5-datos-en-directo) | Recoges las ventas mientras llegan | Totales que cambian cada pocos minutos, o en vivo |
| [6. Quién ve qué](#6-quién-ve-qué) | Repartes un solo informe entre varias personas | Cada persona ve lo suyo, y nada más |
| [7. Orden y confianza](#7-orden-y-confianza) | Dices qué es cada pieza, y cuál es la buena | Nadie tiene que adivinar de dónde sale un número |
| [8. Tus versiones, con Git](#8-tus-versiones-con-git) | Guardas cómo está tu proyecto, y ves qué ha cambiado | Puedes volver a lo que funcionaba |
| [9. De pruebas a producción](#9-de-pruebas-a-producción) | Tienes un área para probar y otra para la gente, y llevas los cambios de una a otra | Cambias el informe sin que nadie se lo encuentre a medias |
| [10. Un informe con tu estilo](#10-un-informe-con-tu-estilo) | Eliges qué cuenta, con diez enfoques, y cómo se ve, con doce estilos o los colores de tu marca | Un informe que contesta lo que tú preguntas, y se ve tuyo |
| [11. Un modelo que contesta más](#11-un-modelo-que-contesta-más) | Preguntas si vendes más que el mes pasado, y qué parte es de cada cosa | Un segundo modelo, y un informe con varias páginas que lo contesta |
| [12. Un informe para imprimir](#12-un-informe-para-imprimir) | Pides una hoja con tus totales, y eliges las fechas | Un PDF que sale igual cada vez |
| [13. Una sola regla para todos](#13-una-sola-regla-para-todos) | Escribes una lista con lo que ve cada persona | Un solo rol, y dar o quitar acceso es cambiar la lista |
| [14. Pregunta tú a tus datos](#14-pregunta-tú-a-tus-datos) | Escribes la misma pregunta en SQL, en KQL y en DAX | Preguntas lo que el informe no dice, y compruebas un número por otro camino |
| [15. Reparte tu informe](#15-reparte-tu-informe) | Juntas el informe y la hoja en una aplicación, con un público para cada grupo | Un solo enlace, y cada persona encuentra lo suyo |
| [16. Cuando tu modelo crece](#16-cuando-tu-modelo-crece) | Miras dónde están los datos, mides qué tarda y pruebas los remedios baratos | Sabes qué mirar si va lento, y qué no tiene vuelta atrás |
| [17. Datos de otro sitio, sin copiarlos](#17-datos-de-otro-sitio-sin-copiarlos) | Haces un acceso directo a una tabla de otro lakehouse, y pones una regla que avisa | Un dato que está en un solo sitio, y un correo cuando pasa algo |

En cada paso verás qué haces, qué contesta Claude y qué tiene que salir. Y arriba, una etiqueta que te dice dónde estás:

*VS Code · el terminal*, *VS Code · el chat de Claude*, *Fabric*, *GitHub*, *Esta página*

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
3. Abre **Advanced** (Avanzado) y elige el tipo **Fabric Trial** (Prueba de Fabric).
4. Pulsa **Apply** (Aplicar).

Quien tenga acceso a tu área de trabajo puede ver los datos que subas a ella. Para probar, lo mejor es una nueva, como esta.

> **¿Te sale un botón que dice Try free (Probar gratis)?** Es otra prueba, la de Power BI: sale si tu cuenta es gratuita. Púlsalo, y con eso aceptas sus condiciones. Es gratis, dura 60 días y no pide la tarjeta del banco. ¿Ya no la quieres? Pulsa tu foto, arriba a la derecha, y después **Cancel trial** (Cancelar prueba).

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

> **¿Qué acabas de instalar?** Diez comandos, que se escriben en el chat de Claude. Cuatro son para montarlo. `new-project` monta el proyecto: es el del paso 5. `new-data` hace que cargue solo lo nuevo, y `table-care` le pone horario y cuida las tablas: los dos son de la [etapa 4](#4-cargas-que-se-hacen-solas). Y `live-data`, de la [etapa 5](#5-datos-en-directo), es para datos que no paran de llegar. Tres son para cuidarlo después: `data-rules`, `save-versions` y `to-production`, de las etapas 6 a 9. Y los demás son para mejorarlo: `report-style`, `better-model` y `print-report`, de las etapas 10 a 17. No hace falta que te los aprendas: escribe `/` en el chat, y Claude te los enseña.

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

> **¿Te ofrece también un enfoque?** Es una página ya pensada para un área, como las ventas o las finanzas. Con el café, di que no por ahora. Lo eliges en la [etapa 10](#10-un-informe-con-tu-estilo), y así tus números son los de la guía.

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
| Enseñárselo a alguien | Con **Share** (Compartir) no basta: el informe lee los datos con la cuenta de quien mira, y esa persona puede verlo vacío. Cómo darle acceso está en la [etapa 6](#6-quién-ve-qué). Hasta entonces, enséñaselo tú en tu pantalla |
| Cambiar algo | Dile, por ejemplo: «añade un total con las ventas de cada mes» |
| Entender una pieza | Dile: «explícame qué hace el cuaderno de silver» |
| Borrarlo todo | Si vas a hacer las etapas 4 a 17, espera: siguen con este café. Si no, dile: «bórralo todo». La guía le pide a Claude que antes te enseñe la lista, y que espere a tu sí. Se va lo que creó, con [todo lo que haya dentro](#cámbialo-o-bórralo) |

#### Cuando vuelvas otro día

Abre VS Code: vuelven solas tu carpeta y tu conversación. No pegues otra vez el comando que empieza el proyecto: escribe en el chat qué quieres hacer.

> **¿No sale tu carpeta?** Abre el menú **File → Open Recent** (Archivo → Abrir reciente).

> **¿No sale el chat?** Pulsa **Claude Code**, abajo a la derecha.

> **¿El chat sale vacío?** Pulsa **Session history**, el reloj de arriba, y elige la última conversación. Si no está, mira abajo del todo, en **Archived sessions**: ahí van a los 14 días. ¿Tampoco? Abre un chat nuevo y escribe «sigue con mi proyecto», con su nombre: a los 30 días, las conversaciones se borran, y tu proyecto no.

#### ¿Por dónde sigo?

- ¿Quieres hacerlo **con tus datos**? Sigue con la [etapa 3](#3-con-tus-datos).
- ¿Quieres que el café **se cargue solo cada noche**? Ve a la [etapa 4](#4-cargas-que-se-hacen-solas).
- ¿Lo van a mirar **otras personas**? Ve a la [etapa 6](#6-quién-ve-qué).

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
> Son los límites de esta guía: Fabric permite más. Una tabla de Fabric, por ejemplo, se puede leer [sin copiarla](#17-datos-de-otro-sitio-sin-copiarlos). Y si valen varias, mira esto:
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

¿No sabes qué totales pedir? Pregúntale: «¿qué enfoques encajan con mis datos?». Te enseña los que les van, como ventas, finanzas o almacén, y qué contesta cada uno. Puedes [verlos aquí](#13-los-diez-enfoques-uno-por-uno).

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

![El correo que te avisa de un fallo, en dos pasos. Uno: Programación, arriba en el pipeline. Dos: Notificaciones de error, con quién recibe el correo. Se guarda solo.](../images/email-es.svg)

1. Abre el pipeline y pulsa **Schedule** (Programación). Está arriba, en la pestaña **Home** (Inicio).
2. En **Failure notifications** (Notificaciones de error), escribe quién recibe el correo, y elígelo: tú, y alguien más, por si estás de vacaciones. Tienen que ser personas o grupos que ya estén en tu organización.
3. Se guarda solo, en cuanto eliges a la persona. ¿Ves un botón **Save** (Guardar)? Entonces, púlsalo.

Solo avisa de las cargas del horario. Si la lanzas tú a mano, no: para eso está la regla de la [etapa 17](#10-que-te-avise-él).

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

Con un proyecto recién montado, lo normal es que te diga que todavía no hace falta. Vuelve a preguntarle en unas semanas. ¿Las tablas están bien, y el informe sigue lento? [Mide qué tarda](#4-mide-antes-de-tocar).

**Qué comprobar:** Claude te da los números de antes y de después. Hay menos ficheros, y las filas son las mismas.

> **¿Tu resultado va a un warehouse, o a una base de datos SQL?** Esos se cuidan solos.

### 14. Quita el horario, o bórralo todo

<!-- video 2 16:49 -->

*Estás en: VS Code · el chat de Claude*

¿Te gusta como está? No hagas nada: sigue entrando cada noche. Si ya no quieres que se cargue solo, escribe:

> **Tú:** Quita el horario
>
> **Claude:** Quitado. Las tablas y el informe siguen ahí.

¿Vas a hacer la [etapa 5](#5-datos-en-directo), o alguna de las siguientes? No borres el café todavía: allí sigues con él.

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

Están escritas en **KQL**, el idioma de los Eventhouse. Se lee de arriba abajo, y la barra `|` quiere decir «y después». Para escribir las tuyas está la [etapa 14](#8-a-lo-que-llega-en-directo-con-kql).

<!-- video 3 13:17 -->

> **¿Cuánto tiempo se guardan las ventas?** Un año, y se borran solas: eso es la **retención**. Las del último mes están más a mano, para contestar rápido: eso es la **caché**. Los dos números salen en [el plan](#6-lee-el-plan-y-móntalo-en-directo): si quieres otros, díselo a Claude.

> **¿De dónde sale la categoría?** No viene en la venta: está en la tabla de productos de tu lakehouse. Una **tabla externa** la mira allí, sin copiarla. Es como mirar en la nevera sin sacar nada. Al revés, que un cuaderno lea lo que hay aquí, está en la [etapa 17](#1-una-tabla-del-eventhouse).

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

¿Vas a hacer la [etapa 6](#6-quién-ve-qué), o alguna de las siguientes? No borres el café todavía: allí sigues con él.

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

Ya lo tienes montado: los datos entran, se cargan solos, y los ves en directo. ¿Lo van a mirar otras personas? Entonces toca cuidarlo. Sigue con la [etapa 6](#6-quién-ve-qué): quién puede ver cada dato.

## 6. Quién ve qué

Compartes el informe del café con la cocina, la barra y la gestoría. Quien lleva la cocina lo abre, y no ve ningún dato. Para salir del paso, le das entrada a tu área de trabajo. Y ahora puede leer todas las tablas, hasta las que no debía. Al acabar esta etapa, cada persona ve lo suyo, y nada más.

Dices quién mira → Claude reparte las filas → Cinco pasos en Fabric → Cada persona ve lo suyo

**Probado en Fabric,** menos lo que necesita a otra persona, como que abra el informe con su cuenta (en los pasos 10, 11, 13 y 14), y dejar de compartirlo (17). ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas el café montado, el de la [etapa 2](#2-tu-primer-proyecto). ¿Tu informe dice 19.004,1? Son los números de aquí. ¿Dice 18.751,9? Es el total del primer día. También vale: los pasos son los mismos, y solo cambian los números.

Al final te hará falta otra persona, con su propia cuenta: la tuya no sirve para probar. ¿No tienes a nadie? Sáltate tres cosas: [poner a la gente en su rol](#3-pon-a-cada-persona-en-su-rol), [compartir el informe](#5-comparte-el-informe) y la segunda prueba del [paso 11](#11-compruébalo-con-otra-persona). La primera sale bien aunque los roles estén vacíos.

No te hacen falta todos los pasos. Mira tu caso:

| Tu caso | Tus pasos |
|---|---|
| Quieres que cada persona vea su parte | Del 1 al 11, en su orden |
| Quieres que todos vean todo, sin repartir nada | Del [1](#1-actualiza-la-guía-y-abre-un-chat-nuevo) al [5](#5-comparte-una-pieza-no-el-área), el [9](#9-por-qué-los-demás-no-ven-datos) y el [10](#10-los-cinco-pasos-en-fabric), sin su punto 3. Y del [11](#11-compruébalo-con-otra-persona), la segunda prueba: tienen que ver tu mismo total |
| Ya conoces los permisos de Fabric | Ve al grano. Primero, el [1](#1-actualiza-la-guía-y-abre-un-chat-nuevo), si ya tenías la guía. Después, el [6](#6-dile-a-claude-quién-mira-el-informe), el [7](#7-lee-el-plan-de-los-roles-y-di-que-sí), el [9](#9-por-qué-los-demás-no-ven-datos) (qué es la tarjeta), el [10](#10-los-cinco-pasos-en-fabric) y el [11](#11-compruébalo-con-otra-persona) |
| Además, alguien no debe ver una columna | El [12](#12-cierra-una-columna), antes que el 10 |
| Alguien trabaja con las tablas, no solo con el informe | El [13](#13-da-solo-unas-tablas). Con gold en un warehouse, el [14](#14-en-un-warehouse-los-permisos-con-sql) |
| Ya lo repartiste, y quieres deshacerlo | El [17](#17-deshazlo-en-su-orden) |

Solo una cosa: si vas a repartirlo, el paso 10 va siempre después del 7. Primero dices qué ve cada persona, y después lo compartes.

### 1. Actualiza la guía, y abre un chat nuevo

<!-- video 4 1:03 -->

*Solo si ya tenías la guía*

El comando de hoy es nuevo: `/fabric-starter:data-rules`. ¿Has instalado la guía hoy? Ya lo tienes: ve al [paso 2](#2-cuatro-puertas-a-los-mismos-datos).

#### 1. Pega dos líneas en el terminal

*Estás en: VS Code · el terminal*

1. ¿Habías cerrado la ventana? [Vuelve a tu carpeta](#cuando-vuelvas-otro-día).
2. Arriba, abre el menú **Terminal → New Terminal** (Nuevo terminal). Se abre en la parte de abajo.
3. Copia estas dos líneas, pégalas en el terminal con **Ctrl+V** y pulsa **Intro**:

```powershell
claude plugin marketplace update fabric-starter
claude plugin update fabric-starter@fabric-starter
```

> **¿VS Code avisa de que pegas varias líneas?** Pulsa **Paste** (Pegar), no **Paste as one line**.

**Qué comprobar:** ha terminado cuando vuelve a salir una línea que empieza por `PS`. ¿Te dice que ya tienes la última? También vale.

#### 2. Abre un chat nuevo

*Estás en: VS Code · el chat de Claude*

El chat que tenías abierto no conoce el comando nuevo. Abre otro:

1. Pulsa **Ctrl+Mayús+P**. Arriba se abre una caja.
2. Escribe `Open in New Tab`, y elige **Claude Code: Open in New Tab**.

**Qué comprobar:** escribe `/` en el chat nuevo. En la lista sale `data-rules`.

> **¿No sale en la lista?** Cierra VS Code del todo, ábrelo, y prueba otra vez con `/`. ¿Sigue sin salir? Pega otra vez las dos líneas.

### 2. Cuatro puertas a los mismos datos

<!-- video 4 1:29 -->

<!-- group Por dónde se entra -->

*Solo para leer*

A los mismos datos se llega por cuatro puertas:

1. **El informe.** Lo abres, y miras.
2. **El modelo.** Son tus fórmulas, con nombre. También se le puede preguntar desde Excel.
3. **SQL.** Es el idioma para preguntar a las tablas.
4. **Los ficheros.** Por dentro, cada tabla es una carpeta con ficheros. Están en OneLake, el disco de Fabric. Por ahí entran los cuadernos.

Cada puerta tiene su portero, y cada portero, su propia lista. Entre ellos no hablan. Por eso, cerrar una puerta no cierra las demás: hay que mirar las cuatro.

**Cuidado:** el informe y el modelo van juntos. Si compartes el informe, das también su modelo, entero, aunque en la página se vea solo una parte.

### 3. Quién llama, y hasta dónde pasa

<!-- video 4 2:16 -->

*Solo para leer*

El portero mira quién eres. Y tú decides a quién apuntas en su lista:

| Quién llama | Cuándo te conviene |
|---|---|
| **Una persona,** con su nombre o su correo | Para una o dos |
| **Un grupo,** que es una lista de personas | Para más. Si alguien llega o se va, cambia la lista, y en Fabric no tocas nada |
| **Una aplicación,** que es un programa que entra solo | Para un programa, con su propia cuenta |

¿Van a ser más de dos? Pide a informática un **grupo de seguridad**, sin correo: es el que vale en todas las puertas. Se lo puedes pedir así: «Necesito tres grupos de seguridad, sin correo: Equipo de cocina, Equipo de barra y Gestoría. En cada uno, estas personas: …». Mientras llega, puedes empezar con los correos.

Tú decides también hasta dónde pasa cada uno. De más a menos:

1. El área entera. Es como dejarle todo el local.
2. Una sola pieza, como el informe. Es una sala.
3. Una tabla.
4. Solo unas filas, o unas columnas. Es un solo cajón.

La regla de toda la etapa: da lo mínimo. Si falta algo, te lo piden. Si sobra, no se entera nadie.

### 4. Las cuatro llaves del área

<!-- video 4 3:08 -->

<!-- group Las llaves del área -->

*Solo para leer*

Tu área de trabajo es como un local con cuatro tipos de llave. Fabric los llama roles:

| La llave | Leer todas las tablas | Crear y ejecutar piezas | Añadir personas | Borrar el área |
|---|---|---|---|---|
| **Admin** (Administrador). Lo puede todo | Sí | Sí | Sí | Sí |
| **Member** (Miembro). Trabaja en todo, y mete a más gente | Sí | Sí | Sí | No |
| **Contributor** (Colaborador). Trabaja en todo, y no mete a nadie | Sí | Sí | No | No |
| **Viewer.** Solo mira, y no cambia nada | Sí | No | No | No |

La llave es de todo el local: vale para lo que hay hoy, y para lo que pongas mañana.

Mira la última fila. Viewer parece la llave perfecta para quien solo quiere ver el informe. Y no lo es:

- Por la puerta de SQL, lee todas las tablas. También bronze, con los datos tal como llegaron.
- Abre los cuadernos, y lee el código y los resultados guardados.
- Y el informe del café, en cambio, le sale sin datos. Lo ves en el [paso 9](#9-por-qué-los-demás-no-ven-datos).

Por eso, al área entra quien trabaja en el proyecto, y nadie más. Con quien solo mira, compartes una pieza: el informe.

> **¿Alguien te ayuda con los cuadernos?** Dale Contributor: con eso le basta. Entra en tu área y pulsa **Manage access** (Administrar acceso): está arriba, o en los tres puntos de arriba. Pulsa **Add people or groups** (Agregar personas o grupos), escribe su correo, elige **Contributor** (Colaborador), y pulsa **Add** (Agregar). Eso sí: verá todos los datos.

### 5. Comparte una pieza, no el área

<!-- video 4 3:57 -->

*Solo para leer*

Compartir es dar una sola pieza, sin llave del área. Hoy lo harás dos veces, en el [paso 10](#10-los-cinco-pasos-en-fabric): con el lakehouse, y con el informe. Siempre con el mismo botón, **Share** (Compartir).

Al compartir salen unas casillas, y cada una abre algo. Las del informe las ves allí. En un lakehouse salen tres, y estas dos son las que abren los datos:

| Si marcas… | Qué puede hacer |
|---|---|
| Ninguna | Entra, pero no ve datos |
| **Read all with SQL analytics endpoint** (Leer todos los datos de punto de conexión de SQL) | Lee todas las tablas, por la puerta de SQL |
| **Read all with Apache Spark** (Leer todos los Apache Spark y suscribirse a eventos) | Lee todo, por la puerta de los ficheros. Es lo que usan los cuadernos |

Los permisos se suman: si alguien tiene dos, vale el que más abre. Por eso, quitar uno no siempre cierra. Dejas de compartirle una pieza, pero aún tiene la llave del área, y sigue entrando.

De vez en cuando, repasa las dos listas: la del área, en **Manage access** (Administrar acceso), y la de cada pieza, en sus tres puntos, en **Manage permissions** (Administrar permisos).

**Cuidado:** cuando quitas un permiso, la puerta puede tardar hasta dos horas en cerrarse.

### 6. Dile a Claude quién mira el informe

<!-- video 4 5:11 -->

<!-- group Cada persona, sus filas -->

*Estás en: VS Code · el chat de Claude*

Los tres van a mirar el mismo informe, y cada uno verá solo sus filas. De eso se encarga un rol del modelo:

- **Rol del modelo.** Es un nombre y un filtro: «Cocina, solo las filas de comida». *Como los buzones de un portal: el mueble es el mismo, y cada persona abre el suyo.*

En Fabric se llama seguridad por filas, o RLS. Filtra el informe y el modelo. Por SQL, o por los ficheros, no filtra nada. Y ojo con el nombre: las llaves del área también se llaman roles, pero son otra cosa.

¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pega este comando:

```
/fabric-starter:data-rules
```

Primero te pregunta con qué proyecto. Contesta: «Ventas café». Después mira lo que hay, y no cambia nada. Te lo cuenta, y te hace otra pregunta:

> **Claude:** He mirado quién entra y qué ve. En tu área solo estás tú. El informe no tiene reglas: quien vea los datos, ve todas las filas. Y ahora mismo, si lo compartes, a los demás les sale sin datos: el modelo los lee con la cuenta de quien mira, y la suya no tiene permiso en los ficheros. Lo puedo repartir por categoría (Bebida y Comida) o por producto. ¿Quién va a mirar el informe, y qué tiene que ver?
>
> **Tú:** La cocina, solo la comida. La barra, solo la bebida. La gestoría, todo.

Contesta así, con tus palabras: quién mira, y qué le toca. Nómbralos a todos. También a quien lo ve todo, como la gestoría.

**Qué comprobar:** Claude te contesta con una tabla, y cada rol tiene su fila.

> **¿Y con tus datos?** Reparte por una columna de tu tabla de gold: la tienda, la región, el departamento. Por ejemplo: «La tienda del centro, lo suyo. La del puerto, lo suyo. Dirección, todo». ¿Esa columna no está en gold? Claude te dice cuáles hay, y puedes pedirle que la añada.

### 7. Lee el plan de los roles, y di que sí

<!-- video 4 6:03 -->

*Estás en: VS Code · el chat de Claude*

> **Claude:** Este es el plan. Todavía no ha cambiado nada:
>
> | Rol | Qué ve | Ventas |
> |---|---|---|
> | Cocina | Categoría = Comida | 10.849,2 |
> | Barra | Categoría = Bebida | 8.154,9 |
> | Gestoría | Todo | 19.004,1 |
> | Sin ningún rol | Nada | — |
>
> - Cocina y Barra suman el total: no se queda nada fuera.
> - Quien no esté en ningún rol no debería ver nada: que no se quede nadie fuera. Y cada persona, en un solo rol.
> - Quien tiene la llave de Admin, de Member o de Contributor del área lo ve todo: los roles no le filtran.
> - Con tu sí, los roles van dentro del modelo, ventas_cafe_model, y se prueban. Nacen vacíos: a las personas las pones tú, en Fabric.
>
> ¿Lo pongo así?

Léelo despacio, y mira tres cosas:

1. Están todos. Quien no salga en la tabla no tiene rol.
2. Cada uno ve lo que le toca, y nada más.
3. Las ventas suman. La cocina y la barra: 10.849,2 + 8.154,9 = 19.004,1. Es el total de tu informe. Si no sale, hay ventas sin repartir.

¿Hay algo mal? Dilo con tus palabras, y te enseña el plan otra vez. ¿Está bien? Di que sí. Tarda tres o cuatro minutos, y es normal:

> **Tú:** Sí
>
> **Claude:** Puesto. Le he preguntado al modelo como si fuera cada rol: Cocina, 10.849,2. Barra, 8.154,9. Gestoría, 19.004,1. Cocina y Barra suman el total: no se queda nada fuera. Ahora te toca a ti, en Fabric. Son cinco pasos, y te doy los enlaces.

No cierres el chat: los enlaces te hacen falta en el [paso 10](#10-los-cinco-pasos-en-fabric).

**Qué comprobar:** los números de la respuesta son los del plan. Con eso sabes que el filtro está bien. Que esas personas puedan abrir el informe es otra cosa, y viene después.

> **¿Tu informe dice 18.751,9?** Tienes solo el primer día. A ti te salen 10.716,1 en la cocina y 8.035,8 en la barra. Suman tu total.

> **¿Dice que ninguna fila tiene ese valor?** Está escrito de otra manera en tus datos. Claude te dice qué valores hay: elige uno.

> **¿Dice que hay ventas que no ve ningún rol?** Falta repartir algo. Dile a quién le toca. ¿No le toca a nadie? Díselo también, y lo deja así.

> **¿Dice que no ha podido comprobar los roles?** Están puestos, pero faltan por probar. Suele pasar si tu llave del área no es la de Admin. Los pruebas tú en Fabric, con **Test as role** (Probar como rol), como en el [paso 11](#11-compruébalo-con-otra-persona). Solo funciona cuando el modelo [ya usa la tarjeta](#4-haz-que-el-modelo-use-la-tarjeta). Así que hazlo en el paso 10, justo antes de compartir el informe.

### 8. Tu cuenta no vale para probar

<!-- video 4 7:03 -->

*Solo para leer*

Abre tú el informe. Lo ves todo, como antes. ¿Se ha roto? No. Los roles del modelo no filtran a quien tiene la llave de Admin, de Member o de Contributor. Y tú eres Admin.

Es como probar una cerradura con la llave maestra: abre siempre, y no te dice nada. De ahí salen cuatro reglas:

1. Con tu cuenta no se prueba. Se lo pides a otra persona, en el [paso 11](#11-compruébalo-con-otra-persona).
2. A quien tenga que cumplir la regla, no le des ninguna de esas tres llaves.
3. Que no se quede nadie sin rol. Lo normal es que no vea nada, pero no te fíes. Por eso la gestoría tiene el suyo, aunque lo vea todo: es un rol sin filtro.
4. Cada persona, en un solo rol. Si está en dos, ve las filas de los dos. Y si uno filtra filas y el otro cierra una columna, los gráficos le dan error.

> **¿Y si tienes cincuenta tiendas?** Nadie quiere cuidar cincuenta roles. Un equipo hace uno solo, con una tabla que dice qué le toca a cada persona. El filtro mira quién ha entrado, con la función `USERPRINCIPALNAME()`, y busca su fila. Se llama **regla dinámica**, y es la [etapa 13](#13-una-sola-regla-para-todos). Aquí hacemos la fija: un rol para cada grupo.

### 9. Por qué los demás no ven datos

<!-- video 4 7:58 -->

<!-- group Que lo vean de verdad -->

*Solo para leer*

Quien lleva la cocina abre el informe, y no ve datos: le sale vacío, o con un error en cada gráfico. Pasa esto:

1. El modelo del café no guarda una copia. Lee los ficheros de OneLake, la cuarta puerta.
2. Llama con la cuenta de quien está mirando. Eso es el inicio de sesión único, o SSO.
3. El portero mira su lista, y quien lleva la cocina no está.

La llave de Viewer no lo arregla: abre la puerta de SQL, y esta no. ¿Y por qué a ti te funciona? Porque tu llave, la de Admin, las abre todas.

Hay dos arreglos:

| El arreglo | Qué pasa |
|---|---|
| Apuntar a cada persona en la lista de los ficheros | El informe funciona, pero le has abierto otra puerta. Ahí los roles del modelo no cuentan: si no pones más reglas, puede leer la tabla entera |
| Que el modelo entre con su propia tarjeta, mire quien mire | La persona tiene su informe, y los ficheros siguen cerrados para ella. **Este es el que usamos** |

- **Tarjeta.** Es la cuenta del área, y no es de ninguna persona. La crea Fabric, y no hay contraseña que guardar. Allí se llama workspace identity, la identidad del área. *Como la del camarero que va al almacén por ti.*

**Cuidado:** la tarjeta lee los datos para todo el mundo. Con la tarjeta y sin roles, quien tenga el informe lo ve todo. Por eso, si vas a repartirlo, los roles van antes.

### 10. Los cinco pasos en Fabric

<!-- video 4 9:20 -->

Ahora te toca a ti, en la web de Fabric: estos pasos no los puede dar Claude. Son cinco. Hazlos en este orden. Solo te saltas uno si el propio paso te lo dice:

Crea la tarjeta → Di qué puede leer → Cada persona, en su rol → El modelo usa la tarjeta → Comparte el informe

Primero la gente, y después la tarjeta en el modelo: así, cuando salgan los datos, cada persona ya tiene su parte. Y compartir, siempre lo último.

Claude te da tres enlaces: el de tu área, el del lakehouse y el del informe. El modelo lo buscas tú, en tu área. ¿No los tienes, o los has perdido? Escribe en el chat de Claude «dame los enlaces para compartirlo». ¿Te pregunta de qué proyecto? Contesta «Ventas café». Te da estos mismos cinco pasos, y no cambia nada.

> **¿Alguien no debe ver una columna?** Ciérrala antes, en el [paso 12](#12-cierra-una-columna). Si no, la ve en cuanto le compartas el informe.

#### 1. Crea la tarjeta del área

<!-- video 4 9:41 -->

*Estás en: Fabric*

Solo puede crearla quien administra el área. Si el área la creaste tú, eres tú. Si no, pídeselo a quien la creó.

![La tarjeta de tu área, en cuatro pasos. Uno: Configuración del área de trabajo, dentro de tu área. Dos: Identidad del área de trabajo. Tres: el botón con un más, + Identidad del área de trabajo. Cuatro: copia su Id. de aplicación, un número largo. La tarjeta se llama igual que tu área.](../images/identity-es.svg)

1. Abre [app.fabric.microsoft.com](https://app.fabric.microsoft.com). A la izquierda, pulsa **Workspaces** (Áreas de trabajo), y elige la tuya: `Pruebas`.
2. Arriba, pulsa la rueda: **Workspace settings** (Configuración del área de trabajo). ¿No la ves? Está en los tres puntos de arriba.
3. Se abre una ventana con varios apartados. Entra en **Workspace identity** (Identidad del área de trabajo).
4. Pulsa el botón que tiene un más: **+ Workspace identity** (+ Identidad del área de trabajo).
5. Salen los datos de la tarjeta. Copia su **Application ID** (Id. de aplicación): un número largo, con letras y guiones. Guárdalo a mano: en el paso siguiente lo pegas dos veces.

**Qué comprobar:** la tarjeta se llama como tu área, `Pruebas`. Y en **State** (Estado) pone **Active** (Activo).

**Cuidado:** no la borres. No se recupera, y el informe dejaría de funcionar.

> **¿El botón sale apagado?** Tu llave de esa área no es la de Admin. Pídeselo a quien la tenga.

> **¿No encuentras Workspace identity?** Mira en qué área estás. En **My workspace** (Mi área de trabajo), que es la tuya personal, no se puede crear.

> **¿En State pone Failed?** No ha salido bien. Espera una hora, y bórrala: todavía no la usa nadie. Después, espera cinco minutos, y créala otra vez.

#### 2. Dile qué puede leer

<!-- video 4 10:12 -->

*Estás en: Fabric*

Recién hecha, la tarjeta no abre nada. Ni en su propia área. Se arregla en tu lakehouse, y son dos cosas: que entre, y que lea una tabla. ¿Tu resultado no está en un lakehouse? Sáltate las dos listas: lo tuyo está más abajo, en «¿Tu resultado está en un warehouse, o en una base de datos SQL?».

![Lo que puede leer la tarjeta, en seis pasos. Uno: Compartir, en tu lakehouse. Dos: el número de la tarjeta, y no su nombre, sin marcar ninguna casilla. Tres: Conceder. Cuatro: Administrar la seguridad de OneLake, y + Nuevo. Cinco: un nombre para el rol, Datos seleccionados con una sola tabla, gold.ventas_resumen, y otra vez el número de la tarjeta. Seis: Crear.](../images/access-es.svg)

**Primero, que entre:**

1. En tu área, busca el lakehouse: `ventas_cafe_data`. Pulsa los tres puntos que salen al lado de su nombre, y **Share** (Compartir). ¿Has entrado con el enlace de Claude? Ya estás dentro: el botón **Share** (Compartir) está arriba a la derecha.
2. Pega el número de la tarjeta, y no su nombre: por el nombre salen personas. Sale `Pruebas`, con ese mismo número: elígela. Nunca elijas una que tenga un correo debajo.
3. No marques ninguna casilla. La de avisar por correo ya viene marcada: da igual. Pulsa **Grant** (Conceder), y un aviso te dice que los permisos están concedidos.

**Después, que lea una tabla:**

1. Abre el lakehouse, si no estás ya dentro: pulsa su nombre. Arriba, pulsa **Manage OneLake security** (Administrar la seguridad de OneLake). Se abre un panel con una lista de roles.
2. Pulsa **New** (+ Nuevo). De nombre, escribe `LecturaInforme`, sin espacios. **Read** (Leer) ya viene marcado. Pulsa **Next** (Siguiente).
3. Elige **Selected data** (Datos seleccionados), y pulsa **Edit** (Editar). ¿No lo ves? Mueve hacia la derecha la barra de abajo. Abre **Tables**, y dentro, `gold`. Marca solo `ventas_resumen`. Pulsa **Add data** (Agregar datos), y después **Next** (Siguiente).
4. Pega otra vez el número de la tarjeta, y elígela.
5. Pulsa **Create** (Crear).

**Qué comprobar:** `LecturaInforme` sale en la lista de roles. Ábrelo. En **Data in role** (Datos en el rol), abre `gold`: está tu tabla, y ninguna más. En **Members in role** (Miembros en el rol) está la tarjeta.

No es un rol como el de la cocina. Es la lista del portero de los ficheros. Hacen falta las dos cosas: si falta una, todos los gráficos del informe dirán «Hubo un problema con uno o más campos». También a ti.

> **¿Ves un rol que tú no has hecho, DefaultReader?** Viene de serie. Déjalo como está.

> **¿La tarjeta no sale al pegar su número?** Mira que esté entero, y que en **State** (Estado) ponga **Active** (Activo). Si acabas de crearla, espera unos minutos, y prueba otra vez. ¿Sigue sin salir? Para Fabric, la tarjeta es una aplicación: puede que un administrador tenga que dejarlas entrar. Pregúntaselo a informática.

> **¿Tu resultado está en un warehouse, o en una base de datos SQL?** Ahí no hay roles de OneLake, y es otra cosa. En los tres puntos de esa pieza, pulsa **Share** (Compartir), y pega el número de la tarjeta. Marca solo la casilla de leer todos los datos con Apache Spark, y acepta. ¿No admite la tarjeta? Dale a ella, y solo a ella, la llave de Contributor. Se hace en tu área, en **Manage access** (Administrar acceso).

#### 3. Pon a cada persona en su rol

<!-- video 4 11:01 -->

*Estás en: Fabric*

Los roles están vacíos: las personas las pones tú. ¿No has hecho roles, o no tienes a nadie? Sáltate este, y sigue en [Haz que el modelo use la tarjeta](#4-haz-que-el-modelo-use-la-tarjeta).

![Cada persona en su rol, en cuatro pasos. Uno: los tres puntos del modelo, y Seguridad. Dos: el rol, como Cocina. Tres: el grupo, y Agregar. Cuatro: Guardar. Después, lo mismo con cada rol.](../images/role-es.svg)

1. Vuelve a tu área, y busca el modelo: `ventas_cafe_model`. El modelo, no el informe.
2. Pulsa sus tres puntos, y **Security** (Seguridad). Salen los tres roles.
3. Elige **Cocina**, escribe el grupo o el correo, y pulsa **Add** (Agregar). Después, **Save** (Guardar): sin eso, no se queda.
4. Haz lo mismo con **Barra**, y después con **Gestoría**.

**Qué comprobar:** al lado de cada rol, entre paréntesis, sale cuántos hay dentro. No hay ninguno a cero. Sal, vuelve a entrar, y mira que siguen ahí.

Cada vez que Claude suba el modelo de nuevo, pasa por aquí: que sigan los tres roles, con toda su gente.

> **¿No te deja poner tu grupo?** Los de Microsoft 365 aquí no valen. Sí valen los de seguridad, los que tienen correo y las listas de distribución.

> **¿Has puesto a alguien donde no era?** Pulsa la **X** que sale al lado de su nombre, y ponlo en su rol.

#### 4. Haz que el modelo use la tarjeta

<!-- video 4 11:46 -->

*Estás en: Fabric*

Este solo puede darlo el dueño del modelo: quien lo montó.

![El modelo usa la tarjeta, en ocho pasos. Uno: los tres puntos del modelo, y Configuración. Dos: Conexiones de puerta de enlace y nube. Tres: Asignación, y Crear una conexión. Cuatro: un nombre, y la Identidad del área de trabajo como método de autenticación. Cinco: la casilla del inicio de sesión único, SSO, viene sin marcar: déjala así. Seis: Crear. Siete: en Asignación, elige la conexión nueva. Ocho: Aplicar.](../images/model-es.svg)

1. En tu área, pulsa otra vez los tres puntos del modelo, `ventas_cafe_model`. Ahora, **Settings** (Configuración).
2. Abre **Gateway and cloud connections** (Conexiones de puerta de enlace y nube). Ahí sale la conexión con la que lee los datos, y un menú al lado: **Maps to** (Asignación).
3. Apunta lo que pone ahora en ese menú: «Valor predeterminado: inicio de sesión único (Entra ID)». Te hará falta si un día quieres [deshacerlo](#17-deshazlo-en-su-orden).
4. Abre el menú, y elige **Create a connection** (Crear una conexión). Se abre otra página, con un panel a la derecha. Casi todo viene ya puesto.
5. Ponle un nombre: `ventas_cafe_tarjeta`.
6. En **Authentication method** (Método de autenticación), elige **Workspace identity** (Identidad del área de trabajo): es tu tarjeta.
7. Mira las casillas. La del inicio de sesión único, SSO, viene **sin marcar**: déjala así. En la pantalla dice «Use el inicio de sesión único de Entra ID para DirectQuery y Direct Lake». La de las puertas de enlace se marca sola, y sale en gris: es normal.
8. Pulsa **Create** (Crear). Fabric te devuelve a la configuración del modelo.
9. La conexión nueva todavía no está elegida. Elígela tú en **Maps to** (Asignación), y pulsa **Apply** (Aplicar).

**Cuidado:** la casilla de SSO lo decide todo. Si la marcas, el modelo vuelve a llamar con la cuenta de cada persona. Y otra vez, sin datos.

Ahora, vuelve a tu área y actualiza el modelo: en sus tres puntos, pulsa **Refresh now** (Actualizar ahora). Con el café, tarda unos segundos. Después, abre tú el informe, `ventas_cafe_report`.

**Qué comprobar:** ves datos, y en **Maps to** (Asignación) sale la conexión nueva. La tarjeta funciona. Pero solo eso: de lo que ven los demás, todavía no sabes nada.

> **¿Te sale Try free (Probar gratis)?** Tu cuenta es gratuita, y hace falta la prueba de Power BI. Está contada en la [etapa 1](#2-crea-tu-área-de-trabajo).

> **¿Te sale un aviso amarillo?** Es normal. El de la conexión dice que la tarjeta solo vale para otras piezas: es un fallo conocido. El del modelo te aconseja una conexión propia y sin SSO: es la que estás creando.

> **¿Todos los gráficos dicen «Hubo un problema con uno o más campos»?** A la tarjeta le falta un permiso. Vuelve a [Dile qué puede leer](#2-dile-qué-puede-leer), y mira que estén las dos cosas. ¿Están? Espera cinco minutos, y actualiza otra vez. Microsoft avisa de que un permiso puede tardar hasta dos horas.

> **¿No sale Workspace identity al crear la conexión?** Solo sale si tu área ya tiene la tarjeta. Vuelve a [Crea la tarjeta del área](#1-crea-la-tarjeta-del-área).

#### 5. Comparte el informe

<!-- video 4 13:22 -->

*Estás en: Fabric*

¿Has hecho roles, y no tienes con quién compartirlo? Salta al [paso 11](#11-compruébalo-con-otra-persona): la primera prueba la haces tú.

![Compartir el informe, en seis pasos. Uno: Compartir, en el informe. Dos: Personas específicas, y no toda la organización. Tres: la casilla de volver a compartirlo viene marcada: quítala. La de crear contenido viene sin marcar: déjala así. Cuatro: Aplicar. Cinco: ahora sí, el grupo, o los correos. Seis: Enviar, o Copiar vínculo.](../images/share-es.svg)

> **¿Le hiciste otro informe a la barra?** Entonces esto se hace dos veces. `ventas_cafe_report`, con la cocina y la gestoría. Y la copia, `ventas_cafe_report_barra`, solo con la barra. Si se te juntan muchos enlaces, hay otra manera: una [aplicación](#15-reparte-tu-informe).

1. Abre el informe, `ventas_cafe_report`. Arriba a la derecha, pulsa **Share** (Compartir). ¿Se abre un menú? Pulsa ahí otra vez **Share** (Compartir).
2. Sale la ventana **Send link** (Enviar vínculo). La primera fila dice para quién es el enlace. Púlsala, y elige **Specific people** (Personas específicas). Toda la organización, no.
3. Debajo hay dos casillas. La primera viene marcada, y con ella se lo podrían pasar a otras personas: quítala.
4. La segunda deja crear contenido con tus datos, y viene sin marcar. Déjala así.
5. Pulsa **Apply** (Aplicar). Vuelves a la ventana de antes.
6. Ahora sí: escribe el grupo, o los correos.
7. ¿Tienen correo? Pulsa **Send** (Enviar). ¿Es un grupo sin correo? No le llegaría nada: pulsa **Copy link** (Copiar vínculo), y pásaselo tú.

Y ninguna llave del área. ¿Ya se la habías dado? Quítasela en tu área, en **Manage access** (Administrar acceso).

**Qué comprobar:** vuelve a tu área, y pulsa los tres puntos del informe. En **Manage permissions** (Administrar permisos), abre **Links** (Vínculos). Sale tu enlace, y es solo para las personas que has puesto.

> **¿Ya lo habías compartido antes?** En esa misma lista, borra los enlaces viejos. Si no, siguen abriendo.

> **¿No te deja compartirlo?** Mira dos cosas. Tu llave del área: tiene que ser la de Admin o la de Member. Y tu licencia de Power BI: hace falta una de pago, como Power BI Pro, o [la prueba gratuita de Power BI](#2-crea-tu-área-de-trabajo), que no es la de Fabric. Las capacidades van por tamaños: si la tuya es menor de F64, quien mira el informe también necesita esa licencia. La capacidad de la prueba gratuita de Fabric puede ser F4 o F64.

### 11. Compruébalo con otra persona

<!-- video 4 14:31 -->

*Estás en: Fabric*

Son dos pruebas. La primera la haces tú, y mira solo el filtro. La segunda es la de verdad, y la hace otra persona.

**Primero, el filtro:**

1. En tu área, pulsa los tres puntos del modelo, y **Security** (Seguridad).
2. Al lado de cada rol hay tres puntos. Pulsa los de **Cocina**, y **Test as role** (Probar como rol).
3. Se abre el informe, y lo ves como si fueras la cocina: solo la comida, y con el total del plan.
4. Arriba, en **Now viewing as** (Ahora se muestra como), cambia de rol: deja marcado solo **Barra**, y pulsa **Aplicar**. Después, solo **Gestoría**. Si marcas dos, se suman.
5. Para salir, pulsa **Back to Row-Level Security** (Atrás).

**Después, la de verdad.** Pide a alguien de cada rol que abra el informe con su cuenta, y te diga qué total de ventas ve:

| Quién lo abre | Qué total debería ver |
|---|---|
| Alguien de la cocina | 10.849,2 |
| Alguien de la barra | 8.154,9 |
| Alguien de la gestoría | 19.004,1 |

**Qué comprobar:** te dicen los números de tu plan. Ya está: cada persona ve lo suyo, y nada más.

¿Te dicen otra cosa? Busca qué les pasa:

| Qué les pasa | Qué miras |
|---|---|
| Les sale vacío, o con un error en cada gráfico | Abre tú el informe. ¿Te pasa igual? A la tarjeta le falta [uno de sus dos permisos](#2-dile-qué-puede-leer). ¿Tú lo ves bien? Mira que estén [en un rol](#3-pon-a-cada-persona-en-su-rol), y que el modelo [use tu conexión](#4-haz-que-el-modelo-use-la-tarjeta), con la casilla de SSO sin marcar |
| Lo ven todo, y no deberían | Que estén en su rol, y no en el de Gestoría. Y que no tengan una llave de Admin, de Member o de Contributor: se ve en **Manage access** (Administrar acceso) |
| No pueden ni abrirlo | Que lo hayas [compartido](#5-comparte-el-informe) con esas personas, o con su grupo. Y su licencia: está contada en ese mismo paso, en «¿No te deja compartirlo?» |

¿Acabas de cambiar algo? Dale un rato, y que prueben otra vez.

> **¿Le has cerrado las ventas a la barra?** Entonces no te dirá un total de ventas, sino las unidades que te dijo Claude: 5.138. Y en la primera prueba, elige arriba, en **Viewing** (Visualización), el informe que hiciste para ella.

> **¿No tienes a quién pedírselo?** Pide a informática una cuenta de prueba. Cuando la tengas, [ponla en un rol](#3-pon-a-cada-persona-en-su-rol), [comparte con ella el informe](#5-comparte-el-informe), y ábrelo con esa cuenta. Hasta entonces, solo sabes que el filtro está bien.

> **¿Test as role no te deja probar?** ¿Habla del inicio de sesión único, SSO? El modelo todavía no usa la tarjeta: [te falta ese paso](#4-haz-que-el-modelo-use-la-tarjeta). ¿Se abre otro informe? Arriba, en **Viewing** (Visualización), marca el círculo de `ventas_cafe_report`, y pulsa **Confirmar**. ¿La página sale vacía? Vuelve a tu área, y entra otra vez por los tres puntos del modelo.

Hasta aquí, lo que le sirve a todo el mundo. Los tres pasos que vienen son solo para algunos. ¿No es tu caso? Salta al [paso 15](#15-qué-cierra-cada-puerta-y-cuál-es-tu-caso).

### 12. Cierra una columna

<!-- video 4 15:16 -->

<!-- group Columnas, tablas y ficheros -->

*Solo si alguien no debe ver una columna*

La barra ya ve solo sus filas. ¿Y si no tiene que ver el dinero, solo las unidades?

**Cuidado:** esconderla no la protege. Puedes quitarla de la página, o marcarla como oculta, y da igual: quien tiene el informe tiene el modelo entero, con esa columna dentro.

Mira quién la necesita:

| Quién la necesita | Cómo se cierra |
|---|---|
| Nadie | Que no llegue a gold: pídele a Claude que la quite. Lo que no está en el modelo no sale por el informe |
| Unas personas sí, y otras no | En su rol. Es lo que haces en este paso |

- **OLS.** Es la seguridad por objetos: le cierra una columna a un rol, y a los demás no. *Para la barra, es como si esa columna no existiera.*

Antes, los roles tienen que estar puestos: es el [paso 7](#7-lee-el-plan-de-los-roles-y-di-que-sí).

#### 1. Pídele a Claude que la cierre

<!-- video 4 15:36 -->

*Estás en: VS Code · el chat de Claude*

> **Tú:** Que la barra no vea las ventas
>
> **Claude:** Este es el plan. Todavía no ha cambiado nada:
>
> | Rol | Qué ve | Ventas |
> |---|---|---|
> | Cocina | Categoría = Comida | 10.849,2 |
> | Barra | Categoría = Bebida, sin Ventas | oculto |
> | Gestoría | Todo | 19.004,1 |
> | Sin ningún rol | Nada | — |
>
> - Barra no verá Ventas. En el informe, esto le dará un error: Ventas por categoría, Ventas por fecha, Ventas por producto, los totales de arriba. Lo mejor es hacerle otro informe, sin eso.
> - El modelo se vuelve a subir. Después, mira en Fabric que cada persona siga en su rol.
>
> ¿Lo pongo así?
>
> **Tú:** Sí
>
> **Claude:** Puesto, y comprobado. La barra ve 5.138 unidades y 185 líneas de venta. Ventas no la ve. He vuelto a subir el modelo: mira en Fabric que cada persona siga en su rol.

Debajo de la tabla te salen también las líneas del otro plan. Aquí van solo las dos nuevas.

**Qué comprobar:** en la respuesta, la barra ve sus unidades, y las ventas no.

> **¿Quieres abrirla otra vez?** Díselo: «Que la barra vea las ventas otra vez». Te enseña el plan, y espera a tu sí.

#### 2. Mira que sigan en su rol

*Estás en: Fabric*

¿Ya habías puesto a la gente en sus roles? En tu área, pulsa los tres puntos del modelo, y **Security** (Seguridad).

**Qué comprobar:** siguen los tres roles, con toda su gente. ¿Falta alguien? Ponlo otra vez.

¿Todavía no has puesto a nadie? Los roles están vacíos, y es normal. Sigue adelante.

#### 3. Hazle otro informe a la barra

*Estás en: Fabric*

En el informe de siempre, casi todo lleva Ventas. En cada uno de esos gráficos, la barra vería «Error al capturar los datos de este objeto visual». Haz una copia, y cambia Ventas por Unidades:

1. En tu área, pulsa los tres puntos del informe, `ventas_cafe_report`, y **Save a copy** (Guardar una copia). Si el menú sale cortado por abajo, mueve la rueda del ratón dentro de él.
2. Ponle un nombre que se entienda, como `ventas_cafe_report_barra`. Deja la misma área, y pulsa **Save** (Guardar).
3. Abre la copia. Arriba a la derecha pone **Viewing** (Visualización): cámbialo a **Editing** (Edición). ¿Tu cuenta es gratuita? Al hacerlo empieza sola la [prueba de Power BI](#2-crea-tu-área-de-trabajo), que no cuesta nada.
4. Pulsa un gráfico. A la derecha, en **Visualizations** (Visualizaciones), quita Ventas: tiene una **X** al lado. Y en **Data** (Datos), marca Unidades.
5. El título del gráfico aún dice Ventas. Pulsa el pincel, **Format visual** (Dar formato a su objeto visual). En **General**, abre **Title** (Título), y cámbialo.
6. Haz lo mismo con los otros dos gráficos. En las cifras de arriba, basta con quitar Ventas.
7. Guarda los cambios: **Save** (Guardar), arriba.

**Qué comprobar:** en la copia no queda nada que diga Ventas. Cuando pruebes el rol de la barra, en el [paso 11](#11-compruébalo-con-otra-persona), pulsa arriba **Viewing** (Visualización), marca el círculo que hay a la izquierda de la copia, y pulsa **Confirmar**. Pulsar su nombre no la elige. Ninguna parte da error.

Con la barra compartes la copia, y no el otro informe. Se hace igual, en [Comparte el informe](#5-comparte-el-informe). ¿Ya tenía el otro? Que abra el nuevo: en el de antes le salen errores, pero las ventas no.

¿Has venido aquí antes del paso 10? Ahora sí: ve a [los cinco pasos](#10-los-cinco-pasos-en-fabric).

### 13. Da solo unas tablas

<!-- video 4 15:59 -->

*Solo para quien comparte las tablas, y no solo el informe*

*Estás en: Fabric*

Esto es para quien trabaja con las tablas de tu lakehouse, por ejemplo con sus propios cuadernos. No le des la llave del área: dale unas tablas.

- **Seguridad de OneLake.** Es la lista del portero de los ficheros: qué tablas o qué carpetas, y quién entra. *Ya la conoces: es lo que hiciste con la tarjeta.*

Los botones son los mismos que en [Dile qué puede leer](#2-dile-qué-puede-leer):

1. En tu área, pulsa los tres puntos del lakehouse, y **Share** (Compartir). Escribe el grupo o el correo, no marques ninguna casilla, y pulsa **Grant** (Conceder).
2. Abre el lakehouse, y pulsa **Manage OneLake security** (Administrar la seguridad de OneLake). Después, **New** (+ Nuevo).
3. Ponle un nombre al rol, sin espacios. **Read** (Leer) ya viene marcado. Pulsa **Next** (Siguiente).
4. Elige **Selected data** (Datos seleccionados), y pulsa **Edit** (Editar). Marca las tablas o las carpetas que le tocan. Pulsa **Add data** (Agregar datos), y **Next** (Siguiente).
5. Escribe el grupo o el correo, elígelo, y pulsa **Create** (Crear).

¿Quieres darle solo unas filas? Abre ese rol. En **Data in role** (Datos en el rol), abre `gold`, pulsa los tres puntos de la tabla, y **Row security**. Escribe la regla con esta forma, con tu tabla, tu columna y tu valor. Después, **Save**:

```sql
SELECT * FROM gold.ventas_resumen WHERE categoria = 'Comida'
```

¿O que no vea alguna columna? En los mismos tres puntos, **Column security**. Marca las que no debe ver, ponlas en **Hide**, y pulsa **Save**. ¿Las dos cosas? En el mismo rol: en dos roles distintos, da error.

**Qué comprobar:** en **Manage OneLake security**, abre **All members in roles**, y pulsa esa persona o ese grupo. En **Granted data** salen sus tablas, y ninguna más.

**Cuidado:** este portero tiene dos trampas.

1. **El rol que ya venía, DefaultReader.** Da todos los datos a quien tenga marcado leer todo con Spark. Aunque le hagas un rol pequeño, lo sigue viendo todo. Quítale ese permiso: está en los tres puntos del lakehouse, en **Manage permissions** (Administrar permisos).
2. **La puerta de SQL.** Tal como viene, no mira estos roles. Quien tenga la llave de Viewer sigue leyéndolo todo por ahí.

> **¿Cómo lo encuentra esa persona?** Tu área no la ve. Que entre en Fabric con su cuenta, y pulse **OneLake**, a la izquierda. Se abre el catálogo, y ahí lo busca por su nombre.

> **¿Y si un día ya no tiene que entrar?** En **Manage OneLake security**, abre su rol. En **Members in role** (Miembros en el rol), pulsa los tres puntos que salen al lado de su nombre, y **Remove from role**. Después, en los tres puntos del lakehouse, abre **Manage permissions**, y quítale también el acceso.

### 14. En un warehouse, los permisos con SQL

<!-- video 4 16:55 -->

*Solo si tu gold está en un warehouse*

¿Elegiste un warehouse para el resultado? Ahí no hay roles de OneLake: los permisos se dan con SQL. Son dos palabras. **GRANT** da. **DENY** niega, y casi siempre gana.

Lo más seguro es esto: compartes el warehouse sin marcar casillas, y la persona entra, pero no ve nada. Con GRANT, le das solo lo suyo. Así, lo que se te olvide se queda cerrado.

Vas a hacer este reparto, para una persona de la cocina y otra de la barra que preguntan a tu tabla con SQL:

| Quién | Qué filas ve | Qué columnas ve |
|---|---|---|
| La cocina | Solo la comida | Todas |
| La barra | Solo la bebida | Todas, menos las ventas |
| Tú | Todas | Todas |

¿Tus datos son otros? Cambia la tabla, las columnas y los valores por los tuyos.

**Cuidado:** esto solo cierra la puerta de SQL. A tu informe no lo protege, porque entra por los ficheros. Para eso están los roles del [paso 7](#7-lee-el-plan-de-los-roles-y-di-que-sí).

#### 1. Abre el editor, y mira tu nombre

*Estás en: Fabric*

1. En tu área, abre el warehouse: pulsa su nombre, `ventas_cafe_warehouse`.
2. Arriba, pulsa **New SQL query** (Nueva consulta de SQL). ¿Sale un menú? Pulsa ahí otra vez **New SQL query**. Se abre una hoja en blanco.
3. Copia esta línea, pégala en la hoja, y pulsa **Run** (Ejecutar):

```sql
SELECT USER_NAME();
```

**Qué comprobar:** abajo, en **Results** (Resultados), sale cómo te llama Fabric. Lo normal es tu correo. Apúntalo tal como sale: te hace falta enseguida.

Los demás bloques se lanzan igual: de uno en uno, y en su orden. Antes de pegar uno, borra el anterior. ¿Algo falla? El error sale en **Messages** (Mensajes).

#### 2. Haz un rol para cada grupo

*Estás en: Fabric*

Son roles de SQL. No tienen que ver con los del modelo, aunque se llamen igual:

```sql
CREATE ROLE cocina;
CREATE ROLE barra;
```

Ahora, mete a cada persona en el suyo. Fabric solo la da de alta cuando le das un permiso: por eso, la primera línea se lo da, y la segunda se lo quita. Con la tercera, entra en su rol. Cambia lo que va entre corchetes por su correo, y deja los corchetes:

```sql
GRANT SELECT ON gold.ventas_resumen TO [correo de la cocina];
REVOKE SELECT ON gold.ventas_resumen FROM [correo de la cocina];
ALTER ROLE cocina ADD MEMBER [correo de la cocina];

GRANT SELECT ON gold.ventas_resumen TO [correo de la barra];
REVOKE SELECT ON gold.ventas_resumen FROM [correo de la barra];
ALTER ROLE barra ADD MEMBER [correo de la barra];
```

¿Sois más? Esas tres líneas, por cada persona. Aquí van correos, y no grupos: más abajo, la regla de las filas mira el correo de quien pregunta.

**Qué comprobar:** en **Messages** no sale ningún error.

> **¿Dice que no encuentra a esa persona?** Mira su correo, letra por letra. Tiene que ser el de la cuenta con la que entra en Fabric.

> **¿Dice que no puedes dar permisos a «yourself»?** Has puesto tu propio correo. Estas líneas son para las otras personas: a ti no te hacen falta.

#### 3. Dale a cada uno su tabla, o sus columnas

*Estás en: Fabric*

```sql
GRANT SELECT ON gold.ventas_resumen TO cocina;

GRANT SELECT ON gold.ventas_resumen (fecha, producto, categoria, mes, total_unidades, total_lineas_de_venta) TO barra;
```

La cocina puede leer la tabla entera. La barra, solo las columnas que van entre paréntesis. Falta `total_ventas`, y por eso no la ve.

**Qué comprobar:** otra vez, ningún error. ¿Dice que no encuentra una columna? Mira cómo se llama en tu tabla, y escríbela igual.

> **¿El editor te subraya en rojo el segundo GRANT?** Es normal. Pulsa **Run** (Ejecutar): funciona igual.

#### 4. Y a cada uno, sus filas

<!-- video 4 17:17 -->

*Estás en: Fabric*

Hacen falta tres cosas. Una lista, que dice qué le toca a cada persona. Una función, que mira esa lista. Y una política, que engancha la función a la tabla.

Primero, un sitio aparte para todo eso:

```sql
CREATE SCHEMA seguridad;
```

Después, la lista. Escribe los correos entre las comillas. El tuyo, tal como lo apuntaste:

```sql
CREATE TABLE seguridad.permisos (
    correo varchar(100) NOT NULL,
    categoria varchar(50) NOT NULL
);

INSERT INTO seguridad.permisos (correo, categoria) VALUES
    ('tu correo', 'Todo'),
    ('correo de la cocina', 'Comida'),
    ('correo de la barra', 'Bebida');
```

Las categorías van escritas igual que en tu tabla, con sus mayúsculas. «Todo» es una palabra nuestra: quien la tiene ve todas las filas.

Ahora, la función. Una fila pasa si, en la lista, tu correo tiene su categoría, o tiene «Todo»:

```sql
CREATE FUNCTION seguridad.ve_categoria (@categoria AS varchar(50))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN
    SELECT 1 AS permitido
    FROM seguridad.permisos AS p
    WHERE (p.categoria = @categoria OR p.categoria = 'Todo')
        AND LOWER(p.correo) = LOWER(USER_NAME());
```

**Cuidado:** la política filtra a todo el mundo. También a ti, aunque seas Admin, y a la cuenta que lanza tu carga. Por eso tú vas en la lista, con «Todo». ¿La carga la lanza otra persona? Ponla también, igual que a ti. Y si de pronto no ves filas, no se ha borrado nada: falta un correo en la lista.

Y por fin, la política:

```sql
CREATE SECURITY POLICY seguridad.por_categoria
ADD FILTER PREDICATE seguridad.ve_categoria(categoria) ON gold.ventas_resumen
WITH (STATE = ON);
```

Míralo tú primero, con esta consulta:

```sql
SELECT categoria, ROUND(SUM(total_ventas), 2) AS ventas
FROM gold.ventas_resumen
GROUP BY categoria;
```

**Qué comprobar:** te salen dos filas. Comida, con 10849.2, y Bebida, con 8154.9. Son los números de tu plan, escritos a la manera de SQL: con punto, y sin separar los miles.

#### 5. Compártelo, y compruébalo

*Estás en: Fabric*

Lo último, compartir:

1. En tu área, pulsa los tres puntos del warehouse, y **Share** (Compartir).
2. Escribe los correos, y no marques ninguna casilla. Pulsa **Grant access**.
3. En esos mismos tres puntos, abre **Settings** (Configuración), y después **SQL connection string**. Copia esa dirección, y pásasela a las dos personas, con el nombre del warehouse.

Con eso entran desde su programa de SQL, y con su cuenta. Por ejemplo, con SQL Server Management Studio, o con la extensión MSSQL de VS Code. Pide a la cocina que lance la consulta de antes. Y a la barra, esta, con las unidades:

```sql
SELECT categoria, SUM(total_unidades) AS unidades
FROM gold.ventas_resumen
GROUP BY categoria;
```

**Qué comprobar:** a cada persona le tiene que salir esto, y nada más:

| Quién | Qué consulta lanza | Qué le sale |
|---|---|---|
| La cocina | La de las ventas | Una fila: Comida, 10849.2 |
| La barra | La de las unidades | Una fila: Bebida, 5138 |
| La barra | La de las ventas | Un error: esa columna no la puede leer |

Después, mira dos cosas más. Tu informe, que tiene que abrirse como siempre. Y tu próxima carga: que termine bien, y que después la cocina y la barra sigan viendo lo suyo.

> **¿Algo de eso falla?** No es lo normal: con el café, la carga de gold y el informe fueron bien. ¿Ya no ven la tabla? Lanza otra vez los dos `GRANT` de [antes](#3-dale-a-cada-uno-su-tabla-o-sus-columnas): puede que la carga la haya hecho nueva. ¿Da un error tu informe, o tu carga? Quita la política. Pero antes saca a las dos personas de sus roles, o verán todas las filas. Está un poco más abajo, en «¿Cómo se deshace?».

> **¿Cuándo se usa DENY?** Cuando alguien ya entra viéndolo todo: con la llave de Viewer, o porque marcaste la casilla de SQL al compartir. Entonces, en vez de dar, niegas:
>
> ```sql
> DENY SELECT ON gold.ventas_resumen TO barra;
> ```
>
> Gana casi siempre. Con una excepción: si después le das unas columnas sueltas, con su `GRANT`, esas sí las ve. Para quitarlo, `REVOKE SELECT ON gold.ventas_resumen FROM barra;`.

> **¿Y la máscara?** El dato está entero, pero sale tapado. Como el ticket de la compra, que solo enseña los últimos números de tu tarjeta del banco. Sirve para que nadie lo vea sin querer. Para proteger, no: con paciencia, preguntando, se adivina. Así tapas las ventas a la barra, en vez de cerrárselas:
>
> ```sql
> ALTER TABLE gold.ventas_resumen ALTER COLUMN total_ventas ADD MASKED WITH (FUNCTION = 'default()');
> GRANT UNMASK ON gold.ventas_resumen TO cocina;
> GRANT SELECT ON gold.ventas_resumen (total_ventas) TO barra;
> ```
>
> La primera línea tapa la columna. La segunda se la destapa a la cocina. Con la tercera, la barra puede pedirla, y le salen ceros.

> **¿Cómo se deshace?** Primero, que no entren. En los tres puntos del warehouse, abre **Manage permissions** (Administrar permisos), y quita a las dos personas. Después, lanza esto:
>
> ```sql
> ALTER ROLE cocina DROP MEMBER [correo de la cocina];
> ALTER ROLE barra DROP MEMBER [correo de la barra];
>
> DROP SECURITY POLICY seguridad.por_categoria;
> DROP FUNCTION seguridad.ve_categoria;
> DROP TABLE seguridad.permisos;
> DROP SCHEMA seguridad;
>
> DROP ROLE cocina;
> DROP ROLE barra;
> ```
>
> ¿Pusiste la máscara? Se quita con `ALTER TABLE gold.ventas_resumen ALTER COLUMN total_ventas DROP MASKED;`.

### 15. Qué cierra cada puerta, y cuál es tu caso

<!-- video 4 17:55 -->

<!-- group Para acabar -->

*Solo para leer*

Cada permiso cierra su puerta, y ninguna más. Es fácil cerrar una, y dejar abierta la de al lado:

| Con esto | Cierras | En esta puerta |
|---|---|---|
| Los roles del modelo | Filas y columnas | El informe y el modelo |
| Los permisos de SQL: GRANT, DENY, la política y la máscara | Tablas, filas y columnas | SQL, y nada más |
| Los roles de OneLake | Tablas, carpetas, filas y columnas | Los ficheros |

El informe del café no pasa por la puerta de SQL. Por eso, un permiso de SQL no le cierra nada.

Y ahora, ¿qué le das a cada persona? Busca tu caso:

| Tu caso | Lo que haces |
|---|---|
| ¿Solo mira el informe? | Comparte solo el informe, y que el modelo use su tarjeta: son [los cinco pasos](#10-los-cinco-pasos-en-fabric) |
| ¿Cada persona, su parte? | Además, [un rol del modelo](#6-dile-a-claude-quién-mira-el-informe) |
| ¿Hay una columna que no debe ver? | Fuera de gold, o [cerrada en su rol](#12-cierra-una-columna) |
| ¿Trabaja con las tablas? | [Un rol de OneLake](#13-da-solo-unas-tablas). En un warehouse, [GRANT](#14-en-un-warehouse-los-permisos-con-sql) |
| ¿Te ayuda a montarlo? | La llave de [Contributor](#4-las-cuatro-llaves-del-área). Con ella ve todos los datos |
| ¿Entra un programa? | Con su propia cuenta de aplicación, y no con la tuya |

- **Entidad de servicio.** Es la cuenta de una aplicación. Se la pides a informática, y le das permisos como a una persona. *Como el pase de un proveedor: entra con el suyo, y no con el tuyo.*

> **¿Preparas un examen de Microsoft?** Lo que cierra cada puerta lo preguntan en el DP-700, y casi todo también en el DP-600.

### 16. Cinco errores fáciles de evitar

<!-- video 4 18:46 -->

*Solo para leer*

| El error | Cómo se evita |
|---|---|
| Dar la llave de Viewer para que vean el informe | [Comparte solo el informe](#5-comparte-el-informe). Con Viewer leen también tus tablas |
| Creer que esconder una columna la protege | Fuera de gold, o [cerrada en su rol](#12-cierra-una-columna) |
| Probar solo con tu cuenta | [Que lo abra otra persona](#11-compruébalo-con-otra-persona). Tú lo ves todo, y no te enteras |
| Dejar a alguien sin rol | Quien lo ve todo también lleva el suyo, como la gestoría |
| Dar los permisos persona a persona | [Un grupo de seguridad](#3-quién-llama-y-hasta-dónde-pasa). El día que alguien se va, nadie se acuerda de quitárselos |

### 17. Deshazlo, en su orden

<!-- video 4 19:04 -->

*Solo si quieres dejar de compartirlo*

Para seguir con la guía no hace falta. Pero si un día lo quitas, el orden importa: los roles, los últimos. Si los quitas con la tarjeta puesta, quien aún tenga el informe lo ve todo.

#### 1. Primero, la tarjeta

*Estás en: Fabric*

Vuelves a dejar el modelo como estaba antes del paso 10:

1. En tu área, pulsa los tres puntos del modelo, `ventas_cafe_model`, y **Settings** (Configuración).
2. Abre **Gateway and cloud connections** (Conexiones de puerta de enlace y nube). En **Maps to** (Asignación), elige la opción que había antes: la apuntaste.
3. Pulsa **Apply** (Aplicar).
4. Vuelve a tu área. En los tres puntos del modelo, pulsa **Refresh now** (Actualizar ahora).

**Qué comprobar:** en **Maps to** (Asignación) ya no sale tu conexión. Tú abres el informe, y sigues viendo los datos. Los demás ya no deberían verlos.

> **¿No apuntaste lo que había?** Lo que viene de serie es el inicio de sesión único. En ese menú se llama «Valor predeterminado: inicio de sesión único (Entra ID)». En inglés, single sign-on.

> **¿Vuelve a salir el aviso amarillo del modelo?** Es por los roles. Se va cuando los quites, en el punto 3.

#### 2. Luego, deja de compartir el informe

*Estás en: Fabric*

1. En tu área, pulsa los tres puntos del informe, `ventas_cafe_report`, y **Manage permissions** (Administrar permisos).
2. Abre **Links** (Vínculos), y borra los enlaces.
3. Abre **Direct access** (Acceso directo). Busca a cada persona o a cada grupo, y en sus tres puntos, pulsa **Remove access** (Quitar acceso). A ti no te quites.
4. ¿Te pregunta por el contenido relacionado? Quítaselo también: es el modelo.

**Qué comprobar:** en **Links** (Vínculos) no queda ninguno. Y en **Direct access** (Acceso directo) salís solo quienes tenéis una llave del área. ¿Le hiciste otro informe a la barra? Haz lo mismo con ese.

#### 3. Y solo entonces, los roles

*Estás en: VS Code · el chat de Claude*

> **Tú:** Quita los roles
>
> **Claude:** Sin roles, quien pueda abrir el informe, y vea sus datos, ve todas las filas. Por eso importa el orden: primero, la tarjeta. Luego, dejar de compartir el informe. Y solo entonces, los roles. ¿Has hecho ya los dos primeros?
>
> **Tú:** Sí, los dos.
>
> **Claude:** Hecho. El modelo ya no tiene roles. Quien pueda abrir el informe, y vea sus datos, ve todas las filas.

**Qué comprobar:** en Fabric, en los tres puntos del modelo, abre **Security** (Seguridad). No sale ningún rol.

#### 4. ¿Y el café? Bórralo solo si has terminado

*Estás en: VS Code · el chat de Claude*

¿Vas a hacer la [etapa 7](#7-orden-y-confianza)? No borres el café todavía: allí sigues con él.

¿Ya has terminado, y era solo una prueba? Escribe: «bórralo todo». La guía le pide a Claude que te enseñe la lista de lo que creó, y que espere a tu sí: léela antes de contestar. Lo que no creó él, no lo toca. Por eso se quedan la tarjeta del área y la conexión: las hiciste tú.

**Cuidado:** [lo de dentro también se va](#cámbialo-o-bórralo), y no cuentes con recuperarlo. Saca antes lo que sea tuyo. ¿Y le hiciste otro informe a la barra, con el mismo modelo? Se va también: Fabric borra los informes con su modelo, y no vuelven. La guía le pide a Claude que te diga antes cómo se llaman.

**Qué comprobar:** si lo has borrado, en tu área ya no están las piezas de la lista. El área sigue ahí.

> **¿Quieres quitar también la conexión?** En Fabric, arriba a la derecha, pulsa el engranaje, y **Manage connections and gateways** (Administrar conexiones y puertas de enlace). Marca `ventas_cafe_tarjeta`, y pulsa **Remove** (Eliminar). ¿Y la tarjeta? Se borra en **Workspace settings** (Configuración del área de trabajo), en **Workspace identity** (Identidad del área de trabajo). Se va en el momento, sin preguntarte, y no se recupera.

### 18. La chuleta de los permisos

<!-- video 4 19:04 -->

*Solo para leer*

Para todo vale el mismo comando, `/fabric-starter:data-rules`. ¿No te acuerdas de él? Díselo con tus palabras: también te entiende.

| Quieres… | Díselo así |
|---|---|
| Saber quién puede ver qué | «¿Quién puede ver qué?» |
| Que cada persona vea su parte | «La cocina, solo la comida. La barra, solo la bebida. La gestoría, todo» |
| Cerrar una columna | «Que la barra no vea las ventas» |
| Volver a abrirla | «Que la barra vea las ventas otra vez» |
| Los cinco pasos en Fabric | «Dame los enlaces para compartirlo» |
| Quitar los roles | «Quita los roles». Antes, los dos primeros pasos del [17](#17-deshazlo-en-su-orden) |

Quédate con tres cosas:

1. Hay cuatro puertas, y cada una se cierra aparte.
2. ¿Alguien no ve datos? Mira su rol, y la tarjeta del modelo.
3. Probar con tu cuenta no vale: pídeselo a otra persona.

Ya sabes quién ve qué. ¿Y si alguien busca tu informe, y no sabe cuál es el bueno, de dónde sale el número, ni a quién preguntar? Sigue con la [etapa 7](#7-orden-y-confianza), con el mismo café.

## 7. Orden y confianza

Buscas ventas en Fabric, y salen tres informes: Ventas, Ventas (2) y Ventas final. Los tres son del café, y dan dos totales distintos. ¿Cuál es el bueno? ¿De dónde sale? ¿Y a quién le preguntas? Al acabar esta etapa, tu informe lo dice él solo, y nadie tiene que adivinarlo.

Dices qué es cada pieza → Marcas la buena → Cualquiera la encuentra

**Probado en Fabric,** menos la etiqueta (paso 8) y la pieza de quien ya no está (19). ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas el café montado, el de la [etapa 2](#2-tu-primer-proyecto). ¿Tu informe dice 19.004,1? Perfecto. ¿Dice 18.751,9? Es el total del primer día, y también vale. Un recordatorio: el lakehouse guarda tus tablas, y la última, gold, ya viene sumada. El modelo tiene los totales, y el informe los enseña. Y el pipeline lo repite todo, con un botón. A cada uno lo llamo pieza. Fabric los llama elementos.

Hoy te basta con un comando, `/fabric-starter:data-rules`. Lo demás lo haces tú, en la web de Fabric. ¿Escribes `/` en el chat, y ese comando no sale? Tu guía es antigua: [actualízala](#1-actualiza-la-guía-y-abre-un-chat-nuevo).

Son seis preguntas. ¿Es tu primera vez? Ve en orden: lo que pones en los pasos 3, 4 y 6 es lo que buscas después, en el 9. ¿Ya lo tienes puesto? Ve a la pregunta que quieras:

| Tu pregunta | Dónde se contesta |
|---|---|
| ¿Cuál es el bueno? | [Pasos 2 a 6](#2-un-nombre-que-se-entienda) |
| ¿Se puede mandar fuera? | [Pasos 7 y 8](#7-un-cartel-no-un-candado) |
| ¿Dónde está? | [Pasos 9 a 11](#9-búscalo-en-el-catálogo) |
| ¿A quién rompo si cambio esto? | [Pasos 12 y 13](#12-sigue-el-dibujo-el-linaje) |
| ¿Quién lo ha tocado? | [Pasos 14 a 16](#14-tu-pregunta-y-dónde-se-mira) |
| ¿Puedo borrar lo que sobra? | [Pasos 17 a 20](#17-lo-que-vuelve-y-lo-que-no) |

> **¿Quieres hacer solo lo imprescindible?** Son cinco cosas, y no hay que pedirle nada a nadie. Están juntas en [la rutina](#21-la-rutina-en-cinco-pasos).

### 1. Qué depende de ti, y qué no

<!-- video 5 1:16 -->

*Solo para leer*

En Fabric, no todo depende de ti. Si un botón no te sale, lo normal es que lo lleve otra persona, o que se pague aparte. No es que lo estés haciendo mal. Hay tres clases de cosas:

| Quién | Por ejemplo |
|---|---|
| **Lo pones tú.** Hoy, y sin pagar nada más | Casi todo lo de esta etapa: los nombres, las descripciones, el contacto, la papelera y el sello, la marca que dice cuál es el bueno |
| **Se lo pides a un administrador** | Lo que vale para toda la empresa: otros dos sellos, y las etiquetas, que dicen lo delicada que es cada pieza |
| **Se paga aparte** | La licencia para poner esas etiquetas, y los registros, que apuntan quién hace qué |

Administradores hay tres, y cada uno lleva una cosa:

- **El del área de trabajo.** Lleva la carpeta de tu proyecto. Si creaste tú el área, eres tú.
- **El de la capacidad.** Lleva la potencia de Fabric. Es quien la compró, o quien empezó la prueba gratuita.
- **El de Fabric.** Lo lleva para toda la organización. Aquí, cuando diga «un administrador», casi siempre es este.

¿La organización es tuya? Entonces, lo de la segunda fila también lo pones tú.

Los pasos que no son para todo el mundo lo dicen debajo del título: empiezan por «Solo si». ¿No es tu caso? Sáltatelos. Y la lista entera, con quién pone cada cosa, está en [la chuleta](#23-la-chuleta).

### 2. Un nombre que se entienda

<!-- video 5 1:50 -->

<!-- group ¿Cuál es el bueno? -->

*Solo para leer*

El bueno se distingue por cuatro cosas: su nombre, su descripción, su contacto y su sello. El nombre es lo primero que se lee. Mira los tres informes del principio:

| El nombre | Lo que le falta |
|---|---|
| Ventas | No dice de qué ventas |
| Ventas (2) | No dice en qué cambia |
| Ventas final | Deja de ser verdad en cuanto alguien hace otro |

En tu Fabric solo está el primero, y con un nombre mejor, el que le puso la guía: `ventas_cafe_report`. Dice de qué proyecto es, `ventas_cafe`, y qué pieza es, `report`. Es como un táper con el nombre en la tapa: sabes lo que hay sin abrirlo.

Los otros dos son un ejemplo, y no los vas a encontrar en tu área. Los hizo alguien a mano. Cuando hagas algo a mano, ponle un nombre así desde el primer día. Por ejemplo, `ventas_cafe_prueba_colores`.

**Cuidado:** no cambies los nombres que puso la guía. Los usa para encontrar sus piezas. ¿Has cambiado uno? Claude se para, y te dice qué nombre tenía: devuélveselo en Fabric.

### 3. Ponle una descripción a cada pieza

<!-- video 5 2:26 -->

*Estás en: VS Code · el chat de Claude*

Debajo del nombre va la descripción: una o dos frases que se leen sin abrir la pieza. El buscador de Fabric también mira ahí. Una buena contesta a tres cosas:

| Lo que tiene que decir | En tu informe |
|---|---|
| Qué es | Ventas del café, por día y por producto |
| De dónde sale | Sale de la tabla gold |
| Cada cuánto cambia | Se carga cada noche |

La de Ventas final está vacía. Por eso nadie sabe por qué da otro total.

No hace falta que las escribas tú. ¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pega esto en el chat. Si Claude no te pregunta con qué proyecto, díselo tú: «con Ventas café».

```
/fabric-starter:data-rules Ponle una descripción a cada pieza
```

Claude escribe una para cada pieza, y otra para cada total, y te las enseña. Las tuyas serán parecidas a estas:

| Pieza | Descripción |
|---|---|
| `ventas_cafe_data` | Las tablas del café, por capas: bronze, silver y gold. |
| `ventas_cafe_1_bronze` | Trae los ficheros de ventas y de productos tal como llegan. Solo los nuevos. |
| `ventas_cafe_2_silver` | Limpia las ventas y los productos: sin repetidos, y cada columna con su tipo. |
| `ventas_cafe_3_gold` | Junta las ventas con sus productos, y calcula los totales de cada día. |
| `ventas_cafe_pipeline` | La carga entera, en orden: bronze, silver, gold y el modelo. |
| `ventas_cafe_model` | Los totales del café para los informes: ventas, unidades y líneas de venta. |
| `ventas_cafe_report` | Ventas del café, por día y por producto. |
| Ventas, el total | Lo vendido |
| Unidades, el total | Cuántas unidades se han vendido. |
| Líneas de venta, el total | Cuántas líneas hay en los tiques. |
| `ventas_resumen`, la tabla | Una fila por cada día y producto, con sus totales. |

¿Te salen más? Es normal: también llevan la suya las cuatro columnas de la tabla, y las piezas de las etapas 4 y 5.

Léelas. Claude sabe cómo está montado tu proyecto. Lo que solo sabes tú, díselo: por ejemplo, que las ventas van sin IVA.

Mira también la de tu informe. ¿Dice de dónde sale, y cada cuánto cambia? Si no, pídelo ahora, antes de decir que sí: «en el informe, añade de dónde sale y cada cuánto se carga». ¿Claude te pregunta cada cuánto? Contéstale «cada noche», si le pusiste un [horario](#10-ponle-un-horario), o «cuando yo lanzo la carga», si no.

> **Claude:** He escrito una para cada pieza, y otra para cada total. Léelas: todavía no ha cambiado nada. ¿Están bien?
>
> **Tú:** En Ventas, añade: sin IVA
>
> **Claude:** Cambiada: «Lo vendido, sin IVA». ¿Las pongo?
>
> **Tú:** Sí
>
> **Claude:** Puestas. Ya salen en el catálogo y en el modelo.

Tarda un par de minutos: vuelve a subir el modelo, y comprueba que los totales siguen iguales.

**Cuidado:** en una descripción no pongas nombres de personas, ni nada delicado. La puede leer gente que no puede abrir los datos.

**Qué comprobar:** pregúntale en el mismo chat «¿qué piezas no tienen descripción?». Tiene que contestar que no falta ninguna. En Fabric las lees en el [paso 9](#9-búscalo-en-el-catálogo).

> **¿Repartiste el informe en la etapa 6?** Claude ha vuelto a subir el modelo: mira en Fabric que cada persona siga en su rol. En tu área, pulsa los tres puntos de `ventas_cafe_model`, y **Security** (Seguridad). Al lado de cada rol, entre paréntesis, sale cuánta gente hay dentro. ¿Falta alguien? [Ponlo otra vez](#3-pon-a-cada-persona-en-su-rol).

### 4. Pon a quién preguntar

<!-- video 5 3:41 -->

*Estás en: Fabric*

Si alguien tiene una duda, ¿a quién le escribe? Eso es el **contacto**, y lo pones tú. Primero, en el informe:

1. Abre [app.fabric.microsoft.com](https://app.fabric.microsoft.com). A la izquierda, pulsa **Workspaces** (Áreas de trabajo), y entra en la tuya, `Pruebas`.
2. En la lista, pon el ratón encima de `ventas_cafe_report`. Pulsa sus tres puntos, **More options (...)**, y elige **Settings** (Configuración).
3. Busca **Contact** (Contacto), y escribe a quién hay que preguntar. Pon solo uno: una persona o, mejor, un grupo, por si alguien se va.
4. Pulsa **Save** (Guardar).

En el modelo no lo busques: el contacto es cosa de los informes.

**Qué comprobar:** abre el informe. Arriba, dentro de Fabric, a la derecha de las pestañas, hay una flecha pequeña: púlsala. Ahí sale el contacto. Si lo pulsas, se abre un correo para escribirle.

Ahora, el área de trabajo, que tiene su propia lista. Solo la cambia un Admin del área. Si la creaste tú, lo eres:

1. A la izquierda, pulsa otra vez **Workspaces** (Áreas de trabajo). Al lado de `Pruebas`, pulsa los tres puntos, y **Workspace settings** (Configuración del área de trabajo). También vale la rueda de arriba, dentro del área.
2. Entra en **General**, y baja hasta «Notificaciones». Ahí está **Contact list** (Contactos del área de trabajo). Si creaste tú el área, con los botones, ya estás en ella. Añade a quien tenga que enterarse de los cambios, y guarda.

A esa lista llegan los avisos del [paso 13](#13-antes-de-cambiar-algo-mira-el-impacto).

> **¿El contacto es lo mismo que el dueño?** No. El dueño, **Owner** (Propietario), es quien creó la pieza. A veces es otra persona, y a veces ya no está. Si nadie pone un contacto, sale quien creó el informe.

### 5. Los tres sellos

<!-- video 5 4:10 -->

*Solo para leer*

Falta el sello, una marca que dice: este es el bueno. Fabric lo llama **Endorsement** (Aprobación). Y hay tres:

- **Promocionada.** Lo pones tú, para recomendar algo tuyo. En inglés, Promoted. *Como el tendero que te dice: llévate este.*
- **Certificado.** Solo lo ponen las personas que elige el administrador. En inglés, Certified. *Como el sello del inspector.*
- **Datos maestros.** Dice cuál manda, si hay varios. También depende del administrador. En inglés, Master data. *Como el libro oficial de precios: si hay dos precios, manda el del libro.*

| Sello | Qué hace falta para ponerlo | Dónde se pone |
|---|---|---|
| Promocionada | Poder editar la pieza. Nada más | En casi todo lo que puedas editar |
| Certificado | Que el administrador lo encienda y te elija a ti, y poder editar la pieza | En casi todo lo que puedas editar |
| Datos maestros | Lo mismo que para Certificado | En lo que tiene datos, como un modelo o un lakehouse. En un informe, no |

**Cuidado:** ninguno comprueba los números, ni da permiso para entrar. El sello vale lo que vale quien lo pone.

### 6. Pon el sello

<!-- video 5 4:43 -->

*Estás en: Fabric*

Antes, una comprobación: que el informe diga lo mismo que tu tabla gold. Abre el informe, y mira el total de arriba. Después, vuelve a VS Code, y pregúntale a Claude en el chat: «¿cuánto suma mi tabla gold?». Si te pregunta con qué proyecto, dile «con Ventas café». En el mío, 19.004,1 en los dos sitios. ¿Coinciden? Vuelve a Fabric, y pon el sello. ¿No coinciden? Todavía no lo pongas: pregúntale a Claude por qué.

![El sello del modelo, en cinco pasos. Uno: los tres puntos del modelo, y Configuración. Dos: Aprobación y detección. Tres: Promocionada, que la puedes poner tú. Certificado y Datos maestros dependen de un administrador. Cuatro: la casilla Active la visibilidad se marca sola: quítala. Cinco: Aplicar. Después, lo mismo en el informe.](../images/badge-es.svg)

1. Entra en tu área de trabajo. Pulsa los tres puntos del modelo, `ventas_cafe_model`, y elige **Settings** (Configuración).
2. Busca **Endorsement and discovery** (Aprobación y detección), y ábrelo.
3. Elige **Promoted** (Promocionada).
4. Se marca sola una casilla, **Make discoverable** (Active la visibilidad). Quítale la marca.
5. Pulsa **Apply** (Aplicar).
6. Ahora, el informe, `ventas_cafe_report`. En su **Settings** (Configuración), busca **Endorsement** (Aprobación), y elige **Promoted** (Promocionada). Aquí se marca sola otra casilla, **Feature on Home** (Destacar en la página principal): quítala también. Y pulsa **Save** (Guardar).

**Qué comprobar:** en la lista de tu área, los dos llevan su sello, en la columna **Endorsement** (Aprobación).

Esto no lo hace Claude. El sello lo pones tú, porque eres tú quien da la cara. Y se queda: aunque Claude suba otra vez el informe o el modelo, siguen ahí el sello y el contacto.

> **¿Te sale Try free (Probar gratis)?** Tu cuenta es gratuita, y hace falta la prueba de Power BI. Está contada en la [etapa 1](#2-crea-tu-área-de-trabajo).

> **¿Certified (Certificado) te sale en gris?** Es que no tienes autorización. Al lado hay un enlace, **How do I get content certified**, para saber cómo pedirla. Si no te dice nada, pregunta al administrador. Para el café, con Promocionada te basta.

> **¿Por qué quitar esas dos marcas?** Con la primera, el modelo lo encuentra toda tu empresa, también quien no tiene permiso. Con la segunda, el informe sale en la página de inicio de quien puede verlo. Para el café no hacen falta. ¿No te salen? Mejor: no hay nada que quitar.

Primera pregunta, contestada: el bueno es el que lleva el sello.

### 7. Un cartel, no un candado

<!-- video 5 5:40 -->

<!-- group ¿Se puede mandar fuera? -->

*Solo para leer*

La gestoría te pide las ventas en un Excel. ¿Se lo puedes mandar, o es algo de puertas adentro? Lo dice su etiqueta, si la tiene:

- **Etiqueta de confidencialidad.** Dice lo delicada que es una pieza: pública, general, confidencial. En inglés, sensitivity label. *Como escribir «Privado» en la tapa de una carpeta: avisa a quien la coge, pero la carpeta se abre igual.*

Dentro de Fabric, por sí sola, no le quita la entrada a nadie. De eso se encargan los permisos, los de la [etapa 6](#6-quién-ve-qué). Es un cartel, no un candado.

Donde sí se nota es al salir: la etiqueta se va con el fichero. Y si lleva cifrado, que es como ir escrito en clave, solo lo abre quien tenga permiso. ¿La gestoría no lo tiene? No podrá abrirlo.

| Lo que sacas de Fabric | ¿Se va con su etiqueta? |
|---|---|
| Un Excel, con los datos de un gráfico | ✓ Sí |
| Un PDF | ✓ Sí |
| El fichero de Power BI Desktop (`.pbix`) | ✓ Sí |
| Un PowerPoint, si lo exportas como imagen | ✓ Sí |
| Un CSV o un TXT | ✗ No. Sale sin etiqueta ni cifrado, y lo abre cualquiera |

¿Tu empresa no usa etiquetas? Escríbelo en la descripción. Pídeselo a Claude, como en el [paso 3](#3-ponle-una-descripción-a-cada-pieza): «en el informe, añade: se puede mandar a la gestoría», o «solo para dentro».

Segunda pregunta, contestada: antes de mandar nada, mira la etiqueta. Si no hay, la descripción. Y si no pone nada, pregunta al contacto.

### 8. Pon la etiqueta

<!-- video 5 6:40 -->

*Solo si tu empresa usa etiquetas de confidencialidad*

*Estás en: Fabric*

Antes de buscar el botón, mira si tienes las cuatro cosas que hacen falta. Casi ninguna depende de ti:

| Qué hace falta | Quién lo pone |
|---|---|
| Una licencia de Purview, la herramienta de Microsoft que protege los datos de una empresa | Tu empresa. Se paga aparte. Algunos planes de Microsoft 365 ya la traen |
| Las etiquetas, creadas y publicadas para ti | Alguien de seguridad |
| Un ajuste encendido: **Allow users to apply sensitivity labels for content** | El administrador de Fabric |
| Power BI Pro o Premium por usuario, y permiso para editar la pieza | Tú |

¿No te sale, o te sale en gris? Es normal: falta alguna de las cuatro. Pregunta a informática: «¿usamos etiquetas de confidencialidad en Fabric, y las puedo poner yo?». Y sigue con la guía: para lo demás no las necesitas.

¿Las tienes todas? Empieza por el modelo:

1. En tu área de trabajo, pulsa los tres puntos de `ventas_cafe_model`, y elige **Settings** (Configuración).
2. Busca el apartado de confidencialidad, y elige la etiqueta. Si hay un botón para guardar, púlsalo.
3. Haz lo mismo con el informe. También se puede con el informe abierto: pulsa la etiqueta que sale arriba, en la cabecera.

Cada informe nuevo que hagas con ese modelo nace con su misma etiqueta. Los que ya tenías, míralos uno a uno.

**Qué comprobar:** abre el informe. Su etiqueta sale arriba, en la cabecera.

¿Tu empresa le pone una a todo lo nuevo? En mi prueba, lo que creó Claude salió con ella. Mira si en la tuya también.

> **¿La pieza ya tenía otra etiqueta?** Pregunta antes de cambiarla. Algunas empresas le añaden un candado a la etiqueta, y alguien se puede quedar fuera.

### 9. Búscalo en el catálogo

<!-- video 5 7:51 -->

<!-- group ¿Dónde está? -->

*Estás en: Fabric*

Quien lleva la cocina quiere ver el informe, y no sabe en qué área está. OneLake es el disco de Fabric, donde están los datos. Y tiene un catálogo:

- **Catálogo de OneLake.** Te dice qué hay, y dónde. En inglés, OneLake catalog. *Como el de una biblioteca: una ficha por cada libro.*

Búscalo tú:

1. En la barra de la izquierda, pulsa **OneLake**. Se abre **OneLake catalog** (Catálogo de OneLake), en la pestaña **Explore** (Explorar).
2. La lista empieza solo con los datos. Encima está el filtro del tipo de pieza: ábrelo, entra en el grupo **Insight types** (Conclusiones), y marca **Report** (Informe). Ahora salen solo los informes.
3. En la caja de buscar del catálogo, escribe `ventas`. Hazlo después del filtro: al cambiar de grupo, la caja se vacía.
4. Mira al lado de cada nombre: ahí salen su área, en **Location** (Ubicación), y su sello, en **Endorsement** (Aprobación). El dueño, **Owner** (Propietario), sale vacío: en los informes es normal.
5. Pulsa `ventas_cafe_report`. Se abre su ficha, y en **Contact** (Contacto) ves a quién preguntar.
6. ¿Y la descripción? La ficha de un informe no la enseña. Para eso está el buscador de arriba del todo: a la derecha, pulsa la lupa, **Search** (Buscar). En algunas pantallas es una caja, en el centro.
7. Escribe `ventas_cafe_report`, y pulsa **Intro**. Sale una lista, y debajo de cada nombre están su área, su descripción y su sello.

**Qué comprobar:** la ficha tiene el contacto del paso 4, y el sello del paso 6. Y el buscador de arriba enseña la descripción del paso 3. ¿La acabas de poner, y no sale? Espera un par de minutos, y busca otra vez.

Ese buscador está en todas las páginas de Fabric, y mira en los nombres y en las descripciones. Por eso importa escribirlas bien. La caja del catálogo solo mira en los nombres.

Haz lo mismo antes de crear un informe nuevo. Si ya hay uno, te ahorras un «Ventas (2)». ¿Quieres ver solo lo que lleva sello? En el catálogo, a la izquierda, pulsa **Endorsed items** (Elementos aprobados).

> **¿No te sale el informe?** Mira otra vez el filtro: tiene que estar en los informes. Y a la izquierda, elige **All workspaces** (Todas las áreas de trabajo). ¿Sigue sin salir? Puede que no tengas permiso: el catálogo no da llaves.

> **¿Y el modelo?** Está en el otro grupo, el de los datos, que es como empieza la lista. Su ficha sí enseña la descripción, y también su dueño y sus tablas.

> **¿Y los datos que no paran de llegar?** Tienen su propia lista, el centro de tiempo real (en inglés, Real-Time hub). Está en la barra de la izquierda, en **Real-Time**. En el café, solo verás algo tuyo si montaste las ventas en directo con un Eventstream, en la [etapa 5](#3-los-tres-caminos). Si no, no saldrá nada, y está bien. Qué más hay en esa página está en la [etapa 17](#9-el-centro-de-tiempo-real).

### 10. Mira qué te falta

<!-- video 5 8:36 -->

*Estás en: Fabric*

El catálogo tiene otra pestaña que repasa lo tuyo: te dice qué falta, y cómo se arregla. Es como el repaso de la bibliotecaria: qué libros no tienen ficha.

Al abrirla, crea un informe y un modelo en tu área personal, **My workspace** (Mi área de trabajo). Los usa la propia pestaña: déjalos como están.

1. A la izquierda, pulsa **OneLake**, y después la pestaña **Govern** (Administrar). La primera vez tarda un poco, y sale una ventana que te la presenta: ciérrala.
2. ¿Llevas tú Fabric en tu empresa? Elige **My data estate** (Mi patrimonio de datos): es lo tuyo. Si no lo llevas, no tienes que elegir nada.
3. Busca **Recommended actions** (Acciones recomendadas). Cada tarjeta es algo que falta, como una descripción o un sello.
4. Pulsa una tarjeta. Se abre una página que te dice por qué importa, cómo se arregla y qué piezas son.

**Qué comprobar:** ninguna pieza del café sale sin descripción. ¿Sale alguna que ya has arreglado? Pulsa **Refresh** (Actualizar), al lado de donde pone cuándo se actualizaron los datos.

> **¿No te sale Govern (Administrar)?** Llega por regiones: puede que a la tuya, todavía no. No la necesitas para seguir.

> **¿Y la tercera pestaña?** Es **Secure** (Seguro). Enseña quién tiene llave de tus áreas: es la [etapa 6](#6-quién-ve-qué), en una pantalla.

### 11. Cuatro maneras de ordenar

<!-- video 5 9:18 -->

*Solo para leer*

Con tres informes te arreglas. Con trescientos, hay que ordenar. Y hay cuatro maneras:

| Manera | Para qué | Quién |
|---|---|---|
| Carpetas | Ordenar tu área por dentro. Van muy bien para lo que haces a mano | Tú |
| Flujo de tareas | Un dibujo con los pasos de tu proyecto. Lo haces tú: sus flechas no son los datos | Tú |
| Dominios | Juntar áreas enteras. Son como las plantas de unos grandes almacenes | Los crea un administrador |
| Tags | Palabras para filtrar, como cocina o ventas | Un administrador hace la lista, y tú eliges cuáles pones |

Ninguna esconde nada: son orden, no permisos. Y no confundas un tag con la etiqueta de confidencialidad, aunque Fabric llame «etiquetas» a los dos.

> **¿Cómo se hace una carpeta?** En los tres puntos de la pieza que quieres guardar, pulsa **Move to** (Mover a). Ahí, pulsa **New folder** (Nueva carpeta), ponle un nombre y créala. Entra en ella, y pulsa **Move here** (Mover aquí). También vale con las piezas de la guía: Claude las sigue encontrando.

> **¿Cómo se hace un flujo de tareas?** Está en tu área, encima de la lista. Elige uno ya hecho, **Select a predesigned task flow**, o empieza el tuyo con **Add a task**. ¿Te estorba? Las flechas de al lado lo esconden.

> **¿Cómo se pone un tag?** En los tres puntos de la pieza, **Settings** (Configuración), **Tags** (Etiquetas) y **Select tags to apply** (Seleccionar etiquetas para aplicar). ¿No hay ninguno para elegir? El administrador todavía no ha hecho la lista.

Tercera pregunta, contestada: está en el catálogo, si alguien lo dejó bien escrito.

### 12. Sigue el dibujo: el linaje

<!-- video 5 10:08 -->

<!-- group ¿A quién rompo si cambio esto? -->

*Estás en: Fabric*

Queda un misterio. ¿Por qué Ventas final da otro total? Para eso está el linaje:

- **Linaje.** Un dibujo que une cada pieza con la que le da los datos. En inglés, Lineage. *Como seguir un plato hacia atrás, hasta saber de dónde viene cada ingrediente.*

No hay que encender nada:

1. Entra en tu área de trabajo.
2. Pulsa los tres puntos de cualquier pieza, y **View workspace lineage** (Ver linaje del área de trabajo).
3. Busca la tarjeta de `ventas_cafe_report`, y sigue las líneas hacia atrás.
4. ¿Hay muchas tarjetas? Pulsa la flecha de abajo a la derecha de la del informe. Se ilumina su camino, y lo demás se apaga.

**Qué comprobar:** el informe sale del modelo, `ventas_cafe_model`. Y el modelo, de tu lakehouse, `ventas_cafe_data`.

Con los tres informes del principio, así se resuelve el misterio:

| Informe | De dónde sale | Su total |
|---|---|---|
| El bueno, `ventas_cafe_report` | Del modelo de la guía, que lee tu lakehouse | 19.004,1 |
| Ventas (2) | Del mismo modelo. Es una copia, y nada más | 19.004,1 |
| Ventas final | De otro modelo, que lee un Excel que guardó alguien | 18.751,9 |

Ese total es el del primer día: nadie ha vuelto a tocar ese Excel. No está mal sumado: está viejo. Y se llamaba final. ¿El tuyo da también 18.751,9? Está bien: es que solo tienes el primer día.

### 13. Antes de cambiar algo, mira el impacto

<!-- video 5 10:55 -->

*Estás en: Fabric*

Ahora, hacia delante. En la tabla gold, quieres que la columna categoría pase a llamarse tipo. ¿A quién le afecta?

- **Análisis de impacto.** La lista de lo que cuelga de una pieza. En inglés, Impact analysis. *Como preguntar qué platos llevan un ingrediente, antes de cambiarlo.*

Mirar no cambia nada. Pruébalo con el café:

1. En el linaje, busca la tarjeta de tu lakehouse, `ventas_cafe_data`.
2. En ella, pulsa el icono del impacto, «Mostrar impacto en las áreas de trabajo».
3. Elige **All downstream items** (Todos los elementos descendientes). La otra pestaña, **Child items** (Elementos secundarios), solo enseña lo primero que cuelga.

**Qué comprobar:** salen el modelo, `ventas_cafe_model`, y su informe, `ventas_cafe_report`. Eso es lo que habría que revisar. Sale también el punto de conexión de SQL: es otra puerta para leer tus tablas, y viene sola con el lakehouse.

Desde ahí mismo se puede avisar por correo, con **Notify contacts** (Notificar contactos). Escribes el mensaje, y pulsas **Send** (Enviar).

**Cuidado:** es un correo de verdad. Llega con tu nombre a las listas de contactos de todas las áreas que salen, las del [paso 4](#4-pon-a-quién-preguntar). Para probar, no lo mandes.

El dibujo ayuda mucho, pero no lo sabe todo:

- **No dice qué columna.** Va por piezas: te dice que el modelo usa tu lakehouse, y nada más.
- **El linaje no enseña quién usa lo tuyo en otras áreas.** Eso solo sale en el análisis de impacto. Al revés, sí: si una pieza tuya lee de otra área, la ves en el dibujo, con el nombre de esa área en su tarjeta.
- **Lo que no puedes ver sale sin nombre.** Pone **Limited access** (acceso limitado). Algo depende de lo tuyo, y toca preguntar.
- **Fabric no te avisa.** No cuentes con ello cuando cambies una tabla: míralo tú antes.

Mi consejo: añade columnas nuevas, y deja las que hay.

Cuarta pregunta, contestada: a quien salga en el impacto. Avísale antes.

### 14. Tu pregunta, y dónde se mira

<!-- video 5 12:20 -->

<!-- group ¿Quién lo ha tocado? -->

*Solo para leer*

¿Ha fallado la carga? ¿Quién abre tu informe? ¿Quién ha compartido Ventas final? Se puede saber, pero cada cosa se mira en un sitio. Busca tu pregunta:

| Tu pregunta | Dónde se mira | Quién lo mira |
|---|---|---|
| ¿Ha fallado algo? ¿Cuánto tardó? | En **Monitor** (Supervisión), el [paso 15](#15-mira-si-ha-ido-bien-monitor) | Tú |
| ¿Quién abre mi informe? | En sus métricas de uso: son el punto 1 del [paso 18](#18-retira-un-informe-y-después-bórralo), y valen para cualquier informe. Guardan 30 días | Tú, con Power BI Pro |
| ¿Quién ha cambiado un cuaderno? | En su **History** (Historial), dentro del propio cuaderno | Tú |
| ¿Qué línea ha cambiado? | En Git, la [etapa 8](#8-tus-versiones-con-git) | Tú |
| ¿Quién ha leído los datos? | En los diagnósticos de OneLake | Tú, si ya estaban encendidos |
| ¿Qué se ha preguntado por SQL? | En la auditoría de SQL | Tú, si ya estaba encendida |
| ¿Por qué va lento, y desde cuándo? | En la supervisión del área. Guarda 30 días | Tú, si ya estaba encendida |
| ¿Quién ha compartido o borrado un informe? | En la auditoría de Purview, la herramienta de Microsoft que protege los datos de una empresa. Guarda 180 días | Se lo preguntas a quien la lleva |
| ¿Quién gasta la capacidad? | En **Fabric Capacity Metrics**. Guarda 14 días | Se lo preguntas a quien lleva la capacidad |

Las tres que dicen «si ya estaba» vienen apagadas. Se encienden en el [paso 16](#16-las-cámaras-vienen-apagadas).

Cuando tengas que preguntar, da tres datos: el día, la hora y el nombre de la pieza. Sin ellos, no lo encuentran.

> **¿Empezaste tú la prueba gratuita?** Entonces, la capacidad la llevas tú, y la última fila también es tuya.

### 15. Mira si ha ido bien: Monitor

<!-- video 5 12:52 -->

*Estás en: Fabric*

Empieza siempre por aquí. No hay que encender nada, y no se paga aparte.

1. En la barra de la izquierda, pulsa **Monitor** (Supervisión). Sale una lista con lo que se ha ejecutado, como el pipeline de anoche.
2. Busca `ventas_cafe_pipeline`, y mira cómo acabó. **Succeeded** (Correcto) es que ha ido bien, y **Failed** (Erróneo), que ha fallado.
3. ¿Ha fallado? Pulsa su nombre. Dentro salen sus pasos, y el motivo.

**Qué comprobar:** sale `ventas_cafe_pipeline`, y pone **Succeeded** (Correcto).

> **¿Tu página es la nueva, o la de siempre?** En la de siempre, cada línea es una carga, con su hora. Para ver lo que tardó, marca esa columna en **Column options** (Opciones de columna). La nueva está en vista previa, es decir, todavía a prueba, y se llama **Job runs** (Ejecuciones de trabajos). Ahí cada línea es una pieza: cómo acabó la última vez, y cuánto tarda de media. Las demás veces, y el motivo si falló, están dentro, en **Run history** (Historial de ejecución). Se entra con **Try it now** (Probar ahora), y se sale con **Back to legacy Monitor hub** (Volver al centro de supervisión heredado).

> **¿No ves la que buscas?** La página nueva empieza por las últimas 24 horas: cámbialo en **Time** (Hora). En la de siempre, mira **Filter** (Filtro). Y ninguna se pone al día sola: pulsa **Refresh** o **Reload** (Actualizar).

> **¿Y sin salir de tu área?** En su lista, la columna **Next refresh** (Próxima actualización) dice cuándo le toca a tu pipeline. Si falla la carga del modelo, sale un aviso rojo al lado de su fecha. ¿Ha fallado el pipeline al lanzarlo tú desde dentro? Abajo, en **Output** (Salida), pulsa el icono que hay al lado de **Failed** (Error): ahí está el motivo.

También se lo puedes preguntar a Claude, en el chat: «¿ha fallado la carga de Ventas café?». Te dice qué pieza ha fallado, y por qué: es el [paso 12 de la etapa 4](#12-si-falla-pregunta-por-qué). Y si la carga tiene [horario](#10-ponle-un-horario), Fabric te puede avisar con tu ordenador apagado: es [el correo](#11-pide-un-correo-si-falla).

> **¿Quieres avisos de otras cosas, como que tarda demasiado?** Para eso Fabric tiene otra pieza, **Activator**. Se paga aparte, y necesita encendida la supervisión del área, la del paso siguiente. Para el café, con el correo te basta. ¿Quieres probar una regla sencilla, sin esa supervisión? Está en la [etapa 17](#10-que-te-avise-él).

### 16. Las cámaras vienen apagadas

<!-- video 5 13:24 -->

*Solo para leer*

Hay tres registros más, y son como las cámaras de un edificio. Las tres vienen apagadas, y una cámara no graba el pasado. Si la enciendes después del problema, lo de ayer no está.

| La cámara | Qué graba | Dónde se enciende |
|---|---|---|
| Diagnósticos de OneLake | Quién lee los datos | En **Workspace settings** (Configuración del área de trabajo), **OneLake** y **Add diagnostic events to a lakehouse** (Agregar eventos de diagnóstico a una instancia de Lakehouse). Antes, crea un lakehouse aparte para guardarlos |
| Auditoría de SQL | Lo que se pregunta por SQL | En tu warehouse, si lo tienes: **Settings** (Configuración) y **SQL audit logs** |
| Supervisión del área | Lo que se ejecuta, con mucho más detalle que la página del paso 15 | En **Workspace settings** (Configuración del área de trabajo) y **Monitoring** (Supervisión). Antes, el administrador tiene que encender tres ajustes. Está en vista previa |

La primera no lo cuenta todo. Cuando alguien lee los datos con una herramienta de Fabric, apunta que entró, pero no qué miró: eso está en los registros de esa herramienta.

¿Las enciendes todas, por si acaso? No, por dos cosas:

1. Gastan capacidad o almacenamiento, y eso se paga.
2. Apuntan lo que hace cada persona: quién, qué y cuándo.

Para el café, con Monitor te sobra. ¿Tus datos son delicados? Decídelo ya, con quien lleva la seguridad, y no cuando haya pasado algo.

> **¿Ya ha pasado algo, y estaban apagadas?** Te quedan Monitor y la auditoría de Purview, los de la tabla del [paso 14](#14-tu-pregunta-y-dónde-se-mira).

Quinta pregunta, contestada: sabrás quién lo tocó, si algo lo estaba apuntando.

### 17. Lo que vuelve, y lo que no

<!-- video 5 14:18 -->

<!-- group ¿Puedo borrar lo que sobra? -->

*Estás en: Fabric*

Sobran Ventas (2) y Ventas final. ¿Los borras y ya está? Espera: mira antes qué pasa si te equivocas. Tu área tiene una papelera, pero no guarda todo.

**La propia ventana de borrar te dice si vuelve o no.** Léela antes de decir que sí. ¿Habla de la «papelera de reciclaje»? Vuelve. ¿Dice «de forma permanente», o «definitivamente»? No vuelve.

| Qué borras | Qué dice la ventana | ¿Vuelve? |
|---|---|---|
| Un cuaderno, un lakehouse o un pipeline | Que va a la «papelera de reciclaje» | ✓ Durante 3 días, y lo recuperas tú |
| Un informe | Que se elimina «de forma permanente» | ✗ No |
| Un modelo | Que se elimina «definitivamente», con todos sus informes | ✗ No, y sus informes tampoco |
| El área entera | Que se elimina «permanentemente», pero después de 7 días | ✓ Durante esos 7 días, y solo la recupera el administrador de Fabric |

El administrador puede cambiar esos plazos, y apagar la papelera. Los ficheros de un lakehouse tienen otra: está en el [paso 20](#20-los-mandos-del-área).

Prueba la papelera antes de necesitarla, con algo que no te importe:

1. En tu área de trabajo, pulsa **New item** (Nuevo elemento), y elige **Notebook** (Cuaderno). Ponle de nombre `prueba_papelera`. Si no te lo pregunta, pulsa la rueda, arriba, **Settings** (Configuración), y cámbialo en **Name** (Nombre).
2. Vuelve a tu área. Pulsa los tres puntos de `prueba_papelera`, y **Delete** (Eliminar). Lee la ventana: habla de la papelera. Entonces, di que sí.
3. En la página de tu área, arriba a la derecha, al lado de **Manage access** (Administrar acceso), pulsa **Recycle bin** (Papelera de reciclaje). Ahí está tu cuaderno, y en «Expira en» pone los días que le quedan.
4. Márcalo con el círculo de su izquierda, y pulsa **Restore** (Restaurar), en la barra de arriba.

**Qué comprobar:** sale el aviso «Elemento restaurado», y `prueba_papelera` está otra vez en la lista de tu área. Ya puedes borrarlo.

**Cuidado:** haz la prueba con ese cuaderno, y nunca con una pieza del café. Y no pulses **Delete permanently** (Eliminar permanentemente): eso no tiene vuelta.

La papelera está en vista previa: Microsoft dice que añadirá más piezas. Por eso, fíate de lo que diga la ventana.

**Lo que habías compartido no vuelve.** Un lakehouse vuelve entero, con sus tablas y sus ficheros. Pero tienes que compartirlo otra vez, también con la tarjeta de la [etapa 6](#6-quién-ve-qué). Un pipeline sí vuelve como estaba: con su horario, encendido, y con su correo de aviso.

> **¿Hay en la papelera cuadernos que no son tuyos?** Los que empiezan por `fabric_starter_look_` son de Claude: con ellos mira tus tablas. Se van solos, a los 3 días.

> **¿Y si borras sin querer el informe del café?** No vuelve, pero lo hizo la guía: pídele a Claude que lo monte otra vez. El nuevo tiene otro enlace. Después, repite [la rutina](#21-la-rutina-en-cinco-pasos). ¿Y si es el modelo? Pídele los dos, el modelo y el informe. Si lo repartiste en la [etapa 6](#6-quién-ve-qué), repite también sus pasos de Fabric: los roles vuelven sin nadie.

### 18. Retira un informe, y después bórralo

<!-- video 5 14:52 -->

*Solo si tienes un informe que sobra*

*Estás en: Fabric*

Con el café recién montado no te sobra ninguno. Vuelve aquí el día que te pase. Como un informe no vuelve, primero se retira, y después se borra:

1. **Mira si alguien lo abre.** En tu área, pulsa los tres puntos del informe, y **View usage metrics report** (Ver informe de métricas de uso). Cuando te avise, arriba a la derecha, pulsa **View usage metrics** (Ver métricas de uso). ¿La pantalla habla de 90 días? Es la antigua: arriba a la derecha, enciende **New usage report** (Nuevo informe de uso), y pulsa otra vez **View usage metrics**. **Report opens** es cuántas veces se ha abierto, en los últimos 30 días.
2. **Pregunta a su contacto.** Si nadie puso uno, sale quien creó el informe.
3. **Avisa en el nombre.** En **Settings** (Configuración), donde pusiste el contacto, llámalo «NO USAR · Ventas final». En la descripción, di cuál es el bueno: «No lo uses. El bueno es ventas_cafe_report». Y guarda.
4. **Espera un par de semanas.**
5. **¿Nadie lo echa de menos? Bórralo.** Pulsa sus tres puntos, y **Delete** (Eliminar). Pero solo el informe.

**Qué comprobar:** el que sobraba ya no está en tu área, y el bueno se abre como siempre.

**Cuidado:** si borras un modelo, pierdes también todos sus informes. Y el modelo de Ventas (2) es el nuestro. El de Ventas final, bórralo cuando ya no tenga ningún informe.

> **¿No te salen las métricas, o salen vacías?** Hacen falta Power BI Pro, o Premium por usuario, y poder editar el informe. Y el administrador las puede apagar. ¿No las tienes? Sigue con el punto 2. ¿Sale todo a cero? Las visitas de hoy no cuentan: míralo otra vez mañana. Y están en vista previa: esa pantalla puede cambiar.

> **¿Lo montó la guía?** Entonces no le cambies el nombre, ni lo borres a mano. [Díselo a Claude](#cámbialo-o-bórralo).

Sexta pregunta, contestada: se puede borrar, pero primero se retira.

### 19. Quédate con la pieza de quien ya no está

<!-- video 5 15:32 -->

*Solo si el dueño de una pieza se ha ido*

*Estás en: Fabric*

¿A quién preguntas por Ventas final? Nadie le puso un contacto, y sale quien lo creó, que ya no trabaja en el café. Eso es un riesgo: si el dueño se va, o no entra en 90 días, sus piezas pueden dejar de funcionar. Si puedes editar una pieza, te la puedes quedar. ¿Es un informe, como Ventas final, o un modelo? Con esos no es así: ve a la tabla de abajo. Con las demás:

1. En tu área de trabajo, pulsa los tres puntos de la pieza, y **Settings** (Configuración).
2. Abre **About** (Acerca de).
3. Pulsa **Take over** (Asumir).
4. El horario y las conexiones no vienen con ella. Repásalos, y ponlos con tu cuenta.

**Qué comprobar:** sale el aviso «Successfully took over the item». Y en el catálogo, el dueño ya eres tú.

En algunas piezas cambia algo:

| La pieza | Qué cambia |
|---|---|
| Un modelo | El botón también se llama **Take over**, pero está arriba, en la página de sus ajustes. Pulsa los tres puntos del modelo, y **Settings** (Configuración), como en el [paso 6](#6-pon-el-sello) |
| Un informe | Estos puntos no valen: el botón de **About** (Acerca de) no es para los informes, y Microsoft no dice dónde está el suyo. Quédate con su modelo, como en la fila de arriba: es el que lee los datos, y el que puede dejar de cargar. Y en el informe, pon un contacto que siga ahí, como en el [paso 4](#4-pon-a-quién-preguntar) |
| Un pipeline | Después, haz un cambio pequeño y guárdalo. Y sus cuadernos se asumen aparte, uno a uno |

### 20. Los mandos del área

<!-- video 5 16:05 -->

*Estás en: Fabric*

Una última parada: la configuración del área. Es como el cuadro de la luz de casa: casi no se toca, pero hay que saber dónde está. Solo la cambia un Admin del área.

1. A la izquierda, pulsa **Workspaces** (Áreas de trabajo). Al lado de `Pruebas`, pulsa los tres puntos, y **Workspace settings** (Configuración del área de trabajo).
2. Entra en **OneLake**, y ahí, en **General**. Mira que **Enable file-level soft delete** (Habilitar la eliminación temporal en el nivel de archivo) esté encendido. ¿Está apagado? Enciéndelo. Es otra papelera, la de los ficheros: los guarda 7 días. Se recuperan con otro programa, Azure Storage Explorer.
3. Lo demás, déjalo como está. Esto es lo que hay:

| El mando | Dónde está | ¿Lo toco? |
|---|---|---|
| Caché de accesos directos | En **OneLake**, en **General** | Déjala como viene. Es para datos de otra nube: en el café no hace falta |
| Dominio | En **General**, donde está el nombre del área | Solo si tu empresa los usa. Dice en qué dominio va tu área |
| Airflow | En **Data Factory**, **Apache Airflow Runtime Settings** (Configuración del trabajo de Apache Airflow) | Déjalo como viene. Encadena tareas, para quien programa en Python. Si lo enciendes, gasta |
| Spark | En **Data Engineering/Science** (Ciencia/Ingeniería de datos), **Spark settings** (Configuración de Spark) | Déjalo como viene. Es el motor de tus cuadernos |

**Qué comprobar:** la papelera de los ficheros está encendida. No has cambiado nada más.

> **¿Por qué no elegir un Spark a tu gusto?** El que viene puesto es como un taxi en la parada: casi siempre sale en 5 o 10 segundos. Uno a tu gusto tarda unos 3 minutos en llegar. Tus cuadernos ya usan el taxi.

### 21. La rutina, en cinco pasos

<!-- video 5 16:52 -->

<!-- group Déjalo presentable -->

*Estás en: Fabric*

¿Por dónde empiezas? Son cinco pasos, y en unos minutos el café queda presentable. No hay que pedirle nada a nadie. ¿Has venido en orden? Ya tienes casi todo: solo te queda mirar el del correo.

| Qué | Dónde se pone | Cómo se hace |
|---|---|---|
| Las descripciones | En cada pieza, con Claude | [Paso 3](#3-ponle-una-descripción-a-cada-pieza) |
| El contacto | En el informe y en el área | [Paso 4](#4-pon-a-quién-preguntar) |
| El sello, Promocionada | En el modelo y en el informe | [Paso 6](#6-pon-el-sello) |
| El correo que te avisa si falla la carga. Solo sirve si la carga tiene [horario](#10-ponle-un-horario) | En el pipeline | [Paso 11 de la etapa 4](#11-pide-un-correo-si-falla) |
| Un repaso, para ver qué falta | En el catálogo, en **Govern** (Administrar) | [Paso 10](#10-mira-qué-te-falta) |

**Qué comprobar:** busca `ventas` otra vez, con el buscador de arriba del todo, el del [paso 9](#9-búscalo-en-el-catálogo). Tu informe se ve a la primera: lleva su sello, y debajo de su nombre dice qué es y de dónde sale. ¿Y a quién preguntar? Sale en su ficha del catálogo.

### 22. Tres errores fáciles de evitar

<!-- video 5 17:33 -->

*Solo para leer*

| El error | Cómo se evita |
|---|---|
| Creer que la etiqueta de confidencialidad cierra la puerta | Dentro de Fabric, la etiqueta avisa. Quien cierra son los permisos, los de la [etapa 6](#6-quién-ve-qué) |
| Borrar un informe porque, total, está la papelera | Un informe no va a la papelera, y la ventana de borrar lo dice. [Primero, retíralo](#18-retira-un-informe-y-después-bórralo) |
| Cambiar una columna sin mirar quién la usa | [Primero, el impacto](#13-antes-de-cambiar-algo-mira-el-impacto) |

### 23. La chuleta

<!-- video 5 17:53 -->

*Solo para leer*

Lo que le pides a Claude:

| Quieres… | Dilo con tus palabras | O con el comando |
|---|---|---|
| Saber qué piezas no tienen descripción | «¿Qué piezas no tienen descripción?» | `/fabric-starter:data-rules` |
| Que las escriba Claude | «Ponle una descripción a cada pieza» | `/fabric-starter:data-rules` |
| Saber quién puede ver qué | «¿Quién puede ver qué?» | `/fabric-starter:data-rules` |
| Saber si ha fallado la carga | «¿Ha fallado la carga de Ventas café?» | `/fabric-starter:table-care` |

El contacto, el sello, el linaje y la papelera son cosa tuya, en Fabric:

| Tu pregunta | Dónde se mira |
|---|---|
| ¿Cuál es el bueno? | En su sello, y en su descripción |
| ¿Se puede mandar fuera? | En su etiqueta. Si no hay, en la descripción. Y si no pone nada, pregunta al contacto |
| ¿Dónde está? | En el catálogo de OneLake |
| ¿A quién rompo si cambio esto? | En el análisis de impacto |
| ¿Quién lo ha tocado? | En la [tabla del paso 14](#14-tu-pregunta-y-dónde-se-mira). Empieza por Monitor (Supervisión) |
| ¿Puedo borrar lo que sobra? | La [ventana de borrar](#17-lo-que-vuelve-y-lo-que-no) te dice si vuelve. Un informe, primero se retira |

> **¿Quién pone cada cosa?** Aquí está todo junto:
>
> | Quién | Qué cosas |
> |---|---|
> | **Lo pones tú.** Hoy, y sin pagar nada más | [Los nombres](#2-un-nombre-que-se-entienda) y [las descripciones](#3-ponle-una-descripción-a-cada-pieza). [El contacto](#4-pon-a-quién-preguntar). [El sello Promocionada](#6-pon-el-sello). [El catálogo](#9-búscalo-en-el-catálogo) y [su pestaña Administrar](#10-mira-qué-te-falta). [Las carpetas y el flujo de tareas](#11-cuatro-maneras-de-ordenar). [El linaje](#12-sigue-el-dibujo-el-linaje) y [el impacto](#13-antes-de-cambiar-algo-mira-el-impacto). [Monitor (Supervisión)](#15-mira-si-ha-ido-bien-monitor) y [el correo de aviso](#11-pide-un-correo-si-falla). [La papelera del área](#17-lo-que-vuelve-y-lo-que-no). [Quedarte con la pieza de quien se ha ido](#19-quédate-con-la-pieza-de-quien-ya-no-está) |
> | **Se lo pides a un administrador** | [Los sellos Certificado y Datos maestros](#5-los-tres-sellos). [Las etiquetas de confidencialidad](#8-pon-la-etiqueta). [Los dominios y los tags](#11-cuatro-maneras-de-ordenar). [La auditoría de Purview](#14-tu-pregunta-y-dónde-se-mira). [Recuperar un área entera](#17-lo-que-vuelve-y-lo-que-no) |
> | **Se paga aparte** | [La licencia de Purview](#8-pon-la-etiqueta). [Los diagnósticos de OneLake, la auditoría de SQL y la supervisión del área](#16-las-cámaras-vienen-apagadas). [Airflow](#20-los-mandos-del-área), si lo enciendes |

Seis preguntas, y las seis tienen respuesta. ¿Y si un lunes el informe da otro número? Buscas la línea que ha cambiado, y vuelves atrás. Eso es Git, la [etapa 8](#8-tus-versiones-con-git).

## 8. Tus versiones, con Git

El viernes, el informe del café decía 19.004,1. El lunes dice 20.904,51, y no se ha vendido nada más: alguien ha tocado algo. Al acabar esta etapa sabes mirar qué ha cambiado, y volver a lo que funcionaba. Y si quieres, tienes una copia fuera de tu ordenador.

Guardas una versión → Miras qué ha cambiado → Vuelves a lo que funcionaba

**Probado en Fabric,** menos crear la cuenta y el repositorio en GitHub, y entrar por primera vez (pasos 10 y 11), lo de los equipos (13 a 15: pide un ajuste que no he podido encender) y los otros ficheros (16). ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas un proyecto ya montado. Aquí seguimos con el café, como quedó en la [etapa 4](#4-cargas-que-se-hacen-solas). ¿Solo has hecho la [etapa 2](#2-tu-primer-proyecto)? También te vale, con otro total: 18.751,9 en vez de 19.004,1.

El comando de esta etapa es nuevo: `/fabric-starter:save-versions`. ¿Escribes `/` en el chat, y no sale? Tu guía es antigua: [actualízala](#1-actualiza-la-guía-y-abre-un-chat-nuevo).

No te hacen falta todos los pasos. Depende de con quién trabajas:

| Tu caso | Tus pasos |
|---|---|
| Trabajas a solas | Del 1 al 9. No necesitas ninguna cuenta más |
| Quieres también una copia en la nube | Además, el [10](#10-crea-tu-repositorio-en-github) y el [11](#11-sube-tus-versiones) |
| Sois un equipo | El 1, el 2 y el 10. Después, del [12](#12-fabric-y-git-para-equipos) al 15 |
| Usas Power BI Desktop o un warehouse, o preparas un examen | Además, el [16](#16-los-otros-ficheros) |

### 1. Partidas guardadas

<!-- video 6 1:29 -->

<!-- group Entender Git -->

*Solo para leer*

Seguro que tienes una carpeta como esta: `presupuesto`, `presupuesto_2`, `presupuesto_2_este_si`. Con un fichero te apañas. Con un proyecto de Fabric cuesta más: además del lakehouse, que guarda los datos, son seis piezas (tres cuadernos, el modelo, el informe y el pipeline), y cada una puede cambiar por su lado.

Piensa en un videojuego. Antes de la parte difícil, guardas la partida. ¿Sale mal? La recuperas, y vuelves a ese punto: no empiezas de cero. **Git** es eso, para los ficheros de tu proyecto: un programa que guarda partidas. Las guarda todas, porque la nueva no pisa la de antes. Y las compara: te enseña qué línea ha cambiado de una a otra.

Git tiene muchas palabras raras. Con tres te basta:

- **Repositorio.** La carpeta de tu proyecto, con todas sus versiones dentro. *Como la caja donde guardas todas tus partidas.*
- **Versión (commit).** Cómo estaba tu proyecto en un momento. Lleva su fecha, y un nombre que le pones tú. *Como una partida guardada.*
- **Historial.** La lista de todas tus versiones, en orden. Ahí buscas la que quieres. *Como la pantalla de «Cargar partida».*

En los botones de Fabric y de GitHub, a una versión la llaman **commit**. Es lo mismo.

### 2. La receta, no el plato

<!-- video 6 2:13 -->

*Solo para leer*

Esto es lo más importante de la etapa. En un juego, la partida lo guarda todo. Aquí, no: Git guarda la receta, y no el plato.

- **Receta.** El código de tus cuadernos, el pipeline, las fórmulas del modelo y cómo está hecho el informe. Esto sí va en la versión, y también tu plan: lo que acordaste con Claude al empezar. *Como la hoja donde pone cuántos huevos lleva.*
- **Plato.** Tus datos. Las ventas se quedan en sus tablas, en Fabric: no van en la versión. *Como la tortilla que ya está en la mesa.*

Tampoco van los permisos, los horarios, ni las personas de cada rol. Un rol dice quién ve qué filas, y es de la [etapa 6](#6-quién-ve-qué). Todo eso sigue en Fabric, como estaba.

De ahí salen dos cosas. Guárdatelas, que luego hacen falta:

1. **No es una copia de seguridad de tus datos.** Si un día se borran tus tablas, Git no las tiene.
2. **Volver atrás no toca tus datos.** Vuelve la receta. Para que cambie el plato hay que cocinarlo otra vez, y eso es el [paso 8](#8-repite-la-carga-completa).

### 3. Mira que tienes Git

<!-- video 6 2:39 -->

<!-- group Guardar y volver -->

*Estás en: VS Code · el terminal*

Git y GitHub se llaman casi igual, y al principio nos liamos todos:

- **Git** es un programa, y está en tu ordenador. Tus versiones se quedan en la carpeta de tu proyecto: sin otra cuenta, y sin pedir permiso a nadie.
- **GitHub** es una página web que guarda una copia. Es optativa, y llega en el [paso 10](#10-crea-tu-repositorio-en-github).

Git se instaló con lo demás, en la [etapa 1](#2-instala-lo-que-te-falta). Mira que esté. Abre VS Code y, arriba, **Terminal → New Terminal** (Nuevo terminal). Pega esta línea, y pulsa **Intro**:

```powershell
git --version
```

**Qué comprobar:** sale `git version`, y un número detrás. Da igual cuál.

> **¿Sale en rojo que no lo reconoce?** Te falta Git. Pega esta línea en el mismo terminal, y espera a que acabe:
>
> ```powershell
> winget install Git.Git
> ```
>
> Cierra VS Code del todo, y ábrelo otra vez. Si no, no encuentra lo que acabas de instalar. Después, repite este paso. ¿Tienes un Mac? Tu línea es `xcode-select --install`.

### 4. Guarda la primera versión

<!-- video 6 3:14 -->

*Estás en: VS Code · el chat de Claude*

Antes, mira tu informe. En Fabric, abre tu área, **Pruebas**, y pulsa `ventas_cafe_report`. El total de Ventas, en el café, es 19.004,1. Ese número va a ir en el nombre de la versión: así sabrás que era la buena.

¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pega este comando. Quiere decir «guardar versiones». Si Claude no te pregunta con qué proyecto, díselo tú: «con Ventas café».

```
/fabric-starter:save-versions
```

> **Claude:** ¿De qué proyecto? Con el nombre de su carpeta me basta.
>
> **Tú:** Ventas café
>
> **Claude:** Este proyecto todavía no tiene versiones. Puedo guardar la primera: el código de tus seis piezas y tu plan, aquí, en tu carpeta. Los datos no se guardan. ¿Qué nombre le pongo? Algo que entiendas dentro de unos meses.
>
> **Tú:** Todo funciona: 19.004,1
>
> **Claude:** Versión 1, guardada: seis piezas y el plan. Tu carpeta ya es un repositorio de Git, y en Fabric no ha cambiado nada. No van en la versión los datos, los permisos, las personas de cada rol ni los horarios: siguen en Fabric, como estaban.

Ya tienes tu primera partida guardada. Claude ha leído cada pieza, como está ahora en Fabric, y ha dejado una copia en la carpeta de tu proyecto, en tu ordenador. Tarda menos de un minuto.

**¿Cuándo guardas la siguiente?** Git no guarda por su cuenta: se lo pides tú, con un «guarda una versión». Hazlo cuando algo funciona, y antes de tocar algo que te dé respeto. Si no ha cambiado nada desde la última, Claude te lo dice, y no guarda otra igual.

**¿Qué nombre le pones?** «Cambios» no te dirá nada. «Añado el total de cada mes», sí.

**Qué comprobar:** Claude dice «Versión 1, guardada», y cuántas piezas lleva.

> **¿Te salen más de seis piezas?** Es normal. Si Claude te cuida las tablas, o tienes datos en directo, sus piezas también cuentan.

> **¿Dice que ha visto una contraseña, una clave o un correo?** No ha guardado nada, y te dice en qué cuaderno está, en qué celda y en qué línea. Quítalo de allí, y pídeselo otra vez. ¿La contraseña era de verdad? Primero cámbiala donde se usa. ¿Es un correo que tiene que estar ahí, como en un pipeline que manda avisos? Entonces, con ese proyecto no puedes guardar versiones. Y no te fíes del todo: puede no verla. Lo seguro es no escribirlas nunca en un cuaderno.

### 5. Cambia una línea, para probar

<!-- video 6 4:30 -->

*Solo si quieres vivirlo en tu proyecto*

Alguien va a meter el IVA dentro de Ventas, y vas a ser tú. Después lo arreglas, en los pasos 6 al 8. ¿Prefieres leerlo? Salta al [paso 6](#6-pregunta-qué-ha-cambiado).

**Cuidado:** hazlo solo con el café, nunca con un proyecto de verdad. Y guarda antes la versión 1, que es la que te va a sacar de aquí.

#### 1. Cambia el cálculo

*Estás en: Fabric*

1. Abre tu área, **Pruebas**, y pulsa el cuaderno `ventas_cafe_3_gold`.
2. El código va en recuadros, que se llaman celdas. Baja más o menos hasta la sexta, y busca la línea que empieza por `SUMS`. Ahí está cómo se calcula cada total.
3. En esa línea, busca la palabra `precio`. Detrás de la comilla que la cierra, y antes del paréntesis, escribe `* 1.10`. Con punto, no con coma.
4. No lo ejecutes. El cuaderno se guarda solo: espera 20 segundos, mira que arriba ponga «Guardado», y ciérralo.

La línea tiene que quedar así:

```python
SUMS = [["total_ventas", "(`unidades` * `precio` * 1.10)"], ["total_unidades", "`unidades`"], ["total_lineas_de_venta", "1"]]
```

> **¿Solo has hecho la etapa 2?** No hay ninguna línea con `SUMS`. Un poco más abajo, busca la que acaba en `.alias("total_ventas"),` y escribe lo mismo, en el mismo sitio. Y tus números serán otros: 20.627,09 donde aquí dice 20.904,51, y 8.806 y 364 donde dice 8.932 y 370.

#### 2. Cárgalo todo otra vez

*Estás en: VS Code · el chat de Claude*

El informe todavía no lo sabe: has cambiado la receta, y no el plato. Pídeselo a Claude, como en la [etapa 4](#9-cárgalo-dos-veces-sin-miedo):

> **Tú:** Hazlo todo otra vez, desde el principio
>
> **Claude:** Rehago silver y gold con todos los ficheros que guarda bronze. Tarda más que una carga normal. ¿Lo hago?
>
> **Tú:** Sí

La carga completa tarda unos cuatro minutos. Al acabar, Claude te avisa de que alguien ha cambiado gold a mano, y de que con tu plan saldría 19.004,1. Tiene razón: has sido tú. Déjalo así: lo arreglas en el paso 7.

**Qué comprobar:** abre el informe, y recarga la página. Ventas dice 20.904,51. Unidades y Líneas de venta siguen igual: 8.932 y 370.

### 6. Pregunta qué ha cambiado

<!-- video 6 4:52 -->

Llega el lunes, y Ventas dice 20.904,51. Las unidades son las mismas, así que ha cambiado el cálculo. Sin versiones, toca abrir las piezas una a una, y acordarse de cómo estaban. Con versiones, se pregunta.

#### 1. Díselo tal cual

*Estás en: VS Code · el chat de Claude*

> **Tú:** El informe dice 20.904,51, y el viernes decía 19.004,1. ¿Qué ha cambiado?
>
> **Claude:** Una pieza, desde la versión 1: `ventas_cafe_3_gold`, el cuaderno de gold. La han cambiado en Fabric, y es una línea. Antes, unidades × precio. Ahora, unidades × precio × 1,10. Parece que alguien ha metido el IVA dentro de Ventas. ¿Guardo este cambio, o vuelvo a la versión 1?

Claude compara lo que hay hoy en Fabric con tu última versión, y te enseña la línea. Multiplicar por 1,10 es sumar un diez por ciento: eso es el IVA.

Todavía no le contestes. Eso es el [paso 7](#7-vuelve-a-la-versión-1).

**Qué comprobar:** Claude nombra una sola pieza, la de gold, y te enseña cómo estaba y cómo está. ¿Te saltaste el paso 5? Entonces te dice que no ha cambiado nada desde la versión 1.

> **¿No ha cambiado nada, y el número es otro?** Entonces no es el código: son los datos. Pregúntale: «¿qué trajo la última carga?».

#### 2. Mira quién ha sido

<!-- video 6 5:13 -->

*Estás en: Fabric*

Eso, Claude no lo sabe: en tus versiones no se ve. Se mira en el propio cuaderno:

1. Abre `ventas_cafe_3_gold`. Claude te da el enlace.
2. Arriba a la derecha, pulsa **History** (Historial). Es un historial que lleva Fabric, no Git: ahí se van guardando los cambios de todos, cada pocos minutos.
3. En la lista, cada cambio sale con su hora y con quién lo hizo. ¿Pone «Guardado desde API pública»? Fue Claude. Pulsa un cambio, y te enseña las dos versiones, una al lado de la otra.
4. Solo mira. Encima de la versión vieja hay un botón, **Restore** (Restaurar). No lo pulses: de volver se encarga Claude, en el paso 7. Después, cierra la pestaña del cuaderno, porque va a escribir en él.

Y pregunta con calma. A lo mejor ese cambio hacía falta, y solo estaba en el sitio equivocado.

**Qué comprobar:** si hiciste el paso 5, en la lista está tu cambio, con su hora. ¿No sale? Fabric los apunta cada cinco minutos: espera un poco.

### 7. Vuelve a la versión 1

<!-- video 6 5:34 -->

*Estás en: VS Code · el chat de Claude*

¿Te saltaste el paso 5? Entonces no hay nada que deshacer. Lee este paso y el 8, para saber cómo es, y sigue en el [paso 9](#9-mira-el-historial).

Claude te ha dado a elegir: guardar el cambio, o volver. Contéstale:

> **Tú:** Vuelve a la versión 1
>
> **Claude:** Hecho. Primero he guardado lo de ahora: es la versión 2, por si lo quieres. Después he puesto en Fabric el código de la versión 1, solo en gold, y eso es la versión 3. El informe sigue diciendo 20.904,51, y no ha fallado nada: ha vuelto la receta, pero los datos se hicieron con la otra. Falta repetir la carga, la completa. ¿La lanzo?

Fíjate en el orden. Primero guarda lo que hay ahora: si te arrepientes, el cambio sigue ahí. Después lleva a Fabric el código de la versión 1. Solo en la pieza que había cambiado: las otras no las toca. Tarda unos dos minutos.

**Qué comprobar:** abre el informe, y recarga la página. Sigue diciendo 20.904,51, y es lo que tiene que pasar. Antes de contestar a Claude, lee el paso 8.

> **¿Tienes el cuaderno abierto en el navegador?** Cierra su pestaña antes de volver. Si se queda abierta, y escribes en ella, Fabric te avisa: otro usuario ha guardado cambios. Pulsa **View changes** (Ver cambios). Al lado de **Saved version** (Versión guardada), pulsa «Mantener esta versión»: es la que acaba de poner Claude. La otra te devolvería el IVA.

> **¿Y si el cambio estaba bien?** Entonces no vuelvas. Dile: «guárdalo», y un nombre que lo explique, como «El IVA, dentro de Ventas».

> **¿Has añadido piezas desde esa versión?** Se quedan como están. Volver no borra ninguna pieza.

> **¿Dice que a esa versión no se puede volver?** Desde entonces ha cambiado algo más que el código: los nombres, dónde se guarda el resultado, cómo se carga o quién ve qué. Claude se para antes de tocar nada, y te dice a cuáles sí.

> **¿Lo que ha vuelto es el modelo, y tienes roles?** No hace falta cargar nada. Pero mira en Fabric que cada persona siga en su rol, como en la [etapa 6](#6-quién-ve-qué).

### 8. Repite la carga completa

<!-- video 6 5:50 -->

*Estás en: VS Code · el chat de Claude*

¿Por qué el informe sigue igual? Ha vuelto la receta. Pero el plato que está en la mesa se cocinó con la otra, la del IVA. Hay que cocinarlo otra vez, y eso es repetir la carga.

Tiene que ser la **completa**, desde el principio. La de cada noche busca ventas nuevas: hoy no hay ninguna, y gold se quedaría como está. ¿Solo has hecho la etapa 2? La tuya es siempre la completa.

**Cuidado:** ¿tus datos vienen de una base de datos que ya no guarda lo antiguo? No digas que sí todavía, y háblalo con Claude. La carga completa solo trae lo que sigue allí, y lo demás se pierde. Si solo ha vuelto gold, Claude puede rehacerlo sin leer esa base de datos. En el café no pasa nada: di que sí.

> **Tú:** Sí
>
> **Claude:** Hecho. Ventas: 19.004,1. Como el viernes.

Quédate con la regla: **después de volver, la carga completa.**

**Qué comprobar:** abre el informe, y recarga la página. Ventas dice 19.004,1.

> **¿Se puede pedir todo junto?** Sí. Escribe: «vuelve a la versión 1, y repite la carga completa». Vale como un sí a las dos cosas.

> **¿Lo dejaste a medias?** No pasa nada. Pregúntale «¿qué ha cambiado?», y Claude te recuerda que falta la carga.

### 9. Mira el historial

<!-- video 6 6:27 -->

*Estás en: VS Code · el chat de Claude*

> **Tú:** Enséñame el historial
>
> **Claude:** Tienes tres versiones:
>
> 1. Todo funciona: 19.004,1
> 2. Como estaba antes de volver a la versión 1
> 3. Vuelve a la versión 1

Cada una sale con su fecha, y con las piezas que cambió. Fíjate: volver atrás no ha borrado nada. Ha añadido una partida más. Y el cambio del IVA tampoco se ha perdido: está en la 2. Si un día lo quieres mirar, escribe: «¿qué cambió en la versión 2?».

**Qué comprobar:** salen tres versiones, y la primera es la tuya, con el nombre que le pusiste. ¿Te saltaste el paso 5? Sale solo esa.

**Ya está: esto es Git.** Quédate con tres frases: «guarda una versión», «¿qué ha cambiado?» y «vuelve a la versión 1».

Queda un cabo suelto: tus versiones están en tu ordenador. Si se rompe, se van con él.

- ¿Trabajas a solas, y eso no te preocupa? Puedes parar aquí. Tienes las frases en [la chuleta](#18-la-chuleta).
- ¿Quieres una copia en la nube? Sigue con el paso 10.
- ¿Sois un equipo? Lee el paso 10, y ve al [paso 12](#12-fabric-y-git-para-equipos).

### 10. Crea tu repositorio en GitHub

<!-- video 6 7:35 -->

<!-- group Una copia en la nube -->

GitHub es una página web que guarda repositorios. Para ti, una caja fuerte fuera de casa: si tu ordenador se rompe, abres la página desde otro, y ahí está el código de cada versión.

¿Es un proyecto de tu empresa? Pregunta antes dónde se puede guardar su código. ¿Sois un equipo? Este paso, solo léelo, y no crees nada. En el [paso 12](#12-fabric-y-git-para-equipos) miras si Fabric os deja usar GitHub, y vuestro repositorio se crea en el [paso 13](#13-une-tu-área-con-un-repositorio), casi igual.

#### 1. Crea tu cuenta

*Estás en: GitHub*

¿Ya tienes una? Entra en [github.com](https://github.com), y ve al punto 2. Si no, es gratis:

1. Abre [github.com/signup](https://github.com/signup). La página está en inglés: aquí tienes cada botón como lo vas a ver.
2. Escribe tu correo, una contraseña nueva y un nombre de usuario. Ese nombre sale en la dirección de tus repositorios.
3. Confirma tu correo. Te llega un mensaje con un código: escríbelo en la página.

**Un consejo:** protégela con el doble factor, que es la contraseña más un código de tu móvil. Se enciende en tu foto, arriba a la derecha: **Settings**, y **Password and authentication**.

#### 2. Crea el repositorio

<!-- video 6 8:03 -->

*Estás en: GitHub*

Es el gemelo de tu carpeta, en la web. Tiene que ser privado, y nacer vacío:

![Un repositorio nuevo en GitHub, en seis pasos. Uno: el más, arriba a la derecha, y New repository. Dos: su nombre, ventas-cafe. Tres: Private, y no Public. Cuatro: sin README ni nada más, porque tiene que nacer vacío. Cinco: Create repository. Seis: copia la dirección de la página.](../images/repository-es.svg)

1. Arriba a la derecha, pulsa el **+**, y después **New repository**, que es «repositorio nuevo».
2. En **Repository name**, escribe un nombre corto: `ventas-cafe`.
3. Marca **Private**, que es «privado». Uno público lo puede leer cualquiera.
4. No añadas nada más: ni README, ni .gitignore, ni licencia. Lo vas a llenar tú, con tus versiones. ¿Te pregunta por SHA-1 o SHA-256? Deja SHA-1, como viene.
5. Pulsa **Create repository**.
6. Copia la dirección de la página. Es parecida a esta: `https://github.com/tu-usuario/ventas-cafe`.

**Cuidado:** ¿por qué privado, si los datos no van? Porque ahí se lee cómo se llaman tus tablas, y de dónde vienen. Y también tu nombre de usuario de Windows: tu plan lleva la ruta de tus ficheros, como `C:/Users/tu-usuario/ventas.csv`.

**Qué comprobar:** al lado del nombre pone **Private**, y no hay ningún fichero. La página te enseña unas líneas para el terminal. No las uses: eso lo hace Claude.

#### 3. Mira qué no se sube nunca

*Solo para leer*

Hay cosas que no se suben ni en privado: contraseñas, claves, y ficheros con datos de personas. Git no olvida: borras un fichero, y sigue en las versiones de antes. ¿Se te ha escapado una contraseña? Cámbiala donde se usa: así, la que quedó guardada ya no abre nada.

### 11. Sube tus versiones

<!-- video 6 8:37 -->

Guardar no es subir. Cuando guardas, la versión se queda en tu ordenador. Subirla lo pides tú, y tarda unos segundos.

#### 1. Dale la dirección a Claude

*Estás en: VS Code · el chat de Claude*

Pega la dirección que has copiado, la tuya:

> **Tú:** Sube mis versiones a esta dirección: `https://github.com/tu-usuario/ventas-cafe`
>
> **Claude:** Voy. Dos cosas antes. La primera vez puede abrirse una ventana de GitHub, para que entres tú: la contraseña va ahí, no en el chat. Y en las versiones no queda escrito ningún correo tuyo: las firma fabric-starter, con una dirección que no es de nadie.

La primera vez, Git pregunta quién eres. Después se acuerda. Puede pasar una de estas tres cosas:

| Qué pasa | Qué haces |
|---|---|
| Claude te da una línea para pegar. Es lo normal en Windows: él no puede abrir la ventana | Pégala en el terminal de VS Code: es `git credential-manager github login`. Se abre una ventana de GitHub. Entra con la cuenta que creó el repositorio, y dile a Claude «ya está» |
| La ventana de GitHub se abre sola | Entra con la cuenta que creó el repositorio, y di que sí |
| No sale nada, y sube | Nada. Tu ordenador ya conocía una cuenta de GitHub, y usa esa |

> **Claude:** Subidas: 3 versiones. El repositorio no es público. Recarga la página, y ahí las tienes. No es una copia de seguridad completa: no lleva los datos, ni la lista de lo que hay en Fabric.

> **¿Dice que es público?** No ha subido nada. En la página del repositorio, pulsa **Settings**. Abajo del todo, en **Danger Zone**, pulsa **Change visibility** y **Change to private**. Te pide que lo confirmes: sigue hasta el último botón. Después, pídeselo otra vez a Claude.

> **¿Dice que no está vacío?** Puede que lo crearas con un README. Crea otro sin nada, y dale esa dirección.

#### 2. Mira qué hay allí

*Estás en: GitHub*

Recarga la página del repositorio. Verás esto:

| Lo que ves | Qué es |
|---|---|
| `fabric` | La carpeta con el código de cada pieza |
| `plan.json` | Tu plan: lo que acordaste con Claude al empezar |
| `.gitignore` y `.gitattributes` | Dos ficheros que usa Git. No los toques |
| **3 Commits** | Tu historial. Púlsalo: salen tus tres versiones, con su nombre y su fecha |

Al lado de cada cosa sale el nombre de la última versión que la cambió. Por eso `fabric` dice «Vuelve a la versión 1», y `plan.json`, «Todo funciona: 19.004,1». ¿Te saltaste el paso 5? Entonces solo tienes una versión, y las dos cosas dicen «Todo funciona: 19.004,1».

Desde hoy, cada vez que guardes una versión, Claude te recuerda que falta subirla: «Versión 4, guardada. Falta subirla. ¿La subo?».

**Qué comprobar:** al lado del nombre pone **Private**, y están tus versiones. No hay ningún fichero con tus ventas.

> **¿Con esto puedo seguir en otro ordenador?** No del todo. Ahí está el código de cada versión, pero para seguir con Claude hace falta la carpeta entera de tu proyecto. Tenla también en tu copia de seguridad de siempre.

**¿Trabajas a solas? Ya lo tienes todo.** Los pasos del 12 al 15 son para equipos: sáltatelos sin miedo. El [16](#16-los-otros-ficheros), solo si usas Power BI Desktop o un warehouse, o preparas un examen.

### 12. Fabric y Git, para equipos

<!-- video 6 9:44 -->

<!-- group En equipo, desde Fabric -->

*Solo para equipos*

Fabric trae su propia conexión con Git. Une un área de trabajo entera con un repositorio, y se guarda con un botón, en la web. ¿Qué gana un equipo? Que nadie depende de tu ordenador: cada persona guarda sus cambios, y trae los de los demás.

Es otra manera de hacerlo, no la segunda parte de la primera. Elige una:

| | Con Claude: pasos 4 al 11 | Con Fabric: pasos 12 al 15 |
|---|---|---|
| ¿Para quién? | Para una persona | Para un equipo |
| ¿Quién da los pasos? | Claude, en el chat | Tú, en la web de Fabric |
| ¿Qué guarda? | Un proyecto | El área de trabajo entera |
| ¿Dónde? | En tu ordenador y, si quieres, en GitHub | En GitHub o en Azure DevOps |
| ¿Van los horarios? | No | Sí |

¿Has hecho ya la primera? No pasa nada, pero no las mezcles: Fabric lleva **su propio repositorio**. Si usas el del paso 10, se estorban.

Antes de empezar, hacen falta tres cosas:

1. **Ser administrador del área.** Si la creaste tú, ya lo eres. El área necesita también capacidad, que es la potencia de Fabric: la de la prueba gratuita vale.
2. **Un ajuste de tu organización.** Para GitHub viene apagado, y lo enciende quien administra Fabric.
3. **Un token.** Es una llave que haces en GitHub, para que Fabric pueda entrar. La haces en el paso 13.

**Qué comprobar:** antes de preparar nada, mira si el ajuste está encendido. En Fabric, abre tu área, y pulsa **Workspace settings** (Configuración del área de trabajo) y **Git integration** (Integración con Git). ¿Se puede elegir **GitHub**? Ve al [paso 13](#13-une-tu-área-con-un-repositorio). ¿Sale en gris? Está apagado: pídelo, y espera a que lo enciendan. Hasta entonces, no prepares nada en GitHub: no te serviría.

¿Quién administra Fabric en tu empresa? Suele ser alguien de informática. Mándale esto:

> Hola. ¿Puedes encender un ajuste de Fabric? Está en la configuración del inquilino (Tenant settings), y se llama «Los usuarios pueden sincronizar elementos del área de trabajo con repositorios de GitHub» («Users can sync workspace items with GitHub repositories»). Es para guardar el código de nuestra área en un repositorio privado. Los datos no van.

> **¿Tu empresa usa Azure DevOps?** Es otro sitio donde guardar repositorios, de Microsoft. Ahí el ajuste viene encendido, y no hay token: entras con la misma cuenta que en Fabric. La organización, el proyecto y el repositorio tienen que existir ya. En el paso 13, ve al punto 3, y elige **Azure DevOps** en vez de **GitHub**.
>
> ¿Te dice que el repositorio está en otra región? Hace falta otro ajuste, y también lo enciende quien administra: «Los usuarios pueden exportar elementos a repositorios de Git en otras ubicaciones geográficas» («Users can export items to Git repositories in other geographical locations»).

### 13. Une tu área con un repositorio

<!-- video 6 10:10 -->

*Solo para equipos*

> **Los pasos 13 a 15 no los he podido probar.** Salen de la documentación de Microsoft y de GitHub. ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

Lo hace una persona, una vez. Los demás solo hacen su token, y ponen su cuenta.

Con GitHub, cada persona necesita su cuenta. ¿No la tienes? Créala como en el [paso 10](#1-crea-tu-cuenta). Y los demás tienen que poder trabajar en el área. ¿Aún no entran? Dales la llave de Contributor, como en la [etapa 6](#4-las-cuatro-llaves-del-área): con ella verán todos los datos.

#### 1. Crea el repositorio del equipo

<!-- video 6 10:41 -->

*Estás en: GitHub*

Créalo en una **organización** de GitHub: es una cuenta compartida, y es gratis. En tu cuenta personal, a los demás no les valdría la llave que hacéis en el punto 2.

1. En [github.com](https://github.com), pulsa tu foto, **Settings**, **Organizations** y **New organization**. Elige la gratuita, y ponle un nombre.
2. En la organización, abre **People**, y pulsa **Invite member** para invitar a cada persona. Le llega un correo, y tiene que aceptar.
3. Arriba a la derecha, pulsa el **+** y **New repository**, como en el [paso 10](#2-crea-el-repositorio).
4. En **Owner**, elige la organización. De nombre, uno distinto del otro: `ventas-cafe-fabric`.
5. Marca **Private**. Y esta vez sí, añade un **README**: es una hoja de presentación, y Fabric necesita que haya algo donde conectarse.
6. Pulsa **Create repository**, y copia la dirección.

> **¿Te pregunta por SHA-1 o SHA-256?** Deja SHA-1. Fabric no admite el otro.

#### 2. Crea tu token

<!-- video 6 11:07 -->

*Estás en: GitHub*

- **Token.** Una llave para que Fabric entre en ese repositorio, y en ninguno más. *Como la llave de una sola puerta, y con fecha de caducidad.*

1. Pulsa tu foto y **Settings**. A la izquierda, abajo del todo, pulsa **Developer settings**.
2. Pulsa **Personal access tokens**, **Fine-grained tokens** y **Generate new token**. Es una llave a medida: decides qué abre.
3. Ponle un nombre, como `fabric`, y elige qué día caduca. Apunta ese día.
4. En **Resource owner**, elige la organización.
5. En **Repository access**, marca **Only select repositories**, y elige ese repositorio y ninguno más.
6. En los permisos, busca **Contents**, y pon **Read and write**: leer y escribir.
7. Pulsa **Generate token**, y cópialo. Solo te lo enseña esta vez.

**Cuidado:** trátalo como una contraseña. Pégalo en Fabric, y en ningún otro sitio: ni en el chat, ni en un correo. Cada persona hace el suyo. Y el día que caduca, Fabric se queda fuera hasta que pongas otro.

> **¿La organización es de otra persona?** Quien la administra tiene que aprobar tu token. Hasta entonces, no abre nada.

> **¿El repositorio ya estaba en la cuenta de alguien?** Quien no sea esa persona necesita una invitación al repositorio, y otra clase de llave: en **Tokens (classic)**, una con la casilla `repo`.

#### 3. Conecta tu área

<!-- video 6 11:37 -->

*Estás en: Fabric*

![Tu área y su repositorio, en ocho pasos. Uno: Configuración del área de trabajo. Dos: Integración con Git. Tres: GitHub, y Agregar cuenta. Cuatro: un nombre, tu token y la dirección del repositorio. Cinco: Connect. Seis: la rama, main, y la carpeta, workspace. Siete: Conectar y sincronizar. Ocho: como la carpeta es nueva, Create and sync.](../images/git-es.svg)

1. Abre tu área, **Pruebas**, y pulsa **Workspace settings** (Configuración del área de trabajo).
2. Pulsa **Git integration** (Integración con Git).
3. Elige **GitHub**, y pulsa **Add account** (Agregar cuenta).
4. Rellena tres cosas: un nombre en **Display name** (Nombre para mostrar), tu token en **Personal access token** (Token de acceso personal), y la dirección en **Repository URL** (URL del repositorio).
5. Pulsa **Connect** (Conectar), y elige tu repositorio.
6. En **Branch** (Rama), elige `main`, que es la principal: las ramas están contadas en el [paso 15](#15-un-área-para-cada-persona). En **Folder** (Carpeta), escribe una que no exista: `workspace`.
7. Pulsa **Connect and sync** (Conectar y sincronizar).
8. Te avisa de que esa carpeta no existe todavía. Pulsa **Create and sync**.

La carpeta está vacía, así que Fabric copia ahí las piezas de tu área. En tu área no cambia nada.

**Cuidado:** ¿te pregunta qué lado manda, el área o Git? No sigas. Ahí ya había algo, y uno de los dos se pierde. Pulsa **Cancel**, y empieza otra vez con otra carpeta.

**Qué comprobar:** en tu área hay un botón nuevo, **Source control** (Control de código fuente). Y en GitHub, dentro de `workspace`, están tus piezas.

> **¿GitHub te sale en gris?** No lo has hecho mal: el ajuste de tu organización sigue apagado, y lo enciende quien administra Fabric. Está en el [paso 12](#12-fabric-y-git-para-equipos).

> **¿Otra persona ya la ha conectado?** No la conectes tú otra vez. Haz tu token, y en **Source control** (Control de código fuente), en **Accounts**, pon tu cuenta.

### 14. Guarda, trae y deshaz

<!-- video 6 12:16 -->

*Solo para equipos*

En tu área, el botón **Source control** (Control de código fuente) lleva un número: cuántas piezas son distintas aquí y en Git. Dentro está todo lo de este paso.

#### 1. Guarda lo tuyo

*Estás en: Fabric*

Guardar en Fabric no guarda en Git. Para eso:

1. Pulsa **Source control** (Control de código fuente), y abre **Changes** (Cambios).
2. Marca las piezas que quieres guardar.
3. Escribe un comentario. Es el nombre de la versión: uno que entendáis todos.
4. Pulsa **Commit** (Confirmar).

Ya tienes otra versión, y ya está en GitHub: aquí no hay que subirla después. Una cosa: guardar el modelo en Git está en vista previa, y Microsoft lo puede cambiar.

#### 2. Trae lo de los demás

*Estás en: Fabric*

¿Ha guardado otra persona? Tráelo a tu área:

1. En **Source control** (Control de código fuente), abre **Updates** (Actualizaciones).
2. Pulsa **Update all** (Actualizar todo), y después **Update** (Actualizar).

Lo trae todo, también lo que hayan borrado. Hasta que no lo hagas, **Commit** sale apagado.

#### 3. Deshaz, con cuidado

<!-- video 6 12:53 -->

*Estás en: Fabric*

En **Changes** (Cambios) hay otro botón: **Undo** (Deshacer). No vuelve a una versión antigua. Solo quita lo que ha cambiado desde la última vez que tu área y Git fueron iguales, también si lo cambió otra persona.

| La pieza que marcas | Qué hace con ella |
|---|---|
| Ya estaba en Git | ✓ Vuelve a como estaba |
| Es nueva, y aún no la has guardado en Git | ✗ La borra entera. En Git no hay ninguna copia a la que volver |

**Cuidado:** antes te hace marcar una casilla que lo avisa: «I understand that workspace items may be deleted and can't be restored». Quiere decir que se pueden borrar piezas, y que no se recuperan. Cuando la veas, párate, y mira qué pieza es.

> **¿Y volver a la versión de hace un mes?** En un cuaderno, abre **History** (Historial), elige la de ese día, y pulsa **Restore** (Restaurar). Para el área entera no hay ningún botón. Se hace en el repositorio, con `git revert`, y después se trae con **Update all** (Actualizar todo). La primera vez, mejor con ayuda.

> **¿Has borrado un lakehouse sin querer?** No empieces por **Undo**: lo trae vacío. En tu área, arriba a la derecha, abre **Recycle bin** (Papelera de reciclaje). Elige el lakehouse, y pulsa **Restore** (Restaurar): vuelve con sus datos. ¿Lo habías compartido? Compártelo otra vez. No lo dejes para luego: de fábrica, son solo tres días. Está contado en la [etapa 7](#17-lo-que-vuelve-y-lo-que-no).

#### 4. Si habéis tocado la misma pieza

<!-- video 6 13:30 -->

*Estás en: Fabric*

Cambias una pieza en tu área y, mientras tanto, alguien cambia la misma en Git. Eso es un **conflicto**. Fabric no sabe cuál es la buena, y al traer los cambios te pregunta, en **Resolve conflicts** (Resolver conflictos). Se elige la pieza entera:

| Eliges | Qué pasa |
|---|---|
| **Accept incoming changes** (Aceptar cambios entrantes) | Entra lo de la otra persona. Lo tuyo se pierde |
| **Keep current content** (Mantener el contenido actual) | Se queda lo tuyo. Al guardarlo, tapas lo de la otra persona |

Antes de elegir, habla con la otra persona, y copia tu código en otro sitio, por si acaso.

¿Cómo se evita? Haz cambios pequeños, guarda a menudo, y trae lo de los demás antes de empezar.

**Qué comprobar:** después de guardar, o de traer, el número de **Source control** baja. A cero, tu área y Git son iguales.

### 15. Un área para cada persona

<!-- video 6 14:09 -->

*Solo para equipos*

Piensa en un documento que ya usa todo el mundo. No pruebas ideas encima: haces un borrador aparte. Y antes de pasarlo a limpio, alguien lo lee. En Git, eso tiene dos nombres:

- **Rama (branch).** Una copia aparte de tus piezas, para probar sin tocar la buena. La principal, la que vale, suele llamarse `main`. *Como un borrador.*
- **Pull request.** Pides que miren tus cambios, para juntarlos con la principal. Se hace en GitHub, o en Azure DevOps, no en Fabric. *Como pedir que te lean el borrador antes de pasarlo a limpio.*

Un área de Fabric mira a una sola rama. Si dos personas tocan la misma, se pisan. Por eso, **una rama y un área para cada persona**. Son seis puntos, y el orden importa: en medio hay dos trampas.

#### 1. Crea tu rama y tu área

<!-- video 6 14:37 -->

*Estás en: Fabric*

> **¿Tu proyecto se montó con una guía más antigua?** Es tu caso si has tenido que actualizarla para llegar aquí. Antes de empezar, quien lo montó tiene que escribir a Claude: «vuelve a montar el modelo de Ventas café». Si no, en el punto 4 puede salir «Cambios pendientes», y no podrás cambiar la dirección.

1. En el área de siempre, guárdalo todo en Git. Tu rama sale de la última versión guardada.
2. Pulsa **Source control** (Control de código fuente), y después **Branches** (Ramas) y **Branch out**.
3. Elige que el área sea **nueva**, y pon dos nombres: el de la rama y el del área. Por ejemplo, `total-por-mes` y `Mis pruebas`.
4. No marques **Select items individually**. Así vienen todas las piezas.
5. Pulsa **Branch out**. Tarda unos minutos, y Fabric te lleva a tu área nueva.

Llegan las piezas, y no los datos. Tendrás que cargarlos allí también. Pero no lances nada todavía: antes, el punto 2.

**Cuidado:** que sea un área nueva. En una que ya usas, puede borrar lo que no esté en Git.

> **¿No te deja?** Hace falta permiso para crear áreas de trabajo, y una capacidad para la tuya. Pídeselo a quien administra Fabric.

#### 2. Mira dónde escribe cada cuaderno

<!-- video 6 15:03 -->

*Estás en: Fabric*

**Cuidado:** es la trampa más grave de esta etapa. Un cuaderno que hiciste tú, a mano, puede seguir escribiendo en el lakehouse del área de siempre. Lo lanzas en tu área nueva, para probar, y cambias los datos de todos. Y no sale ningún error.

Los cuadernos de esta guía, déjalos como están: buscan el lakehouse de su propia área. Con los que has hecho tú, haz esto antes de lanzarlos:

1. Abre el cuaderno en tu área nueva. A la izquierda está su lakehouse. Se llama igual en las dos áreas: por el nombre no se sabe cuál es.
2. Quítalo con la **X**. No lo borras: solo lo sueltas de ese cuaderno.
3. Pulsa **Add lakehouse**, y mira la columna **Location**. Elige el que está en tu área nueva.
4. Ponle la chincheta. Así, el cuaderno escribe en ese.
5. ¿El cuaderno estaba en marcha? Reinicia su sesión.

¿Hay en el código alguna dirección que empieza por `abfss`? Esa no cambia sola: corrígela a mano.

Y mira también el horario. Abre el pipeline de tu área nueva, y pulsa **Schedule** (Programación). Puede llegar encendido, y cargaría solo cada noche. ¿Lo está? Pulsa **Desactivar**, y mira que ponga «Inactivo». Y después, no guardes en Git ese pipeline: podrías apagar también el de todos.

> **¿Tu gold se guarda en un warehouse, en una base de datos SQL o en otro lakehouse?** Entonces el cuaderno de gold de la guía sí lleva escrita la dirección, y es la de siempre. No lances la carga en tu área nueva, aunque lo pidan los puntos 3, 4 y 5: puede escribir en la tabla de todos.

> **¿Tienes un Dataflow?** Su destino tampoco cambia solo. Ábrelo, y mira dónde escribe.

#### 3. Carga solo el primer día

*Estás en: Fabric*

En tu área nueva no hay datos. Sube los del primer día, y nada más. Es a propósito: así tu total sale distinto del de siempre, y en el punto 4 sabes cuál estás viendo.

No se lo pidas a Claude: él trabaja en el área de siempre, y lo cargaría allí. El primer día son **dos ficheros**, las ventas y los productos. Desde la etapa 4, los cuadernos solo miran los que tienen un nombre especial, así que prepáralos antes, en tu ordenador:

1. Abre la carpeta de tu proyecto, y dentro, la carpeta `batches`. Ahí hay una copia de cada fichero que ha cargado Claude.
2. Copia `ventas.csv` y `productos.csv` en tu escritorio.
3. Cambia el nombre a esas dos copias. ¿En tu ordenador no se ve el `.csv` del final? Está escondido: no lo escribas, o saldría dos veces. El nombre tiene que ser este, letra por letra:

| Fichero | Su nombre nuevo |
|---|---|
| `ventas.csv` | `ventas__20260901T000000_000000000001.csv` |
| `productos.csv` | `productos__20260901T000000_000000000001.csv` |

Ahora, en Fabric, en tu área nueva:

1. Abre el lakehouse, `ventas_cafe_data`.
2. A la izquierda, en los tres puntos de **Files**, pulsa **New subfolder** (Nueva subcarpeta). Llámala `landing`, y pulsa **Create** (Crear).
3. Haz lo mismo en `landing`: dentro, una carpeta que se llame `new`.
4. En `new`, pulsa los tres puntos, **Upload** (Cargar) y **Upload files** (Cargar archivos). Elige tus dos ficheros, y pulsa **Upload**.
5. Abre el pipeline, `ventas_cafe_pipeline`, y pulsa **Run** (Ejecutar). ¿Se abre un panel que pregunta por `full`? Ponlo en `true`, porque es tu primera carga, y pulsa **Aceptar**.

**Qué comprobar:** el pipeline acaba en verde. ¿Falla en bronze? Mira los nombres de los dos ficheros: detrás de la tabla van dos guiones bajos, y `.csv` sale una sola vez.

> **¿No tienes la carpeta `batches`?** Está solo en el ordenador de quien montó el proyecto, y solo si hizo la etapa 4. Pídele los ficheros, o bájalos tú: están en el lakehouse del área de siempre. En **Files**, abre `landing` y, en los tres puntos de cada uno, pulsa **Download** (Descargar). El del segundo día está ahí dentro, en la carpeta `loaded`.

> **¿Solo has hecho la etapa 2?** Los nombres se quedan como están, y los dos ficheros van en `landing`, sin la carpeta `new`. Y como tu proyecto solo tiene ese día, tu total saldría igual en las dos áreas. Antes de subir `ventas.csv`, ábrelo, y cambia las unidades de una venta. Así, en el punto 4, si tu informe da 18.751,9, es que lee los datos de siempre.

#### 4. Mira de dónde lee el modelo

<!-- video 6 15:44 -->

*Estás en: Fabric*

Queda otra trampa, y está al leer. El modelo lleva escrita la dirección de sus datos, y esa dirección viaja con él. Así que tu informe nuevo puede seguir leyendo los datos de todos. Tampoco sale ningún error: ves números, y parecen buenos.

Primero, actualiza el modelo, porque acaba de llegar. En tu área nueva, en los tres puntos de `ventas_cafe_model`, pulsa **Refresh now** (Actualizar ahora). Sin eso, el informe puede dar un error. Después, abre el informe, y mira Ventas:

| Ventas dice | Qué quiere decir |
|---|---|
| 18.751,9 | ✓ Lee tus datos: solo hay un día |
| 19.004,1 | ✗ Lee los del área de siempre. Cambia la dirección |

**Qué comprobar:** tu informe da 18.751,9.

¿Te sale? Entonces ya puedes subir el segundo día: es el otro fichero de `batches`, el que ya tiene un nombre largo. Súbelo a `new` tal cual, y pulsa **Run** (Ejecutar) en el pipeline. Esta vez, deja `full` en `false`, y pulsa **Aceptar**. Al acabar, recarga la página del informe: tiene que decir 19.004,1. Ahora sí está bien, porque ya tienes los dos días.

> **¿Cómo se cambia la dirección?** Se hace en el modelo de tu área nueva, con sus dos códigos. Hazlo despacio:
>
> 1. Abre el lakehouse de tu área nueva, y mira la dirección del navegador. Detrás de `groups/` está el código del área, y detrás de `lakehouses/`, el del lakehouse. Copia los dos.
> 2. Vuelve a tu área. En los tres puntos de `ventas_cafe_model`, pulsa **Open** (Abrir) y, dentro, **Open semantic model** (Abrir modelo semántico).
> 3. Arriba a la derecha pone **Viewing** (Visualización). Cámbialo ahora a **Editing** (Edición): si no, no te deja guardar nada. Si sale un aviso verde, es normal: Fabric cambia el formato del modelo.
> 4. Abajo, abre **TMDL view** (Vista TMDL): es el modelo, escrito como un texto. Microsoft todavía la está probando. La primera vez, una ventana te la presenta: pulsa **Probar ahora**.
> 5. A la derecha, en **Data** (Datos), abre la pestaña **Model** (Modelo). Despliega Expresiones, y arrastra `OneLake` al centro. Sale un texto corto, con la dirección dentro.
> 6. Copia esa dirección en un fichero aparte: la necesitas cuando juntes tu cambio.
> 7. Cambia sus dos códigos por los tuyos, y no toques nada más. Pulsa **Preview** (Vista previa), mira la diferencia, y pulsa **Apply** (Aplicar).
> 8. Vuelve al área y, en los tres puntos del modelo, pulsa **Refresh now** (Actualizar ahora). Después, abre otra vez el informe.
>
> La dirección es así. Primero va el código del área, y después el del lakehouse:
>
> ```text
> https://onelake.dfs.fabric.microsoft.com/CODIGO-DEL-AREA/CODIGO-DEL-LAKEHOUSE
> ```

> **¿Sale «Cambios pendientes»?** Seguramente, el modelo se montó con una guía más antigua. Quien lo montó tiene que [actualizar la guía](#1-actualiza-la-guía-y-abre-un-chat-nuevo), abrir un chat nuevo, y escribir: «vuelve a montar el modelo de Ventas café». Claude lo monta en el área de siempre. Después, guárdalo allí en Git, y vuelve al punto 1, con otra rama y otra área.

#### 5. Haz tu cambio

*Estás en: Fabric*

Tu área ya está lista, y lee tus datos. Haz ahora tu cambio, aquí y a mano: en el informe, en el modelo o en un cuaderno. No se lo pidas a Claude: lo cambiaría en el área de siempre. ¿Es un cuaderno? Se cambia como en el [paso 5](#1-cambia-el-cálculo), pero no repitas aquel cambio: metía el IVA dentro de Ventas, y desde aquí acabaría en el proyecto de todos.

¿Has cambiado un cuaderno? Abre otra vez el pipeline, y pulsa **Run** (Ejecutar). ¿Te pregunta por `full`? Ponlo en `true`, y pulsa **Aceptar**: si no, el informe no se entera.

**Qué comprobar:** abre el informe de tu área nueva, y recarga la página: ahí tiene que estar tu cambio. Los demás siguen con el suyo, el de siempre.

#### 6. Junta tu cambio

<!-- video 6 16:14 -->

*Estás en: Fabric*, *Estás en: GitHub*

Tu área era para probar. ¿El cambio está bien? Pásalo al proyecto de todos:

1. Las direcciones que cambiaste eran solo para tu área, y el horario que apagaste, también. ¿En una pieza solo has cambiado eso? No la marques al guardar. ¿Has cambiado algo más? Ponle antes la dirección de siempre: si no, todos acabarían leyendo tus datos.
2. En **Source control** (Control de código fuente), marca tus piezas y pulsa **Commit** (Confirmar). Va a tu rama, no a `main`.
3. En GitHub, abre el repositorio. Sale un aviso con tu rama: pulsa **Compare & pull request**. ¿No sale? En **Pull requests**, pulsa **New pull request**, y elige tu rama.
4. Mira que en **base** ponga `main`. Escribe qué has cambiado, y pulsa **Create pull request**.
5. Pide a otra persona que lo lea. Cuando dé el visto bueno, pulsad **Merge pull request** y **Confirm merge**: tu rama se junta con `main`.
6. En Fabric, en el **área de siempre**, pulsa **Source control** (Control de código fuente), y abre **Updates** (Actualizaciones). Pulsa **Update all** (Actualizar todo), y después **Update** (Actualizar). Sola no se actualiza.
7. ¿Ha cambiado cómo se calcula algo? Repite allí la [carga completa](#8-repite-la-carga-completa): abre su pipeline, y pulsa **Run** (Ejecutar). ¿Te pregunta por `full`? Ponlo en `true`, y pulsa **Aceptar**.

**Cuidado:** si has vuelto a poner la dirección de siempre en un cuaderno, no lo lances más en tu área nueva. Escribiría en los datos de todos.

**Qué comprobar:** en el área de siempre está tu cambio, y el total es el que esperabas.

> **¿Qué hago con mi área nueva?** Ya la puedes borrar. Ábrela, mira que es la tuya y, en **Workspace settings** (Configuración del área de trabajo), en **General**, abajo del todo, pulsa **Remove this workspace** (Quitar esta área de trabajo).

> **¿Usáis Azure DevOps?** La pull request se hace allí, en **Repos** y **Pull requests**. Se junta con el botón **Complete**.

> **¿Se puede obligar a que alguien lo lea?** En un repositorio privado, con la cuenta gratuita, no. Es un acuerdo entre vosotros.

### 16. Los otros ficheros

<!-- video 6 16:46 -->

<!-- group Para acabar -->

*Solo para quien usa Power BI Desktop o un warehouse, o prepara un examen*

No hay que aprenderlos: basta con reconocerlos cuando te salgan. Para usarlos, ve a la [etapa 15](#7-tu-proyecto-en-ficheros-de-texto). **Power BI Desktop** es el Power BI de tu ordenador, y sus ficheros son estos cuatro:

| Fichero | Qué es |
|---|---|
| `.pbix` | El de siempre: todo en un bloque, y casi siempre con los datos dentro. Con él, Git no te enseña qué línea ha cambiado |
| `.pbip` | Lo mismo, abierto en carpetas y ficheros de texto. Es el bueno para Git |
| `.pbit` | Una plantilla: el informe montado, sin datos. Un molde de tarta, para empezar siempre igual |
| `.pbids` | Una tarjeta con la dirección de los datos, pero sin la llave. Quien la abre ya sabe adónde conectarse |

> **¿Cómo se guarda un `.pbip`?** En **File → Save as** (Archivo → Guardar como), y de tipo, `.pbip`. Dentro hay una carpeta, `.pbi`, con una copia de los datos. Git no la sube, pero si le mandas la carpeta entera a alguien, va dentro.
>
> ¿Y el informe del café? Su modelo lee los datos de Fabric, sin copiarlos: se llama **Direct Lake**. Con ese, es en **File → Export** (Archivo → Exportar), y ahí, **Power BI Project**. Está en vista previa. Y cuidado: lo que cambias en Desktop cambia en Fabric al momento. Hazlo con un modelo de pruebas.

> **¿Cómo se hace un `.pbit`?** En **File → Export → Power BI template** (Archivo → Exportar → Plantilla de Power BI). No lleva datos, pero un filtro sí guarda su valor: si filtraste por un cliente, su nombre va dentro.

> **¿Cómo se hace un `.pbids`?** En **File → Options and settings → Data source settings** (Archivo → Opciones y configuración → Configuración de origen de datos). Elige el origen, y pulsa **Export PBIDS**. Solo admite un origen, y no lleva ninguna contraseña. Por dentro es así:
>
> ```json
> {
>   "version": "0.1",
>   "connections": [
>     {
>       "details": {
>         "protocol": "tds",
>         "address": { "server": "TU-SERVIDOR", "database": "TU-BASE-DE-DATOS" }
>       },
>       "options": {},
>       "mode": "DirectQuery"
>     }
>   ]
> }
> ```

Y te van a salir tres nombres más:

| Nombre | Qué es |
|---|---|
| Modelo compartido | Un solo modelo para muchos informes. Así, Ventas quiere decir lo mismo en todos |
| XMLA | La puerta de servicio del modelo. Por ahí entran otros programas, a mirarlo o a cambiarlo |
| Proyecto de base de datos (`.sqlproj`) | El plano de la casa: dice qué tablas hay, y cómo son. Las filas no van |

> **¿Cómo se comparte un modelo?** En Fabric, pulsa los tres puntos del modelo y **Manage permissions** (Administrar permisos), y dale a la otra persona el permiso **Build**. Ella lo encuentra en Power BI Desktop, en **Home → Get data → Power BI semantic models**. No lo borres después: sus informes dejarían de funcionar.

> **¿Cómo entran otros programas, con XMLA?** Con la dirección de tu área: `powerbi://api.powerbi.com/v1.0/myorg/Pruebas`. La tienes en **Workspace settings** (Configuración del área de trabajo), en **Workspace Connection**. La usan programas como SSMS, Tabular Editor o DAX Studio. El área tiene que tener capacidad.

> **¿Tienes un warehouse, o una base de datos SQL?** Ahí, el plano sirve de mucho: al publicarlo, se compara con la base de datos, y se cambia solo lo distinto. Y no tienes que escribirlo tú. Si unes a Git un área con un warehouse, como en el [paso 13](#13-une-tu-área-con-un-repositorio), lo escribe Fabric. Está en vista previa. El café usa un lakehouse, y no lo necesita.

**¿Preparas un examen?** El control de versiones entra en los dos, el DP-700 y el DP-600. El proyecto de base de datos, en el DP-700. Y los ficheros de Power BI Desktop, el modelo compartido y XMLA, en el DP-600.

### 17. Tu caso, y los seis errores

<!-- video 6 18:12 -->

*Solo para leer*

Si te has perdido entre tantas maneras, busca tu caso:

| Tu caso | Tu camino |
|---|---|
| Trabajas a solas | Versiones con Claude, en tu carpeta: [paso 4](#4-guarda-la-primera-versión). Y si quieres, una copia en GitHub: [paso 10](#10-crea-tu-repositorio-en-github) |
| Trabajas en equipo | Fabric unido a Git, y un área para cada persona: [paso 12](#12-fabric-y-git-para-equipos) |
| Tu empresa usa Azure DevOps | Lo mismo, con Azure DevOps en vez de GitHub, y sin token |
| Haces los informes en Power BI Desktop | Guárdalos como `.pbip` |
| Tienes un warehouse | Fabric unido a Git: el plano lo escribe él |

Y estos son los seis errores típicos:

| El error | Qué pasa, y qué hacer |
|---|---|
| Creer que Git guarda los datos | Guarda el código. Los datos vuelven con la carga completa |
| Un repositorio público | Lo puede leer cualquiera. Privado, desde el primer día |
| Una contraseña en un cuaderno | Su sitio es la conexión, en Fabric. ¿Ya la has guardado en Git? Cámbiala |
| Pulsar **Undo** en una pieza nueva | La borra. Antes, guárdala en Git |
| Dos personas en la misma área y la misma rama | Se pisan. Cada una, en la suya |
| Cargar en tu área nueva sin mirar dónde escribe | Puedes cambiar los datos de todos. Mira antes en qué lakehouse |

### 18. La chuleta

<!-- video 6 19:12 -->

*Solo para leer*

Para todo vale el mismo comando, `/fabric-starter:save-versions`. ¿No te acuerdas de él? Díselo con tus palabras: también te entiende.

| Quieres… | Díselo así |
|---|---|
| Guardar cómo está hoy | «Guarda una versión», y le pones un nombre |
| Saber qué ha cambiado | «¿Qué ha cambiado desde la última versión?» |
| Ver todas tus versiones | «Enséñame el historial» |
| Volver a lo que funcionaba | «Vuelve a la versión 1, y repite la carga completa» |
| Tener una copia fuera | «Sube mis versiones a GitHub» |

Ya sabes guardar una versión, ver qué ha cambiado y volver atrás. Y recuerda la regla: vuelve el código, pero los datos se cargan otra vez.

¿Y el IVA? Hacía falta, pero en su sitio: un total nuevo, sin tocar Ventas. Y sin romper el informe que todos miran. Eso es la [etapa 9](#9-de-pruebas-a-producción).

## 9. De pruebas a producción

Son las nueve. Estás cambiando gold, y la gestoría abre el informe justo entonces: ve los números a medias. Al acabar esta etapa tienes dos áreas, una para probar y otra para la gente. Y lo que pruebas en una, lo llevas a la otra con una frase.

Cambias en Pruebas → Lo compruebas → Lo llevas a Producción

**Probado en Fabric,** menos crear el área en la web (paso 3), abrirla a los demás y el correo de los fallos (en el 7 y el 8), y publicar desde Git (17 a 20). ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas un proyecto acabado, con su informe y su pipeline. Aquí seguimos con el café: su informe dice 19.004,1 de Ventas. ¿Solo has hecho la [etapa 2](#2-tu-primer-proyecto)? También te vale, con otro total: 18.751,9. ¿Tu área no se llama Pruebas? Donde ponga Pruebas, piensa en la tuya.

El comando de esta etapa es nuevo: `/fabric-starter:to-production`. ¿Escribes `/` en el chat, y no sale? Tu guía es antigua: [actualízala](#1-actualiza-la-guía-y-abre-un-chat-nuevo).

No te hacen falta todos los pasos. Depende de con quién trabajas:

| Tu caso | Tus pasos |
|---|---|
| Trabajas a solas | Del 1 al 13. Después, del [21](#21-vuelve-a-la-última-versión-buena) al 27 |
| Sois un equipo | Lo mismo, y además del [14](#14-con-botones-la-canalización-de-implementación) al 20: otras maneras de llevar los cambios, con botones o desde Git. En el [23](#23-cuál-es-el-tuyo) eliges la vuestra |

### 1. Qué viaja, y qué no

<!-- video 7 1:56 -->

<!-- group Dos cocinas -->

*Solo para leer*

Hasta ahora has tenido un área, y ahí lo has hecho todo: montar, probar y enseñar. Es como cocinar encima de la mesa del cliente. Cada error lo ve la gente, y a veces antes que tú.

Un restaurante tiene dos cocinas. Tú vas a tener lo mismo:

- **Pruebas.** El área donde cambias cosas, y las miras antes que nadie. Es la que ya tienes. *Como la cocina donde se prueban las recetas.*
- **Producción.** El área que usa la gente. Ahí solo llega lo que ya has comprobado. *Como la cocina que da de comer a los clientes.*
- **CI/CD.** Llevar los cambios de pruebas a producción, sin romper nada. Son unas siglas en inglés, y las vas a oír mucho. *Como pasar un plato a la carta cuando ya te sale bien.*

¿Y qué pasa de una a otra? La receta, y no el plato:

| Qué | ¿Viaja? |
|---|---|
| Los cuadernos, el modelo, el informe y el pipeline | ✓ sí |
| Lo que deja ver cada rol, y las descripciones | ✓ sí, van dentro de las piezas |
| Los datos | ✗ no: cada área tiene su lakehouse, que es su nevera, y se llena aparte |
| Las personas: quién abre el informe, y quién está en cada rol | ✗ no: las pones tú, allí |
| El horario, el sello (la marca que dice: este es el bueno) y el contacto (a quién preguntar) | ✗ no: también los pones allí |

> **¿Por qué no se copian los datos?** Porque un error en los datos de Pruebas llegaría a la gente. Cada área carga los suyos, de los mismos ficheros o de la misma conexión.

### 2. ¿Cuántas áreas te hacen falta?

<!-- video 7 2:30 -->

*Solo para leer*

| Tu caso | Cuántas |
|---|---|
| El informe solo lo miras tú | Una. Con guardar versiones, como en la [etapa 8](#8-tus-versiones-con-git), te basta |
| Lo miran otras personas | Dos: Pruebas y Producción. Es lo mínimo que recomienda Microsoft |
| Alguien tiene que dar el visto bueno antes | Tres: una más en medio, para que esa persona lo mire |

En el café son dos, y es lo que monta Claude. ¿Te hacen falta tres? Mira el [paso 14](#14-con-botones-la-canalización-de-implementación): esa herramienta ya viene con tres paradas.

**¿Pagas el doble?** No tiene por qué. Las dos áreas pueden usar la misma **capacidad**, que es la potencia que pagas. El espacio que ocupan los datos sí va aparte, y hay que contarlo dos veces.

**Cuidado:** si comparten la potencia, una prueba muy grande la nota también Producción. Déjala para cuando nadie esté mirando el informe.

### 3. Crea el área de Producción

<!-- video 7 3:11 -->

<!-- group Monta Producción con Claude -->

*Estás en: Fabric*

Este paso solo lo puedes hacer tú, y es un minuto. Es lo mismo que hiciste para crear Pruebas, en la [etapa 1](#2-crea-tu-área-de-trabajo).

![Un área para Producción, en cuatro pasos. Uno: Áreas de trabajo, a la izquierda, y Nueva área de trabajo. Dos: su nombre, Producción. Tres: Avanzado, con la misma capacidad que Pruebas. Cuatro: Aplicar. Déjala vacía: las piezas las pone Claude.](../images/workspace-es.svg)

1. Entra en [Fabric](https://app.fabric.microsoft.com). A la izquierda, pulsa **Workspaces** (Áreas de trabajo), y después **New workspace** (Nueva área de trabajo).
2. Ponle un nombre: `Producción`. Si ya lo usa alguien, añade el tuyo, como `Producción Ana`.
3. Abre **Advanced** (Avanzado), y elige lo mismo que en Pruebas: el mismo tipo, y la misma capacidad. Viene marcado **Power BI Pro**, así que cámbialo: con la prueba gratuita es **Fabric Trial** (Prueba de Fabric).
4. Pulsa **Apply** (Aplicar).

No metas nada dentro. Las piezas las pone Claude.

**Qué comprobar:** pulsa **Workspaces** otra vez. En la lista salen las dos, Pruebas y Producción, y la nueva está vacía.

> **¿No te acuerdas de qué capacidad usa Pruebas?** Abre el área Pruebas y pulsa **Workspace settings** (Configuración del área de trabajo), arriba a la derecha. Está en **Workspace type** (Tipo de área de trabajo).

> **¿No te deja crearla?** Pregunta a quien lleva Fabric en tu empresa. Puede darte permiso, o crearla y ponerte como **Admin** (Administrador).

> **¿Usas la prueba gratuita?** Para aprender, es perfecta. Pero dura 60 días, y Microsoft dice que no es para producción. Antes de que la gente dependa de este informe, pregunta en tu empresa por una capacidad de pago.

### 4. Pide el plan

<!-- video 7 3:36 -->

*Estás en: VS Code · el chat de Claude*

¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pega este comando. Quiere decir «a producción». Si Claude no te pregunta con qué proyecto, díselo tú: «con Ventas café».

```
/fabric-starter:to-production
```

> **Claude:** ¿Con qué proyecto trabajamos?
>
> **Tú:** Ventas café
>
> **Claude:** ¿A qué área lo llevo? Créala vacía, y dime su nombre.
>
> **Tú:** Producción

Con eso te enseña el plan. Primero, una tabla:

| Qué | En Producción |
|---|---|
| Las piezas | se crean, con el mismo nombre |
| Los datos | entran otra vez, de tus ficheros |
| Quién lo ve, y el horario | los pones tú, allí |

Y debajo, qué piezas son, y qué ficheros entran:

> **Claude:** Las piezas son siete: el lakehouse, el cuaderno de bronze, el cuaderno de silver, el cuaderno de gold, el modelo, el informe y el pipeline.
>
> Entran estos ficheros: ventas.csv, ventas_dia_2.csv y productos.csv.
>
> Este es el plan. Todavía no ha cambiado nada. ¿Lo monto?

Todavía no le contestes. Léelo despacio.

**Qué comprobar:** el plan nombra el lakehouse, los tres cuadernos, el modelo, el informe y el pipeline. Y están todos tus ficheros.

> **¿Te sale algo más en el plan?** Es normal:
>
> | Si además te sale… | Quiere decir |
> |---|---|
> | Ocho piezas, y no siete | La octava es el cuaderno que cuida las tablas, el de la [etapa 4](#13-cuida-las-tablas) |
> | Que lo que deja ver cada rol viaja dentro del modelo | Tienes roles, los de la [etapa 6](#6-quién-ve-qué). Las personas de cada rol las pones tú, allí |
> | Un aviso de que Pruebas tiene un horario | No viaja. Lo arreglas en el [paso 8](#8-ponla-en-marcha-cada-noche) |
> | Que los datos en directo se quedan en Pruebas | Las piezas de la [etapa 5](#5-datos-en-directo), de momento, no viajan |
> | Que los datos entran por la misma conexión | Tus datos no son ficheros. No tienes que hacer nada |

> **¿Tu resultado va a un warehouse que ya tenías?** Claude se para, y no monta nada: las dos áreas escribirían en el mismo sitio. Te pregunta a dónde va lo de Producción. Lo más fácil es contestarle: «a uno nuevo».

> **¿Dice que a Pruebas le falta algo?** Hay un paso sin acabar, o hecho antes del último cambio. Termínalo primero en Pruebas, mira su informe, y vuelve aquí.

### 5. Di que sí, y espera

<!-- video 7 4:06 -->

*Estás en: VS Code · el chat de Claude*

> **Tú:** Sí
>
> **Claude:** Va bien. Lleva más de lo que cabe en una orden, así que sigo desde donde estaba.

No es un botón que copia. Claude monta cada pieza otra vez, una a una, en el área nueva. Así, cada una nace ya sabiendo cuál es su cocina.

Es la espera más larga de esta etapa: hace seguido lo que hiciste en las etapas 2 y 4. Con el café son unos 18 minutos, en dos órdenes. Deja la ventana abierta, y vuelve en un rato.

Mientras, mira los ficheros de VS Code. Al lado de la carpeta de tu proyecto hay otra: `Ventas café - producción`. Es la de Producción, y la usa Claude. Ahí no toques nada a mano.

**Qué comprobar:** Claude escribe «Producción está montada». El paso siguiente es leer despacio lo que viene detrás.

> **¿Te pide permiso para ejecutar un programa?** Es el de la guía, el que crea las piezas en Fabric. Pulsa el botón que empieza por **Yes, allow**, o por **Yes, and don't ask again**.

> **¿Se ha cortado, o has cerrado la ventana?** Abre el chat, y escribe «llévalo a producción». Sigue por donde iba, y no hace nada dos veces.

### 6. Dos totales iguales no bastan

<!-- video 7 4:33 -->

*Estás en: VS Code · el chat de Claude*

> **Claude:** Producción está montada: siete piezas, con los mismos nombres.
>
> Lo primero: **ninguna de Producción lee datos de Pruebas**. Lo he mirado pieza a pieza.
>
> Y los totales son iguales en las dos: Ventas 19.004,1, Unidades 8.932 y Líneas de venta 370.
>
> De momento solo la ves tú. ¿Te doy los cinco pasos para compartirla?

Fíjate en el orden, que vale también si un día lo miras sin Claude. Primero, de dónde lee cada pieza. Después, los totales, uno a uno. Y solo entonces, compartir. ¿Por qué no bastan los totales?

Un ejemplo. Alguien abre el informe de Producción y, por error, lo conecta al modelo de Pruebas. Los ficheros son los mismos, así que el total también: 19.004,1 en los dos. En Fabric no se nota nada, y no sale ningún aviso. Hasta que un día cambias algo en Pruebas, y sale en el informe de la gente.

Cada área y cada lakehouse tienen un código que no se repite: su **identificador**. Es como la dirección de un sobre: la carta llega a donde dice la dirección, ponga lo que ponga dentro. Claude abre cada pieza de Producción, y busca si alguna lleva la dirección de Pruebas. Tiene que ser así:

| Pieza | De dónde lee |
|---|---|
| Los tres cuadernos | Del lakehouse de su propia área. Lo buscan por su nombre |
| El modelo | De la tabla de gold de Producción |
| El informe | Del modelo de Producción |
| El pipeline | No lee nada: lanza los cuadernos de Producción |

¿Dudas otro día? Escribe «compara Pruebas y Producción». Claude lo mira otra vez, y no cambia nada.

**Qué comprobar:** Claude dice que ninguna pieza de Producción lee datos de Pruebas. Después, abre el enlace del informe, que Claude te da al final: Ventas dice 19.004,1.

> **¿Solo has hecho la etapa 2?** Tus totales son 18.751,9, 8.806 y 364. Lo que importa es que sean iguales en las dos.

> **¿Dice que hay un fallo, y los totales cuadran?** Ha encontrado justo lo que buscaba: una pieza de Producción que lee algo de Pruebas, como el informe del ejemplo. Te dice cuál es, y te propone llevarla otra vez. Dile que sí, y lo vuelve a mirar.

### 7. Ábrela a los demás

<!-- video 7 5:27 -->

Producción ya funciona, pero solo la ves tú. En este paso se la abres a los demás, y pones su sello y su contacto. En el siguiente van el horario, el fichero de cada día, y cerrar el enlace de Pruebas.

#### 1. Pide los enlaces

*Estás en: VS Code · el chat de Claude*

Al acabar, Claude te ha preguntado si te da los cinco pasos. Dile que sí. ¿Es otro día? Escribe esto:

> **Tú:** Dame los enlaces para compartir Producción

Claude te escribe cinco pasos, con el nombre de cada pieza y sus enlaces. Son los mismos que diste en la [etapa 6](#10-los-cinco-pasos-en-fabric). Ahora, los enlaces van al área de Producción.

> **¿Te pregunta de qué proyecto?** Puede pasar en un chat nuevo, con cualquier frase de esta etapa. Contesta «Ventas café».

#### 2. Da los cinco pasos, en Producción

*Estás en: Fabric*

Mira arriba, en cada página, que estás en el área **Producción**. Dalos en este orden. ¿No te acuerdas de alguno? Pulsa su nombre: ahí lo tienes entero, con su dibujo.

1. **[Crea la tarjeta](#1-crea-la-tarjeta-del-área).** Es la identidad del área. La de Pruebas no vale aquí: cada área tiene la suya. Se llama igual que el área, `Producción`, y su número es otro. Cópialo.
2. **[Dile qué puede leer](#2-dile-qué-puede-leer).** Con ese número, las mismas dos cosas: que entre en el lakehouse de Producción, y que lea solo la tabla de gold, `gold.ventas_resumen`.
3. **[Pon a cada persona en su rol](#3-pon-a-cada-persona-en-su-rol).** Los roles han viajado dentro del modelo, pero están vacíos. ¿No tienes roles? Entonces, quien abra el informe ve todas las filas.
4. **[Haz que el modelo use la tarjeta](#4-haz-que-el-modelo-use-la-tarjeta).** Crea otra conexión, como `Tarjeta de Producción`. La casilla del inicio de sesión único (SSO), déjala también sin marcar: si la marcas, el modelo lee con la cuenta de cada persona, y no con la tarjeta. Elige esa conexión en **Maps to** (Asignación), pulsa **Apply** (Aplicar), y actualiza el modelo.
5. **[Comparte el informe](#5-comparte-el-informe).** Siempre el último.

**Cuidado:** si el modelo no usa la tarjeta, a los demás el informe les sale vacío, o con un error en cada gráfico. Con tu cuenta no lo notas: tú lo ves todo. ¿Ya la usa, y el error te sale también a ti? A la tarjeta le falta un permiso: vuelve a [Dile qué puede leer](#2-dile-qué-puede-leer), y mira que en Producción estén las dos cosas.

**Qué comprobar:** pide a una persona de cada rol que abra el informe de Producción con su cuenta, y te diga qué ve. En el café, a la cocina le salen 10.849,2 de Ventas. A la gestoría, 19.004,1.

> **¿No tienes a nadie?** Sáltate el 3 y el 5, y da los otros tres. Después, abre tú el informe de Producción: Ventas dice 19.004,1.

> **¿Le hiciste otro informe a la barra, en la etapa 6?** Ese no viaja: el comando solo lleva las piezas que montó la guía. [Hazlo otra vez](#3-hazle-otro-informe-a-la-barra), ahora en Producción, y comparte ese con la barra.

#### 3. Pon el sello, y a quién preguntar

*Estás en: Fabric*

¿Pusiste en Pruebas [el sello](#6-pon-el-sello) y [el contacto](#4-pon-a-quién-preguntar) de la etapa 7? No han viajado. Ponlos ahora en Producción, con los mismos pasos. Y en Pruebas, quita el sello del modelo y del informe, en el mismo sitio donde lo pusiste: el bueno es uno solo.

### 8. Ponla en marcha cada noche

<!-- video 7 6:01 -->

Ya la ve la gente. Falta que se llene sola, y que nadie siga mirando la de antes.

#### 1. Pon el horario allí, y quita el de Pruebas

*Estás en: VS Code · el chat de Claude*

El horario de Pruebas no viaja. Pídele otro a Claude, con el nombre del área:

> **Tú:** Quiero que Producción se cargue sola cada noche
>
> **Claude:** Te propongo que Fabric lance el pipeline de Producción cada día a las 03:00. ¿Lo programo así?
>
> **Tú:** Sí, a las 03:00
>
> **Claude:** Programado: cada día a las 03:00.

¿Pruebas tenía un horario, el de la [etapa 4](#10-ponle-un-horario)? Quítalo. Con los dos encendidos, Fabric hace el mismo trabajo dos veces:

> **Tú:** Quita el horario de Pruebas
>
> **Claude:** Quitado. Las tablas y el informe siguen ahí.

#### 2. Pide el correo, también allí

*Estás en: Fabric*

El correo que avisa de un fallo se pone en cada pipeline. El que pusiste en Pruebas no sirve para este:

1. Abre el área **Producción**, y en ella el pipeline, `ventas_cafe_pipeline`.
2. Pulsa **Schedule** (Programación). Está arriba, en la pestaña **Home** (Inicio).
3. En **Failure notifications** (Notificaciones de error), escribe quién recibe el correo, y elígelo: tú, y alguien más. Se guarda solo, en cuanto eliges a la persona: si recargas la página, sigue ahí. ¿Ves un botón **Save** (Guardar)? Entonces, púlsalo.

**Qué comprobar:** en la lista de Producción, la columna **Next refresh** (Próxima actualización) dice cuándo le toca al pipeline: a las 03:00. En la de Pruebas, al lado de su pipeline no pone nada.

#### 3. Sube a Producción el fichero de cada día

*Estás en: VS Code · el chat de Claude*

¿Tus datos son ficheros? Hasta hoy escribías «sube el fichero de hoy». Desde hoy, di también dónde:

> **Tú:** Sube el fichero de hoy a Producción

Pega detrás su ruta. De noche se carga. En Pruebas ya no hace falta, salvo que quieras probar algo con él. Y si tus datos vienen de una conexión, no tienes que hacer nada.

> **¿Solo has hecho la etapa 2?** Sáltate este punto: lo tuyo está en el [paso 12](#12-llega-el-fichero-de-hoy).

#### 4. Cierra el enlace de Pruebas

*Estás en: Fabric*

La gente ya tiene el enlace de Producción: se lo mandaste en el paso 7, al compartir el informe. ¿Tenías compartido también el de Pruebas? Falta cerrarlo, y sin prisa:

1. Mira que no se te olvida nadie: quien miraba el informe de Pruebas tiene que tener el de Producción.
2. ¿Alguien te ha dicho ya que lo abre con su cuenta, y que ve los datos? Si no, espera.
3. Solo entonces, [deja de compartir](#2-luego-deja-de-compartir-el-informe) el de Pruebas. En el área Pruebas, en los tres puntos del informe, pulsa **Manage permissions** (Administrar permisos), y quita los enlaces y a las personas.

**Cuidado:** los roles de Pruebas, si los tienes, no los quites. Van dentro del modelo. Sin ellos en Pruebas, el siguiente viaje los quita también en Producción, y quien tenga el informe lo ve todo.

**Qué comprobar:** la gente abre el informe de Producción. En Pruebas ya solo entras tú, o quien te ayuda a montarlo.

### 9. Haz el cambio en Pruebas

<!-- video 7 6:36 -->

<!-- group Un cambio que viaja -->

*Estás en: VS Code · el chat de Claude*

La gestoría pide un total más: las ventas con el IVA. Díselo a Claude con el nombre del área delante, Pruebas:

> **Tú:** En Pruebas, añade un total: Ventas con IVA, con el 10 %
>
> **Claude:** Ya está, en Pruebas: Ventas con IVA, 20.904,51. Producción no ha cambiado.

Claude cambia tres piezas: el cuaderno de gold, el modelo y el informe. Si te pregunta antes de cada una, dile que sí.

Fíjate: es un total nuevo, al lado. Ventas no se toca. Si metes el IVA dentro de Ventas, cambias un número que la gente ya conoce, y nadie sabe por qué.

**Qué comprobar:** Claude dice 20.904,51, y que Producción no ha cambiado.

> **¿Solo has hecho la etapa 2?** Donde aquí dice 20.904,51, a ti te sale 20.627,09.

### 10. Míralo antes que nadie

<!-- video 7 6:58 -->

*Estás en: Fabric*

Abre el informe de **Pruebas**. El cambio todavía no lo ha visto nadie más, así que este es el momento de encontrar los fallos. Hazte tres preguntas:

1. **¿Se entiende el nombre?** «Ventas con IVA» lo entiende cualquiera. «Total 2», no.
2. **¿Tiene sentido el número?** 19.004,1, más un 10 %, son 20.904,51. Haz la cuenta.
3. **¿Lo de antes sigue bien?** Ventas, 19.004,1. Unidades, 8.932. Líneas de venta, 370.

¿Algo no te gusta? Pídeselo a Claude, y vuelve a mirarlo. Las veces que quieras: la gente sigue viendo Producción, como estaba.

**Qué comprobar:** el informe de Pruebas tiene cuatro totales. El de Producción, tres.

> **¿Ya tienes cuatro totales, y añades otro?** Se calcula igual, y está en el modelo. Pero el informe de esta guía solo enseña los cuatro primeros. Dile a Claude cuáles quieres ver.

### 11. Guarda una versión, y llévalo

<!-- video 7 7:15 -->

*Estás en: VS Code · el chat de Claude*

Antes de llevarlo, elige el momento. A las nueve, no: la gestoría está mirando. Mientras viaja el cambio, al informe de Producción le pueden faltar números. Mejor cuando nadie lo mire.

Y guarda una versión. Es tu vuelta atrás, si algo sale mal:

> **Tú:** Guarda una versión: Ventas con IVA
>
> **Claude:** Versión 4, guardada: Ventas con IVA.

Si no hiciste la [etapa 8](#8-tus-versiones-con-git), la tuya es la versión 1. Ahora sí:

> **Tú:** Llévalo a producción
>
> **Claude:** Este es el plan. Todavía no ha cambiado nada:
>
> - Cambian tres piezas: el cuaderno de gold, el modelo y el informe.
> - Las otras cuatro piezas se quedan como están.
> - Totales nuevos: Ventas con IVA.
>
> ¿Lo llevo?
>
> **Tú:** Sí
>
> **Claude:** Llevado. He cambiado tres piezas, y las otras cuatro no se han tocado. Ninguna de Producción lee datos de Pruebas. Y los cuatro totales son iguales en las dos: Ventas con IVA, 20.904,51.

Esta vez es más corto: solo viaja lo que ha cambiado. Estas tres piezas tardan entre seis y siete minutos. Una sola, entre tres y cinco.

**Qué comprobar:** abre el informe de Producción. Hay cuatro totales, y Ventas sigue en 19.004,1.

> **¿Ya la habías compartido?** El modelo se ha escrito otra vez, así que Claude te pregunta si mira que los demás sigan viendo sus datos. Dile que sí. ¿Tienes roles? Míralo también tú: en Fabric, en los tres puntos del modelo de Producción, pulsa **Security** (Seguridad). Cada persona tiene que seguir en el suyo.

> **¿Has cambiado algo a mano en Pruebas?** Un gráfico en el informe, por ejemplo. También viaja, y el plan te lo dice. ¿Has añadido una página? Antes de guardar, vuelve a la primera: el informe se abre por la que tenías delante.

> **¿Te dice que no hay nada que llevar?** Producción ya está como Pruebas. ¿Seguro que hiciste el cambio en Pruebas, y no en otro proyecto?

> **¿Pregunta por una pieza que alguien ha cambiado en Producción?** Si llevas la tuya, ese cambio se pierde. ¿Lo quieres guardar? Hazlo también en Pruebas. ¿Se puede perder? Díselo: antes de llevar la tuya, Claude guarda una copia en la carpeta de Producción.

### 12. Llega el fichero de hoy

<!-- video 7 7:48 -->

*Estás en: VS Code · el chat de Claude*

Ahora, un día cualquiera. El café trae el fichero del tercer día, con cuatro ventas. Va a Producción, y solo allí:

> **Tú:** Haz la prueba del tercer día, en Producción
>
> **Claude:** Producción ha sumado las cuatro ventas de hoy: 19.092,1. Pruebas sigue en 19.004,1. Si Producción leyera los datos de Pruebas, su número no se habría movido.

Así quedan las dos:

| Total | Pruebas | Producción |
|---|---|---|
| Ventas | 19.004,1 | 19.092,1 |
| Unidades | 8.932 | 8.976 |
| Líneas de venta | 370 | 374 |
| Ventas con IVA | 20.904,51 | 21.001,31 |

Esta es la prueba de verdad: cada área tiene sus datos. ¿Y si ahora las comparas?

> **Tú:** Compara Pruebas y Producción
>
> **Claude:** Producción tiene un fichero más, `ventas_dia_3.csv`. Los totales ya no son iguales, y está bien: cada área tiene sus datos. Los de Producción cuadran con sus propios ficheros. Si quieres volver a compararlos, carga ese fichero también en Pruebas.

**Qué comprobar:** abre los dos informes. El de Producción dice 19.092,1, y el de Pruebas sigue en 19.004,1.

> **¿Y con tus datos?** Escribe «ha llegado el fichero de hoy, cárgalo en Producción», y pega su ruta: entra en ese momento. ¿Puede esperar a la noche? Escribe «sube el fichero de hoy a Producción», como en el [paso 8](#8-ponla-en-marcha-cada-noche).

> **¿Quieres que vuelvan a ser iguales?** Escribe «haz la prueba del tercer día, en Pruebas». Las dos dicen 19.092,1.

> **¿Solo has hecho la etapa 2?** Tu proyecto todavía no sabe cargar solo lo nuevo. Enséñaselo en Pruebas, con la [etapa 4](#4-pídele-que-cargue-solo-lo-nuevo), y llévalo a Producción como en el paso 11.

### 13. Desde hoy, se cambia en Pruebas

<!-- video 7 8:21 -->

*Estás en: VS Code · el chat de Claude*

La regla es corta: se cambia en Pruebas, se mira en Pruebas, y se lleva a Producción. Claude también la sigue:

> **Tú:** En Producción, cambia el nombre de un total
>
> **Claude:** Esta es la copia de Producción. Cámbialo en Pruebas, y tráelo aquí. ¿Lo hago en Pruebas?

**Qué comprobar:** Claude no cambia nada en Producción, y se ofrece a hacerlo en Pruebas. Si solo era para verlo, dile que no.

En Producción solo se hacen cuatro cosas:

1. Cargar los datos de cada día.
2. Ponerle el horario, y su correo.
3. Compartir el informe, con su sello y su contacto, y poner a cada persona en su rol.
4. Mirar qué ha fallado.

**Cuidado:** es una regla, no un candado. En Fabric, quien tenga permiso puede cambiar una pieza de Producción a mano. Por eso, reparte allí muy pocas llaves. Quien solo mira el informe no necesita ninguna.

**Esto es lo que necesitas a solas.** ¿No trabajas en equipo? Salta al [paso 21](#21-vuelve-a-la-última-versión-buena), que es para el día que algo sale mal. Lo que sigue son otras maneras de llevar los cambios, para equipos.

### 14. Con botones: la canalización de implementación

<!-- video 7 8:57 -->

<!-- group La herramienta de Fabric -->

*Solo para equipos*

Fabric trae su propia herramienta para llevar los cambios, y va con botones. Le va bien a un equipo que quiere ver qué cambia antes de llevarlo.

- **Canalización de implementación (deployment pipeline).** Une dos áreas, o más, y lleva las piezas de una a otra. Los datos no los lleva. *Como un montacargas entre las dos cocinas: sube las recetas, y no los platos.*

Implementar es llevar algo a donde lo usa la gente. El botón se llama **Deploy**, que es lo mismo en inglés. Y no la confundas con el pipeline que ya tienes: aquel mueve los datos, y esta mueve las piezas.

**Cuidado:** no conectes las áreas que montó Claude. El montacargas puede poner en Producción el modelo de Pruebas. Los dos caminos son buenos: lo que da problemas es mezclarlos. Por eso, aquí vas a practicar con otras dos áreas.

Y un aviso más: hoy, llevar modelos con ella está en vista previa. Microsoft todavía puede cambiarlo.

**¿Preparas un examen?** Esta herramienta entra en los dos, el DP-700 y el DP-600.

#### 1. Crea dos áreas para practicar

*Estás en: Fabric*

Haz el [paso 3](#3-crea-el-área-de-producción) otra vez, dos veces:

1. Un área que se llame `Práctica 1`. Hace de Pruebas.
2. Otra que se llame `Práctica 2`. Hace de Producción.

Las dos, con la misma capacidad que las tuyas. Y las dos, vacías.

#### 2. Monta otro café, en la primera

*Estás en: VS Code · el chat de Claude*

Abre un chat nuevo, y pega esta línea. Monta un proyecto aparte, que se llama Práctica, con los datos del ejemplo:

```
/fabric-starter:new-project lang=es project="Práctica" workspace="Práctica 1" from=example fresh=ask change=all who=report code=yes
```

Es la [etapa 2](#2-tu-primer-proyecto) otra vez, y tarda lo mismo. Di que sí al plan, y después a cada paso, hasta el pipeline.

**Qué comprobar:** en el área `Práctica 1` hay siete piezas, y todas empiezan por `practica`. Su informe dice 18.751,9 de Ventas.

#### 3. Crea la canalización

<!-- video 7 9:24 -->

*Estás en: Fabric*

1. A la izquierda, pulsa **Workspaces** (Áreas de trabajo). Abajo del todo, pulsa **Deployment pipelines** (Canalizaciones de implementación).
2. Pulsa **New pipeline** (Nueva canalización). Ponle un nombre, como `Montacargas de práctica`, y pulsa **Next** (Siguiente).
3. Fabric te propone tres paradas, con el nombre en inglés: **Development**, **Test** y **Production**. Las llama fases. Decide ahora cuántas quieres: después, el número ya no se puede cambiar. Aquí son dos. Borra la de en medio, con su papelera, y pulsa **Create and continue** (Crear y continuar).
4. En **Development**, donde pone **Add content to this stage** (Agregar contenido a esta fase), elige `Práctica 1`, y pulsa **Assign** (Asignar), que es una marca ✓.
5. En **Production**, haz lo mismo con `Práctica 2`.

**Qué comprobar:** cada parada tiene su área. En la primera salen tus siete piezas. En la segunda, ninguna.

> **¿Tu área no sale en la lista?** Tiene que cumplir tres cosas: que tú seas su administrador, que tenga capacidad de Fabric, y que no esté ya en otra canalización.

#### 4. Compara, y sube

<!-- video 7 9:44 -->

*Estás en: Fabric*

Siempre se empieza por el sitio de llegada:

1. Pulsa la parada **Production**. Debajo sale una lista con las piezas de las dos áreas.
2. Mira la etiqueta de cada pieza. Dice en qué se parecen las dos áreas.
3. Al lado del botón **Deploy** (Implementar) pone de dónde suben. Tiene que ser **Development**.
4. Marca tus siete piezas, y pulsa **Deploy**.
5. Sale una ventana, **Deploy to this stage** (Implementar en esta fase), con la lista de lo que va a subir. Hoy pone «Nuevos (7)». Otro día, lo que hayas cambiado sale en otra pestaña, «Diferente».
6. La casilla que habla de continuar si algo falla viene **marcada**. Déjala así: si una pieza falla, las demás suben.
7. Si quieres, escribe algo en **Add a note** (Agregar una nota). Pulsa **Deploy** otra vez, y espera: suele tardar menos de un minuto. Al acabar sale «Contenido implementado correctamente».

Estas son las etiquetas:

| Si pone… | Quiere decir |
|---|---|
| **Only in source** (Solo en el origen) | Es nueva: en Producción todavía no está |
| **Different from source** (Diferente del origen) | Está en las dos, y no es igual. Sale cuando cambias algo en la primera área |
| **Same as source** (Igual que el origen) | Es igual en las dos: así queda cuando la subes. No hace falta hacerlo otra vez |
| **Not in source** (que no está en el origen) | Solo está en Producción. Se queda como está |

¿Y qué sube de verdad? Las piezas, y alguna sorpresa:

| Qué | ¿Sube? |
|---|---|
| Los cuadernos, el modelo, el informe y el pipeline | ✓ sí |
| El lakehouse | ✓ sí, pero vacío. Hay que llenarlo allí |
| El horario del pipeline, y el de los cuadernos | ✓ sí. Con la guía no viajaban |
| Las contraseñas, los permisos, y las personas de cada rol | ✗ no |
| El horario del modelo, el sello y el contacto | ✗ no |

**Cuidado:** el horario del pipeline llega a Producción como esté en Pruebas. ¿Allí está apagado? El de Producción se apaga también, y nadie te avisa: a la mañana siguiente no hay datos nuevos. El día que uses la canalización de verdad, haz dos cosas:

1. Pon el horario solo en Producción. En Pruebas no dejes ninguno, ni apagado: quítalo. Así, el de Producción se queda como estaba.
2. Después de cada viaje en el que suba el pipeline, abre el de Producción, pulsa **Schedule** (Programación), y mira que su horario sigue encendido.

> **¿Cómo se quita un horario?** Abre el pipeline, y pulsa **Schedule** (Programación). En ese horario, pulsa el lápiz, **Edit** (Editar). Abajo del todo, pulsa **Delete schedule** (Eliminar programación). El botón de desactivar no lo quita: solo lo apaga.

**Qué comprobar:** la parada **Production** dice «Implementación correcta», con su hora. Y en el área `Práctica 2` están las siete piezas, con los mismos nombres.

> **¿Una pieza no ha subido?** El motivo está en **Deployment history** (Historial de implementación). Las demás sí han subido.

> **¿Va un informe nuevo?** Marca también su modelo: si el modelo no está allí, falla. El botón **Select related** (Seleccionar relacionados) lo marca por ti.

> **¿Hay una pieza que no se deja marcar?** Es el SQL analytics endpoint, que va dentro del lakehouse. Se crea solo. Microsoft anuncia que se podrá subir desde febrero de 2027.

> **¿Tu pantalla no es así?** Hay una nueva y una antigua. Se cambia de una a otra con un interruptor, arriba a la derecha.

### 15. La trampa: mira de dónde lee el modelo

<!-- video 7 10:29 -->

*Solo para equipos*

Hay modelos que no guardan los datos: los leen directamente del lakehouse. Se llaman **Direct Lake**, y el del café es de esos. Llevan escrita la dirección de su lakehouse, y al subir llegan con la de antes. Vas a verlo, y a arreglarlo.

#### 1. Abre el informe nuevo

*Estás en: Fabric*

1. Abre el área `Práctica 2`. En los tres puntos del modelo, `practica_model`, pulsa **Refresh now** (Actualizar ahora).
2. Abre el informe. Ventas dice 18.751,9. Parece que todo ha ido bien.
3. Ahora abre el lakehouse, `practica_data`. Está vacío.

¿De dónde salen entonces esos 18.751,9? De `Práctica 1`. No hay ningún error, ni ningún aviso. Y el número cuadra.

También se ve en el dibujo del linaje, el de la [etapa 7](#12-sigue-el-dibujo-el-linaje). Ábrelo en `Práctica 2`. El lakehouse se llama igual en las dos áreas, así que no te fíes del nombre: mira en qué área está. Si no es `Práctica 2`, lo pone en su tarjeta.

**Qué comprobar:** el informe tiene números, y su lakehouse no tiene datos. Esa es la trampa.

#### 2. Llena la segunda área

*Estás en: Fabric*

Para saber de qué cocina viene un número, las dos tienen que dar uno distinto. Primero, prepara los ficheros en tu ordenador:

1. Descarga los dos del ejemplo: [ventas.csv](https://github.com/LargoLujan/fabric-starter/blob/main/skills/new-project/example/es/ventas.csv) y [productos.csv](https://github.com/LargoLujan/fabric-starter/blob/main/skills/new-project/example/es/productos.csv). En cada página, el botón es **Download raw file**, una flecha hacia abajo, arriba a la derecha.
2. Abre `ventas.csv` con el Bloc de notas: botón derecho, **Abrir con**, y **Bloc de notas**.
3. La primera venta es `1;01/09/2026;1;29;1,5`. Cambia el 29 por 129, y guarda. Son 150 más en las ventas.

Después, súbelos a `Práctica 2`:

1. Abre su lakehouse, `practica_data`. A la izquierda, en los tres puntos de **Files**, pulsa **New subfolder** (Nueva subcarpeta). Llámala `landing`, y pulsa **Create** (Crear).
2. En los tres puntos de `landing`, pulsa **Upload** (Cargar) y **Upload files** (Cargar archivos). Elige los dos ficheros, y pulsa **Upload**.
3. Vuelve al área, abre el pipeline, `practica_pipeline`, y pulsa **Run** (Ejecutar). Espera a que acabe. Este pipeline ya usa los cuadernos de aquí, y no los de `Práctica 1`.

**Qué comprobar:** el lakehouse de `Práctica 2` ya tiene tablas. Su informe tendría que decir 18.901,9. Pero ábrelo: sigue en 18.751,9. Está leyendo la cocina de al lado.

#### 3. Pon la dirección en un parámetro

<!-- video 7 11:03 -->

*Estás en: Fabric*

La trampa se arregla con una regla:

- **Regla de implementación (deployment rule).** Cambia algo de una pieza en cuanto llega. Aquí dice: cuando llegue este modelo, cámbiale la dirección por la de aquí. *Como una nota en la puerta de Producción.*

Pero la regla no busca dentro de un texto. Solo sabe rellenar un **parámetro**, que es un hueco con nombre. Así que, primero, la dirección tiene que ir en uno.

Apunta los códigos de `Práctica 1` y de `Práctica 2`. Son dos de cada área. Abre su lakehouse, y mira la dirección del navegador: detrás de `groups/` está el del área, y detrás de `lakehouses/`, el del lakehouse.

Copia este texto en el Bloc de notas, y pon en la última línea los dos códigos de `Práctica 1`:

```tmdl
createOrReplace

	expression OneLake =
			let
			    Source = AzureStorage.DataLake(OneLakeSourceUrl, [HierarchicalNavigation = true])
			in
			    Source

	expression OneLakeSourceUrl = "https://onelake.dfs.fabric.microsoft.com/CODIGO-DEL-AREA/CODIGO-DEL-LAKEHOUSE" meta [IsParameterQuery = true, IsParameterQueryRequired = true, Type = "Text"]
```

Y ahora, llévalo al modelo:

1. En el área `Práctica 1`, en los tres puntos de `practica_model`, pulsa **Open** (Abrir) y, dentro, **Open semantic model** (Abrir modelo semántico).
2. Arriba a la derecha pone **Viewing** (Visualización). Cámbialo a **Editing** (Edición): si no, no te deja guardar nada. Sale un aviso verde: Fabric cambia el formato del modelo, y empieza a guardar sus versiones. Es normal.
3. Abajo hay tres pestañas. Pulsa la tercera, **TMDL view** (Vista TMDL). Es el modelo, escrito como un texto. Microsoft todavía la está probando. La primera vez, una ventana te la presenta: pulsa **Probar ahora**.
4. Borra el ejemplo que trae, y pega tu texto, ya con tus dos códigos. Pégalo tal cual: los huecos del principio de cada línea también cuentan.
5. Pulsa **Preview** (Vista previa). A la izquierda está el modelo de antes, y a la derecha, el de después, con lo nuevo en verde. Si hay líneas que no son tuyas, como `lineageTag`, las pone Fabric.
6. Mira que tus dos códigos están bien: lo que viene no se puede deshacer. Pulsa **Apply** (Aplicar), y espera a que salga «Cambios aplicados al modelo».
7. Vuelve al área y, en los tres puntos del modelo, pulsa **Refresh now** (Actualizar ahora).

**Qué comprobar:** abre el informe de `Práctica 1`. Sigue diciendo 18.751,9. La dirección es la misma, pero ahora está en un hueco que se puede rellenar.

> **¿La tabla sale con un triángulo rojo?** Es normal después de aplicar. Se quita al actualizar el modelo.

> **¿Sale «Cambios pendientes»?** El modelo se montó con una guía anterior a esta. [Actualiza la guía](#1-actualiza-la-guía-y-abre-un-chat-nuevo), abre un chat nuevo, y escribe: «vuelve a montar el modelo de Práctica». Después, repite este paso.

#### 4. Pon la regla, y sube otra vez

*Estás en: Fabric*

Hay que subir el modelo dos veces. La primera lleva el hueco. La segunda, con la regla ya puesta, lo rellena.

1. Vuelve a tu canalización. Está en el mismo sitio donde la creaste. Pulsa **Production**, marca solo `practica_model`, y súbelo.
2. En la caja de esa misma parada, pulsa el icono de las reglas, **Deployment rules** (Reglas de implementación). Sale una lista: elige `practica_model`.
3. Abre **Parameter rules** (Reglas de los parámetros), y pulsa **Add rule** (Agregar regla).
4. En **From** (De), elige `OneLakeSourceUrl`. En **To** (Hasta) hay una lista, con la dirección de ahora, la de `Práctica 1`. Ábrela, y elige **Other** (Otros).
5. Sale una casilla con la dirección. Cambia sus dos códigos por los de `Práctica 2`: primero va el del área, y después, el del lakehouse.
6. Pulsa **Save** (Guardar). Para salir, pulsa **Cerrar** dos veces: la primera te devuelve a la lista.
7. Sube el modelo otra vez. Hasta el siguiente viaje, la regla no hace nada.
8. En `Práctica 2`, en los tres puntos del modelo, pulsa **Refresh now** (Actualizar ahora). Después, abre el informe.

**Qué comprobar:** el informe de `Práctica 2` dice 18.901,9, y el de `Práctica 1` sigue en 18.751,9. Cada uno lee ya de su cocina.

La regla se queda puesta para los próximos viajes. Pero después de cada uno, haz siempre dos cosas: actualiza el modelo de Producción, y mira de dónde lee.

> **¿El modelo dice «Diferente del origen», y no lo has tocado?** Es por la regla: la etiqueta cambia al guardarla. Se quita al subir el modelo otra vez.

> **¿El informe de `Práctica 2` da un error?** Falta el último punto: hasta que lo actualizas, el modelo no ha leído su lakehouse.

> **¿No te deja poner la regla?** Solo puede el dueño del modelo. ¿Es de otra persona? En la [etapa 7](#19-quédate-con-la-pieza-de-quien-ya-no-está) está cómo quedarte con él.

> **¿Antes subía, y ahora falla?** Puede que alguien haya quitado o cambiado el parámetro en la primera área. Entonces la regla deja de valer. Quítala, sube el modelo, y ponla otra vez.

### 16. La biblioteca de variables

<!-- video 7 12:12 -->

<!-- group Lo que cambia en cada sitio -->

*Solo para equipos*

La receta es la misma, pero a veces algo cambia. Por ejemplo, la carpeta de entrada: en Pruebas, unos pocos ficheros. En Producción, los de verdad. Si la escribes dentro del cuaderno, hay que cambiarla en cada viaje. Y un día se te olvida.

Para eso está la biblioteca:

- **Biblioteca de variables (variable library).** Una pieza más del área, con los valores que cambian. El cuaderno ya no lleva la carpeta escrita: la pregunta cada vez. *Como la misma receta, con los ingredientes de cada cocina.*
- **Conjunto de valores (value set).** Los valores de un sitio. En cada área hay uno activo, y solo uno. *Como la lista de la compra de cada cocina.*

¿En el café? No hace falta. Los cuadernos buscan el lakehouse por su nombre, y en las dos áreas se llama igual. Y hay dos cosas que la biblioteca no hace:

- No arregla la trampa de antes: el modelo y el informe no la leen.
- No es sitio para contraseñas: quien abre la biblioteca, ve los valores.

#### 1. Crea la biblioteca

*Estás en: Fabric*

1. En `Práctica 1`, pulsa **New item** (Nuevo elemento), y elige **Variable library** (Biblioteca variable).
2. Llámala `Ajustes`, y pulsa **Create** (Crear). Los nombres, aquí, sin tildes.
3. Pulsa **New variable** (Nueva variable). De nombre, `carpeta_entrada`. De tipo, **String**, que es un texto.
4. En esa misma línea, en **Default value set** (Conjunto de valores predeterminado), escribe la carpeta de Pruebas: `landing/pruebas`.
5. Pulsa **Add value set** (Agregar conjunto de valores), y llámalo `Produccion`. No marques **Set as active** (Establecer como activo): aquí manda el valor de Pruebas. Pulsa **Create** (Crear).
6. Sale otra columna, `Produccion`, ya rellena con el valor de Pruebas. Cámbialo por la otra carpeta: `landing/diario`.
7. Pulsa **Save** (Guardar).

**Qué comprobar:** hay una línea, `carpeta_entrada`, con dos valores. Uno para cada sitio.

#### 2. Léela desde un cuaderno

*Estás en: Fabric*

En `Práctica 1`, pulsa **New item** (Nuevo elemento), y elige **Notebook** (Cuaderno). Te pide un nombre: ponle `prueba_ajustes`. Pega estas dos líneas, y pulsa **Run all** (Ejecutar todo):

```python
ajustes = notebookutils.variableLibrary.getLibrary("Ajustes")
print(ajustes.carpeta_entrada)
```

**Qué comprobar:** debajo sale `landing/pruebas`.

En un cuaderno de verdad, esa carpeta se usa así, para leer un fichero:

```python
ventas = spark.read.csv(f"Files/{ajustes.carpeta_entrada}/ventas.csv", header=True, sep=";")
```

> **¿Y en un pipeline?** También puede leerla. Abajo, en la pestaña **Library variables** (Variables de biblioteca), pulsa **New** (Nuevo), y elige tu variable. Después sale en **Add dynamic content** (Agregar contenido dinámico), en la casilla donde te haga falta.

#### 3. Súbela, y activa su conjunto

<!-- video 7 12:41 -->

*Estás en: Fabric*

1. En tu canalización, pulsa **Production**. Marca las dos piezas nuevas, `Ajustes` y `prueba_ajustes`, y súbelas.
2. En `Práctica 2`, abre `Ajustes`. En los tres puntos de `Produccion`, pulsa **Set as active** (Establecer como activo). Sale una ventana para confirmarlo: pulsa otra vez **Set as active**.
3. Pulsa **Save** (Guardar).
4. Abre `prueba_ajustes`, y pulsa **Run all** (Ejecutar todo).

**Qué comprobar:** ahora sale `landing/diario`. El cuaderno es el mismo, y la carpeta es otra.

**Cuidado:** esa elección no viaja. Si se te olvida activarlo allí, Producción usa el valor de Pruebas, y no sale ningún error.

> **¿El cuaderno lo lanza un programa, y no una persona?** Hoy, así no puede leer la biblioteca. Tenlo en cuenta para los pasos que siguen.

### 17. Publica desde Git, con fabric-cicd

<!-- video 7 13:33 -->

<!-- group Que se publique solo -->

*Solo para equipos*

> **Los pasos 17 a 20 no los he podido probar.** Salen de la documentación de Microsoft y de GitHub. ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

Hasta ahora, alguien pulsa un botón. También se puede pulsar solo. El código del equipo está en un repositorio: llega un cambio, y un ordenador de GitHub lo lleva a Fabric. Es el despertador que enciende la cafetera.

¿Publicas a solas, una vez al mes? No te compensa: cuesta más montarlo que hacerlo a mano. Esto es para un equipo con programadores, y con su código en Git.

Ya van tres nombres que se parecen. Cada uno hace una cosa:

| Se llama… | Y hace esto |
|---|---|
| Pipeline de datos | Mueve los datos, cada noche |
| Canalización de implementación | Mueve las piezas de un área a otra. Alguien pulsa un botón |
| GitHub Actions. En Azure DevOps, Azure Pipelines | Ejecuta órdenes en un ordenador que no es el tuyo. Aquí, las de publicar |

El trabajo lo hace **fabric-cicd**: un programa de código abierto, con el apoyo de Microsoft. Lee una carpeta de tu repositorio, y publica todas sus piezas en el área de destino. Todas, cada vez.

Antes de empezar, hacen falta tres cosas:

1. **El repositorio del equipo**, `ventas-cafe-fabric`. Es el que llenó Fabric, en la [etapa 8](#13-une-tu-área-con-un-repositorio). El de tus versiones con Claude no es para esto.
2. **Un área de destino, vacía.** Créala como en el paso 3, y llámala `Práctica 3`. El día que lo hagáis de verdad, será vuestra Producción.
3. **Un ajuste de tu organización**, el que deja entrar en Fabric a los programas. En muchas empresas ya está encendido.

¿No sabes si lo está? Mándale esto a quien administra Fabric:

> Hola. ¿Puedes mirar si está encendido un ajuste de Fabric? Está en la configuración del inquilino (Tenant settings), y se llama «Los principales de servicio pueden llamar a las API públicas de Fabric» («Service principals can call Fabric public APIs»). Es para publicar nuestras piezas desde GitHub. El programa solo entra en las áreas donde le demos permiso.

**Cuidado:** el destino no puede ser la Producción que montó Claude, ni un área de tu canalización. Cada área, con una sola manera de llevar los cambios.

#### 1. Apunta tres códigos

*Estás en: Fabric*

Vuelve el problema de la dirección: el modelo lleva escrita la de Pruebas. Aquí no hay regla. Se lo dices al programa en un fichero, y para eso necesitas los códigos:

1. Abre el lakehouse de **Pruebas**, y mira la dirección del navegador. Detrás de `groups/` está el código del área, y detrás de `lakehouses/`, el del lakehouse.
2. Abre el área `Práctica 3`. Detrás de `groups/` está el suyo. Lakehouse todavía no tiene.

**Qué comprobar:** tienes tres códigos en el Bloc de notas, y al lado de cada uno, de quién es.

#### 2. Escribe los tres ficheros

*Estás en: GitHub*

Abre el repositorio del equipo, `ventas-cafe-fabric`. Los tres se crean igual:

1. Pulsa **Add file** y **Create new file**.
2. Escribe el nombre con su carpeta, tal cual. Al escribir la barra, `/`, GitHub crea la carpeta.
3. Pega el texto en el hueco grande.
4. Pulsa **Commit changes**, y otra vez **Commit changes** en la ventana que sale.

El primero dice qué dirección se cambia por cuál. Se llama `workspace/parameter.yml`:

```yaml
find_replace:
  - find_value: "CODIGO-DEL-AREA-PRUEBAS"
    replace_value:
      PROD: "$workspace.$id"
    item_type: "SemanticModel"
  - find_value: "CODIGO-DEL-LAKEHOUSE-DE-PRUEBAS"
    replace_value:
      PROD: "$items.Lakehouse.ventas_cafe_data.$id"
    item_type: "SemanticModel"
```

Pon tus dos códigos de Pruebas donde pone `CODIGO`, y deja las comillas. Lo que empieza por `$` no se toca: ahí el programa pone solo los códigos del destino. ¿Tu lakehouse no se llama `ventas_cafe_data`? Pon su nombre.

El segundo es la orden de publicar. Se llama `.deploy/fabric_workspace.py`, y se pega tal cual:

```python
import os
from pathlib import Path

from azure.identity import AzureCliCredential
from fabric_cicd import FabricWorkspace, publish_all_items

root = Path(os.getenv("GITHUB_WORKSPACE", ".")).resolve()

production = FabricWorkspace(
    workspace_id=os.environ["WORKSPACE_ID"],
    environment="PROD",
    repository_directory=str(root / "workspace"),
    item_type_in_scope=["Lakehouse", "Notebook", "DataPipeline", "SemanticModel", "Report"],
    token_credential=AzureCliCredential(),
)

publish_all_items(production)
```

El tercero es el despertador: le dice al ordenador de GitHub qué hacer, y en qué orden. Se llama `.github/workflows/publicar.yml`, y también se pega tal cual:

```yaml
name: Publicar en Producción

on: workflow_dispatch

permissions:
  id-token: write
  contents: read

jobs:
  publicar:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: '3.12'
      - run: pip install fabric-cicd
      - uses: azure/login@v3
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          allow-no-subscriptions: true
      - run: python .deploy/fabric_workspace.py
        env:
          WORKSPACE_ID: ${{ vars.WORKSPACE_ID }}
```

La línea que dice `workflow_dispatch` hace que solo se ponga en marcha si alguien pulsa un botón. Para empezar, mejor así.

**Qué comprobar:** en la página del repositorio hay dos carpetas nuevas, `.deploy` y `.github`. Y dentro de `workspace`, además de tus piezas, está `parameter.yml`.

> **¿Qué es `PROD`?** El nombre del sitio de llegada. Tiene que ser igual en el primer fichero y en el segundo. Si no, las direcciones no se cambian, y no sale ningún error.

### 18. Dale su cuenta al programa

<!-- video 7 14:27 -->

*Solo para equipos*

Ese ordenador tiene que entrar en Fabric. Pero no es una persona: no puede mirar un código en el móvil. Entra con la cuenta de una aplicación, que ya viste en la [etapa 6](#15-qué-cierra-cada-puerta-y-cuál-es-tu-caso). Se llama **entidad de servicio**, en inglés, service principal, y solo entra donde le des permiso.

#### 1. Crea la cuenta

*Estás en: tu navegador · Microsoft Entra*

Microsoft Entra es la página donde tu empresa tiene sus cuentas. Se entra con la misma que usas en Fabric.

1. Abre [Microsoft Entra](https://entra.microsoft.com). A la izquierda, pulsa **Entra ID**, y después **App registrations** (Registros de aplicaciones).
2. Pulsa **New registration** (Nuevo registro).
3. Ponle un nombre, como `publicar-en-fabric`. Lo demás, como está. Pulsa **Register** (Registrar).
4. Se abre su página. Copia dos códigos en el Bloc de notas: **Application (client) ID** (Identificador de aplicación (cliente)) y **Directory (tenant) ID** (Identificador de directorio (inquilino)).

**Qué comprobar:** tienes los dos códigos. El primero es el de la cuenta del programa, y el segundo, el de tu empresa. No son contraseñas.

> **¿No te deja registrarla?** Tu empresa lo ha cerrado. Pide a quien administra las cuentas que la cree, y que te ponga a ti como dueño. Lo necesitas para el paso 19.

#### 2. Dale la llave justa

*Estás en: Fabric*

1. Abre el área `Práctica 3`, y pulsa **Manage access** (Administrar acceso).
2. Pulsa **Add people or groups** (Agregar personas o grupos), y escribe el nombre de la cuenta, `publicar-en-fabric`. Elígela cuando salga.
3. En la lista de roles, elige **Contributor** (Colaborador), y pulsa **Add** (Agregar).

Esa llave, y solo en esa área. En Pruebas no necesita ninguna: las piezas las coge de Git.

**Qué comprobar:** en la lista de quién tiene acceso sale `publicar-en-fabric`, y a su lado, **Contributor**.

#### 3. Dile a GitHub quién es

*Estás en: GitHub*

En la página del repositorio del equipo:

1. Pulsa **Settings**, la última pestaña de arriba. A la izquierda, pulsa **Secrets and variables**, y después **Actions**.
2. Pulsa **New repository secret**. De nombre, `AZURE_CLIENT_ID`. Pega el código de la cuenta, y pulsa **Add secret**.
3. Haz otro igual. De nombre, `AZURE_TENANT_ID`. Pega el código de tu empresa.
4. Abre la pestaña **Variables**, y pulsa **New repository variable**. De nombre, `WORKSPACE_ID`. Pega el código del área `Práctica 3`, y pulsa **Add variable**.

**Qué comprobar:** hay dos secretos y una variable, y sus nombres son iguales que aquí, en mayúsculas.

> **¿Y dónde va la contraseña?** No hay. Así es mejor: nadie la puede perder, ni copiar. En el paso siguiente, GitHub y Microsoft aprenden a reconocerse. ¿Algún día otra herramienta te pide una? Va en los secretos de GitHub, o en el almacén de claves de Azure, Azure Key Vault. Nunca en un fichero del repositorio: lo ve todo el equipo, y se queda en el historial para siempre.

### 19. Publica, y mira de dónde lee

*Solo para equipos*

Falta que Microsoft reconozca a tu repositorio. Para eso necesita su nombre exacto, letra por letra. Y la manera más fácil de verlo es lanzarlo una vez, sabiendo que va a fallar.

#### 1. Lánzalo, para que falle

*Estás en: GitHub*

1. En el repositorio, pulsa la pestaña **Actions**. A la izquierda, pulsa **Publicar en Producción**.
2. A la derecha, pulsa **Run workflow**, y otra vez **Run workflow** en la ventana pequeña.
3. Espera un minuto. Sale una línea nueva, con una cruz roja. Es lo que buscas.
4. Ábrela, y pulsa **publicar**. Después, abre el paso que tiene la cruz: es el de `azure/login`.
5. Busca `subject claim`, y copia lo que va detrás del guion.

Es algo como esto:

```text
repo:mi-equipo@123456/ventas-cafe-fabric@456789:ref:refs/heads/main
```

Es el nombre completo de quien llama: tu equipo, tu repositorio y la rama `main`. Los números los pone GitHub. Si tu repositorio es antiguo, puede que no los lleve: cópialo como salga.

#### 2. Preséntaselo a Microsoft

*Estás en: tu navegador · Microsoft Entra*

1. Vuelve a [Microsoft Entra](https://entra.microsoft.com). En **App registrations** (Registros de aplicaciones), abre `publicar-en-fabric`.
2. A la izquierda, pulsa **Certificates & secrets** (Certificados y secretos). Abre la pestaña **Federated credentials** (Credenciales federadas), y pulsa **Add credential** (Agregar credencial).
3. En **Federated credential scenario** (Escenario de credencial federada), elige **Other issuer** (Otro emisor).
4. En **Issuer** (Emisor), pega `https://token.actions.githubusercontent.com`.
5. En **Subject identifier** (Identificador de sujeto), pega el nombre que copiaste. En algunas pantallas, la casilla se llama **Value** (Valor).
6. Ponle un nombre, como `github-main`, y pulsa **Add** (Agregar).

Desde ahora, Microsoft se fía de ese repositorio, y solo de su rama principal. Se llama **federación**, y lo verás escrito como OIDC.

**Qué comprobar:** en **Federated credentials** sale `github-main`.

> **En la lista sale también uno para GitHub. ¿Por qué no ese?** Escribe el nombre por ti, pero puede que lo ponga sin los números. Entonces no es igual, y no te deja entrar.

#### 3. Publica

*Estás en: GitHub*

1. Vuelve a **Actions**, y pulsa **Publicar en Producción**.
2. Pulsa **Run workflow**, y otra vez **Run workflow**. Espera unos minutos.

**Qué comprobar:** sale una marca verde. Y en Fabric, en el área `Práctica 3`, están tus piezas.

La marca verde quiere decir «publicado». No quiere decir que esté bien. Falta lo más importante.

> **¿Falla otra vez en `azure/login`?** El nombre no es igual. Compara lo que pone detrás de `subject claim` con lo que pegaste en Microsoft Entra. También cuentan las mayúsculas.

> **¿Falla en el último paso?** Ábrelo, y lee las líneas del final. Suele ser una de estas dos: la cuenta no tiene **Contributor** en esa área, o el ajuste de tu organización está apagado. ¿Están bien las dos, y no tiene permiso? Prueba con la llave **Member** (Miembro).

#### 4. Mira de dónde lee

*Estás en: Fabric*

El lakehouse ha llegado vacío, y ahora eso te ayuda. En `Práctica 3`, en los tres puntos del modelo, `ventas_cafe_model`, pulsa **Refresh now** (Actualizar ahora). Después, abre el informe:

| El informe… | Quiere decir |
|---|---|
| Sale sin números, o con un aviso | ✓ Lee su lakehouse, que está vacío. Es lo que quieres |
| Dice 19.004,1 | ✗ Lee el de Pruebas. Mira los dos códigos, y que `PROD` esté igual en los dos ficheros |

¿Lee el suyo? Pues llénalo. Es lo mismo que hiciste en la [etapa 8](#3-carga-solo-el-primer-día), con los ficheros del primer día. Después, actualiza el modelo otra vez.

**Qué comprobar:** el informe de `Práctica 3` dice 18.751,9, lo que suma el primer día. El de Pruebas sigue en 19.004,1.

> **¿No te deja actualizar el modelo?** Lo ha creado el programa, así que el dueño es él. En la [etapa 7](#19-quédate-con-la-pieza-de-quien-ya-no-está) está cómo quedártelo.

> **¿El modelo te pide una conexión?** La primera vez se pone a mano. Está en sus ajustes, en **Gateway and cloud connections** (Conexiones de puerta de enlace y nube), el mismo sitio donde elegiste la tarjeta en la [etapa 6](#4-haz-que-el-modelo-use-la-tarjeta).

### 20. Antes de publicar, que alguien lo mire

<!-- video 7 15:01 -->

*Solo para equipos*

Publicar es fácil. Lo difícil es saber si se debe. Antes de cada viaje hacen falta tres cosas: que una persona diga que sí, que lo haya mirado de verdad, y que sepa qué se va a borrar.

#### 1. Que alguien lo apruebe

*Estás en: GitHub*

Ahora hay que pulsar **Run workflow**, y quien lo pulsa es quien da el visto bueno. Para muchos equipos, con eso basta.

También puede salir solo, con cada cambio que llega a `main`. Pero entonces hace falta una puerta:

- **Entorno (environment).** Una puerta con alguien que revisa. El viaje espera hasta que esa persona diga que sí. *Como el cocinero jefe, que prueba el plato antes de que salga.*

**Cuidado:** si tu repositorio es **privado**, GitHub pide el plan Enterprise para esto. No lo hagas público por eso: tu código lo vería cualquiera. Sin ese plan, quédate con el botón.

> **¿Tenéis ese plan, y queréis la puerta?** Son tres cambios, y en este orden. El primero, crear la puerta:
>
> 1. En el repositorio, pulsa **Settings**. A la izquierda, pulsa **Environments**, y después **New environment**.
> 2. Llámala `Produccion`, sin tilde, y pulsa **Configure environment**.
> 3. Marca **Required reviewers**, y elige quién revisa. Pueden ser hasta seis personas: basta con que una diga que sí.
> 4. Marca **Prevent self-review**. Así, nadie aprueba lo suyo.
> 5. Pulsa **Save protection rules**.
>
> El segundo, en Microsoft Entra. Con la puerta, cambia el nombre de quien llama. Añade otra credencial, como en el paso 19, con el mismo nombre y otro final: donde ponía `ref:refs/heads/main`, escribe `environment:Produccion`. Lo de delante se queda igual.
>
> Y el tercero, en `publicar.yml`. Ábrelo en GitHub, y pulsa el lápiz. Cambia la línea de `on:` por estas tres:
>
> ```yaml
> on:
>   push:
>     branches: [main]
> ```
>
> Y debajo de `runs-on`, a su misma altura, añade una:
>
> ```yaml
>     environment: Produccion
> ```
>
> Guárdalo con **Commit changes**. Ese fichero también es un cambio en `main`, así que el primer viaje sale en ese momento.
>
> **Qué comprobar:** en **Actions** hay un viaje esperando. A quien revisa le sale el botón **Review deployments**.

> **¿Usáis Azure DevOps?** Hace lo mismo, con Azure Pipelines, y las aprobaciones van aparte: quien cambia el fichero de los pasos no puede quitarlas. Microsoft tiene un [tutorial entero](https://learn.microsoft.com/es-es/fabric/cicd/tutorial-fabric-cicd-azure-devops). **Cuidado:** su ejemplo, además de publicar, borra. Quita la línea que dice `unpublish_all_orphan_items`.

#### 2. Mira esto, antes de decir que sí

<!-- video 7 15:27 -->

*Solo para leer*

| Mira… | Cómo |
|---|---|
| De dónde lee Producción. Siempre lo primero | En el linaje, en qué área está el lakehouse |
| Que no falten filas, ni haya ventas repetidas | Las filas de la tabla, con las del fichero |
| Que el informe diga lo mismo que las tablas | El total del informe, con el de gold |
| A quién le afecta | En el análisis de impacto, el de la [etapa 7](#13-antes-de-cambiar-algo-mira-el-impacto) |

> **¿Y el modelo?** Tiene su propio corrector, como el de los textos: el **analizador de buenas prácticas**, en inglés, Best Practice Analyzer. Busca malas costumbres: un total sin formato, un código que se ve y no hace falta, una fecha guardada como texto. No sabe si un número está bien.
>
> Está en Fabric, en la página del modelo, en el menú **Model health**. Abre un cuaderno que ya viene escrito. Pulsa **Run all** (Ejecutar todo), y al final sale la lista.

#### 3. Mira qué se va a borrar

<!-- video 7 15:47 -->

*Solo para leer*

Esta es la trampa de publicar solo: algunas de estas herramientas borran. Por ejemplo, `fab deploy`, que usa fabric-cicd desde el terminal. De fábrica, quita de Producción todo lo que no esté en tu carpeta: informes, modelos, cuadernos y pipelines. El lakehouse no lo toca.

Los tres ficheros de esta guía no borran nada. Pero si copias otros de internet, busca estas dos cosas:

| Si ves… | Haz esto |
|---|---|
| `unpublish_all_orphan_items`, en un fichero `.py` | Quita esa línea |
| Un `config.yml`, y nada que diga `unpublish` | Añade las dos líneas de abajo |

```yaml
unpublish:
  skip: true
```

Y antes de publicar, mira qué hay en Producción que no esté en tu carpeta. Si un informe o un modelo se borra así, hoy no cuentes con la papelera.

### 21. Vuelve a la última versión buena

<!-- video 7 16:23 -->

<!-- group Si sale mal -->

*Solo si algo ha salido mal*

*Estás en: VS Code · el chat de Claude*

Imagina que llevas otro cambio, y está mal: el IVA del café es el 10 %, y alguien ha puesto el 21 %. La gente ya lo está viendo. Lo primero que buscas es un botón para deshacer, y no lo hay. Tampoco en la herramienta de Fabric: su historial es solo una lista.

Se arregla igual que se hizo: en Pruebas, y se lleva. Primero, vuelve atrás:

> **Tú:** En Pruebas, vuelve a la última versión buena, y repite la carga completa
>
> **Claude:** Tienes cinco versiones. Las dos últimas son la 4, «Ventas con IVA», y la 5, «IVA al 21 %». ¿A cuál vuelvo?
>
> **Tú:** A la 4
>
> **Claude:** Hecho. He puesto en Pruebas el código de la versión 4, y he repetido la carga completa. Ventas con IVA: 20.904,51, como antes. Lo de hace un momento no se pierde: es la versión 5.

**¿Cuál es la buena?** La de antes del cambio que ha salido mal. Fíjate: si guardas una versión antes de cada viaje, como en el paso 11, la última es justo la que falla.

¿Por qué la carga completa? Está contado en la [etapa 8](#8-repite-la-carga-completa): ha vuelto la receta, pero no el plato.

Ahora abre el informe de Pruebas, y míralo. ¿Está como antes? Llévalo:

> **Tú:** Llévalo a producción

Claude te enseña el plan, como siempre: qué piezas cambian, y cuáles se quedan. Léelo, y di que sí.

**Qué comprobar:** el informe de Producción vuelve a estar bien. Los totales de las dos áreas no son iguales si el fichero de hoy solo está en Producción. No es un fallo: es lo del paso 12.

> **¿Y arreglarlo a mano en Producción, que es más rápido?** Con prisa, dan ganas. Pero el fallo sigue en Pruebas, y puede volver en el siguiente viaje.

> **¿No tienes ninguna versión de antes?** Entonces no hay a dónde volver. Cuéntale a Claude qué cambiaste, y que lo deshaga en Pruebas. Míralo, y llévalo. Y desde hoy, guarda una antes de cada viaje.

> **¿Las piezas están bien, y lo que falla son los datos?** No vuelvas a ninguna versión. Eso se arregla en el [paso 22](#22-si-es-una-tabla-se-arregla-en-la-tabla).

> **¿Alguien ha borrado una pieza de Producción?** Escribe «llévalo a producción». Claude ve que falta, y la crea otra vez. ¿Era el informe? Es uno nuevo, con otro enlace: compártelo de nuevo, y ponle otra vez el sello y el contacto. ¿Era el modelo? Su informe se borró con él. Claude crea los dos: haz otra vez el [paso 7](#7-ábrela-a-los-demás). ¿Era el lakehouse? Mira antes en la [papelera](#17-lo-que-vuelve-y-lo-que-no): si está, vuelve con sus datos, pero hay que compartirlo otra vez. ¿Era el pipeline? Mira antes también en la papelera: si está, vuelve con su horario y su correo. El nuevo viene sin ellos: ponlos otra vez, como en el [paso 8](#8-ponla-en-marcha-cada-noche).

### 22. Si es una tabla, se arregla en la tabla

<!-- video 7 16:49 -->

*Solo si los datos de Producción están mal*

*Estás en: Fabric*

Una pieza se arregla llevándola otra vez. Una tabla, no: los datos no viajan. Lo más fácil es volver a cargarlo todo.

**Cuidado:** ¿tus datos vienen de un sitio que ya no guarda lo antiguo? Háblalo antes con Claude. La carga completa solo trae lo que sigue allí, y lo demás se pierde.

Si no es tu caso, escribe en el chat de Claude: «En Producción, repite la carga completa». Las piezas se quedan como están: solo entran otra vez los datos. En el café tarda unos cuatro minutos.

¿Y si ahora no puedes? Por ejemplo, porque son muchos datos, y la gente está esperando. Una tabla del lakehouse se acuerda de cómo estaba. Miras su historial, y vuelves a la versión buena. Son dos órdenes, y van de una en una. La primera enseña cómo estaba:

```sql
DESCRIBE HISTORY gold.ventas_resumen;
```

Y la segunda vuelve a la versión que le digas:

```sql
RESTORE TABLE gold.ventas_resumen TO VERSION AS OF 12;
```

1. Abre el lakehouse donde está la tabla, `ventas_cafe_data`. Mira arriba que es el de Producción.
2. Pulsa **New SparkSQL Query** (Nueva consulta de SQL de Spark).
3. Pega la primera orden, y pulsa **Run** (Ejecutar). La primera vez tarda alrededor de un minuto. Sale una lista. Cada línea es una versión de la tabla: su número está en `version`, y su hora, en `timestamp`. ¿No se ve entera? Arrastra el borde derecho de esa columna.
4. Busca la última de antes del fallo, y apunta su número. **Ojo con la hora:** acaba en Z, y no es la de tu reloj. Es la hora UTC: en la España peninsular, súmale una hora en invierno y dos en verano.
5. Borra la orden, y pega la segunda. Cambia el 12 por tu número antes de pulsar **Run** (Ejecutar).
6. Vuelve al área. En los tres puntos del modelo, pulsa **Refresh now** (Actualizar ahora).

**Cuidado:** vuelve la tabla entera, tal como estaba entonces. Lo que entró después desaparece. ¿Has vuelto al miércoles? El jueves y el viernes ya no están. Y la carga de cada noche no los trae: busca ventas nuevas, y esas ya las tiene silver. En cuanto puedas, pide la carga completa.

**Qué comprobar:** abre el informe. El total es el de antes del fallo.

> **¿El fallo venía de más atrás, de un fichero o de una tabla de silver?** Arréglalo allí primero. Gold se hace con lo que hay en silver: si el error sigue ahí, volverá.

> **¿Dice que no puede volver a esa versión?** La limpieza, `VACUUM`, ya ha borrado sus ficheros. De fábrica guarda los de siete días, como viste en la [etapa 4](#13-cuida-las-tablas). Así que no esperes mucho.

> **¿Prefieres hacerlo en un cuaderno?** En el lakehouse, pulsa **Analyze data with** (Análisis de datos con), **Notebook** y **New notebook** (Nuevo cuaderno). Borra lo que trae la celda. En la primera línea escribe `%%sql`, y debajo, la orden. Ejecútala con el triángulo de la izquierda. Al acabar, borra ese cuaderno: en Producción no pinta nada.

### 23. ¿Cuál es el tuyo?

<!-- video 7 17:29 -->

<!-- group Para acabar -->

*Solo para leer*

Hay varias maneras de llevar los cambios, y todas son buenas. Busca tu caso:

| Tu caso | Con qué | Quién lo lleva |
|---|---|---|
| Solo lo miras tú | Una sola área, y tus versiones guardadas: [etapa 8](#8-tus-versiones-con-git) | Nadie: ya está ahí |
| Trabajas a solas, y lo miran otras personas | Dos áreas, con la guía y Claude: [paso 3](#3-crea-el-área-de-producción) | Claude, con tu sí |
| Sois un equipo, y preferís botones | La canalización de implementación, con su regla: [paso 14](#14-con-botones-la-canalización-de-implementación) | Una persona, con un botón |
| Hay programadores, y el código está en Git | GitHub Actions o Azure Pipelines, con fabric-cicd: [paso 17](#17-publica-desde-git-con-fabric-cicd) | Un programa, si alguien lo aprueba |

Empieza por el más sencillo que te sirva. Cuando haga falta, pasas al siguiente.

### 24. Cinco errores muy comunes

<!-- video 7 17:56 -->

*Solo para leer*

Nos pasan a todos:

| El error | Qué hacer |
|---|---|
| Creer que los datos viajan | Viaja solo la receta. Los datos se cargan allí: [paso 12](#12-llega-el-fichero-de-hoy) |
| Fiarse solo de los totales | Primero, de dónde lee cada pieza: [paso 6](#6-dos-totales-iguales-no-bastan) |
| Dejar el horario en las dos áreas | Solo en Producción: [paso 8](#8-ponla-en-marcha-cada-noche) |
| Publicar sin ver qué se borra | El borrado, apagado. Y mira antes: [paso 20](#20-antes-de-publicar-que-alguien-lo-mire) |
| Tocar algo a mano en Producción | Se cambia en Pruebas, y se lleva: [paso 13](#13-desde-hoy-se-cambia-en-pruebas) |

### 25. Bórralo, si era una prueba

¿Has montado Producción solo para aprender? Quítala así, por partes. El café de Pruebas déjalo: te sirve para seguir practicando.

#### 1. Pídeselo a Claude

*Estás en: VS Code · el chat de Claude*

¿La habías compartido? Deja antes de compartir su informe, como en el paso 8. Después, escribe:

> **Tú:** Borra Producción
>
> **Claude:** Esto es PRODUCCIÓN: lo que la gente mira cada día, y no una prueba. Voy a borrar siete piezas: el informe, el modelo, el pipeline, los tres cuadernos y el lakehouse, con todos sus datos. El área se queda, vacía. Y de Pruebas no se borra nada. ¿Lo borro?

Lee la lista antes de decir que sí. ¿Has cargado allí ficheros tuyos, que no están en ningún otro sitio? Guarda antes una copia: están en la carpeta `batches`, dentro de `Ventas café - producción`, y se borran con lo demás.

¿Hiciste el paso 14? Escribe también «borra el proyecto Práctica».

**Qué comprobar:** el área Producción está vacía. Y el informe de Pruebas sigue diciendo 19.004,1.

> **¿Vas a seguir usando el informe de Pruebas?** En los pasos 7 y 8 le quitaste el sello, el horario y a las personas. Si te hacen falta, ponlos otra vez.

> **¿Has terminado del todo, y quieres borrar también el café de Pruebas?** Si vas a seguir con la [etapa 10](#10-un-informe-con-tu-estilo), espera: sigue con este café. Y hazlo siempre después, cuando Producción ya no esté. Si lo compartiste en la etapa 6, antes deja de compartirlo, [en su orden](#17-deshazlo-en-su-orden). Después, escribe «bórralo todo», y lee la lista, igual que antes.

#### 2. Quita lo que hiciste tú

*Estás en: Fabric*

Claude solo borra lo que creó él. Lo demás lo pusiste tú, a mano. De esta lista, haz solo lo que tengas, y en este orden:

1. **La canalización.** Ábrela. En cada parada, abajo a la derecha, pulsa los tres puntos y **Unassign workspace** (Anulación de asignación del área de trabajo), y después **Unassign** (Desasignar). Va lo primero: un área que está en una canalización no se deja borrar. Cuando no quede ningún área en sus paradas, borra también la canalización, en los tres puntos de arriba a la derecha. No se recupera.
2. **Las áreas.** Son Producción, y las de práctica. Abre cada una. En **Workspace settings** (Configuración del área de trabajo), en **General**, abajo del todo, pulsa **Remove this workspace** (Quitar esta área de trabajo), y confírmalo. Su tarjeta se va con ella.
3. **La conexión de la tarjeta de Producción.** No se va con el área. Arriba a la derecha, pulsa el engranaje, y **Manage connections and gateways** (Administrar conexiones y puertas de enlace). Marca `Tarjeta de Producción`, y pulsa **Remove** (Eliminar).

**Cuidado:** un área se va con todo lo que tenga dentro. Y la ventana que te lo pregunta no dice cómo se llama. Antes de quitarla, lee su nombre dos veces: está ahí mismo, en **General**.

**Qué comprobar:** pulsa **Workspaces** (Áreas de trabajo). Quedan solo las que quieres.

#### 3. Quita también lo de GitHub

*Solo para equipos*

¿Hiciste los pasos del 17 al 20? Quedan dos cosas:

1. **En GitHub**, los datos para entrar. Están en **Settings**, **Secrets and variables** y **Actions**: borra los dos secretos y la variable. Y en el repositorio, borra el fichero `publicar.yml`: sin él, nadie puede volver a publicar.
2. **En [Microsoft Entra](https://entra.microsoft.com)**, la cuenta del programa. En **App registrations** (Registros de aplicaciones), abre `publicar-en-fabric`, y pulsa **Delete** (Eliminar).

**Qué comprobar:** en GitHub no queda ningún secreto ni ninguna variable, y `publicar-en-fabric` ya no está en la lista de Microsoft Entra.

### 26. La chuleta

<!-- video 7 18:14 -->

*Solo para leer*

| Quieres… | Dilo con tus palabras | O con el comando |
|---|---|---|
| Montar Producción, o llevar un cambio | «Llévalo a producción» | `/fabric-starter:to-production` |
| Cargar los datos del día | «Ha llegado el fichero de hoy. Cárgalo en Producción» | `/fabric-starter:new-data` |
| Dejarlos subidos para la noche | «Sube el fichero de hoy a Producción» | `/fabric-starter:new-data` |
| Salir de dudas | «Compara Pruebas y Producción» | `/fabric-starter:to-production` |
| Que la vean los demás | «Dame los enlaces para compartir Producción» | `/fabric-starter:data-rules` |
| Que se cargue sola | «Quiero que Producción se cargue sola cada noche» | `/fabric-starter:table-care` |
| Volver a lo que funcionaba | «En Pruebas, vuelve a la última versión buena, y repite la carga completa». Después, «llévalo a producción» | `/fabric-starter:save-versions` |

No hacen falta estas palabras exactas. Díselo como te salga: también te entiende.

### 27. Lo que ya tienes

<!-- video 7 18:40 -->

*Solo para leer*

Empezaste cocinando en la mesa del cliente. Ahora tienes dos cocinas. Quédate con dos frases:

- Viaja la receta, y no el plato.
- Dos totales iguales no bastan: primero, de dónde lee.

Y con esto cierras un bloque entero. Mira lo que ya sabes hacer:

- Que cada persona vea lo suyo, y nada más: [etapa 6](#6-quién-ve-qué).
- Que se sepa qué informe es el bueno, y a quién preguntar: [etapa 7](#7-orden-y-confianza).
- Volver a lo que funcionaba, cuando algo se rompe: [etapa 8](#8-tus-versiones-con-git).
- Probar en un sitio, y llevarlo a otro cuando ya está bien: esta etapa.

Lo que viene ahora es mejorarlo. Empieza por lo que más se ve: [qué cuenta tu informe, y con qué colores](#10-un-informe-con-tu-estilo). Y si te atascas con algo, mira la [Ayuda](#ayuda).

## 10. Un informe con tu estilo

Tu informe funciona, pero es el mismo para cualquiera: unos totales, una línea y unas barras, en blanco y azul. Al acabar esta etapa cuenta lo que a ti te hace falta, con los gráficos que mejor lo explican, y lleva tus colores. Va la primera porque lo que hagas después, el segundo informe y la hoja, sale ya con tu estilo.

Eliges qué cuenta → Eliges cómo se ve → Tu informe se ve tuyo

**Probada en Fabric.** Allí he montado tres de los diez enfoques a partir de un fichero: Ventas en tienda, Atención al cliente y Riesgos laborales. Los diez informes los he abierto allí con datos inventados, y Power BI da los mismos números que la guía.

**Antes de empezar,** necesitas un informe montado con la guía. Aquí seguimos con el café. ¿Dice 19.004,1? Perfecto. ¿Dice 18.751,9? Es el total del primer día, y también vale. ¿Son tus datos, y no el café? Los pasos son los mismos: donde ponga `ventas_cafe`, piensa en el nombre de tu proyecto.

El comando de esta etapa es nuevo: `/fabric-starter:report-style`. ¿Escribes `/` en el chat, y no sale? Tu guía es antigua: [actualízala](#1-actualiza-la-guía-y-abre-un-chat-nuevo). Allí la comprobación habla de otro comando: a ti te tiene que salir este.

| Lo que te pasa | Tus pasos |
|---|---|
| No sabes qué números mirar | Del 1 al 7. Primero eliges qué cuenta, y después, los colores |
| La página te vale, y solo quieres tus colores | El 1, el 2, y del 5 al 7 |
| Ya has retocado el informe a mano | Antes de empezar, lee el [paso 10](#10-si-lo-has-retocado-a-mano) |
| Tienes otros informes, hechos sin la guía | Además, el [paso 11](#11-lleva-tu-estilo-a-otros-informes) |
| Quieres saber qué datos te hacen falta | El [paso 13](#13-los-diez-enfoques-uno-por-uno) lo dice, número a número |

### 1. Qué cambia, y qué no

*Solo para leer*

En un informe se eligen dos cosas, y van por separado:

- **Enfoque.** Lo que cuenta: qué números salen, con qué gráficos y en qué orden. *Como dos periódicos, el de deportes y el de economía: hablan del mismo día, y no se parecen.*
- **Estilo.** Cómo se ve: los colores, el fondo y la letra. *Como la ropa: te cambias, y sigues siendo tú.*

Aquí van cuatro de los diez enfoques. No es la misma página con otros colores: cada una contesta otras preguntas.

![Cuatro de las diez páginas, en pequeño: Riesgos laborales, Venta por internet, Finanzas y Alumnado. Cada una lleva otros gráficos, en otro orden.](../images/approaches-es.svg)

Lo que no cambia son tus datos. Si el café ha vendido 19.004,1, lo sigue diciendo.

Cinco palabras más que vas a ver:

- **KPI.** Un número que dice si algo va bien. Son las siglas inglesas de «indicador clave». *Como el termómetro: 39 no es un número más, es que tienes fiebre.*
- **Objetivo.** El número con el que te quedas a gusto. Lo pones tú. *Como la raya del depósito: si bajas de ahí, se enciende la luz.*
- **Tema.** El fichero donde Power BI guarda los colores y la letra de un informe. Vale para más de uno. *Como un uniforme: se lo pone quien lo necesita.*
- **Código de color.** Una almohadilla y seis letras o números, como `#6B4226`. Dice un color exacto. *Como la referencia de un bote de pintura.*
- **Contraste.** Cuánto se distingue la letra de lo que tiene detrás. *Como el lápiz amarillo en un folio blanco: está, pero no se lee.*

### 2. Mira tu informe de varias maneras

*Estás en: VS Code · el chat de Claude*

¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pega este comando. Quiere decir «estilo del informe».

```
/fabric-starter:report-style
```

> **Claude:** ¿De qué proyecto? Con el nombre de su carpeta me basta.
>
> **Tú:** Ventas café
>
> **Claude:** A tus datos les va un enfoque: Ventas en tienda. Te he dibujado tu informe con él, y en doce estilos, en una página que está en la carpeta de tu proyecto: `styles.html`. Mírala. ¿Quieres ese enfoque, o te quedas con la página de siempre y cambiamos solo los colores?

La página está en la carpeta de tu proyecto, `Ventas café`. A la izquierda de VS Code, pulsa sobre `styles.html` con el botón derecho, y elige **Reveal in File Explorer** (Mostrar en el Explorador de archivos). Allí, doble clic: se abre en tu navegador. Primero salen los enfoques, y debajo, los estilos.

**Qué comprobar:** en cada dibujo sale el nombre de tu proyecto. ¿Tus datos son ficheros de tu ordenador, como los del café? Entonces los números son los tuyos. ¿Vienen de una base de datos? Son inventados, y la página lo dice: para dibujarla no hace falta conectarse a ningún sitio.

### 3. Elige qué cuenta: el enfoque

*Estás en: VS Code · el chat de Claude*

Hay diez, uno para cada área:

| Enfoque | Para qué sirve |
|---|---|
| Ventas en tienda | Cuándo se vende más, qué se vende y qué deja más margen |
| Venta por internet | Dónde se pierde la gente antes de comprar, y qué canal trae a quien compra |
| Marketing | Qué anuncios devuelven más de lo que cuestan, y cuáles solo gastan |
| Finanzas | Cuánto ganamos, en qué se va el dinero y si vamos como estaba previsto |
| Personas | Cuántos somos, cuánta gente entra y sale y cuánto tiempo se pierde, sin señalar a nadie |
| Riesgos laborales | Dónde se hace daño la gente, por qué, y si va a mejor |
| Alumnado | Cuántos llegan del primer día al aprobado, dónde se quedan y qué curso necesita ayuda |
| Operaciones | Si los pedidos salen cuando se prometió, por qué se retrasan y dónde se atascan |
| Atención al cliente | Por qué nos escriben, cuánto esperan y si damos abasto |
| Almacén | Qué hay que pedir ya, de qué sobra, y cuánto dinero hay guardado |

No hace falta que los pruebes uno a uno. Claude mira los nombres de tus columnas y te enseña los que salen de tus datos. El primero es el que mejor les va. ¿No hay ninguno para ti? La página de siempre vale para cualquier dato.

El café lo tiene fácil, porque solo le va uno. Pídeselo:

> **Tú:** El de ventas en tienda
>
> **Claude:** De sus siete KPIs, dos salen ya de tus datos: Ventas, y Venta media por día. Una pregunta antes de seguir: ¿cada fila de tu fichero es un ticket entero?
>
> **Tú:** No, un ticket puede tener varias filas
>
> **Claude:** Entonces no cuento los tickets, porque saldrían de más. Nos quedamos con esos dos.

Contesta con calma a lo que te pregunte. Hay cosas que los datos no dicen, y solo las sabes tú. Si aquí dices que sí sin mirar, el ticket medio sale mal, y nadie se entera.

¿Y los otros cinco? También te dice qué les falta:

| Para tener… | Le falta al fichero del café… |
|---|---|
| Tickets, Ticket medio, Unidades por ticket | Cuántos tickets hubo |
| Margen bruto % | Lo que nos costó lo que se vendió |
| Devoluciones % | El dinero que se devolvió y las ventas (sin restar nada) |

Eso ya es media ayuda: sabes qué apuntar. Si el café añade a su fichero lo que le cuesta cada producto, le sale el margen.

> **¿Tus datos hablan de personas?** Ningún enfoque saca nombres en el informe. En Personas y en Alumnado, de un grupo con menos de cinco solo sale cuántos son, y ningún otro número suyo: así no se reconoce a nadie. Pero quien abre el informe lo ve entero. Si no todos deben verlo, haz también la [etapa 6](#6-quién-ve-qué).

### 4. Quédate con pocos KPIs

*Solo para leer*

¿Cuáles merecen la pena? Hazte cuatro preguntas con cada uno:

| Pregúntate… | Y si es que no… |
|---|---|
| ¿Contesta algo que quiero saber? | Quítalo. Está bien calculado, pero nadie lo va a mirar |
| ¿Lo puedo comparar con algo? | 19.004, solo, no dice si es mucho. Junto al mes pasado, sí. La guía ya lo pone debajo de cada número |
| ¿Lo puedo repartir? | Un total dice que algo va mal. Por días o por productos, dice dónde |
| ¿Haría algo distinto si cambiara? | Es una curiosidad, y no un KPI |

Con cuatro o cinco basta. Cada enfoque empieza por los que más dicen, y saca solo los que caben. ¿Quieres otros? Pídelos por su nombre: «quita Venta media por día», o «pon también Margen bruto».

**¿Tienes un objetivo?** Dilo: «quiero vender 250 al día». Cuando el número se queda corto, sale en rojo. La guía no te propone ninguno, porque el bueno depende de tu negocio. ¿No tienes? No digas nada: la página funciona igual.

> **¿Quieres uno que no está?** Dile a Claude cómo se calcula con tus totales. Por ejemplo: «añade Precio medio, que es Ventas entre Unidades».

### 5. Elige cómo se ve: el estilo

*Estás en: VS Code · el chat de Claude*

Cada enfoque trae un estilo que le va bien. El de tienda trae Tierra: marrón, como el café. ¿Te gusta? No digas nada. ¿Prefieres otro? Hay doce:

![El informe del café en los doce estilos de la guía, dos en cada fila: Azul corporativo, Marino y dorado, Verde bosque, Burdeos, Grafito y naranja, Turquesa, Violeta, Tierra, Un solo color, Alto contraste, Noche y Limpio. Todos llevan los mismos números: Ventas, 19.004,1. Noche es el único oscuro, y Limpio es blanco, con los colores de Microsoft.](../images/styles-es.svg)

| Estilo | Va bien para |
|---|---|
| Azul corporativo | Casi todo el mundo: oficinas, servicios, administración. Si no sabes cuál, este |
| Marino y dorado | Finanzas, abogados y dirección: serio, como una memoria anual impresa |
| Verde bosque | Campo, alimentación, naturaleza y sostenibilidad |
| Burdeos | Vino, hoteles, cultura y universidades |
| Grafito y naranja | Industria, obras, logística y talleres |
| Turquesa | Salud, deporte, viajes y cuidado de personas |
| Violeta | Educación, marketing, diseño y empresas nuevas |
| Tierra | Cafeterías, panaderías, artesanía y tiendas pequeñas: cálido, como el café |
| Un solo color | Informes que se imprimen en blanco y negro: cada color es también más claro o más oscuro que el de al lado |
| Alto contraste | Personas que ven poco, proyectores viejos y salas con mucha luz |
| Noche | Pantallas en la pared y salas con poca luz. No es para imprimir |
| Limpio | Quien quiere Power BI tal como viene: blanco y con los colores de Microsoft. El informe no lleva tema propio |

Se lo dices a Claude con una frase. Hay tres maneras:

| Si tienes… | Dile… |
|---|---|
| Un estilo que te gusta | «Ponle el de Verde bosque» |
| Los colores de tu marca | «Con los colores de mi empresa: #1F5FA8 y #E07B26» |
| Tu logo, en un fichero PNG o SVG | «Saca los colores de mi logo. Está en la carpeta del proyecto, y se llama logo.png» |

Con un color basta. Con dos queda mejor: el primero es el principal, y el segundo, el de acento. El principal se ve mucho, y el de acento, poco. Es a propósito: si todo destaca, no destaca nada.

![El informe del café con el estilo Tierra, y tres números. Uno, el color principal, marrón: la banda de arriba, la línea y las barras. Dos, el color de acento, naranja: una raya fina al lado de cada total. Tres, el fondo y la letra.](../images/colors-es.svg)

Si quieres, pide también dos cosas más. **El fondo:** cualquiera de los doce se puede pedir en oscuro. **La letra:** hay ocho, Segoe UI, Arial, Verdana, Tahoma, Trebuchet MS, Georgia, Calibri y Cambria. ¿No sabes cuál? No digas nada: cada estilo trae la suya.

> **¿No sabes los códigos de tu marca?** Los sabe quien hizo tu logo o tu página web. ¿Tienes el logo en un fichero? Entonces no te hacen falta: cópialo en la carpeta de tu proyecto, y dile a Claude cómo se llama. Lo lee en tu ordenador, y no va a ningún sitio.

> **¿Tu logo es un JPG?** De ese no se pueden sacar bien los colores: al guardarlo, se mezclan. Ábrelo con Paint, guárdalo como PNG, y dale ese.

### 6. Lee el plan del informe, y di que sí

*Estás en: VS Code · el chat de Claude*

¿Guardas versiones, como en la [etapa 8](#8-tus-versiones-con-git)? Guarda una ahora. Si no te convence, vuelves a la de antes.

Dile a Claude lo que has elegido:

> **Tú:** Ventas en tienda, y con su estilo

Claude te enseña cómo va a quedar, y todavía no ha cambiado nada:

| Qué | Cómo va a quedar |
|---|---|
| Enfoque | Ventas en tienda. Cuándo se vende más, qué se vende y qué deja más margen |
| KPIs | Ventas, Venta media por día |
| Estilo | Tierra. Cafeterías, panaderías, artesanía y tiendas pequeñas: cálido, como el café |
| Colores | #6B4226, en la banda del título y en las barras; #C4782C, para señalar lo importante |
| Letra | Trebuchet MS |
| Fondo | Claro |
| Medido | Se lee bien, y sus colores se distinguen, también con daltonismo |

> **Claude:** Venta media por día es Ventas entre los días con datos. Los demás totales dan lo mismo que ahora. No se crea nada nuevo: se vuelven a escribir `ventas_cafe_3_gold`, `ventas_cafe_model` y `ventas_cafe_report`. ¿Lo pongo?
>
> **Tú:** Sí

Tarda unos cuatro minutos. Al acabar, Claude te enseña lo que dice cada KPI:

| KPI | Ahora | Comparado con antes |
|---|---|---|
| Ventas | 19.004 | ▲ Mejor: nov 244 → dic 263 |
| Venta media por día | 207 | ▲ Mejor: nov 244 → dic 263 |

La flecha compara con los mismos días de antes. En el café, diciembre solo tiene un día. Por eso va al lado del primer día de noviembre, y no del mes entero.

> **Claude:** He calculado los dos KPIs aparte, con tus ficheros, y coinciden. Si tenías el informe abierto, recarga la página.

¿No te convence el plan? No digas que sí: pide otra cosa. Claude te lo enseña otra vez, y pone lo que has elegido lo primero en `styles.html`, para que lo veas antes. Hazlo las veces que quieras.

### 7. Ábrelo, y mira los números

*Estás en: Fabric*

Abre el enlace que te da Claude, o entra en tu área, **Pruebas**, y pulsa `ventas_cafe_report`. ¿Lo tenías abierto? Pulsa la tecla **F5**, que recarga la página.

![El informe del café con el enfoque Ventas en tienda y el estilo Tierra. Arriba, dos números grandes: Ventas, 19.004, y Venta media por día, 207. Debajo, qué se vende cada día de la semana, lo que más se vende y las ventas de cada mes. Un botón dice Cómo se lee.](../images/focus-es.svg)

Se lee de arriba abajo. Primero, los KPIs, con cómo iban antes. Después, dónde pasa: qué día y qué producto. Al final, si va a más. Cada gráfico tiene una pregunta de título, y la respuesta, debajo.

¿La última columna parece un desastre? No lo es: diciembre solo tiene un día, y la línea de debajo del título lo avisa.

Arriba, a la derecha, está el botón **Cómo se lee**. Te lleva a otra página, que explica cada número: qué contesta, cómo se calcula, y con qué hay que tener cuidado.

**Qué comprobar:** Ventas dice 19.004. Es tu 19.004,1, sin el decimal. Has cambiado lo que cuenta el informe, y no el dato.

> **¿Ya lo habías compartido?** El enlace es el mismo, y la próxima vez que lo abran sale la página nueva. ¿Le hiciste una copia a la barra, en la etapa 6? Esa se queda como estaba.

> **¿Lo ves blanco y azul, como antes?** Pulsa otra vez **F5**. Si sigue igual, díselo a Claude: «el informe sigue sin estilo».

### 8. No te fíes solo del ojo

*Solo para leer*

Un color bonito puede no leerse bien. En tu pantalla sí, y en el proyector de la sala, no. Y hay quien confunde el rojo con el verde: más o menos, uno de cada doce hombres, y una de cada doscientas mujeres.

Por eso el plan tiene una fila que se llama **Medido**. Los colores no se eligen a ojo: se miden, y tienen que pasar cinco pruebas.

| Qué se mide | Para qué |
|---|---|
| La letra se lee bien | Que nadie tenga que acercarse a la pantalla |
| Las barras y las líneas destacan del fondo | Que el gráfico se entienda en el proyector |
| Dos colores juntos se distinguen | Que dos barras seguidas no parezcan una |
| También los distingue quien tiene daltonismo | Que nadie se quede sin entenderlo |
| Lo bueno y lo malo no dependen del rojo y el verde | Que un aviso se vea aunque no se vea el color |

¿Y si el color de tu marca no las pasa? En la banda va tal cual: es tu marca. En los gráficos y en la letra va el mismo color, un poco más oscuro, y el plan te lo dice. Por ejemplo, con un amarillo:

> **Claude:** #FFE600 va tal cual en la banda. En los gráficos va como #BA7D00, y en la letra, como #946200: el mismo color, más oscuro, para que se vea bien.

De los doce, solo uno no las pasa todas: Limpio, que son los colores de Power BI tal como vienen. El plan también lo dice.

### 9. Cámbialo las veces que quieras

*Estás en: VS Code · el chat de Claude*

No hace falta pegar otra vez el comando. En el mismo chat, díselo con tus palabras:

| Si quieres… | Dile… |
|---|---|
| Un objetivo | «Quiero vender 250 al día» |
| Otros KPIs | «Quita Venta media por día» |
| Otro enfoque | «Enséñamelo con el de Finanzas» |
| Volver a la página de siempre | «Quítale el enfoque» |
| Ponerlo en una pantalla de la pared | «Ponlo en oscuro» |
| Imprimirlo en blanco y negro | «Ponle Un solo color» |
| Que se lea en un proyector viejo | «Ponle Alto contraste» |
| Otra letra | «El mismo, con la letra Georgia» |
| Dejarlo sin colores | «Quítale el estilo» |

Cada vez, Claude te enseña el plan y espera a tu sí. Solo escribe otra vez lo que hace falta: para un objetivo o un color, el informe. Para otro enfoque, también gold y el modelo, y tarda más.

### 10. Si lo has retocado a mano

*Solo si has cambiado algo del informe en Fabric*

Claude escribe el informe entero. Si has movido un gráfico, o has añadido una página, lo ve y se para antes de tocar nada:

> **Claude:** Alguien ha cambiado el informe en Fabric desde la última vez. ¿Lo dejo como está, o lo escribo otra vez? Si lo escribo, guardo antes una copia del tuyo.

| Si eliges… | Qué pasa |
|---|---|
| Dejarlo | No se toca nada |
| Escribirlo otra vez | Tus cambios salen del informe. Queda una copia en la carpeta de tu proyecto, dentro de `copies` |
| Solo los colores | Se quedan tus cambios. Pide el tema: «dame el tema en un fichero». Ponlo tú en Fabric: en el informe, pulsa **Edit** (Editar), **View** (Ver) y **Theme** (Tema). En **Theme settings** (Configuración del tema), pulsa **Import theme** (Importar tema), elige el fichero, y guarda |

### 11. Lleva tu estilo a otros informes

*Solo si usas Power BI Desktop*

**Power BI Desktop** es el Power BI de tu ordenador: un programa gratuito para hacer informes. Allí también valen tus colores, aunque el informe no lo haya hecho la guía. El enfoque no se puede llevar así: son gráficos, y no colores.

#### 1. Pide el fichero

*Estás en: VS Code · el chat de Claude*

Dile: «dame el tema en un fichero». Lo deja en la carpeta de tu proyecto, con un nombre como `theme-earth.json`.

#### 2. Ponlo en el otro informe

*Estás en: Power BI Desktop*

1. Abre el informe y, arriba, pulsa **Design** (Diseño).
2. Pulsa **Import theme** (Importar tema).
3. Busca el fichero en la carpeta de tu proyecto, y pulsa **Open** (Abrir).

> **¿No ves Design?** Tu Power BI Desktop es de antes. Pulsa **View** (Ver) y, en **Themes** (Temas), la flecha pequeña. Elige **Browse for themes** (Buscar temas).

**Qué comprobar:** los gráficos cambian de color al momento. La banda de arriba no sale: es una pieza de tu informe, y no va en el tema.

### 12. Si tienes Producción

*Solo si has hecho la etapa 9*

Todo esto se cambia en Pruebas, como lo demás. Míralo allí, y llévalo como cualquier otro cambio: con el [paso 11 de la etapa 9](#11-guarda-una-versión-y-llévalo). Si solo son colores, el plan dirá que cambia una pieza, el informe. Con un enfoque nuevo, son más.

¿Se lo pides a la carpeta de Producción? Claude te dice que no, y te manda a Pruebas.

### 13. Los diez enfoques, uno por uno

*Solo para leer*

Busca el tuyo. Dice qué contesta cada KPI, y qué tiene que haber en tus datos para que salga. ¿No lo tienes así? A veces sale de otras dos columnas: las ventas, por ejemplo, de las unidades y el precio.

El nombre de cada KPI lleva a la página de donde viene su definición. Muchas están en inglés. Los números de los dibujos son inventados.

> **¿Qué hay en Ventas en tienda?** Cuándo se vende más, qué se vende y qué deja más margen. Todo va por el día en que se cobró.
>
> ![La página del enfoque Ventas en tienda, con datos inventados.](../images/approach-shop-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Ventas](https://help.loyverse.com/es/help/sales-summary-report-back-office) | ¿Cuánto hemos vendido? | Las ventas (sin lo devuelto) |
> | [Tickets](https://help.loyverse.com/es/help/receipts-section-reports-back) | ¿Se compra más o menos veces? | Cuántos tickets hubo y las ventas (sin lo devuelto) |
> | [Ticket medio](https://www.shopify.com/blog/average-transaction-value) | ¿Cuánto se gasta la gente cada vez que compra? | Las ventas (sin lo devuelto) y cuántos tickets hubo |
> | [Margen bruto %](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | De cada cien euros vendidos, ¿cuántos quedan tras pagar lo que costó el producto? | Las ventas (sin lo devuelto) y lo que nos costó lo que se vendió |
> | [Venta media por día](https://calculator.academy/average-daily-sales-calculator/) | ¿Cuánto vendemos un día normal? | Las ventas (sin lo devuelto) y el día de la venta |
> | [Unidades por ticket](https://www.shopify.com/blog/basket-size) | ¿Cuántas cosas se lleva la gente cada vez que compra? | Cuántas cosas se vendieron y cuántos tickets hubo |
> | [Devoluciones %](https://www.shopify.com/blog/retail-metrics) | De cada cien euros vendidos, ¿cuántos acaban devueltos? | El dinero que se devolvió y las ventas (sin restar nada) |

> **¿Qué hay en Venta por internet?** Dónde se pierde la gente antes de comprar, y qué canal trae a quien compra. Todo va por la fecha de cada fila: el día de la visita o del pedido.
>
> ![La página del enfoque Venta por internet, con datos inventados.](../images/approach-online-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Tasa de conversión](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | De cada 100 visitas, ¿cuántas acaban en pedido? | Las visitas que acabaron en pedido y las visitas |
> | [Ventas](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | ¿Cuánto hemos vendido por internet? | Las ventas (sin lo devuelto) |
> | [Ventas por visita](https://www.sitecore.com/resources/insights/ecommerce/revenue-per-visit) | ¿Cuánto vale cada visita? | Las ventas (sin lo devuelto) y las visitas |
> | [Carritos abandonados %](https://baymard.com/lists/cart-abandonment-rate) | De cada 100 carritos, ¿cuántos se quedan sin pagar? | Las visitas que acabaron en pedido y los carritos con algo dentro |
> | [Pago abandonado %](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | De cada 100 que empiezan a pagar, ¿cuántos se van? | Las visitas que acabaron en pedido y cuántos empezaron a pagar |
> | [Valor medio del pedido](https://woocommerce.com/document/woocommerce-analytics/) | ¿Cuánto se gasta la gente en cada pedido? | Las ventas (sin lo devuelto) y cuántos pedidos hubo |
> | [Pedidos](https://woocommerce.com/document/woocommerce-analytics/) | ¿Cuántos pedidos han entrado? | Cuántos pedidos hubo |
> | [Devoluciones %](https://nrf.com/media-center/press-releases/consumers-expected-to-return-nearly-850-billion-in-merchandise-in-2025) | De cada cien euros vendidos, ¿cuántos acaban devueltos? | El dinero que se devolvió y las ventas (sin restar nada) |

> **¿Qué hay en Marketing?** Qué anuncios devuelven más de lo que cuestan, y cuáles solo gastan. Todo va por el día del anuncio, aunque la venta llegue después.
>
> ![La página del enfoque Marketing, con datos inventados.](../images/approach-marketing-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Retorno (ROAS)](https://support.google.com/google-ads/answer/13405059) | ¿Cuánto vuelve por cada euro que pongo en anuncios? | Las ventas de los anuncios (en dinero) y lo que cuestan los anuncios |
> | [Coste por conversión](https://support.google.com/google-ads/answer/6270625) | ¿Cuánto me cuesta conseguir cada venta o contacto? | Lo que cuestan los anuncios y cuántas ventas o contactos hubo |
> | [Rentabilidad (ROI)](https://support.google.com/google-ads/answer/1722066) | ¿Gano o pierdo, contando lo que me cuesta el producto? | Las ventas de los anuncios (en dinero), lo que te costaron los productos vendidos y lo que cuestan los anuncios |
> | [Ventas de los anuncios](https://support.google.com/google-ads/answer/6270625) | ¿Cuánto he vendido gracias a los anuncios? | Las ventas de los anuncios (en dinero) |
> | [Gasto en anuncios](https://support.google.com/google-ads/answer/2454071) | ¿Cuánto llevo gastado en anuncios? | Lo que cuestan los anuncios |
> | [Tasa de conversión](https://support.google.com/google-ads/answer/2684489) | De cada 100 clics, ¿cuántos hacen lo que buscabas? | Cuántas ventas o contactos hubo y los clics |
> | [Tasa de clics (CTR)](https://support.google.com/google-ads/answer/2615875) | De cada 100 veces que sale el anuncio, ¿cuántas lo pinchan? | Los clics y cuántas veces salió el anuncio |
> | [Coste por clic (CPC)](https://support.google.com/google-ads/answer/14074) | ¿Cuánto pago por cada clic? | Lo que cuestan los anuncios y los clics |

> **¿Qué hay en Finanzas?** Cuánto ganamos, en qué se va el dinero y si vamos como estaba previsto. Todo va por el mes al que corresponde, no por el día en que se cobra o se paga.
>
> ![La página del enfoque Finanzas, con datos inventados.](../images/approach-finance-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Resultado del año](https://www.boe.es/buscar/act.php?id=BOE-A-2007-19966) | ¿Ganamos o perdemos dinero? | Los ingresos, los gastos y el mes |
> | [Margen sobre ingresos](https://openstax.org/books/principles-financial-accounting/pages/a-financial-statement-analysis) | De cada cien euros que ingresamos, ¿cuántos nos quedan? | Los ingresos, los gastos y el mes |
> | [Frente a lo previsto](https://openstax.org/books/principles-managerial-accounting/pages/7-5-explain-how-budgets-are-used-to-evaluate-goals) | ¿Vamos mejor o peor de lo que teníamos previsto? | Los ingresos, los gastos, lo previsto, si entra o sale y el mes |
> | [Gasto sobre lo previsto](https://openstax.org/books/principles-managerial-accounting/pages/7-5-explain-how-budgets-are-used-to-evaluate-goals) | ¿Cuánto llevamos gastado de lo que estaba previsto? | Los gastos, lo previsto, si entra o sale y el mes |
> | [Ingresos del año](https://www.boe.es/buscar/act.php?id=BOE-A-2007-19966) | ¿Cuánto hemos ingresado? | Los ingresos y el mes |
> | [Gastos del año](https://www.boe.es/buscar/act.php?id=BOE-A-2007-19966) | ¿Cuánto nos cuesta tener el negocio abierto? | Los gastos y el mes |
> | [Personal sobre ingresos](https://www.banque-france.fr/system/files/2023-10/note115_0.pdf) | De cada cien euros que ingresamos, ¿cuántos van al equipo? | Lo que cuesta el equipo, los ingresos y el mes |
> | [Colchón de ventas](https://openstax.org/books/principles-managerial-accounting/pages/3-5-calculate-and-interpret-a-companys-margin-of-safety-and-operating-leverage) | ¿Cuánto pueden bajar las ventas antes de que perdamos dinero? | Los gastos, si el gasto es fijo o variable, los ingresos y el mes |
> | [Resultado previsto](https://openstax.org/books/principles-managerial-accounting/pages/7-5-explain-how-budgets-are-used-to-evaluate-goals) | ¿Cuánto teníamos previsto ganar a estas alturas del año? | Lo previsto, si entra o sale y el mes |

> **¿Qué hay en Personas?** Cuántos somos, cuánta gente entra y sale y cuánto tiempo se pierde, sin señalar a nadie. Todo va por meses, con las personas que hay el último día de cada uno.
>
> ![La página del enfoque Personas, con datos inventados.](../images/approach-people-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Plantilla](https://revista.seg-social.es/2019/09/17/que-es-el-informe-de-vida-laboral-de-empresas/) | ¿Cuántas personas somos ahora? | Cuántas personas hay el último día del mes |
> | [Rotación del año](https://www.boe.es/doue/2023/2772/L00001-00284.pdf) | De cada 100 personas, ¿cuántas se han ido desde enero? | Cuántas personas han dejado la empresa (las bajas médicas no van aquí), cuántas personas hay el último día del mes y el mes |
> | [Absentismo](https://www.adeccoinstitute.es/wp-content/uploads/2026/07/xv-informe-absentismo-anual-2026.pdf) | De cada 100 horas previstas, ¿cuántas se pierden? | Las horas perdidas por ausencias (sin vacaciones ni festivos), las horas que tocaba trabajar, cuántas personas hay el último día del mes y el mes |
> | [Altas en la empresa](https://www.bls.gov/opub/hom/jlt/concepts.htm) | ¿Cuánta gente ha entrado? | Cuántas personas han entrado y cuántas personas hay el último día del mes |
> | [Salidas de la empresa](https://www.bls.gov/opub/hom/jlt/concepts.htm) | ¿Cuánta gente se ha ido? | Cuántas personas han dejado la empresa (las bajas médicas no van aquí) y cuántas personas hay el último día del mes |
> | [Horas extra %](https://www.ine.es/metodologia/t22/t2230187.pdf) | Por cada 100 horas previstas, ¿cuántas se hacen de más? | Las horas extra (en horas y no en euros), las horas que tocaba trabajar, cuántas personas hay el último día del mes y el mes |
> | [Coste por persona y mes](https://www.ine.es/metodologia/t22/t2230187.pdf) | ¿Cuánto nos cuesta cada persona al mes? | Lo que cuesta el equipo a la empresa, cuántas personas hay el último día del mes y el mes |

> **¿Qué hay en Riesgos laborales?** Dónde se hace daño la gente, por qué, y si va a mejor. Todo va por el día en que pasó.
>
> ![La página del enfoque Riesgos laborales, con datos inventados.](../images/approach-safety-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Índice de frecuencia](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/37-serie-ntp-numeros-1191-a-1214-ano-2024/ntp-1211-estadisticas-de-accidentabilidad-en-la-empresa-2024) | ¿Hay más o menos accidentes para las horas que trabajamos? | Cuántos accidentes fueron con baja, las horas trabajadas y el día en que pasó |
> | [Índice de gravedad](https://www.mites.gob.es/estadisticas/eat/eat25/FuentesyNotas.pdf) | ¿Cuántos días de baja nos cuestan los accidentes? | Los días de baja, las horas trabajadas y el día en que pasó |
> | [Días sin accidentes](https://www.osha.gov/laws-regs/standardinterpretations/2012-03-12-0) | ¿Cuántos días llevamos sin que nadie se quede en casa por un accidente? | Cuántos accidentes fueron con baja, las horas trabajadas y el día en que pasó |
> | [Casi accidentes del año](https://www.aiche.org/sites/default/files/docs/pages/ccps_process_safety_metrics_-_v4.1.pdf) | ¿Se avisa de los sustos antes de que alguien se haga daño? | Cuántos casi accidentes hubo y el día en que pasó |
> | [Accidentes del año](https://www.mites.gob.es/estadisticas/eat/eat25/FuentesyNotas.pdf) | ¿Cuántos accidentes con baja ha habido? | Cuántos accidentes fueron con baja y el día en que pasó |
> | [Duración de las bajas](https://www.mites.gob.es/estadisticas/eat/eat25/FuentesyNotas.pdf) | Cuando hay un accidente, ¿cuántos días de baja supone? | Los días de baja, cuántos accidentes fueron con baja y el día en que pasó |

> **¿Qué hay en Alumnado?** Cuántos llegan del primer día al aprobado, dónde se quedan y qué curso necesita ayuda. Todo va por el día del examen.
>
> ![La página del enfoque Alumnado, con datos inventados.](../images/approach-students-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Aprobados del total](https://www.ciencia.gob.es/dam/jcr:c97a27d7-06aa-4e5b-bde6-1b04ee488a08/Metodologia_IRA.pdf) | De cada 100 matrículas, ¿cuántas se aprueban? | Cuántos aprobaron y cuántos se matricularon |
> | [Aprobados del examen](https://www.ciencia.gob.es/dam/jcr:c97a27d7-06aa-4e5b-bde6-1b04ee488a08/Metodologia_IRA.pdf) | De cada 100 que se examinan, ¿cuántos aprueban? | Cuántos aprobaron, cuántos se presentaron y cuántos se matricularon |
> | [Llegan al examen](https://www.ciencia.gob.es/dam/jcr:c97a27d7-06aa-4e5b-bde6-1b04ee488a08/Metodologia_IRA.pdf) | De cada 100 matrículas, ¿cuántas llegan al examen? | Cuántos se presentaron y cuántos se matricularon |
> | [Asistencia](https://edsight.ct.gov/relatedreports/ReportNotes_AttendanceDashboard.pdf) | De cada 100 clases posibles, ¿a cuántas se va? | A cuántas clases se fue, a cuántas clases se podía ir y cuántos se matricularon |
> | [Dejan la asignatura](https://www.ciencia.gob.es/dam/jcr:c97a27d7-06aa-4e5b-bde6-1b04ee488a08/Metodologia_IRA.pdf) | De cada 100 matrículas, ¿cuántas se dejan a medias? | Cuántos lo dejaron y cuántos se matricularon |
> | [Nota media](https://web-pro3.uhu.es/unidad-calidad/sites/unidad-calidad/files/2024-02/catalogo-indicadores-siiu.pdf) | ¿Qué nota se saca de media? | La nota final (sobre 10) y cuántos se matricularon |
> | [Matrículas](https://web-pro3.uhu.es/unidad-calidad/sites/unidad-calidad/files/2024-02/catalogo-indicadores-siiu.pdf) | ¿Cuántas matrículas hay? | Cuántos se matricularon y cuántos aprobaron |

> **¿Qué hay en Operaciones?** Si los pedidos salen cuando se prometió, por qué se retrasan y dónde se atascan. Todo va por el día prometido.
>
> ![La página del enfoque Operaciones, con datos inventados.](../images/approach-operations-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Pedidos a tiempo](https://scor.ascm.org/performance/reliability/RL.2.2) | ¿Cumplimos lo que prometimos? | Si llegó a tiempo y el día prometido |
> | [Atrasados sin terminar](https://scor.ascm.org/performance/reliability/RL.3.38) | ¿Qué va tarde y sigue sin terminar? | El día prometido y el día en que se entregó |
> | [Tiempo medio por pedido](https://scor.ascm.org/performance/responsiveness/RS.1.1) | ¿Cuánto tarda un pedido, de principio a fin? | El día en que se entregó y el día en que entró |
> | [Con error o repetidos](https://asq.org/quality-resources/quality-glossary/f) | ¿Cuántos salen mal o hay que repetir? | Cuántas se repitieron o se rechazaron y cuántas unidades |
> | [Minutos por pedido](https://support.toasttab.com/en/article/Kitchen-Reports-Overview?lang=en_US) | ¿Cuántos minutos lleva preparar un pedido? | Los minutos que lleva cada pedido |
> | [Pedidos terminados](https://support.toasttab.com/en/article/Kitchen-Reports-Overview?lang=en_US) | ¿Cuántos pedidos hemos terminado? | El día en que se entregó |
> | [Unidades por hora](https://www.bls.gov/news.release/prod2.tn.htm) | ¿Cuánto hacemos en cada hora de trabajo? | Cuántas unidades y las horas trabajadas |
> | [Disponibilidad](https://www.oee.com/calculating-oee/) | ¿La máquina funciona cuando la necesitamos? | Cuánto tiempo estuvo parado y el tiempo previsto |
> | [Eficiencia de máquina](https://www.oee.com/calculating-oee/) | ¿Cuánto del tiempo previsto acaba en piezas buenas? | Cuántas salieron bien, el tiempo ideal de cada unidad y el tiempo previsto |

> **¿Qué hay en Atención al cliente?** Por qué nos escriben, cuánto esperan y si damos abasto. Todo va por el día en que entró cada caso.
>
> ![La página del enfoque Atención al cliente, con datos inventados.](../images/approach-support-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Casos pendientes](https://support.zendesk.com/hc/en-us/articles/4408827693594-Metrics-and-attributes-for-Zendesk-Support) | ¿Cuántos casos están hoy sin resolver? | El día en que se resolvió |
> | [Resueltos en plazo](https://support.freshdesk.com/support/solutions/articles/50000000041-support-metrics-in-freshdesk-analytics) | ¿Resolvemos en el plazo que prometimos? | Si cumplió el plazo y el día en que entró |
> | [Días en resolver](https://support.freshdesk.com/support/solutions/articles/50000000019-average-resolution-time-in-analytics-helpdesk-performance-) | ¿Cuánto tarda un caso en quedar resuelto? | Los días hasta resolverlo y el día en que entró |
> | [Satisfacción](https://support.zendesk.com/hc/en-us/articles/4408827693594-Metrics-and-attributes-for-Zendesk-Support) | De quienes opinan, ¿cuántos se van contentos? | La valoración (de 1 a 5) y el día en que entró |
> | [Horas de espera](https://support.zendesk.com/hc/en-us/articles/4408827693594-Metrics-and-attributes-for-Zendesk-Support) | ¿Cuánto espera alguien hasta que le contestamos? | Las horas hasta la primera respuesta y el día en que entró |
> | [Casos nuevos](https://support.freshdesk.com/support/solutions/articles/50000000041-support-metrics-in-freshdesk-analytics) | ¿Nos escriben más o menos que antes? | El día en que entró |
> | [Resueltos a la primera](https://support.zendesk.com/hc/en-us/articles/4408827693594-Metrics-and-attributes-for-Zendesk-Support) | ¿Cuántos se resuelven sin tener que volver a escribir? | Si se resolvió a la primera y el día en que entró |
> | [Casos reabiertos](https://learn.microsoft.com/en-us/dynamics365/customer-service/use/case-metrics) | ¿Cuántos casos dimos por resueltos sin estarlo? | Cuántas veces se reabrió, el día en que se resolvió y el día en que entró |

> **¿Qué hay en Almacén?** Qué hay que pedir ya, de qué sobra, y cuánto dinero hay guardado. Todo va por el día en que se miró lo que había.
>
> ![La página del enfoque Almacén, con datos inventados.](../images/approach-stock-es.svg)
>
> | KPI | Qué contesta | Qué necesita |
> |---|---|---|
> | [Bajo mínimo](https://www.eoi.es/sites/default/files/savia/documents/eoi_mbapt_stocks.pdf) | ¿Cuántos productos hay que pedir ya? | Cuántos hay y el mínimo (a partir del que se pide más) |
> | [Días de cobertura](https://scor.ascm.org/performance/assets/AM.2.2) | ¿Para cuántos días me llega lo que tengo? | Cuántos hay, cuántos salen y el día en que se miró |
> | [Roturas de stock](https://www.ghsupplychain.org/sites/default/files/2019-07/5-Key%20Performance%20Indicators-2018.pdf) | De cada 100 productos, ¿cuántos están a cero? | Cuántos hay |
> | [Valor del almacén](https://scor.ascm.org/performance/assets/AM.2.8) | ¿Cuánto dinero tengo metido en el almacén? | Lo que cuesta todo lo que hay |
> | [Rotación del almacén](https://openstax.org/books/principles-financial-accounting/pages/10-5-examine-the-efficiency-of-inventory-management-using-financial-ratios) | ¿Cuántas veces se ha renovado el almacén? | Cuántos salen, lo que te cuesta uno, lo que cuesta todo lo que hay y el día en que se miró |
> | [Exactitud del inventario](https://www.ghsupplychain.org/sites/default/files/2019-07/Measuring%20SC%20Perf.pdf) | ¿Puedo fiarme de lo que dice el ordenador? | Cuántos se han contado a mano y cuántos decía el ordenador que había |
> | [Servido de lo pedido](https://scor.ascm.org/performance/reliability/RL.3.46) | De cada 100 unidades que me piden, ¿cuántas sirvo? | Cuántos de esos has servido y cuántos te han pedido |
> | [Existencias](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/analytics-fields) | ¿Cuántas unidades me quedan? | Cuántos hay |

### 14. La chuleta del informe

*Solo para leer*

| Quiero… | Qué hago |
|---|---|
| Ver qué enfoques me van, y los doce estilos | `/fabric-starter:report-style`, y abro `styles.html` |
| Elegir qué cuenta | «El de ventas en tienda» |
| Un objetivo | «Quiero vender 250 al día» |
| Elegir cómo se ve | «Ponle el de Verde bosque», «en oscuro», «con la letra Georgia» |
| Los colores de mi marca, o los de mi logo | «Con estos colores: #1F5FA8 y #E07B26», «saca los colores de mi logo, logo.png» |
| Los mismos colores en otro informe | «Dame el tema en un fichero» |
| La página de siempre | «Quítale el enfoque» |

Quédate con tres frases:

- Primero la pregunta, y después el gráfico.
- El objetivo lo pones tú.
- No te fíes solo del ojo: mídelo.

Tu informe ya cuenta lo tuyo, y con tus colores. Los de las dos etapas siguientes llevan también tus colores, pero siguen con sus propios totales. ¿Y si te hacen una pregunta que no está en la página? Es la [etapa 11](#11-un-modelo-que-contesta-más).

## 11. Un modelo que contesta más

Tu informe dice cuánto has vendido. No dice si es mucho. ¿Es más que el mes pasado? ¿Cuánto llevas este año? ¿Qué parte es del café? Al acabar esta etapa tienes otro informe, con varias páginas, que lo contesta. El de siempre se queda como está.

Haces una pregunta → Lees el plan → Dices que sí → Abres el informe nuevo

**Probada en Fabric casi entera.** Allí he montado el modelo y su informe, las cuentas salen bien, y he pulsado los botones del informe. Las preguntas en DAX (paso 7) las he lanzado en Power BI Desktop. Falta verlo en un móvil. ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas un proyecto montado con la guía, por lo menos hasta su modelo. Sus totales tienen que llevar una fecha, y gold tiene que estar en un lakehouse, que es lo que propone la guía. ¿No es tu caso? Claude lo ve al mirar, te lo dice, y no crea nada. Aquí seguimos con el café. ¿Dice 19.004,1? Perfecto. ¿Dice 18.751,9? Es el total del primer día: también vale, y algún número te saldrá distinto. ¿Son tus datos, y no el café? Los pasos son los mismos: donde ponga `ventas_cafe`, piensa en el nombre de tu proyecto.

El comando de esta etapa es nuevo: `/fabric-starter:better-model`. ¿Escribes `/` en el chat, y no sale? Tu guía es antigua: [actualízala](#1-actualiza-la-guía-y-abre-un-chat-nuevo). Allí la comprobación habla de otro comando: a ti te tiene que salir este.

| Lo que quieres | Tus pasos |
|---|---|
| Solo saber cuánto, como hasta ahora | Ninguno. Quédate con tu informe de siempre |
| Comparar un mes con otro, o ver qué parte es de cada cosa | Del 1 al 6 |
| Entender cómo calcula, o presentarte al DP-600 | Además, el [paso 7](#7-mira-cómo-lo-calcula) |
| Que lo vean otros | Además, el [paso 8](#8-si-lo-van-a-ver-otros) |

### 1. Por qué hace falta otro modelo

*Solo para leer*

Tu modelo de siempre lee una sola tabla, y le llega ya sumada: una fila por día, producto y categoría. Para decir cuánto, es la mejor: pequeña y rápida.

Para comparar, hace falta otra forma. Las ventas van en el centro. Alrededor va aquello por lo que las miras: los productos y los días.

![Las tres tablas del modelo. Arriba, Ventas, con una fila por cada venta: 370. Se une a otras dos. Productos, con 4 filas, por el id del producto. Y Calendario, con 365 filas, por la fecha. En cada línea hay un asterisco en el lado de Ventas, y un 1 en el otro.](../images/star-es.svg)

Por esa forma se llama **modelo en estrella**. Con dos puntas lo parece poco. Con clientes, tiendas y empleados, lo parece más.

El asterisco quiere decir «muchas», y el 1, «una»: un producto sale en muchas ventas, y cada venta es de un solo producto.

¿Guardas el historial de tus productos, como en la [etapa 4](#2-quieres-recordar-cómo-era-antes)? Si uno cambió de categoría, cada venta cuenta con la que tenía ese día. En tu plan pondrá «una fila por cada versión de cada producto».

Cinco palabras que vas a ver:

- **Tabla de hechos.** Una fila por cada cosa que pasó: una venta, con su día y sus totales. *Como los tiques de la caja, uno detrás de otro.*
- **Dimensión.** Una fila por cada cosa por la que miras: un producto, con su nombre y su categoría. *Como la etiqueta de un producto: se escribe una vez, y no en cada tique.*
- **Relación.** La línea que une dos tablas, por algo que está en las dos. *Como el número del guardarropa: con él, cada abrigo encuentra a su dueño.*
- **Medida.** Un total con nombre. Se calcula cuando alguien mira, con lo que está mirando. *Como la tecla del total de la caja: suma lo que hay delante.*
- **Calendario.** Una fila por cada día, también los que no vendiste. *Como el de la pared: los días están, aunque no haya nada apuntado.*

### 2. Haz la pregunta

*Estás en: VS Code · el chat de Claude*

¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pega este comando. Quiere decir «un modelo mejor».

```
/fabric-starter:better-model
```

> **Claude:** ¿De qué proyecto? Con el nombre de su carpeta me basta.
>
> **Tú:** Ventas café
>
> **Claude:** Esto es lo que contesta hoy tu modelo, y lo que contestaría con la estrella. ¿Qué quieres saber?

| Pregunta | Hoy | Con la estrella |
|---|---|---|
| ¿Cuánto suma Ventas, por día, por mes, por Producto o por Categoría? | sí | sí |
| ¿Cuánto fue el mes anterior? Si el último mes va a medias, cuenta solo los mismos días | no | sí |
| ¿Cuánto ha subido o bajado desde el mes anterior, en %? | no | sí |
| ¿Cuánto llevamos desde el 1 de enero? | no | sí |
| ¿Cuánto sale al día, de media, en los últimos 7 días? Los días sin datos no cuentan | no | sí |
| ¿Qué parte del total es de cada Producto o Categoría? | no | sí |
| ¿En qué puesto va cada Producto o Categoría, de más a menos? | no | sí |
| ¿Y contra el mismo mes del año pasado? | no | todavía no |

**Qué comprobar:** lo que quieres saber dice «no» en la columna **Hoy**. ¿Ya dice «sí»? Entonces no te hace falta otro modelo, y puedes dejarlo aquí.

### 3. Lee el plan, y di que sí

*Estás en: VS Code · el chat de Claude*

> **Tú:** Quiero saber si vendo más que el mes pasado, y qué parte es de cada producto

Claude te enseña un plan, y todavía no ha hecho nada. Trae las tablas del dibujo, lo que se crea y las cuentas nuevas. Propone seis para Ventas, y lo mismo para Unidades y para Líneas de venta. ¿Con una te basta? Díselo: «solo el mes anterior».

| Total nuevo | Qué contesta |
|---|---|
| Ventas, mes anterior | ¿Cuánto fue el mes anterior? Si el último mes va a medias, cuenta solo los mismos días |
| Ventas, cambio | ¿Cuánto ha subido o bajado desde el mes anterior, en %? |
| Ventas, en el año | ¿Cuánto llevamos desde el 1 de enero? |
| Ventas, media de 7 días | ¿Cuánto sale al día, de media, en los últimos 7 días? Los días sin datos no cuentan |
| Ventas, parte del total | ¿Qué parte del total es de cada Producto o Categoría? |
| Ventas, puesto | ¿En qué puesto va cada Producto o Categoría, de más a menos? |

> **Claude:** Con tu sí, se crean tres piezas en Pruebas: un cuaderno que hace las tablas, un modelo y su informe. Tu modelo de siempre, su informe y sus roles se quedan como están. ¿Está bien así?
>
> **Tú:** Sí

¿Prefieres pensarlo? Di que no: no se crea nada, y todo sigue como está.

Tarda unos minutos, y mientras te va dando los números. Son estos:

| Qué mira | Qué tiene que salir |
|---|---|
| Las filas de cada tabla | 370 ventas, 4 productos y 365 días |
| Los totales, contra tus datos limpios | 19.004,1 en Ventas, 8.932 en Unidades y 370 en Líneas de venta |
| Los totales, contra tu modelo de siempre | Los mismos tres |

**Qué comprobar:** cada total cuadra dos veces. Si uno no cuadra, Claude se para antes de hacer el informe, y te dice cuál.

> **¿Dice que hay ventas que no encuentran su producto?** No se pierden. Van a una fila aparte, que se llama «(sin dato)», y el total no cambia.

### 4. Abre el informe nuevo

*Estás en: Fabric*

Abre el enlace que te da Claude, o entra en tu área, **Pruebas**, y pulsa `ventas_cafe_informe_estrella`. Esta es su primera página, con el estilo Tierra de la [etapa 10](#10-un-informe-con-tu-estilo). Si no elegiste ninguno, sale con los colores de Power BI.

![La primera página del informe nuevo, con cuatro números. Uno, una tarjeta para cada total: Ventas, 263,20 en el último mes, y 244,30 un mes antes. Dos, las barras de los productos: el cruasán va el primero. Tres, las barras de las categorías: la comida va la primera. Cuatro, los botones que llevan a las otras páginas.](../images/summary-es.svg)

**Qué comprobar:** en la primera tarjeta pone 263,20. Debajo está lo de un mes antes, 244,30, y lo que ha subido, un 7,7 %. Y el cruasán va el primero de los productos.

> **¿Solo tienes el primer día?** Tu último mes es noviembre, y está entero. En la tarjeta pone 6.847,40, y un mes antes, 6.384,70.

> **¿El último mes solo tiene un día?** Es así: el café llega hasta el 1 de diciembre. Por eso se compara con el 1 de noviembre, y no con noviembre entero. Si no, parecería que vendes un 96 % menos.

### 5. Pregúntale con el ratón

*Estás en: Fabric*

Este informe no es una foto. Contesta a lo que señalas y a lo que pulsas:

1. Pon el ratón sobre la barra del cruasán, sin pulsar. Sale una ventana pequeña: cómo le ha ido, mes a mes.
2. Pulsa la barra de **Comida**. Lo demás cambia, y habla solo de la comida. Púlsala otra vez, y vuelve todo.
3. Arriba a la derecha hay un botón que dice **Elige una barra de la izquierda para ver su ficha**. Pulsa la barra del cruasán, y el botón cambia: **Ver su ficha**. Púlsalo: es la página del cruasán, y de nada más. Para salir, **Volver**.
4. Arriba, al lado de **Resumen**, pulsa **Detalle**. Allí están los números, uno a uno. Arriba eliges el mes y la categoría.

**Qué comprobar:** en **Detalle**, el cruasán de noviembre dice 2.217,60. El total de esa tabla es el de siempre, 19.004,10.

> **¿El botón no cambia?** Las fichas son de los productos, y no de las categorías: pulsa una barra de **Ventas por producto**.

### 6. Comprueba las cuentas

*Estás en: VS Code · el chat de Claude*

Un porcentaje bonito no prueba nada. Pídele que te lo demuestre:

> **Tú:** ¿De verdad vendí más en noviembre?
>
> **Claude:** Sí: 6.836,4 en noviembre, y 6.384,7 en octubre. Es un 7,07 % más. He hecho las mismas cuentas aparte, sin este modelo, y dan lo mismo en todos los meses.

| Año y mes | Ventas | mes anterior | cambio | en el año | media de 7 días |
|---|---|---|---|---|---|
| 2026-09 | 5.519,8 | — | — | 5.519,8 | 191,26 |
| 2026-10 | 6.384,7 | 5.519,8 | 15,67 % | 11.904,5 | 212,16 |
| 2026-11 | 6.836,4 | 6.384,7 | 7,07 % | 18.740,9 | 236,83 |
| 2026-12 | 263,2 | 244,3 | 7,74 % | 19.004,1 | 240,67 |

**Qué comprobar:** Claude dice que todo cuadra. Hay cosas que parecen raras, y están bien:

| Lo que ves | Por qué es así |
|---|---|
| Septiembre no tiene mes anterior | El café empieza en septiembre. Antes no hay nada con qué comparar |
| Diciembre sube un 7,74 % con un solo día | Se compara un día con un día: el 1 de diciembre con el 1 de noviembre |
| «En el año» acaba en 19.004,1, el total de todo | Todas tus ventas son de 2026. En enero empieza otra vez de cero |
| Si miras un año entero, el mes anterior sale vacío | Un año no tiene mes anterior |

> **¿Es con tus datos?** Dos cosas más. Si tu primer mes empezó pasada su primera semana, el segundo no se compara: le faltan demasiados días. Y si no vendiste nada en los últimos días de un mes, se compara solo hasta tu última venta.

> **¿Hiciste roles en la [etapa 6](#6-quién-ve-qué)?** Claude pregunta también como si fuera cada uno, y lo compara con tu modelo de siempre. Son un par de minutos más. Si uno ve algo que no le toca, te dice que no compartas este informe todavía.

### 7. Mira cómo lo calcula

*Solo si te gusta saber cómo funciona, o te presentas al DP-600*

#### 1. Mira la estrella

*Estás en: Fabric*

1. En tu área, busca `ventas_cafe_modelo_estrella`. En sus tres puntos, pulsa **Open** (Abrir) y, dentro, **Open semantic model** (Abrir modelo semántico).
2. Ahí están las tres tablas y sus líneas, como en el dibujo del paso 1. Se abre solo para mirar: no puedes estropear nada.

¿Vas al examen? Tu tabla de siempre está *desnormalizada* (denormalized): lo lleva todo junto, y el nombre del producto se repite en muchas filas. La estrella lo separa.

#### 2. Hazle tú una pregunta

*Estás en: Fabric*

1. Vuelve a tu área, pulsa otra vez los tres puntos, y elige **Write DAX queries**. En español está dentro de **Open** (Abrir): **Abrir en la vista de consulta DAX**. ¿Sale en gris? [Enciéndelo en tu área](#9-a-tu-modelo-con-dax).
2. Borra lo que haya, pega lo de aquí abajo, y pulsa **Run** (Ejecutar).

```dax
EVALUATE
SUMMARIZECOLUMNS(
    'Calendario'[Año y mes],
    "Este mes", [Ventas],
    "El anterior", [Ventas, mes anterior]
)
ORDER BY 'Calendario'[Año y mes]
```

**Qué comprobar:** salen cuatro meses, con los números del paso 6.

Ese idioma se llama **DAX**, y es el de las cuentas de Power BI. Esa pregunta se lee así: «para cada mes, dame las ventas y las del mes anterior».

#### 3. Lee una de las cuentas

*Solo para leer*

Cada total del modelo es una frase en DAX. Así está escrito «Ventas, mes anterior»:

```dax
VAR __first =
    CALCULATE(
        MIN('Calendario'[Fecha]),
        REMOVEFILTERS(),
        'Calendario'[Con datos] = 1
    )
VAR __last =
    CALCULATE(
        MAX('Calendario'[Fecha]),
        REMOVEFILTERS(),
        'Calendario'[Con datos] = 1
    )
VAR __known =
    FILTER(
        VALUES('Calendario'[Fecha]),
        NOT ISBLANK('Calendario'[Fecha])
            && 'Calendario'[Fecha] <= __last
    )
VAR __before = DATEADD(__known, -1, MONTH)
RETURN
    IF(
        HASONEVALUE('Calendario'[Año y mes])
            && __first <= MINX(__before, 'Calendario'[Fecha]) + 6,
        CALCULATE([Ventas], __before)
    )
```

| El trozo | Qué hace |
|---|---|
| `VAR` y `RETURN` | Guarda un resultado con un nombre, y al final dice qué devuelve. Lo que se guarda se llama variable |
| `MIN` y `MAX`, con `REMOVEFILTERS` | Busca el primer día con ventas y el último, sin hacer caso de lo que hayas elegido |
| `Con datos` | Una columna escondida del calendario: pone 1 en los días con ventas. Así, el último día es el mismo para todos, también para quien solo ve una parte |
| `FILTER` | Quita los días que todavía no han llegado |
| `DATEADD` | Va un mes atrás, con los mismos días |
| `CALCULATE` | Hace otra vez la cuenta, ahora con esos días |
| `HASONEVALUE` | Solo contesta si hay un mes elegido. Si hay varios, lo deja vacío |
| `MINX`, con el `+ 6` | Busca el primer día del mes anterior. Si tus datos empiezan más de seis días después, no compara |

#### 4. De dónde lee los datos

*Solo para leer*

Un modelo puede leer de tres maneras. Las dos tuyas, el de siempre y este, usan la primera:

| Manera | Qué hace | Se parece a |
|---|---|---|
| Direct Lake | Lee tus tablas donde están, sin copiarlas | Cocinar con lo que hay en la nevera |
| Import (Importar) | Hace una copia, y hay que ponerla al día | Hacer la compra de la semana |
| DirectQuery | Pregunta al origen cada vez que alguien mira | Bajar a la tienda por cada cosa |

### 8. Si lo van a ver otros

*Solo si has hecho la etapa 6*

Es otro modelo, y los permisos del de siempre no valen para él. Mira tres cosas:

1. **Los roles.** Nacen hechos, iguales que en el de siempre: lo que alguien no ve allí, aquí tampoco. Compruébalo antes con el [paso 6](#6-comprueba-las-cuentas): Claude pregunta como si fuera cada uno.
2. **Las personas.** Esos roles nacen vacíos. Pon a cada una en el suyo: en tu área, los tres puntos de `ventas_cafe_modelo_estrella`, y **Security** (Seguridad).
3. **La tarjeta.** Es la misma de la etapa 6: no hagas otra. De sus [cinco pasos](#10-los-cinco-pasos-en-fabric) repites tres. En el 2, abre tu rol `LecturaInforme` y, en **Data in role** (Datos en el rol), pulsa **Edit data** (Editar datos): marca también `gold.fact_ventas`, `gold.dim_productos` y `gold.dim_calendario`, y pulsa **Add data** (Agregar datos). En el 4, con este modelo, elige la conexión que ya tienes, `ventas_cafe_tarjeta`. Y en el 5, comparte este informe.

**Qué comprobar:** lo mismo que en la etapa 6. Míralo como si fueras otra persona, antes de repartirlo.

> **¿Cambias un rol más adelante?** Después, vuelve a este comando y dile: «rehaz la estrella». Hasta entonces, este modelo sigue con la regla de antes, y Claude te avisa si lo miras.

### 9. Que elija quien mira

*Solo si haces tus propios informes*

Hay dos cosas más que no salen en el plan. Hay que pedirlas, porque cada una es una cosa más que aprender:

| Si quieres… | Dile… | Cómo se llama |
|---|---|---|
| Que quien mira elija cómo se divide un gráfico: por producto, por categoría o por mes | «Que se pueda elegir: producto, categoría o mes» | Parámetro de campo (*field parameter*) |
| Ver cualquier total como estaba el mes anterior, sin hacer uno para cada uno | «Que cualquier total se pueda ver como el mes anterior» | Grupo de cálculo (*calculation group*) |

Van en el modelo, y el informe de esta etapa nace sin ellas. Se ponen en un informe tuyo, como el de la [etapa 15](#9-que-otra-persona-haga-su-propio-informe):

1. Pulsa **Edit** (Editar). En **Visualizations** (Visualizaciones), elige **Slicer** (Segmentación de datos).
2. En **Data** (Datos), busca **Periodo**, y arrástralo dentro. Quien mira elige **Ahora**, **Mes anterior** o **Cambio**, y los totales de la página cambian.
3. Con **Ver por**, haz lo mismo. Y arrástralo también al eje de tu gráfico.

> **¿Algo sale vacío?** En **Mes anterior** no sale la parte del total, y en **Cambio**, tampoco el puesto. Está hecho así: ese número engañaría.

### 10. Cuando cambia algo

*Solo para leer*

| Qué cambia | Qué haces |
|---|---|
| Llegan datos nuevos, y tienes pipeline | Nada. Desde ahora, el pipeline hace también estas tablas, al final de cada carga |
| Llegan datos nuevos, y no tienes pipeline | «Actualiza la estrella» |
| Añades un total, o una columna | Primero, tu proyecto, como siempre. Después, «rehaz la estrella» |
| Empiezas a guardar el [historial](#2-quieres-recordar-cómo-era-antes) de una tabla, o lo dejas | «Rehaz la estrella». Hasta entonces, su cuaderno se para, y Claude te lo dice |
| Alguien cambia algo de ella en Fabric | Claude se para, y te pregunta. No escribe encima sin tu sí |
| Ya [cuidabas las tablas](#13-cuida-las-tablas) de tu proyecto | «Cuida mis tablas», otra vez: ahora cuenta también las de la estrella |
| Tienes Producción, de la [etapa 9](#9-de-pruebas-a-producción) | La estrella se queda en Pruebas, por ahora |
| No te convence | De momento se queda: Claude solo sabe borrarla con el proyecto entero. Nada de lo que tenías depende de ella |

¿Quieres comparar con el mismo mes del año pasado? Esta guía todavía no hace esa cuenta. Y harían falta los datos de los dos años.

### 11. La chuleta del modelo

*Solo para leer*

| Quiero… | Qué hago |
|---|---|
| Saber qué contesta hoy mi modelo | `/fabric-starter:better-model` |
| Comparar con el mes pasado | «¿Vendo más que el mes pasado?» |
| Ver qué parte es de cada cosa | «¿Qué parte es de cada producto?» |
| Saber si las cuentas están bien | «Comprueba la estrella» |
| Meter datos nuevos, si no tienes pipeline | «Actualiza la estrella» |
| Que siga un cambio de mi proyecto: un total, una columna o un rol | «Rehaz la estrella» |

Quédate con dos frases:

- En el centro, lo que pasó. Alrededor, aquello por lo que lo miras.
- Un porcentaje no vale nada hasta que lo compruebas aparte.

Ya tienes dos informes: el de siempre dice cuánto, y el nuevo, si es mucho. ¿Y si alguien lo quiere en papel? Es la [etapa 12](#12-un-informe-para-imprimir).

## 12. Un informe para imprimir

La gestoría del café no quiere un enlace: quiere una hoja. Al acabar esta etapa la tienes, con tus totales, el nombre de tu proyecto arriba y el número de página abajo. La guardas en PDF, la imprimes o la mandas por correo, y cada vez sale igual.

Pides la hoja → Lees el plan → Dices que sí → La imprimes

**Todavía sin probar en Fabric.** Funciona en mi ordenador, con un programa que imita a Fabric, y el fichero de la hoja cumple las reglas que publica Microsoft. Falta crearla allí, porque mi cuenta no tiene la licencia que hace falta. ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

> **Lo primero que voy a probar.** Que Fabric deje crear la hoja, y que la hoja sepa leer tu modelo. Microsoft dice que sí, y yo todavía no lo he visto. ¿Te da un error? No has hecho nada mal: [cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas dos cosas. Una licencia de Power BI: de pago, o [su prueba gratuita](#2-crea-tu-área-de-trabajo), que no es la de Fabric. Y un proyecto montado con la guía, por lo menos hasta su modelo. Aquí seguimos con el café. ¿Dice 19.004,1? Perfecto. ¿Dice 18.751,9? Es el total del primer día, y también vale. ¿Son tus datos, y no el café? Los pasos son los mismos: donde ponga `ventas_cafe`, piensa en el nombre de tu proyecto.

El comando de esta etapa es nuevo: `/fabric-starter:print-report`. ¿Escribes `/` en el chat, y no sale? Tu guía es antigua: [actualízala](#1-actualiza-la-guía-y-abre-un-chat-nuevo). Allí la comprobación habla de otro comando: a ti te tiene que salir este.

| Lo que quieres | Tus pasos |
|---|---|
| Una hoja con todo | Del 1 al 6 |
| La de un mes, o la de una categoría | Los mismos. Se elige en el [paso 5](#5-elige-qué-sale-en-ella) |
| Que llegue sola, cada lunes | Además, el [paso 9](#9-que-llegue-sola-al-correo). Lee antes su aviso |

### 1. La pantalla y la hoja

*Solo para leer*

Tu informe está hecho para mirarlo en una pantalla. Si lo imprimes, sale una foto: lo que no cabía, no está. Para el papel hace falta otra pieza.

| | Tu informe | La hoja |
|---|---|---|
| Es para | Mirarlo, pulsar en él, preguntarle más cosas | Imprimirla, firmarla, mandarla, guardarla |
| Una tabla larga | Enseña lo que cabe, y te mueves por ella | Salen todas las filas, en las hojas que hagan falta |
| Cada vez | Como lo ha dejado cada uno | Igual, con las fechas que pides |

Las dos leen del mismo modelo. Por eso dicen los mismos números. Así sale la del café:

![La hoja del café, para el papel. Arriba, el nombre del proyecto, lo que lleva y sus fechas. Debajo, una tabla con las ventas, las unidades y las líneas de venta de cada producto, en dos partes: Bebida, 8.154,90, y Comida, 10.849,20. Al final, el total de todo: 19.004,10. Abajo, el día en que se hizo y el número de página.](../images/paper-es.svg)

Tres palabras que vas a ver:

- **Informe paginado.** Un informe hecho para el papel: su tabla sigue en la hoja siguiente, con sus títulos otra vez. *Como una factura de varias páginas.*
- **Parámetro.** Lo que la hoja te pregunta antes de abrirse, como las fechas. *Como el camarero: pregunta, y luego sirve.*
- **Suscripción.** Un encargo para que llegue sola al correo, cada día o cada semana. *Como el periódico en el buzón.*

### 2. Pide tu hoja

*Estás en: VS Code · el chat de Claude*

¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pega este comando. Quiere decir «informe para imprimir».

```
/fabric-starter:print-report
```

> **Claude:** ¿De qué proyecto? Con el nombre de su carpeta me basta.
>
> **Tú:** Ventas café

No te hace más preguntas. Mira qué tiene tu modelo, y te propone una hoja entera: es más fácil cambiar algo que ya ves.

### 3. Lee el plan, y di que sí

*Estás en: VS Code · el chat de Claude*

Esta es la del café. Todavía no ha hecho nada:

| | |
|---|---|
| En cada hoja | El nombre del proyecto, las fechas que se eligieron, el día en que se hizo y el número de página |
| Una parte para cada | Categoría, con su total |
| Una fila para cada | Producto |
| Lo que se suma | Ventas, Unidades y Líneas de venta. Al final, el total de todo |
| Antes de abrirse, pregunta | Desde, Hasta y Categoría. Si nadie toca nada, sale todo |
| La hoja | A4, en vertical |

> **Claude:** Con tu sí, se crea una pieza en Pruebas: `ventas_cafe_para_imprimir`. Nada de lo que tienes cambia. ¿Está bien así?
>
> **Tú:** Sí
>
> **Claude:** Hecho. He sumado la hoja, y da lo mismo que tu modelo: 19.004,1 en Ventas, 8.932 en Unidades y 370 en Líneas de venta. Aquí tienes su enlace.

¿Quieres otra cosa? No digas que sí: díselo, como en el [paso 8](#8-cámbiala-a-tu-gusto). Claude te enseña el plan otra vez.

> **¿Claude dice que no ha podido sacar la hoja para sumarla?** Hay empresas que no lo dejan. No pasa nada: te da los totales que tienen que salir, y los miras tú en el paso siguiente.

### 4. Ábrela, y mira la última línea

*Estás en: Fabric*

Abre el enlace que te da Claude, o entra en tu área, **Pruebas**, y pulsa `ventas_cafe_para_imprimir`. Arriba salen las preguntas, ya contestadas para que salga todo. Debajo, tu hoja.

**Qué comprobar:** en la última línea pone Total, y 19.004,10. Es el número de tu informe. En el papel, el dinero lleva siempre dos decimales.

> **¿Sale en blanco?** Pulsa **View report** (Ver informe), arriba. A veces espera a que lo pulses.

> **¿Tiene varias páginas?** Arriba hay dos flechas para pasar de una a otra. El total de todo está en la última.

### 5. Elige qué sale en ella

*Estás en: Fabric*

La gestoría quiere noviembre, y solo la bebida. Esas son las preguntas de arriba:

![Las preguntas de la hoja, y su PDF, en cuatro pasos. Uno: Parámetros, arriba. Dos: del 1 al 30 de noviembre, y solo Bebida. Tres: Ver informe. Cuatro: Exportar, y PDF. El total de abajo dice 2.895,30.](../images/print-es.svg)

1. Si no ves las preguntas, pulsa **Parameters** (Parámetros).
2. En **Desde**, pon el 1 de noviembre. En **Hasta**, el 30. En **Categoría**, deja marcada solo Bebida.
3. Pulsa **View report** (Ver informe).

**Qué comprobar:** ahora el total es 2.895,30: el café, 1.957,50, y el té, 937,80. Arriba pone las fechas, y «Categoría: Bebida». La hoja dice siempre qué lleva: así nadie la confunde con la de todo.

### 6. Guárdala en PDF, e imprímela

*Estás en: Fabric*

1. Arriba, pulsa **Export** (Exportar), y elige **PDF**. Es el paso 4 del dibujo de antes.
2. Se descarga en tu ordenador. Ábrelo, e imprímelo como cualquier otro: con la tecla **Ctrl** pulsada, la **P**.

En esa misma lista están Excel y Word. Con Excel, la gestoría puede seguir sumando.

**Qué comprobar:** el PDF dice lo mismo que la pantalla. Abajo, a la izquierda, está el día en que lo hiciste. A la derecha, el número de página.

### 7. Pide el enlace ya preparado

*Estás en: VS Code · el chat de Claude*

¿Y si cada mes tienes que elegir lo mismo? No lo elijas: pídeselo a Claude.

> **Tú:** Dame el PDF de noviembre, solo la bebida
>
> **Claude:** Aquí tienes el enlace. Al abrirlo se descarga el PDF, con noviembre y solo la bebida. No da permiso a nadie: quien lo abra tiene que poder ver la hoja.

Guárdalo, y ábrelo cuando quieras: lleva dentro lo que elegiste, y los datos de ese día.

> **Cuidado con los nombres.** Lo que eliges se lee en el enlace. Si es el nombre de una persona, lo ve quien tenga el enlace. Claude te avisa.

### 8. Cámbiala a tu gusto

*Estás en: VS Code · el chat de Claude*

Díselo con tus palabras:

| Si quieres… | Dile… |
|---|---|
| Un mes en cada fila | «Una fila para cada mes» |
| Una sola tabla, sin partes | «Sin separar por categoría» |
| Que quepan más totales | «Ponla apaisada» |
| Solo un total | «Solo las ventas» |
| Que pregunte otra cosa | «Que pregunte también por el producto» |
| El papel de Estados Unidos | «En tamaño carta» |

Claude te enseña el plan, y espera a tu sí. Es la misma pieza, con el mismo enlace. Tu informe de siempre no cambia.

¿Le has puesto un estilo a tu informe, en la [etapa 10](#10-un-informe-con-tu-estilo)? La hoja lleva los mismos colores, sobre blanco. Así no gasta tinta en el fondo.

### 9. Que llegue sola al correo

*Estás en: Fabric*

Esto lo haces tú, porque Fabric no deja que lo haga Claude. Para mandárselo a otras personas hace falta una licencia de pago, como Power BI Pro. Antes, un aviso:

> **Mira quién la hace.** En el correo va lo que ve **quien crea la suscripción**, y no lo que puede ver cada persona. Si repartiste tu informe en la [etapa 6](#6-quién-ve-qué), y tú lo ves todo, a la cocina también le llega todo. En ese caso, no lo hagas así.

1. Abre la hoja y, arriba, pulsa **Subscribe** (Suscribirse).
2. Pulsa **Create a subscription** (Crear una suscripción), y ponle un nombre.
3. Escribe a quién le llega. Elige **PDF**.
4. En **Repeat** (Repetir), elige cada cuánto, y la hora.
5. Pulsa **Save** (Guardar). Para probar, **Run now** (Ejecutar ahora).

**Qué comprobar:** el correo llega con el PDF, y su total es el de la hoja.

> **¿Quieres que mande siempre el mes pasado?** Esta hoja todavía no sabe hacerlo: en una suscripción, las fechas que eliges se quedan fijas. Si no eliges ninguna, manda todo.

### 10. Cuando cambia algo

*Solo para leer*

| Qué cambia | Qué haces |
|---|---|
| Llegan datos nuevos | Nada. La hoja los pide cada vez que se abre |
| Añades un total, o una columna | Primero, tu proyecto, como siempre. Después, Claude te avisa de que la hoja es de antes, y la vuelve a escribir con tu sí |
| Alguien la cambia en Fabric | Claude se para, y te pregunta. No escribe encima sin tu sí |
| Tienes Producción, de la [etapa 9](#9-de-pruebas-a-producción) | La hoja se queda en Pruebas: la guía todavía no sabe llevarla |
| No te convence | De momento se queda: Claude solo sabe borrarla con el proyecto entero. Si no la abres, no hace nada |

¿Quieres otro dibujo, con tu logo o con otra forma? Se hace con **Power BI Report Builder** (Generador de informes), un programa gratuito de Microsoft para Windows. La guía no lo usa.

### 11. La chuleta de la hoja

*Solo para leer*

| Quiero… | Qué hago |
|---|---|
| Una hoja con mis totales | `/fabric-starter:print-report` |
| La de un mes | «Dame el PDF de noviembre» |
| La de una categoría | «Solo la bebida» |
| Cambiarla | «Ponla apaisada», «una fila para cada mes» |
| Saber si está bien sumada | «¿La hoja dice lo mismo que mi modelo?» |
| Que llegue sola | En Fabric, **Subscribe** (Suscribirse) |

Quédate con dos frases:

- La pantalla es para preguntar, y la hoja, para guardar la respuesta.
- En el correo va lo que ve quien lo manda.

Ya tienes tu hoja. ¿Sois muchos, y la gente entra y sale? La [etapa 13](#13-una-sola-regla-para-todos) cambia los roles por una lista. ¿Sois pocos? Sáltatela, y ve a la [14](#14-pregunta-tú-a-tus-datos).

## 13. Una sola regla para todos

En la [etapa 6](#6-quién-ve-qué) hiciste tres roles: la cocina, la barra y la gestoría. Con tres va bien. Con cincuenta tiendas, y gente que entra y sale cada semana, no hay quien lo cuide. Al acabar esta etapa hay un solo rol, y una lista en un fichero tuyo que dice qué ve cada persona. Cambia alguien, y solo cambias la lista.

Escribes la lista → Lees el plan → Dices que sí → Cambias la lista cuando quieras

**Probada en Fabric, menos con otra persona.** Allí he puesto una lista de cuatro, y he preguntado al modelo con mi cuenta: sale justo su parte. Falta que lo abra alguien con la suya. Aquí hay que fiarse poco: si lo usas, no te saltes el [paso 7](#7-compruébalo-antes-de-repartirlo). ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas un proyecto montado con la guía, por lo menos hasta su modelo. Aquí seguimos con el café. ¿Ya hiciste los roles de la etapa 6? No los quites tú: se van solos cuando llega la lista. Es una cosa o la otra. ¿Son tus datos, y no el café? Los pasos son los mismos: donde ponga `ventas_cafe`, piensa en el nombre de tu proyecto.

**Mira antes dos cosas.** ¿Tienes Producción, de la [etapa 9](#9-de-pruebas-a-producción)? Con la lista, Claude no lleva ningún cambio allí: la lista todavía no viaja. ¿Tienes el segundo modelo, el de la [etapa 11](#11-un-modelo-que-contesta-más), o lo quieres? Tampoco conoce la lista. Si necesitas alguno de los dos, quédate con los roles.

El comando es el de la etapa 6: `/fabric-starter:data-rules`. Lo nuevo está en lo que le pides. ¿Hace tiempo que no actualizas la guía? [Actualízala](#1-actualiza-la-guía-y-abre-un-chat-nuevo) antes: con una antigua, el comando sale igual, y no sabe hacer la lista.

Un recordatorio de la etapa 6. **La tarjeta** es la cuenta de tu área: con ella, el modelo lee los datos para los demás. **Una llave del área** es la de Admin, Member o Contributor: a quien tiene una, no le filtra ningún rol.

| Lo que quieres | Tus pasos |
|---|---|
| Sois pocos, y casi nunca cambia nadie | Ninguno. Quédate con los roles de la etapa 6 |
| Sois muchos, o cambiáis a menudo | Del 1 al 7 |
| Ya tienes la lista, y entra o sale alguien | El [6](#6-entra-alguien-y-otra-persona-se-va) |
| Saber si tu informe está bien cerrado, con lista o sin ella | El [8](#8-pregunta-si-está-cerrado-de-verdad) |
| Que no se lleven los datos a Excel | El [9](#9-decide-si-se-pueden-llevar-los-datos) |

### 1. Un rol para cada grupo, o una lista

*Solo para leer*

Un rol de la etapa 6 lleva dentro su filtro: «Cocina, solo la comida». Para cada grupo nuevo, otro rol.

Con una lista, el rol es siempre el mismo. Su regla no dice «comida» ni «bebida». Dice: «mira quién ha entrado, y búscalo en la lista».

| | Un rol para cada grupo | Una lista |
|---|---|---|
| Va bien con | Pocos grupos, que no cambian | Muchas personas, o cambios cada semana |
| Entra alguien nuevo | Lo pones en su rol, en Fabric | Lo pones en la lista, y en el grupo de todos |
| Un grupo nuevo | Otro rol, y subir el modelo otra vez | Una fila más. El modelo no se toca |
| Lo que hay que cuidar | Que nadie esté en dos roles | La lista: quien la cambia, cambia lo que se ve |

- **Regla dinámica.** La misma regla para todos, que busca en una lista lo que le toca a cada persona. En el examen se llama *dynamic row-level security*. *Como el portero con la lista de invitados: la puerta es una, y él mira tu nombre.*
- **Lista de personas.** Un fichero tuyo con dos columnas: la cuenta de cada persona, y lo que ve. *Como esa lista: quien no está, no entra.*

### 2. Escribe la lista

*Estás en: Excel*

Una fila para cada persona y cada cosa que ve. La primera fila es para los títulos, y los pones tú:

| Cuenta | Qué ve |
|---|---|
| *la cuenta de Ana* | Comida |
| *la cuenta de Luis* | Comida |
| *la cuenta de Marta* | Bebida |
| *la cuenta de Pablo* | Comida |
| *la cuenta de Pablo* | Bebida |
| *la cuenta de Carla* | * |

1. **Cuenta** es el correo con el que esa persona entra en Microsoft: entero, con su arroba. A veces no es el que usa para escribir: pregúntalo.
2. **Qué ve** va escrito como en tus datos. Las mayúsculas dan igual.
3. ¿Ve dos cosas? Dos filas, como Pablo. ¿Lo ve todo? Un asterisco, como Carla.
4. Guárdala en tu ordenador, fuera de la carpeta del proyecto: lleva correos. Vale un Excel o un CSV.

**Qué comprobar:** no hay más columnas que esas dos. Quien no esté en la lista no va a ver nada.

> **¿La va a leer Claude?** No. La lee el programa de la guía, y a Claude solo le dice cuántas personas hay, y cuántas ven cada cosa. Los correos no salen en el chat, ni en tu proyecto, ni en tus versiones de la [etapa 8](#8-tus-versiones-con-git).

### 3. Pídeselo a Claude

*Estás en: VS Code · el chat de Claude*

¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pega este comando, el de la etapa 6.

```
/fabric-starter:data-rules
```

> **Claude:** ¿De qué proyecto? Con el nombre de su carpeta me basta.
>
> **Tú:** Ventas café. Somos muchos: quiero una lista de personas, y no un rol para cada grupo
>
> **Claude:** ¿Por qué columna se reparte? Puede ser Producto o Categoría.
>
> **Tú:** Por categoría
>
> **Claude:** ¿Dónde está tu lista?
>
> **Tú:** C:\Listas\personas.xlsx

### 4. Lee el plan, y di que sí

*Estás en: VS Code · el chat de Claude*

Claude te enseña quién va a ver qué, sin un solo nombre. Todavía no ha hecho nada:

| Qué ve | Personas | Ventas |
|---|---|---|
| Categoría = Bebida | 2 | 8.154,9 |
| Categoría = Comida | 3 | 10.849,2 |
| Todo | 1 | 19.004,1 |
| Quien no está en la lista | — | Nada |

Cinco personas, y la tabla suma seis: Pablo está dos veces, porque ve dos cosas.

Debajo salen unas líneas. Fíjate en estas cuatro:

| La línea | Qué quiere decir |
|---|---|
| «Se quita Cocina, Barra y Gestoría» | Los roles de la etapa 6 se van. Quien estaba en ellos no ve nada hasta que lo pongas en el nuevo |
| «La lista se guarda en una tabla» | Se queda en tu lakehouse, y oculta en el informe. Quien tenga una llave del área puede leerla, y cambiarla |
| «Esto está en la lista, y no en los datos» | Solo sale si algo está mal escrito, como «Comidas». Corrígelo en tu fichero, y pídelo otra vez |
| «Va en dos veces» | Solo sale si ya repartiste tu informe. Primero, la lista; después, un paso tuyo en Fabric; y luego, el modelo |

¿Prefieres pensarlo? Di que no: no se crea nada, y todo sigue como está.

> **Tú:** Sí
>
> **Claude:** He guardado la lista: 5 personas. Tu modelo no ha cambiado, y la gente ve lo mismo que antes. Falta una cosa tuya, en Fabric: que la tarjeta pueda leer la lista. Es lo primero del paso 5. Avísame cuando esté
>
> **Tú:** Ya está
>
> **Claude:** Hecho. Tu modelo tiene un solo rol, «Cada cual lo suyo». Lo he preguntado como alguien de ese rol que no está en la lista: ve 0. Ahora te toca lo segundo del paso 5

¿Todavía no has repartido tu informe? Entonces no se para: lo hace todo seguido.

**Qué comprobar:** el número de personas es el tuyo. Y el total del modelo sigue siendo 19.004,1: la lista no cambia los datos.

### 5. Tus dos cosas en Fabric

*Estás en: Fabric*

La lista ya dice qué ve cada persona. Falta que Fabric las deje pasar. ¿Repartiste el informe en la etapa 6? Solo cambian dos de sus [cinco pasos](#10-los-cinco-pasos-en-fabric):

1. **La tarjeta también tiene que leer la lista.** En tu lakehouse, `ventas_cafe_data`, abre **Manage OneLake security** (Administrar la seguridad de OneLake), y pulsa el rol que hiciste para ella, `LecturaInforme`. En **Data in role** (Datos en el rol), pulsa **Edit data** (Editar datos). Abre `gold`, marca también `ventas_resumen_permisos`, y pulsa **Add data** (Agregar datos).
2. **Todos en el mismo rol.** En los tres puntos de `ventas_cafe_model`, abre **Security** (Seguridad). Elige **Cada cual lo suyo**, y escribe el grupo de todos, o sus correos. Pulsa **Add** (Agregar), y después, **Save** (Guardar): sin eso, no se queda.

¿No lo has repartido todavía? Haz los cinco. Pídeselos a Claude: «dame los pasos para compartirlo».

**Qué comprobar:** el informe se abre, y a ti te sale 19.004,1. Si todos los gráficos dan error, falta el primero de estos dos.

### 6. Entra alguien, y otra persona se va

*Estás en: VS Code · el chat de Claude*

Esto es lo que ganas. Luis se va, y entra Nora, en la barra. Cambia las filas en tu fichero, guárdalo, y díselo:

> **Tú:** He cambiado la lista
>
> **Claude:** Desde la última vez, personas que entran: 1. Que ya no están: 1. Que ven otra cosa: 0. ¿Está bien así?
>
> **Tú:** Sí

Tarda un minuto o dos. El modelo no se toca, y nadie pierde su sitio. A Luis se le acaba en cuanto termina: quien no está en la lista no ve nada.

Y en Fabric, o en tu grupo, saca a Luis y mete a Nora. Hacen falta las dos cosas:

| | Está en el rol | No está en el rol |
|---|---|---|
| **Está en la lista** | Ve lo suyo | No ve nada |
| **No está en la lista** | No ve nada | No ve nada |

¿Compartiste el informe con el grupo? Entonces Nora ya puede abrirlo. ¿Con correos sueltos? Compártelo también con ella.

**Qué comprobar:** los tres números que dice Claude son los tuyos. ¿Entran más de los que has puesto? No digas que sí, y mira el fichero.

### 7. Compruébalo antes de repartirlo

*Estás en: VS Code · el chat de Claude*

> **Tú:** ¿Funciona la lista?
>
> **Claude:** He preguntado al modelo como si fuera cada persona de la lista: 5 de 5 ven lo que dice. Tu cuenta no está en ella, y con ese rol ve 0: está bien.

A veces Fabric no deja preguntar en nombre de otra persona. Entonces Claude te lo dice, y solo ha probado la regla.

**Qué comprobar:** falta lo de siempre. Pide a una persona de cada clase que abra el informe con su cuenta, y te diga qué total ve: 10.849,2 la comida, y 8.154,9 la bebida. Hasta entonces, no está probado.

> **¿Alguien ve más de lo que dice la lista?** Casi siempre tiene una llave del área: Admin, Member o Contributor. A quien la tiene no le filtra ningún rol.

> **¿Alguien de otra empresa no ve nada?** Fabric puede llamarle por su correo, o con una forma larga: `ana_otra.com#EXT#@tuempresa.onmicrosoft.com`. Añade a la lista otra fila igual que la suya, con esa forma. Y en el rol, ponle con su correo, y no dentro de un grupo. [Microsoft lo cuenta aquí](https://learn.microsoft.com/es-es/fabric/security/service-admin-row-level-security#considerations-for-external-b2b-guest-users).

### 8. Pregunta si está cerrado de verdad

*Estás en: VS Code · el chat de Claude*

Esto vale también con los roles de la etapa 6. Un informe puede tener buenos roles, y una puerta abierta al lado:

> **Tú:** ¿Está cerrado de verdad?

Claude contesta con once preguntas. Las seis primeras las mira él en Fabric, y dice **Sí** o **No**. Las otras cinco no se pueden mirar desde fuera, y te dice dónde están:

| La pregunta | Quién lo mira |
|---|---|
| ¿Solo tú tienes una llave del área? | Claude |
| ¿Nadie entra como Viewer? | Claude |
| ¿El modelo lee con una cuenta suya? | Claude |
| ¿Hay roles? | Claude |
| ¿Está cerrado llevarse los datos a Excel? | Claude |
| ¿Es el único informe de ese modelo? | Claude |
| ¿Está cada persona en el rol, y solo en uno? | Tú, en Fabric |
| ¿Nadie tiene más permisos que mirar? | Tú, en Fabric |
| ¿No sale ningún correo con todo? | Tú, en Fabric |
| ¿No está en Internet? | Tú, en Fabric |
| ¿No ha quedado un nombre en un filtro? | Tú, en Fabric |

La «cuenta suya» del modelo es la tarjeta. Y si tienes el segundo modelo, o la hoja para imprimir, debajo te dice qué pasa con ellos.

**Qué comprobar:** empieza por cada **No**. Un «no lo sé» no es un sí: míralo.

### 9. Decide si se pueden llevar los datos

*Estás en: VS Code · el chat de Claude*

En los tres puntos de un gráfico hay un **Export data** (Exportar datos): lo que se ve acaba en un Excel. Si nadie elige, también las filas de debajo. Tú decides:

| Si quieres… | Dile… |
|---|---|
| Que nadie se lleve nada | «Que no se pueda exportar» |
| Que se lleven solo lo que se ve en cada gráfico | «Que solo exporten lo que se ve» |
| Que se lleven también las filas de debajo | «Que puedan exportarlo todo» |

**Qué comprobar:** con «que no se pueda», esa opción ya no deja sacar nada. No es un candado: quien ve un número lo puede copiar, o hacerle una foto. Lo que ve cada persona lo cierran los roles.

### 10. Volver a los roles

*Solo si la lista no te convence*

*Estás en: VS Code · el chat de Claude*

> **Tú:** Quiero volver a los roles de antes: la cocina, la barra y la gestoría

Claude te enseña el plan, y con tu sí vuelven los tres. La tabla con la lista se borra, porque guarda correos. Después, pon a cada persona en su rol, como en la [etapa 6](#3-pon-a-cada-persona-en-su-rol).

### 11. Lo que la lista todavía no hace

*Solo para leer*

| Esto | Qué pasa |
|---|---|
| Llevarla a Producción, la [etapa 9](#9-de-pruebas-a-producción) | Todavía no viaja. Claude se para, y te lo dice. Con los roles de la etapa 6, sí |
| Repartir por dos columnas a la vez | No: la lista mira una sola |
| Cerrar una columna a alguien | No con la lista. Eso se hace con roles, en la [etapa 6](#12-cierra-una-columna) |
| El segundo modelo, el de la [etapa 11](#11-un-modelo-que-contesta-más) | No la usa. Si ya lo tienes, se queda con los roles de antes: deja de compartirlo. Claude te avisa. Si no lo tienes, no lo monta mientras haya una lista |
| Leer la lista de una web, o de SharePoint | No: tiene que estar en tu ordenador |

La hoja de la [etapa 12](#12-un-informe-para-imprimir) sí la sigue: lee de tu modelo de siempre.

### 12. La chuleta de la lista

*Solo para leer*

| Quiero… | Qué hago |
|---|---|
| Pasar de los roles a una lista | `/fabric-starter:data-rules`, y «quiero una lista de personas» |
| Dar o quitar acceso | Cambio el fichero, y «he cambiado la lista». Y el grupo, en Fabric |
| Saber si funciona | «¿Funciona la lista?» |
| Saber si hay otra puerta abierta | «¿Está cerrado de verdad?» |
| Que no se lleven los datos | «Que no se pueda exportar» |

Quédate con dos frases:

- Los roles no cambian. Cambia la lista.
- Quien no está en la lista no ve nada. Quien tiene una llave del área lo ve todo.

Ya das y quitas acceso desde una lista. ¿Y si te preguntan algo que el informe no dice? Es la [etapa 14](#14-pregunta-tú-a-tus-datos).

## 14. Pregunta tú a tus datos

Hasta ahora, las cuentas las hacía Claude, y tú mirabas el informe. Pero un día alguien te pregunta algo que el informe no dice. Al acabar esta etapa sabes preguntárselo tú a tus datos, en los tres idiomas de Fabric. Casi siempre con la misma pregunta: «¿cuánto he vendido de cada categoría?».

Abres una hoja en blanco → Escribes la pregunta → La lanzas → La guardas con un nombre

**Probada en Fabric casi entera.** Los pasos del 2 al 7 los he hecho allí, con un lakehouse. Las preguntas en DAX (paso 9) las he lanzado en Power BI Desktop, y los botones de ese paso no los he pulsado. El de KQL (paso 8) está sin probar: ahí he hecho la cuenta aparte. ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas las ventas del café en Fabric, de la [etapa 2](#2-tu-primer-proyecto). Abre tu informe, y mira el total. ¿Dice 19.004,1? Perfecto. ¿Dice 18.751,9? Es el total del primer día: también vale, y algún número te saldrá distinto. ¿Es otro proyecto? Cambia los nombres de las tablas y de las columnas por los tuyos.

Esta vez no hay comando nuevo. Escribes tú, en Fabric.

| Lo que quieres | Tus pasos |
|---|---|
| Saber qué idioma usa cada sitio | El [1](#1-qué-idioma-para-cada-sitio) |
| Preguntar a tus tablas | Del 2 al 5 |
| Preguntar sin escribir | El [2](#2-abre-una-hoja-de-sql) y el [6](#6-lo-mismo-arrastrando) |
| Guardar una pregunta, para no escribirla otra vez | El [7](#7-guárdala-con-un-nombre) |
| Preguntar a lo que llega en directo | El [8](#8-a-lo-que-llega-en-directo-con-kql), si hiciste la etapa 5 con un Eventhouse |
| Preguntar a tu modelo | El [9](#9-a-tu-modelo-con-dax) |
| Que te la escriba Claude | El [10](#10-que-te-la-escriba-claude) |

### 1. Qué idioma para cada sitio

*Solo para leer*

Preguntar a tus datos es escribir una **consulta**, y lanzarla. Las de esta etapa solo miran: puedes equivocarte, y tus datos siguen igual.

- **Consulta.** Una pregunta escrita. Te contesta con una tabla. *Como lo que le pides al camarero: él va a la cocina, y te lo trae.*
- **SQL.** El idioma para preguntar a las tablas. *Como el de una biblioteca: te vale en casi todas.*
- **KQL.** El idioma de los Eventhouse, donde cae lo que llega en directo. *Como mirar el marcador, con el partido en marcha.*
- **DAX.** El idioma de los modelos. *Como la caja del café: el total ya está hecho, y solo lo pides.*

En los tres tiene que salir lo mismo: 10.849,20 de comida y 8.154,90 de bebida. En total, 19.004,10.

> **¿Hay que saberse los tres?** No. Empieza por SQL: es el que más te vas a encontrar, también fuera de Fabric.

### 2. Abre una hoja de SQL

*Estás en: Fabric*

De las cuatro puertas de la [etapa 6](#6-quién-ve-qué), dos son de tu lakehouse. Hoy usas la de SQL: se llama **SQL analytics endpoint**, y Fabric la crea sola. Por ella, tus tablas solo se leen: no puedes cambiar ninguna fila.

1. En tu área, **Pruebas**, abre tu lakehouse: pulsa su nombre, `ventas_cafe_data`.
2. Arriba, a la derecha, abre el menú **Analyze data with** (Análisis de datos con).
3. Elige **SQL analytics endpoint**.
4. Arriba, pulsa **New SQL query** (Nueva consulta de SQL). ¿Sale un menú? Pulsa ahí otra vez **New SQL query**.

**Qué comprobar:** se abre una hoja en blanco. A la izquierda está el **Explorer** (Explorador). Abre **Schemas**, `gold` y **Tables**: ahí está `ventas_resumen`.

> **¿No ves ese menú?** Vuelve a tu área. Hay otra pieza con el mismo nombre que tu lakehouse, de tipo SQL analytics endpoint, o «punto de conexión de análisis SQL». Es la misma puerta.

> **¿Tu resultado está en un warehouse, o en una base de datos SQL?** Ábrelo por su nombre, y sigue por el punto 4. Para el [paso 5](#5-junta-dos-tablas), abre tu lakehouse: silver está allí. Y en una base de datos SQL no hay editor visual: sáltate el [6](#6-lo-mismo-arrastrando).

### 3. Tu primera pregunta, línea a línea

*Estás en: Fabric*

1. Copia esta consulta, y pégala en la hoja.
2. Pulsa **Run** (Ejecutar).

```sql
SELECT categoria, ROUND(SUM(total_ventas), 2) AS ventas
FROM gold.ventas_resumen
GROUP BY categoria
ORDER BY ventas DESC;
```

**Qué comprobar:** abajo, en **Results** (Resultados), salen dos filas:

| categoria | ventas |
|---|---|
| Comida | 10849.2 |
| Bebida | 8154.9 |

Son los números de antes, escritos a la manera de SQL: con punto, y sin separar los miles. Suman 19.004,10, el total de tu informe.

Esto pide cada línea:

| Línea | Qué pide |
|---|---|
| `SELECT` | Las columnas que quieres ver. Aquí, la categoría y una suma |
| `SUM(total_ventas)` | La suma de esa columna. `ROUND(…, 2)` la deja en dos decimales, y `AS ventas` le pone un nombre |
| `FROM` | De qué tabla: su capa, `gold`, un punto, y su nombre |
| `GROUP BY` | Una fila por cada categoría, con lo suyo ya sumado. Como una tabla dinámica de Excel |
| `ORDER BY … DESC` | El orden: de más a menos |

Hay una regla que se olvida mucho: la columna que no sumas va también en `GROUP BY`. ¿Añades `producto` en la primera línea? Añádelo también en esa.

> **¿Sale un error?** Está en **Messages** (Mensajes), y en inglés. `Invalid column name` quiere decir que ninguna columna se llama así. Míralo letra por letra: sin tildes, sin espacios, y en minúsculas.

> **¿Sale el total de antes?** Si acabas de cargar datos, la puerta de SQL puede tardar un poco en enterarse. Espera un minuto, y lánzala otra vez.

### 4. Solo noviembre, y solo comida

*Estás en: Fabric*

Para quedarte con unas filas está `WHERE`. Va antes de `GROUP BY`, porque primero se eligen las filas, y después se suman. Borra la consulta de antes, pega esta, y pulsa **Run** (Ejecutar):

```sql
SELECT producto, ROUND(SUM(total_ventas), 2) AS ventas
FROM gold.ventas_resumen
WHERE mes = '2026-11' AND categoria = 'Comida'
GROUP BY producto
ORDER BY ventas DESC;
```

**Qué comprobar:** salen los dos productos de comida. Suman 3.941,10:

| producto | ventas |
|---|---|
| Cruasán | 2217.6 |
| Bocadillo | 1723.5 |

Cambia la línea de `WHERE`, y cambias la pregunta:

| Quieres… | Escribe… |
|---|---|
| Octubre y noviembre | `WHERE mes IN ('2026-10', '2026-11')` |
| De un día a otro | `WHERE fecha BETWEEN '2026-11-01' AND '2026-11-15'` |
| Lo que empieza por C | `WHERE producto LIKE 'C%'` |
| Solo lo que suma más de 2.000 | Otra línea, debajo de `GROUP BY`: `HAVING SUM(total_ventas) > 2000` |

`WHERE` mira cada fila. `HAVING` mira la suma, cuando ya está hecha.

> **¿No sale ninguna fila?** Mira el texto que buscas: `'comida'` no es lo mismo que `'Comida'`. Y va entre comillas simples, no dobles.

### 5. Junta dos tablas

*Estás en: Fabric*

Las ventas de una en una están en silver, y cada una solo lleva el número de su producto. La categoría está en otra tabla, la de productos. Las dos se juntan por lo que comparten, `id_producto`:

```sql
SELECT p.categoria, ROUND(SUM(v.unidades * v.precio), 2) AS ventas
FROM silver.ventas AS v
JOIN silver.productos AS p ON p.id_producto = v.id_producto
GROUP BY p.categoria
ORDER BY ventas DESC;
```

**Qué comprobar:** 10849.2 y 8154.9, como en el paso 3. Por dos caminos sale lo mismo: así sabes que gold está bien sumada.

- `AS v` y `AS p` son motes, para no escribir el nombre entero de la tabla cada vez.
- `JOIN … ON` busca, para cada venta, su producto. Como BUSCARV en Excel.
- Con `JOIN`, una venta que no encuentra su producto no sale. Con `LEFT JOIN`, sí, y su categoría queda vacía.

> **¿Guardas el historial de tus productos?** Se elige en la [etapa 4](#2-quieres-recordar-cómo-era-antes). Entonces un producto puede tener varias filas, y sus ventas se contarían varias veces. Añade `AND p._current = 1` al final de la línea de `JOIN`: solo mira la fila de ahora. ¿Alguno cambió de categoría? Entonces los dos números no salen iguales: gold cuenta cada venta con la que tenía ese día.

### 6. Lo mismo, arrastrando

*Estás en: Fabric*

En el **editor visual** no escribes: arrastras la tabla, y pulsas botones. Se parece a Power Query. Por debajo, Fabric escribe el SQL.

1. Arriba, al lado de **New SQL query** (Nueva consulta de SQL), pulsa la flecha, y elige **New visual query** (Nueva consulta visual).
2. En el **Explorer** (Explorador), busca `ventas_resumen`, la de gold, y arrástrala hasta el centro.
3. En el cuadro de la tabla, pulsa **+**. Sale una lista larga, con un buscador arriba.
4. Escribe `agrupar` en el buscador, y elige **Group by** (Agrupar por).
5. Elige la columna `categoria`.
6. En **New column name** (Nuevo nombre de columna), escribe `ventas`.
7. En **Operation** (Operación), elige **Sum** (Suma).
8. En **Column** (Columna), elige `total_ventas`.
9. Pulsa **OK** (Aceptar).

**Qué comprobar:** debajo salen las dos filas de siempre, 10849.2 y 8154.9. ¿Con muchos más decimales? Es el mismo número: aquí nadie lo ha redondeado.

> **¿No se deja arrastrar?** Pulsa la tabla con el botón derecho, y elige **Insert into canvas** (Insertar en el lienzo).

> **¿Solo noviembre?** Fíltralo antes de agrupar. En la tabla de abajo, pulsa la flecha que hay en el título `mes`, y deja marcado solo `2026-11`.

### 7. Guárdala con un nombre

*Solo si vas a hacer la misma pregunta más veces*

Tus hojas se guardan solas, en **My queries**. Guardar una con nombre es otra cosa: queda al lado de tus tablas, y se le puede preguntar. Hay tres maneras:

- **Vista.** Una consulta con nombre, que se usa como una tabla. No guarda copia: cada vez que la miras, pregunta otra vez. *Como un canal de la tele: sale lo que hay ahora.*
- **Función.** Una consulta con un hueco, que rellenas al preguntar. *Como una fórmula de Excel: le das un dato, y te contesta.*
- **Procedimiento almacenado.** Una tarea con nombre: varias órdenes, una detrás de otra. En inglés, *stored procedure*. *Como una receta: dices su nombre, y se hacen todos los pasos.*

En un lakehouse y en un warehouse se guardan igual. Cambia una cosa: en el lakehouse, un procedimiento solo puede preguntar.

Cada bloque de este paso va solo. Borra lo que haya en la hoja, pégalo, y pulsa **Run** (Ejecutar).

#### 1. Una vista

*Estás en: Fabric*

```sql
CREATE OR ALTER VIEW dbo.v_por_categoria AS
SELECT categoria, ROUND(SUM(total_ventas), 2) AS ventas
FROM gold.ventas_resumen
GROUP BY categoria;
```

Es la consulta del paso 3, con un nombre delante. `dbo` es un cajón que trae Fabric: ahí va lo tuyo, sin mezclarse con lo de la guía. El orden no se guarda en la vista: se pide al mirarla.

Ahora, pregúntale como a una tabla. El `*` quiere decir «todas sus columnas»:

```sql
SELECT * FROM dbo.v_por_categoria
ORDER BY ventas DESC;
```

**Qué comprobar:** otra vez, 10849.2 y 8154.9. Y a la izquierda, dentro de `dbo`, tu vista está en **Views**.

#### 2. Una función, con un hueco

*Estás en: Fabric*

```sql
CREATE OR ALTER FUNCTION dbo.f_por_mes (@categoria varchar(50))
RETURNS TABLE
AS
RETURN
    SELECT mes, ROUND(SUM(total_ventas), 2) AS ventas
    FROM gold.ventas_resumen
    WHERE categoria = @categoria
    GROUP BY mes;
```

El hueco es `@categoria`. Lo de detrás, `varchar(50)`, dice qué cabe en él: un texto de hasta 50 letras. Rellénalo al preguntar:

```sql
SELECT * FROM dbo.f_por_mes('Comida')
ORDER BY mes;
```

**Qué comprobar:** salen cuatro filas, una por mes. La de noviembre, 3941.1, como en el paso 4.

#### 3. Un procedimiento

*Estás en: Fabric*

```sql
CREATE OR ALTER PROCEDURE dbo.p_resumen_del_mes @mes varchar(7)
AS
SELECT categoria, ROUND(SUM(total_ventas), 2) AS ventas
FROM gold.ventas_resumen
WHERE mes = @mes
GROUP BY categoria
ORDER BY ventas DESC;
```

También tiene un hueco, `@mes`. Aquí la receta lleva un solo paso, y podría llevar más. Para lanzarla no se pregunta: se da la orden, con `EXEC`.

```sql
EXEC dbo.p_resumen_del_mes @mes = '2026-11';
```

**Qué comprobar:** 3941.1 de comida y 2895.3 de bebida.

> **¿Quieres borrar una?** Con la vista, `DROP VIEW dbo.v_por_categoria;`. Con las otras dos, `DROP FUNCTION` y `DROP PROCEDURE`, y su nombre. Tus tablas no se tocan.

**Cuidado:** esto lo has hecho a mano, y la guía no lo conoce. Tu informe no lo usa. Y si llevas tu proyecto a Producción, no viaja: allí hay que lanzarlo otra vez.

### 8. A lo que llega en directo, con KQL

*Solo con Eventhouse*

¿No hiciste la [etapa 5](#5-datos-en-directo) con un Eventhouse? Pasa al [9](#9-a-tu-modelo-con-dax).

KQL se lee de arriba abajo. La primera línea dice la tabla. Cada una de las otras recoge lo que sale de la de encima, y le hace algo. La barra `|` quiere decir «y después».

#### 1. Acerca tu tabla gold

*Estás en: Fabric*

En el Eventhouse están las ventas en directo, y no las de siempre. Para verlas desde ahí se pone un **acceso directo**: lleva a la tabla de tu lakehouse, y no la copia. Como los iconos de tu escritorio.

1. En tu área, abre la base de datos KQL, `ventas_cafe_4_kql`.
2. Pulsa **+**, y elige **New** (Nuevo).
3. Elige **OneLake shortcut** (Acceso directo de OneLake).
4. Elige **Microsoft OneLake**.
5. Elige tu lakehouse, `ventas_cafe_data`, y pulsa **Next** (Siguiente).
6. Abre **Tables** (Tablas), abre `gold`, y marca `ventas_resumen`.
7. Pulsa **Next** (Siguiente), y después, **Create** (Crear).

**Qué comprobar:** en el **Explorer** (Explorador), dentro de **Shortcuts** (Accesos directos), está `ventas_resumen`.

> **¿Hay dos piezas con ese nombre?** Una es el Eventhouse. La otra es la base de datos que lleva dentro: abre esa.

> **¿Te pregunta por el método de conexión?** Deja el que viene puesto, **Pass-through**: cada persona mira con su propia cuenta.

#### 2. La misma pregunta, en KQL

*Estás en: Fabric*

1. A la derecha de la base de datos, pulsa **Explore your data** (Explorar los datos). Se abre una ventana con ejemplos.
2. Borra lo que haya, pega esto, y pulsa **Run** (Ejecutar).

```kql
external_table('ventas_resumen')
| summarize ventas = round(sum(total_ventas), 2) by categoria
| order by ventas desc
```

**Qué comprobar:** 10849.2 de comida y 8154.9 de bebida. Lo mismo que en SQL.

`external_table` quiere decir que la tabla no está aquí, sino en tu lakehouse. `summarize … by` suma y agrupa. ¿Solo noviembre, y solo comida? Pon esta línea debajo de la primera: `| where mes == '2026-11' and categoria == 'Comida'`. Ahí el igual se escribe dos veces. Sale una fila, 3941.1, lo que sumaba en el paso 4.

#### 3. Las ventas en directo

*Estás en: Fabric*

Estas sí están en casa, y su tabla va sin `external_table`. ¿Cuáles son las tres más grandes?

```kql
silver_ventas_directo
| project id_venta, momento, importe = unidades * precio
| top 3 by importe
```

`project` elige las columnas, y `importe` es una nueva, que calculas ahí mismo. `top` se queda con las primeras, de más a menos.

**Qué comprobar:** si enviaste todas las de la etapa 5, son la 1012, con 15; la 1010, con 9, y la 1007, con 8.8.

### 9. A tu modelo, con DAX

*Estás en: Fabric*

Tu informe no pregunta a las tablas: le pregunta al modelo. Ahí el total ya está hecho, y tiene nombre, `[Ventas]`. Por eso aquí no escribes ninguna suma.

1. En tu área, busca el modelo, `ventas_cafe_model`. El modelo, no el informe.
2. Pulsa sus tres puntos, y elige **Write DAX queries**. En español está dentro de **Open** (Abrir): **Abrir en la vista de consulta DAX**.
3. Borra lo que haya, pega esto, y pulsa **Run** (Ejecutar).

```dax
EVALUATE
SUMMARIZECOLUMNS(
    'ventas_resumen'[Categoría],
    "Total", [Ventas]
)
ORDER BY [Total] DESC
```

**Qué comprobar:** 10.849,20 de comida y 8.154,90 de bebida. Lo mismo que con SQL, y sin escribir la suma. Los decimales pueden salir de otra manera.

> **¿Write DAX queries sale en gris?** Es un ajuste de tu área. Pulsa **Workspace settings** (Configuración del área de trabajo), abre **Power BI** y **General**, y marca *Users can edit data models in the Power BI service*. Después, recarga la página.

`EVALUATE` quiere decir «enséñame esta tabla». `SUMMARIZECOLUMNS` hace una fila por cada categoría. Y `"Total", [Ventas]` pone al lado el total de tu modelo, con el nombre que tú le des.

Para noviembre y comida, la misma tabla va dentro de `CALCULATETABLE`, y las condiciones, detrás:

```dax
EVALUATE
CALCULATETABLE(
    SUMMARIZECOLUMNS(
        'ventas_resumen'[Producto],
        "Total", [Ventas]
    ),
    'ventas_resumen'[Categoría] = "Comida",
    'ventas_resumen'[Mes] = "2026-11"
)
ORDER BY [Total] DESC
```

**Qué comprobar:** 2.217,60 del cruasán y 1.723,50 del bocadillo. En DAX, los textos van entre comillas dobles. En SQL, entre simples.

> **¿Sale otro número que en SQL?** Puede que el modelo todavía tenga los datos de antes. En sus tres puntos, pulsa **Refresh now** (Actualizar ahora), y pregunta otra vez.

### 10. Que te la escriba Claude

*Estás en: VS Code · el chat de Claude*

No hace falta saberse todo esto de memoria. Claude conoce los tres idiomas, y en la carpeta de tu proyecto están los nombres de tus tablas. Lo tuyo es entender cada línea antes de lanzarla.

¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día). Después, pregunta con tus palabras:

> **Tú:** Con la tabla gold de mi proyecto, escríbeme en SQL cuánto he vendido cada mes de cada categoría. No la lances tú. Explícame cada línea, y la pego yo en Fabric
>
> **Claude:** Aquí la tienes. `SELECT` pide el mes, la categoría y la suma. `FROM` dice la tabla. `GROUP BY` hace una fila por cada mes y categoría. Y `ORDER BY` las pone por meses

Antes de pegarlo en Fabric, mira tres cosas:

1. Que empieza por `SELECT`. ¿Ves un `DELETE`, un `UPDATE`, un `INSERT` o un `DROP`? Esas órdenes cambian o borran. No lo lances, y pregunta para qué está.
2. Que la tabla y las columnas son las tuyas.
3. Que sabes qué hace cada línea. ¿Hay una que no? Pregúntaselo: «¿qué hace `GROUP BY` aquí?».

*Estás en: Fabric*

¿Todo en orden? Pégala en una hoja de SQL, y pulsa **Run** (Ejecutar).

**Qué comprobar:** salen ocho filas, dos por mes. Busca una que ya conoces: la comida de noviembre, 3941.1, como en el paso 4. Si un número que conoces sale bien, puedes fiarte más de los otros.

> **¿Da un error?** Copia lo que dice **Messages** (Mensajes), y pégalo en el chat. El error, y no las filas: el chat no es sitio para datos de personas. Dile también que es T-SQL: así se llama el SQL de estas hojas.

> **¿La quieres en otro idioma?** «Pásamela a DAX, para mi modelo». Y compara las dos: tienen que dar lo mismo.

### 11. La chuleta de las preguntas

*Solo para leer*

La misma pregunta, en los tres idiomas:

| Qué haces | SQL | KQL | DAX |
|---|---|---|---|
| Decir la tabla | `FROM` | La primera línea | Delante de cada columna |
| Quedarte con unas filas | `WHERE` | `where` | `CALCULATETABLE` |
| Agrupar y sumar | `GROUP BY` y `SUM` | `summarize … by` | `SUMMARIZECOLUMNS` |
| Elegir las columnas | `SELECT` | `project` | Las que escribes dentro |
| Ordenar | `ORDER BY` | `order by` | `ORDER BY` |
| Buscar un texto | `= 'Comida'` | `== 'Comida'` | `= "Comida"` |

Quédate con dos frases:

- Cada sitio tiene su idioma: SQL para las tablas, KQL para lo que llega en directo, y DAX para el modelo.
- La misma pregunta tiene que dar el mismo número. Si no, para y mira por qué.

Ya sabes preguntar a tus datos, y comprobar un número por otro camino. ¿Y cómo les llega todo a los demás, con un solo enlace? Es la [etapa 15](#15-reparte-tu-informe).

## 15. Reparte tu informe

En la [etapa 6](#6-quién-ve-qué) repartiste tu informe con un enlace. Con uno solo va bien. Pero ya tienes también una hoja para imprimir, y puede que otro informe más: tres enlaces, y nadie sabe cuál era cuál. Al acabar esta etapa hay una aplicación: un solo sitio, con un solo enlace, donde cada grupo encuentra lo suyo. Y sabes qué hacer cuando alguien te pide un correo cada lunes, o hacer su propio informe con tus datos.

Montas la aplicación → Haces un público para cada grupo → Les das acceso → La pones al día

**Todavía sin probar en Fabric.** Aquí no hay ningún programa mío: son botones de Fabric y de Power BI, y los pulsas tú. Sus nombres, y lo que hace cada uno, salen de las páginas de Microsoft, leídas en diciembre de 2026. Falta pulsarlos. ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas dos cosas de la [etapa 6](#6-quién-ve-qué): la tarjeta de tu área, y los roles, o la lista de la [etapa 13](#13-una-sola-regla-para-todos). Sin la tarjeta, los demás abren la aplicación y no ven datos. Sin roles ni lista, lo ven todo. Aquí seguimos con el café.

> **¿Ya tienes Producción?** Monta la aplicación en esa área, y no en Pruebas: es la que usa la gente. La hoja de la [etapa 12](#12-un-informe-para-imprimir) todavía no llega hasta allí, así que de momento va solo el informe.

| Lo que quieres | Tus pasos |
|---|---|
| Que alguien abra tu informe, y nada más | Ninguno. Te basta con el enlace de la etapa 6 |
| El informe y la hoja, en un mismo sitio | Del 1 al 5 |
| Que el informe les llegue solo, por correo | El [6](#6-que-llegue-al-correo) |
| Ver tu proyecto por dentro, o pasar una plantilla | El [7](#7-tu-proyecto-en-ficheros-de-texto) y el [8](#8-una-plantilla-y-una-dirección) |
| Que otra persona haga su propio informe | El [9](#9-que-otra-persona-haga-su-propio-informe) |
| Preparar el DP-600 | Del 7 al 10 |

### 1. Cinco maneras de que lo vean

*Solo para leer*

Todas enseñan el mismo informe. Lo que las separa es una pregunta: al abrirlo, ¿mira Fabric quién eres?

| La manera | Qué le llega | ¿Ve solo lo suyo? |
|---|---|---|
| Un enlace, el de la etapa 6 | Un informe | Sí, lo de su rol |
| Una aplicación | Varios informes, con un menú | Sí, lo de su rol |
| Dentro de Teams o de PowerPoint | El informe, sin salir de allí | Sí, lo de su rol |
| Un correo | Una foto del informe | No: lo que ve quien lo crea |
| Un papel, o un PDF | La hoja de la etapa 12 | No: lo que ve quien lo hace |

Las tres primeras son puertas: cada persona entra con su cuenta, y necesita acceso y su rol. Las dos últimas son fotos: quien las tiene, las ve.

> **Hay una sexta, y no la uses.** En **File → Embed report** (Archivo → Insertar informe) está **Publish to web (public)** (Publicar en web, público). Deja tu informe abierto en Internet: lo ve cualquiera, sin cuenta, y puede llegar también a los datos de debajo.

**¿Hay que pagar?** Depende de dos cosas:

- **Licencia.** Lo que tu cuenta puede hacer en Power BI. Con la gratuita trabajas para ti. Con una de pago, como Power BI Pro, también repartes. *Como un carnet: uno te deja entrar, y otro te deja traer invitados.*
- **Capacidad.** La potencia de Fabric que tienes, por tamaños. La de la prueba gratuita puede ser F4 o F64. *Como la potencia de la luz.*

| La manera | Qué necesitas tú | Qué necesita quien lo mira |
|---|---|---|
| Enlace, aplicación, Teams o PowerPoint | Una licencia de pago, o [la prueba gratuita de Power BI](#2-crea-tu-área-de-trabajo) | Con una capacidad menor de F64, lo mismo que tú. Con F64 o más, le vale la gratuita |
| Un correo a otras personas | Una licencia de pago | Para leer el correo, nada |
| Un papel, o un PDF | Lo mismo que para abrir la hoja | Nada |

> **¿Cómo se pone en Teams?** En el canal, pulsa **+**, elige **Power BI**, y pulsa **Save** (Guardar). Pega el enlace en **Paste a Power BI link** (Pegar un vínculo de Power BI), y pulsa **Add tab** (Agregar pestaña). Ponerlo ahí no le da permiso a nadie.

> **¿Y en PowerPoint?** En el informe, pulsa **Share** (Compartir), y **Open in PowerPoint** (Abrir en PowerPoint). Tampoco le da permiso a nadie. No elijas **Public snapshot**: eso ya es una foto, y la ve cualquiera que abra la presentación.

### 2. Monta la aplicación

*Estás en: Fabric*

- **Aplicación (app).** Un sitio con tu informe, tu hoja y lo que quieras añadir, con un menú y un solo enlace. En Fabric se llama *org app*. *Como una tienda: la gente ve lo que has puesto en el escaparate, y no el almacén.*

1. Entra en tu área: Pruebas, o la de Producción si ya la tienes. Pulsa **New** (Nuevo). Si no lo ves, es **New item** (Nuevo elemento).
2. Elige **Org app** (Aplicación de la organización), y ponle un nombre: `Ventas café`.
3. Pulsa **Create** (Crear).
4. Pulsa **Add content** (Agregar contenido). Marca `ventas_cafe_report` y, si la hiciste, la hoja: `ventas_cafe_para_imprimir`.
5. Pulsa **Add to app** (Agregar a la aplicación). ¿Sale antes **Next: Visibility**? Púlsalo, y deja las dos piezas marcadas.
6. Pulsa **Save** (Guardar).

**Qué comprobar:** pulsa **View app** (Ver aplicación). En el menú están el informe y la hoja, y el informe dice 19.004,1. Fuera de tu área, todavía no la ve nadie.

> **¿No sale Org app?** Puede que esté apagado en tu empresa. El ajuste se llama *Users can discover and create org apps*, y lo enciende quien lleva Fabric: pídeselo. Mientras, te vale la aplicación del área de trabajo: está al final del [paso 5](#5-ponla-al-día).

**¿Hay que pagar?** La aplicación no se paga aparte. Hace falta lo mismo que para el enlace, y vale para los pasos 2 a 5.

> **¿Quieres una portada?** Pulsa **Add** (Agregar), y **Overview** (Información general): una página con todo lo que hay dentro. Al entrar se abre lo primero del menú. Para subirla, en sus tres puntos, pulsa **Move up** (Subir), y guarda otra vez.

> **¿Y el sello, y la descripción?** La aplicación tiene los suyos, aparte de los de tu informe. Se ponen en su **Settings** (Configuración). Qué quiere decir cada sello está en la [etapa 7](#5-los-tres-sellos).

> **¿No te deja guardar?** Te falta permiso para repartir lo que has puesto dentro. En la práctica, hace falta la llave del área de Admin o la de Member.

### 3. Un público para cada grupo

*Estás en: Fabric*

El informe es para todos. La hoja, solo para la gestoría. No hacen falta dos aplicaciones: basta con dos públicos.

> **¿Tu gestoría es otra empresa?** Entonces la aplicación no le sirve: aquí solo entra gente de la tuya. Mándale la hoja en PDF, como en la [etapa 12](#6-guárdala-en-pdf-e-imprímela).

¿No tienes la hoja, o montas la aplicación en Producción? Entonces te vale el público que ya viene hecho. Salta al [paso 4](#4-dales-acceso-y-compruébalo), y pon en él a todos.

- **Público.** Unas personas, y lo que sale en su menú. En Fabric se llama audiencia, *audience*. *Como las cartas de un restaurante: una para los niños, otra para los mayores, y una sola cocina.*

1. Abre la aplicación, y pulsa **Edit app** (Editar aplicación).
2. Pulsa **Manage audiences** (Administrar audiencias). Ya hay un público hecho.
3. En los tres puntos de ese público, pulsa **Rename** (Renombrar), y llámalo `Equipo`.
4. Pulsa **New audience** (Nueva audiencia), y llámalo `Gestoría`.
5. Marca qué ve cada uno. Hay una casilla para cada pieza y cada público: ponlas como en la tabla de abajo.
6. Pulsa **Save** (Guardar).

| La pieza | Equipo | Gestoría |
|---|---|---|
| `ventas_cafe_report` | Sí | Sí |
| `ventas_cafe_para_imprimir` | No | Sí |

> **Un público no es un candado.** Dice qué piezas salen en el menú de cada grupo. No dice qué filas. La cocina y la barra están en el mismo público, y abren el mismo informe. Que cada una vea solo lo suyo lo hacen los roles de la [etapa 6](#6-quién-ve-qué), o la lista de la [etapa 13](#13-una-sola-regla-para-todos).

**Qué comprobar:** abre otra vez **Manage audiences** (Administrar audiencias). La hoja está marcada en Gestoría, y en Equipo no.

> **¿Se puede abrir una pieza que está sin marcar?** En principio no: al quitar la marca, la aplicación quita también su permiso. Pero hay una opción que lo cambia, **Access to hidden content** (Acceso al contenido oculto), dentro de **Item access setting** (Configuración de acceso a elementos). Si la enciendes en un solo público, todos pueden abrirlo todo. Déjala apagada.

> **¿Le hiciste otro informe a la barra, en la etapa 6?** Entonces son tres públicos. En el de la barra, marca solo su copia, `ventas_cafe_report_barra`. Y en Equipo se queda la cocina, con el informe de siempre.

### 4. Dales acceso, y compruébalo

*Estás en: Fabric*

1. En la aplicación, pulsa **Share** (Compartir), y **Add person or group** (Agregar persona o grupo).
2. Escribe el grupo de la cocina y el de la barra, o sus correos, y elige el público Equipo. ¿Te saltaste el paso 3? Solo hay uno: elige ese.
3. ¿Sale una opción para que ellos también la repartan? Déjala sin marcar.
4. Haz lo mismo con la gestoría, y el público Gestoría.
5. Fabric les avisa por correo. ¿Es un grupo sin correo? Entonces pasa tú el enlace: **Share** (Compartir), y **Copy link to this app** (Copiar vínculo a esta aplicación). Solo le abre a quien ya tiene acceso.

Y ninguna llave del área. A quien la tiene no le filtra ningún rol.

**Qué comprobar:** con tu cuenta no puedes, porque a ti te lo enseña todo. **Preview app** (Vista previa de la aplicación) tampoco vale: es tu cuenta. Pide a una persona de cada grupo que la abra con la suya, y que te diga qué ve:

| Quién | Qué hay en su menú | Qué total ve |
|---|---|---|
| La cocina | El informe | 10.849,2 |
| La barra | El informe | 8.154,9 |
| La gestoría | El informe y la hoja | 19.004,1 |

En la hoja, el total de la gestoría sale con dos decimales: 19.004,10. Es el mismo.

Y una pregunta más, para Claude: «¿está cerrado de verdad?». Es el [paso 8 de la etapa 13](#8-pregunta-si-está-cerrado-de-verdad), y busca otras puertas abiertas. Los públicos de la aplicación no los mira: esos los miras tú.

> **¿Abre la aplicación, y el informe sale sin datos?** La aplicación abre la puerta, y los datos los da el modelo. Si le pasa a una persona, le falta su [rol](#3-pon-a-cada-persona-en-su-rol), o su fila en la [lista](#6-entra-alguien-y-otra-persona-se-va). Si les pasa a todos, mira la [tarjeta](#4-haz-que-el-modelo-use-la-tarjeta).

> **¿Le has dado acceso, y dice que no lo tiene?** Con un grupo grande puede tardar un rato. Después, que cierre la sesión de Fabric y vuelva a entrar.

> **¿Dónde la encuentra otro día?** En Fabric, a la izquierda, en **Apps** (Aplicaciones). En **My apps** (Mis aplicaciones) todavía no sale.

> **¿Y los enlaces de la etapa 6?** Siguen abriendo. Si ya no hacen falta, quítalos: en los tres puntos del informe, **Manage permissions** (Administrar permisos), y **Links** (Vínculos). Así cuidas una sola puerta.

### 5. Ponla al día

*Estás en: Fabric*

Dentro de la aplicación no hay una copia de tu informe: está el tuyo. Por eso, casi todo se pone al día sin que hagas nada:

| Cambias… | Cuándo lo ve la gente |
|---|---|
| Los datos, con una carga nueva | La próxima vez que abre el informe |
| El informe: un color, un gráfico | En cuanto queda guardado en Fabric |
| Lo que hay en la aplicación, o sus públicos | Cuando pulsas **Save** (Guardar) |

**Para añadir un informe:**

1. Abre la aplicación, y pulsa **Edit app** (Editar aplicación).
2. Pulsa **Add content** (Agregar contenido), y marca el informe.
3. Fabric te pregunta qué públicos lo ven. Elígelos, y pulsa **Add to app** (Agregar a la aplicación).
4. Pulsa **Save** (Guardar).

**Para sacar a una persona:**

1. Pulsa **Share** (Compartir), y **Manage access** (Administrar acceso).
2. En el menú de esa persona, pulsa **Remove access** (Quitar acceso).

Pierde lo que le dio la aplicación. ¿Tenía también un enlace, o una llave del área? Eso sigue abriendo: quítaselo aparte.

**Qué comprobar:** pulsa **View app** (Ver aplicación). El informe nuevo está en el menú.

> **¿Y si un cambio sale mal?** La gente lo ve al momento. Para eso está [Producción](#9-de-pruebas-a-producción): cambias en Pruebas, lo miras, y ellos siguen con lo de antes hasta que lo llevas.

Hay otra clase de aplicación, la **del área de trabajo**. Es la de siempre, y puede que en tu empresa uséis esa. Sirve para lo mismo, y cambia esto:

| | La de esta etapa | La del área de trabajo |
|---|---|---|
| Cómo empieza | **New** (Nuevo), y **Org app** (Aplicación de la organización) | **Create app** (Crear aplicación), en tu área |
| Cuántas puede haber | Las que quieras | Una en cada área |
| Cuándo se ve un cambio | Al momento | Cuando pulsas **Update app** (Actualizar aplicación) |
| La hoja para imprimir | Trae su permiso | Tienes que dar permiso tú, en el modelo |
| Si sacas a alguien | Pierde también el permiso del modelo | Ese permiso se lo quitas tú |

### 6. Que llegue al correo

*Estás en: Fabric*

Una foto del informe en el correo, cada lunes. Se llama suscripción, y los botones son los de la hoja: están en la [etapa 12](#9-que-llegue-sola-al-correo). Antes de pulsarlos, decide quién la crea, porque el correo lleva lo que ve **quien la crea**:

| Si… | La crea… |
|---|---|
| Todos pueden verlo todo | Tú, y pones los correos de los demás |
| Cada persona ve lo suyo | Cada persona, la suya |

Con el informe, tres cosas son distintas:

1. El correo lleva la foto de una página, y en **Report page** (Página del informe) dices cuál. El informe entero, en PDF, pide una capacidad Premium, que en Fabric es F64 o mayor, o una licencia Premium por usuario.
2. Hay una casilla, **Permission to view the report/dashboard in Power BI** (Permiso para ver el informe o el panel en Power BI). Con ella, quien no tenía acceso al informe pasa a tenerlo. Déjala sin marcar: el acceso lo das en la aplicación.
3. El informe se puede pedir desde dentro de la aplicación. La hoja no: esa, desde tu área.

**Qué comprobar:** pulsa **Run now** (Ejecutar ahora), y abre el correo. Si lo ha pedido alguien de la cocina, dice 10.849,2. ¿Dice 19.004,1? Lo ha creado alguien que lo ve todo: bórralo.

**¿Hay que pagar?** Para mandárselo a otras personas, sí: una licencia de pago. Para pedir el tuyo, también, menos si tu área está en una capacidad Premium: en Fabric, F64 o mayor. Con la prueba gratuita de Fabric, no le llega a nadie de fuera de tu empresa.

> **¿Quieres borrarla, o ha dejado de llegar?** Se borra en **Subscribe** (Suscribirse), con el dibujo de la papelera. Y deja de llegar al cabo de un año, o si cambias el nombre de la página. Entonces, créala otra vez.

### 7. Tu proyecto, en ficheros de texto

Un informe de Power BI se puede guardar de dos maneras. En un bloque cerrado, el `.pbix`. O abierto, en una carpeta con ficheros de texto, que se pueden leer, comparar y guardar en Git. A lo segundo se le llama proyecto, y su fichero acaba en `.pbip`.

#### 1. Mira el tuyo

*Estás en: VS Code*

La guía escribe el tuyo así desde el principio. ¿Habías cerrado la ventana? [Vuelve a tu carpeta](#cuando-vuelvas-otro-día). Abre la de tu proyecto, y dentro, `fabric`. Solo para mirar, sin cambiar nada:

| Carpeta o fichero | Qué es |
|---|---|
| `ventas_cafe_model.SemanticModel` | Tu modelo: una carpeta |
| Dentro, `definition/tables/ventas_resumen.tmdl` | Tu tabla, con sus columnas y sus totales |
| Dentro, `definition/expressions.tmdl` | De qué lakehouse lee |
| `ventas_cafe_report.Report` | Tu informe: otra carpeta |
| Dentro, `definition/pages` | Sus páginas, con un fichero para cada gráfico |
| Dentro, `definition.pbir` | A qué modelo le pregunta |

**Qué comprobar:** abre `ventas_resumen.tmdl`, y busca `measure 'Ventas'`. Al lado está su cuenta: `SUM('ventas_resumen'[total_ventas])`.

#### 2. Haz uno en tu ordenador

*Solo si usas Power BI Desktop*

*Estás en: Power BI Desktop*

Por si quieres hacer un informe tú, con el ratón, sobre el mismo modelo. El camino de la [etapa 8](#16-los-otros-ficheros) es otro: abre el modelo para cambiarlo. Este solo le pregunta, y no puede estropearlo.

1. Entra con tu cuenta, y abre **Home → Get data → Power BI semantic models** (Inicio → Obtener datos → Modelos semánticos de Power BI).
2. Elige `ventas_cafe_model`, y pulsa **Connect** (Conectar).
3. Pon un gráfico, el que quieras.
4. Abre **File → Save as** (Archivo → Guardar como). De tipo, elige `.pbip`.

**Qué comprobar:** en la carpeta hay un fichero `.pbip`, y otra carpeta que acaba en `.Report`. El fichero es solo un atajo para abrirlo: tu informe es la carpeta. El modelo no está ahí. Sigue en Fabric, y tu informe le pregunta.

**¿Hay que pagar?** No. Power BI Desktop es gratuito, y guardar en tu ordenador también. Para subir ese informe y repartirlo, mira la tabla del [paso 1](#1-cinco-maneras-de-que-lo-vean).

> **¿Vas a mandarle la carpeta a alguien?** Mira antes si hay otra dentro que se llama `.pbi`, y no la mandes: puede llevar una copia de los datos.

### 8. Una plantilla, y una dirección

*Solo si usas Power BI Desktop*

Son dos ficheros para pasárselos a otra persona. Ninguno lleva datos ni contraseñas:

- **Plantilla (.pbit).** Un informe ya montado, con sus páginas y sus cuentas, y vacío. *Como un molde de bizcocho: la masa la pones tú.*
- **Dirección (.pbids).** Dónde están los datos, y nada más. Quien lo abre entra con su cuenta. *Como una tarjeta con la dirección, y sin la llave.*

#### 1. Guarda la plantilla

1. Abre un informe tuyo, y quita los filtros que lleven un nombre. Los datos no van en la plantilla, pero lo que pone en un filtro, sí.
2. Abre **File → Export → Power BI template** (Archivo → Exportar → Plantilla de Power BI).
3. Escribe para qué sirve, y pulsa **OK** (Aceptar).

#### 2. Guarda la dirección

*Solo si tus datos vienen de una base de datos*

Con el informe del paso 7 no se puede: le pregunta a un modelo de Fabric, y una dirección no sabe abrirlo. Hace falta otro, que lea de un sitio al que también llegue la otra persona, como una base de datos.

1. En ese informe, abre **File → Options and settings → Data source settings** (Archivo → Opciones y configuración → Configuración de origen de datos).
2. Elige el origen, y pulsa **Export PBIDS**.

**Qué comprobar:** ábrelos con doble clic. La plantilla abre un informe nuevo, ya montado, y va a buscar los datos con tu cuenta. La dirección te pide entrar, y después, qué tablas quieres.

**¿Hay que pagar?** No, ninguno de los dos.

> **¿Y una dirección para los datos del café?** Solo podría llevar a tu lakehouse, por su puerta de SQL, y allí los roles del modelo no cuentan: quien tiene permiso ve la tabla entera. Es para quien prepara los datos contigo, y no para quien solo mira. Para que otra persona use tu modelo, sigue con el paso 9.

### 9. Que otra persona haga su propio informe

*Estás en: Fabric*

Alguien del equipo quiere otro gráfico, y otro, y otro. No le mandes un fichero: dale permiso para usar tu modelo. Así, Ventas quiere decir lo mismo en su informe y en el tuyo.

- **Permiso de crear.** Deja hacer informes nuevos con tu modelo, y no deja cambiarlo. En Fabric se llama *Build*. *Como prestar tu cocina: cada uno hace su plato, y nadie toca tus recetas.*

1. En los tres puntos de `ventas_cafe_model`, pulsa **Manage permissions** (Administrar permisos).
2. En **Direct access** (Acceso directo), pulsa **Add user** (Agregar usuario).
3. Escribe el correo de esa persona.
4. Hay tres casillas. Deja marcada solo la de crear: **Allow recipients to build content with the data associated with this semantic model** (Permitir que los destinatarios compilen contenido con los datos asociados a este modelo semántico). Las otras dos le dejarían cambiar tu modelo, o repartirlo.
5. Pulsa **Grant access** (Conceder acceso).

Esa persona lo abre en Power BI Desktop, como en el [paso 7](#2-haz-uno-en-tu-ordenador). Y ve más que con la aplicación:

| | Con la aplicación | Con el permiso de crear |
|---|---|---|
| Las filas | Las de su rol | Las de su rol |
| Las columnas escondidas | No le salen | Le salen todas |
| Llevarse los datos a Excel | Lo que tú decidas, en la [etapa 13](#9-decide-si-se-pueden-llevar-los-datos) | Sí, también las filas de debajo |
| Entrar con otros programas | No | Sí, para mirar |

Por eso en la etapa 6 dejaste esa casilla sin marcar. Dale este permiso solo a quien hace informes contigo, y nunca a un público entero. ¿Hay una columna que no puede ver? Esconderla no basta: [ciérrala](#12-cierra-una-columna).

**Qué comprobar:** que ponga Ventas en su informe, y te diga qué sale. Si es de la cocina, 10.849,2: el rol también manda ahí. ¿No le sale nada? Le falta su rol.

**¿Hay que pagar?** Sí. Para guardar su informe en un área y repartirlo, esa persona necesita también una licencia de pago. Con la gratuita, solo puede hacerlo para ella, en **My workspace** (Mi área de trabajo), y si tu capacidad es F64 o más.

> **¿Y si un día borras tu modelo?** Su informe deja de funcionar. Antes de cambiarlo o de borrarlo, mira quién lo usa: es el [análisis de impacto](#13-antes-de-cambiar-algo-mira-el-impacto).

### 10. La puerta para otros programas

*Solo para leer*

Hay programas que no son de Fabric y saben trabajar con un modelo. Entran por una puerta que se llama **XMLA**, con la dirección de tu área: empieza por `powerbi://`, y está en la [etapa 8](#16-los-otros-ficheros). Basta con saber que existe, y para qué:

| Quieres… | ¿Hace falta? |
|---|---|
| Que la gente vea tu informe | No |
| Que otra persona haga informes con tu modelo | No: basta con el [paso 9](#9-que-otra-persona-haga-su-propio-informe) |
| Saber por qué una cuenta tarda, con DAX Studio | Sí, para leer |
| Cambiar el modelo, con Tabular Editor | Sí, para escribir. En un proyecto de la guía, pídeselo mejor a Claude: así queda en tus versiones |

Con el permiso de crear, por ahí se pregunta y no se cambia nada, y los roles siguen contando. Con una llave de Admin, Member o Contributor, se ve todo. Y se puede cambiar, si quien lleva la capacidad lo ha permitido.

**¿Hay que pagar?** El área tiene que estar en una capacidad, o en Premium por usuario, que es otra licencia de pago. DAX Studio y Tabular Editor 2 son de código abierto, y gratuitos.

### 11. Lo que todavía falta

*Solo para leer*

| Esto | Qué pasa |
|---|---|
| Que la aplicación la monte Claude | No la monta. La guía no tiene un comando para eso: los botones los pulsas tú |
| Llevarla a Producción | Con el comando de la guía no viaja: móntala allí a mano, y da los accesos otra vez. Si tus áreas van con Git, o con una canalización de implementación, Microsoft dice que sí viaja, menos las personas |
| Que se borre con el proyecto | No se borra, porque no la creó Claude. En sus tres puntos, pulsa **Delete** (Eliminar). Tus informes se quedan, y la gente pierde lo que le dio la aplicación |
| La hoja, dentro de Producción | Todavía no: se queda en Pruebas |
| Repartir a gente de fuera de tu empresa | Aquí no está. Pregúntalo a quien lleva Fabric en tu empresa |
| Ver esto funcionar | Lo primero que voy a mirar es la tabla del [paso 4](#4-dales-acceso-y-compruébalo), con otras cuentas |

### 12. La chuleta de repartir

*Solo para leer*

| Quiero… | Qué hago |
|---|---|
| Que una persona vea mi informe | El enlace de la etapa 6 |
| Juntar varios informes en un sitio | **New** (Nuevo), y **Org app** (Aplicación de la organización) |
| Que cada grupo encuentre lo suyo | Un público para cada uno, en **Manage audiences** (Administrar audiencias) |
| Que cada persona vea solo sus filas | Su rol, o su fila en la lista. Un público no lo hace |
| Sacar a alguien | **Manage access** (Administrar acceso), y **Remove access** (Quitar acceso) |
| Que el informe llegue solo | **Subscribe** (Suscribirse). Si hay roles, cada persona pide el suyo |
| Que otra persona haga informes | Permiso de crear, en los tres puntos del modelo |

Quédate con dos frases:

- Un público dice qué piezas salen. Un rol dice qué filas.
- Un correo y un papel llevan lo que ve quien los hace.

Ya lo has repartido: un solo enlace, y cada persona encuentra lo suyo. ¿Y si un día el informe va lento? Es la [etapa 16](#16-cuando-tu-modelo-crece).

## 16. Cuando tu modelo crece

El café tiene 370 ventas, y su informe va rápido. ¿Y si fueran 300 millones? Casi todo lo que has montado sigue valiendo. Pero un día un informe va lento, y cada persona tiene su teoría: que falta potencia, que es la red, que hay que hacerlo otra vez. Al acabar esta etapa sabes mirar antes de tocar: dónde están los datos, qué tarda y qué se prueba primero.

Sabes dónde están los datos → Mides qué tarda → Pruebas los remedios baratos → Y si no basta, los grandes

**Probada en Fabric solo en parte.** Allí he mirado el interruptor del paso 2, y cumple: lo que carga el pipeline sale en el informe sin pulsar nada. Las dos preguntas del paso 6 las he lanzado en Power BI Desktop. Los demás botones están sin pulsar: sus nombres salen de las páginas de Microsoft, leídas en diciembre de 2026. Y no doy ningún tiempo, porque no lo he medido. ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas el café de la [etapa 2](#2-tu-primer-proyecto). ¿Tu informe dice 19.004,1? Perfecto. ¿Dice 18.751,9? Es el total del primer día: también vale, y algún número te saldrá distinto.

> **Con el café, aquí solo se mira.** Los pasos 2, 3, 4 y 6 no cambian nada. Los pasos del 7 al 10 cuentan cosas que sí cambian un modelo, y algunas no tienen vuelta atrás. Si las quieres probar, hazlo con otro modelo, uno que puedas borrar.

| Lo que quieres | Tus pasos |
|---|---|
| Saber por qué ves un número viejo | [Paso 2](#2-qué-hace-refresh-now-en-el-tuyo) |
| Que tu informe vaya más rápido | Del 4 al 6 |
| Montar un modelo con muchísimos datos | El 1, el 3, el 7 y el 8 |
| Preparar el DP-600 | Todos |

### 1. Dónde están los datos cuando preguntas

*Solo para leer*

Cada gráfico le pregunta al modelo. ¿Y el modelo, de dónde saca la respuesta? Cada una de sus tablas lo hace a su manera. Tres las viste en la [etapa 11](#4-de-dónde-lee-los-datos), y hay una más:

- **Direct Lake.** Lee los ficheros de tus tablas de Fabric, y trae a la memoria solo las columnas que le piden. *Como cocinar con lo que hay en la nevera.*
- **Import (Importar).** Guarda una copia de todo dentro del modelo. *Como hacer la compra de la semana.*
- **DirectQuery.** No guarda nada: le pregunta al origen cada vez. *Como bajar a la tienda por cada cosa.*
- **Dual.** Contesta con su copia, o le pregunta al origen, según con qué tabla se junte. *Como tener sal en casa, y saber dónde la venden.*

| Manera | Qué hay que recargar | Cuándo te conviene |
|---|---|---|
| Direct Lake | Ningún dato: solo mira cuáles son los últimos ficheros | Tus datos ya están en Fabric. Es la tuya |
| Import | Toda la copia, o [solo los días nuevos](#7-que-solo-se-recarguen-los-días-nuevos) | Los datos están fuera de Fabric, o no tienes una capacidad |
| DirectQuery | Nada | Hay que ver lo de ahora mismo, y el origen aguanta las preguntas |
| Dual | Su copia | Una tabla pequeña que se une a unas de Import y a otras de DirectQuery |

Las dos primeras contestan de memoria. DirectQuery espera al origen en cada gráfico, y por eso suele ser la más lenta.

### 2. Qué hace Refresh now en el tuyo

*Estás en: Fabric*

En un modelo de importación, **Refresh now** (Actualizar ahora) copia todos los datos otra vez. En el tuyo no copia ninguno: mira cuáles son los últimos ficheros de cada tabla, y se queda con esa lista. En inglés se llama *framing*.

Por eso a veces ves el número viejo: el informe enseña lo que había la última vez que el modelo miró. Casi nunca hay que pulsar el botón, porque hay un interruptor que lo hace solo. Búscalo, sin cambiarlo:

1. En tu área, pulsa los tres puntos de `ventas_cafe_model`, y elige **Settings** (Configuración).
2. Abre **Refresh** (Actualizar).

**Qué comprobar:** **Keep your Direct Lake data up to date** (Mantener actualizados los datos de Direct Lake) está encendido. Viene así, y Microsoft aconseja dejarlo.

¿Y si el número sigue siendo el de ayer?

| Qué puede pasar | Qué haces |
|---|---|
| La carga ha fallado, o no ha acabado | [Pregunta por qué](#12-si-falla-pregunta-por-qué). El modelo no tiene nada nuevo que enseñar |
| El interruptor está apagado | Enciéndelo, o pulsa **Refresh now** (Actualizar ahora) después de cada carga |
| El modelo dio un error al mirar, y Fabric dejó de intentarlo | Arregla el error, y pulsa **Refresh now** (Actualizar ahora). Si acaba bien, vuelve a mirar solo |

> **¿Y quién lo pulsa en tu proyecto?** Si cargas los datos con Claude, en el chat, él recarga el modelo al final y compara los totales. El horario de la noche no lo hace: ahí cuentas con el interruptor.

### 3. Cuál de los dos tienes, y cuánto le cabe

*Estás en: VS Code*

Hay dos clases de Direct Lake, y no hacen lo mismo cuando algo no cabe. Mira cuál es la tuya, sin cambiar nada:

1. [Vuelve a tu carpeta](#cuando-vuelvas-otro-día), y abre la de tu proyecto.
2. Abre `fabric`, después `ventas_cafe_model.SemanticModel`, y dentro, `definition`.
3. Abre `expressions.tmdl`.

**Qué comprobar:** pone `AzureStorage.DataLake`. El tuyo va sobre OneLake: lee los ficheros directamente. Si miras el de otra persona y pone `Sql.Database`, u `OneLake.SqlAnalytics`, ese va por la puerta de SQL, la de la [etapa 14](#14-pregunta-tú-a-tus-datos).

| | Sobre OneLake, el tuyo | Por SQL |
|---|---|---|
| De dónde puede leer | De varios sitios de Fabric | De uno solo |
| Una vista de SQL, como tabla | No vale | Vale, pero pasa a DirectQuery |
| Juntarlo con tablas de Import | Se puede | No se puede |
| Si algo no cabe | La recarga falla, y el informe no contesta hasta que lo arreglas | Pasa a DirectQuery: contesta, pero más despacio |

- **Respaldo (fallback).** Pasar a DirectQuery cuando no se puede de la otra manera. *Como bajar por la escalera cuando no va el ascensor.*

El tuyo no lo tiene. En uno que va por SQL, la consulta DAX `EVALUATE TABLETRAITS()` te dice si está pasando.

¿Y cuánto cabe? Depende de tu capacidad. Estos son dos de los límites, de [la tabla de Microsoft](https://learn.microsoft.com/es-es/fabric/fundamentals/direct-lake-overview#fabric-capacity-requirements), leída en diciembre de 2026:

| Tu capacidad | Filas en una tabla | Ficheros en una tabla |
|---|---|---|
| F2, F4, F8, F16 o F32 | 300 millones | 1.000 |
| F64 | 1.500 millones | 5.000 |

La prueba gratuita puede ser F4 o F64. Al tope de ficheros se puede llegar mucho antes que al de filas: basta con muchas cargas pequeñas, y una tabla que nadie cuida.

### 4. Mide antes de tocar

*Estás en: Fabric*

«Va lento» no dice nada. Hace falta saber qué gráfico tarda, y en qué. Power BI trae un reloj para eso:

1. Abre tu informe, `ventas_cafe_report`, y pulsa **Edit** (Editar).
2. Abre **View → Performance Analyzer** (Ver → Analizador de rendimiento).
3. Pulsa **Start recording** (Iniciar grabación).
4. Pulsa **Refresh visuals** (Actualizar objetos visuales).
5. Cuando hayan salido todos, pulsa **Stop** (Detener).

**Qué comprobar:** hay una fila por cada gráfico, con lo que ha tardado, en milésimas. Abre la que más, y mira en qué se ha ido:

| Lo que pone | Qué es | Si es lo que más tarda |
|---|---|---|
| **DAX query** (Consulta DAX) | El modelo busca la respuesta | Mira su cuenta, en el [paso 6](#6-la-misma-cuenta-lenta-y-rápida) |
| **Direct query** (Consulta directa) | El origen contesta. Solo sale con DirectQuery | Mira el origen, o el respaldo del paso 3 |
| **Visual display** (Visualización visual) | El dibujo, en tu pantalla | Enseña menos cosas, o elige otro gráfico |
| **Other** (Otros) | Se prepara, y espera a que acaben los demás | Quita gráficos de esa página |

Mide dos veces: en la primera, el modelo puede estar trayendo las columnas a la memoria. ¿Solo tarda esa? Entonces es eso.

Para salir, pulsa **Reading view** (Vista de lectura). Si te pregunta por los cambios, no los guardes: así tu informe sigue como lo dejó Claude.

### 5. Cinco remedios baratos

*Solo para leer*

Van antes que pagar una capacidad más grande. Prueba uno, y mide otra vez:

| Remedio | Por qué ayuda |
|---|---|
| Menos gráficos en una página | Cada uno hace su pregunta, y unos esperan a otros. Lo que sobra, a otra página |
| Filtrar antes | Una tabla con todas las ventas las pide todas, aunque nadie las lea. Enseña un mes, o las diez mayores |
| Menos columnas | En un modelo de importación, todas ocupan memoria. En el tuyo, las que alguien usa. La que nadie mira no tiene que llegar a gold |
| Números enteros en las claves | La columna que une dos tablas va mejor con números que con textos. Tu [estrella](#11-un-modelo-que-contesta-más) ya une así los productos |
| Cuidar las tablas | Muchos ficheros pequeños cuestan más que unos pocos grandes. Pídeselo a Claude: [etapa 4](#13-cuida-las-tablas) |

### 6. La misma cuenta, lenta y rápida

*Estás en: Fabric*

Dos fórmulas pueden dar el mismo número, y una costar más. Pregúntaselo a tu modelo, como en la [etapa 14](#9-a-tu-modelo-con-dax): no cambia nada.

1. En tu área, pulsa los tres puntos de `ventas_cafe_model`, y elige **Write DAX queries**. En español está dentro de **Open** (Abrir): **Abrir en la vista de consulta DAX**. ¿Sale en gris? [Enciéndelo en tu área](#9-a-tu-modelo-con-dax).
2. Borra lo que haya, pega esto, y pulsa **Run** (Ejecutar).

```dax
EVALUATE
ROW(
    "Con la tabla entera",
    CALCULATE([Ventas], FILTER('ventas_resumen', 'ventas_resumen'[Categoría] = "Comida")),
    "Con una columna",
    CALCULATE([Ventas], 'ventas_resumen'[Categoría] = "Comida")
)
```

**Qué comprobar:** los dos dicen 10.849,20, lo que vendes de comida. Los decimales pueden salir de otra manera.

La primera recorre la tabla fila a fila, para quedarse con unas cuantas. La segunda filtra una sola columna, y para eso está hecho Power BI. Con 370 ventas no lo vas a notar. Con millones, puede que sí.

> **¿Vas a cambiar una en un informe?** En un gráfico por categoría no son iguales: la segunda pone la comida también en la fila de la bebida. Para que respete la fila, escribe `KEEPFILTERS('ventas_resumen'[Categoría] = "Comida")`.

Y no hagas dos veces la misma cuenta: guárdala con `VAR`. Esto dice cuánto más vendes de comida que de bebida:

```dax
EVALUATE
VAR Comida = CALCULATE([Ventas], 'ventas_resumen'[Categoría] = "Comida")
VAR Bebida = CALCULATE([Ventas], 'ventas_resumen'[Categoría] = "Bebida")
RETURN
    ROW("De más", DIVIDE(Comida - Bebida, Bebida))
```

**Qué comprobar:** sale 0,33 y más decimales: un 33 % más. `Bebida` está dos veces en la última línea, y su cuenta se hace una sola vez.

### 7. Que solo se recarguen los días nuevos

*Solo si tu modelo es de importación*

El tuyo no lo necesita, porque no copia nada. Uno de importación lo copia todo cada vez, también las ventas de hace tres años, que ya no cambian. Con la actualización incremental (*incremental refresh*), guarda lo viejo y trae solo los últimos días. Es lo que hiciste con las tablas en la [etapa 4](#4-pídele-que-cargue-solo-lo-nuevo), pero dentro del modelo.

Se prepara una vez, en Power BI Desktop:

| Qué | Cómo |
|---|---|
| Dos parámetros, `RangeStart` y `RangeEnd` | **Transform data → Manage Parameters** (Transformar datos → Administrar parámetros). Se llaman así, letra por letra, y son de tipo **Date/Time** (Fecha y hora) |
| Un filtro en la fecha | Posterior o igual que `RangeStart`, y anterior a `RangeEnd`. El «igual», solo en uno: si va en los dos, hay filas que salen repetidas |
| La regla | Botón derecho en la tabla, e **Incremental refresh** (Actualización incremental). Ahí dices cuánto guardas, y cuánto recargas cada vez |
| Publicar, y recargar | La primera vez lo trae todo. Las siguientes, solo los días que has dicho |

Vale con una licencia Power BI Pro. Y el origen tiene que saber filtrar por fecha, como una base de datos.

Hay tres cosas que sorprenden:

- **Los días se cuentan desde hoy,** y no desde tu última venta. Las del café acaban el 1 de diciembre de 2026: los últimos siete días ya no traerían ninguna.
- **Si lo publicas otra vez,** se pierde la copia, y hay que traerlo todo de nuevo.
- **Ya no se puede descargar.** Guarda tu fichero de Power BI Desktop.

### 8. El formato grande

*Solo para leer*

Un modelo de importación tiene un tope. Para pasarlo, hasta lo que dé tu capacidad, hay un interruptor. Antes de tocarlo, conviene saber qué cuesta:

| Pregunta | Respuesta |
|---|---|
| ¿Cuándo hace falta? | [Microsoft](https://learn.microsoft.com/es-es/fabric/enterprise/powerbi/service-premium-large-models) da dos cifras, con los datos ya comprimidos: el tope normal es 1 GB, y para pasar de 10 GB es obligatorio. También ayuda si otros programas escriben en el modelo, por [XMLA](#10-la-puerta-para-otros-programas) |
| ¿Dónde se pone? | En **Settings** (Configuración) del modelo: **Large semantic model storage format** (Formato de almacenamiento de modelo semántico grande) |
| ¿Qué cuesta? | Mientras esté puesto, tu área no se puede pasar a una capacidad de otra región |
| ¿Qué no tiene vuelta atrás? | Quitarlo: se borran las versiones que Fabric guarda de ese modelo |
| ¿Lo tiene ya el tuyo? | Puede ser. Fabric lo pone solo cuando abres el modelo para cambiarlo: es el aviso verde de la [etapa 9](#15-la-trampa-mira-de-dónde-lee-el-modelo) |

### 9. Un modelo con tablas de dos sitios

*Solo para leer*

Tus ventas están en Fabric, y los objetivos de cada mes, en un Excel. En un modelo caben las dos cosas, cada tabla a su manera:

- **Modelo compuesto (composite model).** Junta tablas que se leen de maneras distintas. *Como una comida con tu guiso y un postre comprado.*

| Qué juntas | Dónde se hace |
|---|---|
| Direct Lake sobre OneLake, con Import | En la web: abre el modelo, pásalo a **Editing** (Edición), y pulsa **Get data** (Obtener datos) |
| Import, con DirectQuery | En Power BI Desktop. Si salen del mismo origen, pon en Dual las tablas pequeñas que las unen |
| Direct Lake por SQL, con otras | No se puede |

Antes de hacerlo, piensa en dos cosas:

- **Pasar una tabla de Direct Lake a Import no tiene vuelta atrás.** Pruébalo en un modelo que puedas borrar.
- **Con DirectQuery, tus datos pueden viajar.** Para contestar, Power BI puede meter nombres de tu Excel en la pregunta que le hace a la base de datos. Si son delicados, no los juntes.

### 10. Cuando los dos lados tienen varios

*Solo para leer*

En tu estrella, un producto tiene muchas ventas, y cada venta, un solo producto. Con las promociones ya no es así: el cruasán está en dos, y cada una lleva varios productos. Para eso se pone una tabla en medio:

- **Tabla puente (bridge table).** Una fila por cada pareja: esta promoción, con este producto. *Como las listas del gimnasio: una persona va a varias clases, y en cada clase hay varias personas.*

Las promociones y los productos se unen a la puente, y no entre sí. En la unión de la puente con los productos, **Cross filter direction** (Dirección de filtro cruzado) va en **Both** (Ambos). Sin eso, al elegir una promoción, las ventas no se enteran.

Con las ventas del café, saldría esto:

| Promoción | Lleva | Vende |
|---|---|---|
| Desayuno | Café y cruasán | 11.420,70 |
| Merienda | Té y cruasán | 8.640,60 |

**La trampa:** si las sumas, salen 20.061,30. Todo el café vende 19.004,10, y eso con el bocadillo, que no está en ninguna. El cruasán ha contado dos veces. Cada promoción está bien, y sumarlas no.

### 11. Lo que falta por probar

*Solo para leer*

| Esto | Qué pasa |
|---|---|
| Un modelo lento de verdad | El del café no lo es. Falta montar uno con una tabla muy grande, y medirlo |
| Que Claude mida, o te monte los pasos 7 a 10 | La guía no tiene comando para eso. Para cuidar las tablas sí: `/fabric-starter:table-care` |
| Lo primero que voy a mirar | El analizador del paso 4, con el café delante |

### 12. La chuleta de un modelo que crece

*Solo para leer*

| Si te pasa esto… | Mira aquí |
|---|---|
| Ves el número de ayer | La carga, y después el interruptor: [paso 2](#2-qué-hace-refresh-now-en-el-tuyo) |
| Un solo gráfico tarda | Su consulta DAX, y su cuenta: [paso 6](#6-la-misma-cuenta-lenta-y-rápida) |
| Tardan todos los de una página | Cuántos hay: [paso 5](#5-cinco-remedios-baratos) |
| Cada mes va un poco peor | Los ficheros de tus tablas: [etapa 4](#13-cuida-las-tablas) |
| La recarga falla, y la tabla es enorme | Cuánto cabe: [paso 3](#3-cuál-de-los-dos-tienes-y-cuánto-le-cabe) |
| La recarga copia años que ya no cambian | La actualización incremental: [paso 7](#7-que-solo-se-recarguen-los-días-nuevos) |
| Las partes suman más que el total | Algo cuenta dos veces: [paso 10](#10-cuando-los-dos-lados-tienen-varios) |

Quédate con dos frases:

- Mide antes de tocar, y mide otra vez después.
- Antes de pagar más potencia, quita lo que sobra.

Ya sabes qué mirar antes de tocar nada. ¿Y si los datos que te faltan ya están en otro sitio de Fabric? Es la [etapa 17](#17-datos-de-otro-sitio-sin-copiarlos).

## 17. Datos de otro sitio, sin copiarlos

El café va a abrir una tienda web, y necesita la lista de productos. Esa lista ya existe: está en tu lakehouse, en `silver.productos`. Si la copias, tendrás dos, y un día no dirán lo mismo. Al acabar esta etapa, sabes leerla desde otro lakehouse, sin copiarla. Y sabes poner una regla que te escribe cuando pasa algo en Fabric.

Eliges entre copiar y apuntar → Haces un acceso directo → Cuentas las filas → Pones una regla → Lo quitas

**Probada en Fabric solo en parte.** Los pasos 3 y 4, y quitar el acceso directo (paso 11), los he hecho allí. Los demás botones están sin pulsar: sus nombres salen de las páginas de Microsoft, leídas en diciembre de 2026. Los números están comprobados, con los ficheros del ejemplo. ¿Algo no sale como aquí? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues).

**Antes de empezar,** necesitas el café de la [etapa 2](#2-tu-primer-proyecto), en tu área Pruebas. ¿Tu informe dice 19.004,1? Perfecto. ¿Dice 18.751,9? Es el total del primer día: también vale, y algún número te saldrá distinto. Lo que hagas va aparte, y al final lo quitas. ¿Habías cerrado la ventana? [Vuelve a tu carpeta y a tu chat](#cuando-vuelvas-otro-día).

| Lo que quieres | Tus pasos |
|---|---|
| Leer una tabla de otro lakehouse | Del 1 al 4 |
| Leer ficheros que están fuera de Fabric | El [5](#5-a-un-sitio-de-fuera) y el [6](#6-quién-puede-leer-lo-que-hay-detrás) |
| Tener en Fabric una base de datos entera | El [7](#7-duplicar-una-base-entera) |
| Que te escriba cuando pasa algo | El [9](#9-el-centro-de-tiempo-real) y el [10](#10-que-te-avise-él) |

### 1. Copiar, apuntar o duplicar

*Solo para leer*

La guía casi siempre ha copiado tus datos. Hay otras dos maneras, y la primera ya salió en la [etapa 14](#1-acerca-tu-tabla-gold):

- **Acceso directo (shortcut).** Una tabla que se ve en tu lakehouse, y que está en otro sitio. *Como los iconos de tu escritorio: abren el programa, y no son el programa.*
- **Duplicado (mirroring).** Una copia de una base de datos entera, que Fabric hace y pone al día sin ti. *Como un espejo: lo que se mueve delante, se mueve dentro.*

| Tus datos | Lo mejor | Quién los pone al día |
|---|---|---|
| Ya están en Fabric, en otro lakehouse | Un acceso directo | Nadie: es el mismo dato |
| Son ficheros de Azure, de Amazon o de SharePoint | Un acceso directo | Nadie: es el mismo dato |
| Están en una base de datos que cambia todo el día | Un duplicado | Fabric |
| Hay que limpiarlos, o guardar cómo eran antes | Una copia, como en la [etapa 3](#3-con-tus-datos) | Tu pipeline |

**¿Dudas?** Prueba primero el acceso directo: no ocupa sitio, y se quita en un minuto.

### 2. Si alguien borra el original

*Solo para leer*

| Si… | Entonces… |
|---|---|
| Borras el acceso directo | El original se queda como estaba |
| Borran el original, lo mueven o le cambian el nombre | El acceso directo sigue ahí, y puede dejar de funcionar |
| Cambia una fila del original | La ves cambiada |
| Escribes en el acceso directo, y tienes permiso en los dos sitios | Escribes en el original |
| Apuntas a un esquema o a una carpeta, y borras algo **de dentro** | Se borra en el original |

La última es la peligrosa. Por eso aquí apuntas a una sola tabla, y no a un esquema.

**Cuidado:** no apuntes nunca desde Producción a Pruebas. El día que alguien borre Pruebas, el informe de todos se queda sin datos.

### 3. Haz uno, a mano

#### 1. Un lakehouse para la tienda

*Estás en: Fabric*

1. En tu área, **Pruebas**, pulsa **New item** (Nuevo elemento).
2. Elige **Lakehouse**, y llámalo `tienda_web`.
3. Deja marcada la casilla **Lakehouse schemas** (Esquemas de almacén de lago de datos).
4. Pulsa **Create** (Crear).

**Qué comprobar:** se abre vacío. A la izquierda, en el **Explorer** (Explorador), dentro de **Tables** (Tablas), está `dbo`.

#### 2. El acceso directo

*Estás en: Fabric*

1. Pulsa los tres puntos de `dbo`, y **New table shortcut** (Nuevo acceso directo de tabla).
2. En **Internal sources** (Orígenes internos), elige **Microsoft OneLake**.
3. Elige el lakehouse del café, `ventas_cafe_data`, y pulsa **Next** (Siguiente).
4. ¿Te pregunta por el método de conexión? Deja **Pass-through** (Identidad de paso a través), y pulsa **Connect** (Conectar).
5. Abre **Tables** (Tablas), abre `silver`, y marca `productos`.
6. Pulsa **Next** (Siguiente), y después, **Create** (Crear).

**Qué comprobar:** dentro de `dbo` está `productos`. Púlsala: son los cuatro productos del café. En sus tres puntos, abre **Properties** (Propiedades). Abajo pone **Shortcut Type** (Tipo de acceso directo): no es una copia.

### 4. Míralo desde SQL y desde un cuaderno

Se usa como una tabla más.

#### 1. Desde SQL

*Estás en: Fabric*

1. En `tienda_web`, arriba a la derecha, pulsa **Analyze data with** (Análisis de datos con), y elige **SQL analytics endpoint** (Punto de conexión de análisis SQL).
2. Pulsa **New SQL query** (Nueva consulta de SQL).
3. Pega esto, y pulsa **Run** (Ejecutar).

```sql
SELECT COUNT(*) AS filas
FROM dbo.productos;
```

**Qué comprobar:** en **Results** (Resultados) pone 4, como en el original. ¿No encuentra la tabla? Pulsa **Refresh** (Actualizar), en el **Explorer** (Explorador), y espera un minuto.

Ahora únela a las ventas del café. El nombre de su lakehouse va delante:

```sql
SELECT p.categoria, ROUND(SUM(v.unidades * v.precio), 2) AS ventas
FROM ventas_cafe_data.silver.ventas AS v
JOIN dbo.productos AS p ON p.id_producto = v.id_producto
GROUP BY p.categoria
ORDER BY ventas DESC;
```

**Qué comprobar:** 10849.2 de comida y 8154.9 de bebida, como en la [etapa 14](#5-junta-dos-tablas).

#### 2. Desde un cuaderno

*Estás en: Fabric*

1. Vuelve a `tienda_web`. Pulsa **Analyze data with** (Análisis de datos con), **Notebook** y **New notebook** (Nuevo cuaderno).
2. Arriba, pulsa la rueda, **Settings** (Configuración). En **Name** (Nombre), escribe `prueba_tienda`, y cierra ese panel.
3. Borra lo que trae la celda, y pega esto.
4. Ejecútala con el triángulo de la izquierda. La primera vez tarda alrededor de un minuto.

```sql
%%sql
SELECT COUNT(*) AS filas
FROM dbo.productos
```

**Qué comprobar:** 4 otra vez.

> **¿Hacía falta el acceso directo?** En SQL, y en la misma área, no: basta con poner delante el nombre del lakehouse, como con las ventas. Para otra área, ficheros de fuera o un modelo de la tienda, sí.

### 5. A un sitio de fuera

*Solo para leer*

En el paso 3, en vez de los orígenes internos, eliges uno de **External sources** (Orígenes externos):

| Dónde están los datos | Qué te pide Fabric |
|---|---|
| Azure Data Lake Storage | La dirección (URL), y una cuenta que pueda leerlos |
| Amazon S3 | La dirección, y una clave con su secreto. Ahí solo se lee |
| OneDrive o SharePoint | La dirección de tu sitio, y tu cuenta de trabajo |
| Un servidor de tu empresa | La dirección, la clave y una [puerta de enlace](#3-pregunta-si-hace-falta-una-puerta-de-enlace) |

La clave, o la contraseña, la escribes tú en la ventana de Fabric, y se guarda en una conexión, como las de la [etapa 3](#2-crea-la-conexión-si-te-hace-falta). **Claude no te la pide nunca,** y en el chat no se pega. ¿La has pegado sin querer? Pide una nueva, y que anulen la vieja.

> **¿Son ficheros sueltos, como un CSV?** El acceso directo va en **Files** (Archivos), con **New shortcut** (Nuevo acceso directo), y un cuaderno los lee.

### 6. Quién puede leer lo que hay detrás

*Solo para leer*

Depende de con qué cuenta se abre la puerta de detrás:

| Cómo lo leen | Con qué cuenta | Quién ve los datos |
|---|---|---|
| Un acceso directo dentro de Fabric, desde un cuaderno | La de cada persona | Quien tiene permiso en los dos sitios |
| El mismo, desde SQL, tal como viene | La del dueño del lakehouse, que eres tú | Quien puede usar ese SQL, aunque no tenga permiso en el original |
| Un acceso directo a un sitio de fuera | La de la conexión | Cualquiera que pueda entrar en tu lakehouse |

En las dos últimas, das permiso para lo tuyo, y ven también lo de detrás. Piénsalo antes de dar acceso, como en la [etapa 6](#6-quién-ve-qué).

### 7. Duplicar una base entera

*Solo para leer*

Aquí sí hay una copia, y la hace Fabric: trae la base de datos, y después cada cambio, casi al momento.

| Pregunta | Respuesta |
|---|---|
| ¿Qué bases valen? | Azure SQL, SQL Server, Azure Cosmos DB, PostgreSQL de Azure, Oracle, SAP, Snowflake y Google BigQuery, entre otras |
| ¿Cuánto cuesta copiar? | Nada: no gasta de tu capacidad |
| ¿Y guardar la copia? | Gratis hasta 1 TB (mil gigas) por cada unidad de tu capacidad. Con la más pequeña, la F2, son 2 TB |
| ¿Y preguntarle? | Lo de siempre: cada consulta gasta de tu capacidad |
| ¿Y si paro la capacidad? | Deja de copiar, y lo guardado se paga |

El café no lo necesita: sus datos son dos ficheros. ¿Tú sí? Los pasos cambian con cada base, y hay que tocar algo en ella. Enséñale a quien la lleva [la página de Microsoft](https://learn.microsoft.com/es-es/fabric/mirroring/overview).

### 8. Que lo tuyo salga a OneLake

*Solo con un Eventhouse, o con un modelo que guarda sus datos*

OneLake es el disco de Fabric: se puede apuntar a lo que está ahí. Dos cosas no salen solas, y cada una tiene su interruptor.

#### 1. Una tabla del Eventhouse

*Estás en: Fabric*

1. Abre la base de datos KQL de la [etapa 5](#5-datos-en-directo), `ventas_cafe_4_kql`.
2. Pulsa la tabla `bronze_ventas_directo`, la que guarda todo lo que llega.
3. A la derecha, en **OneLake**, cambia **Availability** (Disponibilidad) a **Enabled** (Habilitado).
4. ¿Sale **Apply to existing tables** (Aplicar a las tablas existentes)? Márcalo, para que salga también lo que ya había.
5. Pulsa **Enable** (Habilitar).

**Qué comprobar:** en `tienda_web`, empieza otro acceso directo, y elige `ventas_cafe_4_kql` en vez del lakehouse. En la lista sale esa tabla.

**Cuidado:** enciéndelo en una tabla, y no en la base de datos entera. Mientras está encendido, Fabric no deja vaciarla, y Claude vacía `silver_ventas_directo_rows` cuando le pides «haz lo directo otra vez, desde el principio», o si cambias la clave o un tipo en el plan. ¿Está encendido en todas? Apágalo antes, y enciéndelo después.

#### 2. Las tablas de un modelo

*Estás en: Fabric*

El modelo del café no lo necesita: lee tus tablas donde están. Esto es para uno que guarda los datos dentro, como casi todos los de Power BI Desktop, y que está en un área de Fabric.

1. En tu área, abre los tres puntos del modelo, y **Settings** (Configuración).
2. Abre **OneLake integration** (Integración de OneLake), ponlo en **On** (Activado), y pulsa **Apply** (Aplicar).
3. Actualiza el modelo. Hasta entonces, no sale nada.

**Qué comprobar:** empieza otro acceso directo, y elige el modelo: salen sus tablas. Sus totales, las medidas, no.

### 9. El centro de tiempo real

*Estás en: Fabric*

Lo que pasa ahora mismo tiene su propia página, que ya salió en la [etapa 7](#9-búscalo-en-el-catálogo). En inglés, *Real-Time hub*.

1. En la barra de la izquierda, pulsa **Real-Time** (Tiempo real).
2. Mira **Streaming data** (Datos de transmisión), la primera página.
3. En la columna **Source item** (Elemento de origen), busca `ventas_cafe_5_eventos`: es tu Eventstream.

**Qué comprobar:** está ahí, si montaste lo directo con un Eventstream. Con ficheros, no sale nada tuyo, y está bien.

| La página | Qué hay |
|---|---|
| **Streaming data** (Datos de transmisión) | Los flujos y las tablas KQL que puedes ver |
| **Fabric events** (Eventos de Fabric) | Lo que pasa en tus piezas: una carga acaba, o llega un fichero |
| **Azure events** (Eventos de Azure) | Lo que pasa en tus ficheros de Azure |
| **Rules** (Reglas) | Los avisos que has puesto. Está en vista previa |

### 10. Que te avise él

*Estás en: Fabric*

El correo de la [etapa 4](#11-pide-un-correo-si-falla) solo avisa si falla una carga del horario. Una regla mira también las que lanzas tú, y avisa de lo que elijas. La pieza se llama **Activator**. Empieza por algo que puedes probar ya: que una carga acaba bien.

1. En el centro de tiempo real, abre **Fabric events** (Eventos de Fabric).
2. Pon el ratón sobre **Job events** (Eventos de trabajo), y pulsa **Set alert** (Establecer alerta).
3. En **Rule name**, el nombre de la regla, escribe `Carga terminada`.
4. En **Source** (Origen), pulsa **Select source events** (Seleccionar eventos de origen).
5. En **Event types** (Tipos de eventos), deja solo `Microsoft.Fabric.ItemJobSucceeded`: ha acabado bien.
6. Deja **By item**. Elige tu área, Pruebas, y tu pipeline, `ventas_cafe_pipeline`.
7. Pulsa **Next** (Siguiente), y **Save** (Guardar).
8. En **Check** (Comprobar), elige **On each event** (En cada evento).
9. En **Select action** (Seleccionar acción), elige **Send email** (Enviar correo electrónico), y escribe tu correo del trabajo.
10. En **Save location** (Guardar ubicación), elige Pruebas y **Create a new item** (Crear un nuevo elemento). Llámalo `avisos_cafe`.
11. Pulsa **Create** (Crear), y **Done** (Listo).

**Qué comprobar:** abre `ventas_cafe_pipeline`, pulsa **Run** (Ejecutar), y espera a que acabe. ¿Te pregunta por `full`? Deja `false`. En unos minutos te llega un correo.

- **¿Y si falla?** Haz otra igual, con `Microsoft.Fabric.ItemJobFailed`. Salta también si la carga se cancela.
- **¿A quién puede escribir?** Solo a gente de tu organización.
- **¿Hay que pagar?** Gasta un poco de tu capacidad cada hora, aunque no avise de nada. Pararla no basta: gasta hasta que la borras.

> **¿Solo sabe escribir correos?** También escribe en Teams, o lanza un pipeline o un cuaderno. Así, una carga empieza cuando llega un fichero.

### 11. Quítalo, sin borrar el original

*Estás en: Fabric*

Antes de borrar cada pieza, lee la ventana: te dice [si vuelve o no](#17-lo-que-vuelve-y-lo-que-no).

1. En `tienda_web`, pulsa los tres puntos de `productos`, y **Delete** (Eliminar). La ventana tiene que hablar de un **acceso directo**. Si es así, confirma.
2. Abre `ventas_cafe_data`, y en `silver` pulsa `productos`. Siguen los cuatro.
3. En tu área, borra `prueba_tienda`, y después, `tienda_web`.
4. En el centro de tiempo real, abre **Rules** (Reglas). En los tres puntos de `Carga terminada`, pulsa **Delete** (Eliminar).
5. En tu área, borra también `avisos_cafe`.
6. ¿Encendiste algo en el paso 8? Apágalo en el mismo sitio.

**Qué comprobar:** pregunta en el chat «¿cuánto suma mi tabla gold?». Sigue en 19.004,1: tu proyecto está igual.

### 12. Lo que todavía falta

*Solo para leer*

| Esto | Qué pasa |
|---|---|
| Que lo haga Claude | La guía no tiene un comando para esto |
| Llevarlo a Producción | No viaja. Allí se hace otra vez, y apuntando a lo de Producción |
| Que se borre con el proyecto | No: Claude solo borra lo que ha creado él. Usa el [paso 11](#11-quítalo-sin-borrar-el-original) |
| Montar un duplicado | Aquí solo está contado |
| Verlo funcionar | Voy a probar primero el correo del [paso 10](#10-que-te-avise-él), y la tabla del [paso 6](#6-quién-puede-leer-lo-que-hay-detrás) con otra cuenta |

### 13. La chuleta de los datos de fuera

*Solo para leer*

| Quiero… | Qué hago |
|---|---|
| Leer una tabla de otro lakehouse | **New table shortcut** (Nuevo acceso directo de tabla), en los tres puntos de `dbo` |
| Leer ficheros de fuera | Lo mismo, y elijo en **External sources** (Orígenes externos) |
| Tener una base de datos entera, siempre al día | Un duplicado, con quien lleva esa base |
| Que me avise | **Set alert** (Establecer alerta). Si ya no quiero la regla, la borro |

Quédate con dos frases:

- Borrar el acceso directo no borra nada. Borrar algo de dentro, sí.
- Antes de compartir un lakehouse, mira a dónde llevan sus accesos directos.

Y con esto acabas la guía. Empezaste con dos ficheros. Ahora tienes un informe que se carga solo, donde cada persona ve lo suyo, y que se abre con un solo enlace. ¿Y ahora? Hazlo otra vez con tus datos, desde la [etapa 3](#3-con-tus-datos). Y si te atascas, mira la [Ayuda](#ayuda).

## Ayuda

Busca aquí lo que necesites. No hace falta leerla entera.

### Si algo falla

Lo primero, pregúntale a Claude: «¿qué ha pasado?». Lee el aviso, te dice el motivo y qué puedes hacer tú. Si no lo sabe, la guía le pide que te lo diga.

O busca tu caso: [al instalar](#al-instalar), [al montar o cargar](#al-montar-o-cargar), [con una conexión](#con-una-conexión), [al compartir el informe](#al-compartir-el-informe), [al ponerlo en orden](#al-ponerlo-en-orden), [con tus versiones](#con-tus-versiones), [al llevarlo a Producción](#al-llevarlo-a-producción), [al mejorarlo](#al-mejorarlo) o [en equipo](#en-equipo-con-git-o-con-botones).

#### Al instalar

| Ves | Qué hacer |
|---|---|
| El terminal no conoce `claude`, `git` o `python` | Cierra VS Code del todo y ábrelo otra vez. Si sigue igual, repite el [paso 2](#2-instala-lo-que-te-falta) |
| El terminal no conoce `fab` | Pega `python -m pip install ms-fabric-cli`, y cierra y abre VS Code |
| `Command 'git' not found`, o Claude dice que Git no está | Falta Git. Pega `winget install Git.Git` en el terminal, y cierra y abre VS Code. Después, repite lo que estabas haciendo |
| Escribes `/` en el chat, y no salen los comandos de la guía | La guía no está instalada. [Instálala](#5-instala-la-guía-y-entra-en-fabric), y después cierra VS Code y ábrelo |
| Escribes `/` en el chat, y falta `data-rules`, `save-versions`, `to-production`, `report-style`, `better-model` o `print-report` | Tu guía no está al día. [Actualízala](#1-actualiza-la-guía-y-abre-un-chat-nuevo), y abre un chat nuevo |
| Falta `openpyxl` o `pyarrow` | Es para leer un Excel o un Parquet. Claude te da una línea: pégala en el terminal |

#### Al montar o cargar

| Ves | Qué hacer |
|---|---|
| Fabric no acepta tu inicio de sesión | Pega `fab auth login` en el terminal, y repite el paso |
| No hay conexión con Fabric | No se pierde nada. Cuando vuelva la red, pide otra vez el mismo paso |
| El área de trabajo no tiene capacidad | ¿No tienes ninguna? [Empieza la prueba gratuita](#1-empieza-la-prueba-gratuita-de-fabric). ¿Ya la tienes? Asígnasela al área: ábrela, y pulsa **Workspace settings** (Configuración del área de trabajo), arriba a la derecha. Está en **Workspace type** (Tipo de área de trabajo) |
| `NOT FINISHED YET` | Es normal: Fabric tarda más. Claude repite lo mismo, y sigue donde estaba |
| Claude se para, y habla de un límite (`limit`) | Has llegado al límite de tu plan de Claude. No has roto nada. Espera a la hora que pone, y escribe: «mira cómo está el proyecto, y sigue». Si te ofrece pagar más, puedes decir que no |
| Se cerró la ventana, o se apagó el ordenador, a mitad de un paso | No se crea nada dos veces. Escribe: «mira cómo está el proyecto, y sigue» |
| Cambiaste en Fabric el informe o el modelo, y Claude se para | No se pierde nada. Te pregunta si te quedas con el tuyo o si lo escribe otra vez. Si cambiaste un cuaderno, lo guarda y sigue: solo pregunta si tiene que escribirlo de nuevo |
| Le cambiaste el nombre a una pieza en Fabric, y Claude se para | Busca las piezas por su nombre. Te dice cuál tenía: [devuélveselo en Fabric](#2-un-nombre-que-se-entienda), y pide otra vez el mismo paso |
| No encuentra la tabla | Mira el nombre. Claude te dice las que hay |
| La carga de la noche ha fallado | Pregúntale a Claude: «¿ha fallado la carga de Ventas café?». Te dice por qué, y quién puede arreglarlo. [Casi siempre es una de cuatro cosas](#12-si-falla-pregunta-por-qué). Si falla muchas veces seguidas, Fabric apaga el horario: cuando lo arregles, dile a Claude que lo encienda otra vez |
| No ha fallado nada, y lo de hoy no sale en el informe | ¿Tus datos son ficheros? Fabric no los busca en tu ordenador: [sube el de hoy](#10-ponle-un-horario), y entra de noche. Para no esperar, escribe: «ha llegado un fichero de ventas», y su ruta. ¿Vienen de una conexión? Pregunta: «¿qué trajo la última carga?» |
| Lo directo se cortó, o no acabó | Escribe: «ponte al día». [Sigue por donde iba](#15-si-se-corta-o-si-quieres-borrarlo): no se repite ni se pierde nada |
| En directo, falta una venta en el total | Llegó tarde, y su tramo ya estaba cerrado: está en silver, y gold no la suma. O llegó sin su hora, y está apartada. [Aquí está contado](#9-una-venta-llega-tarde) |

#### Con una conexión

| Ves | Qué hacer |
|---|---|
| Fabric no puede entrar | Busca la conexión donde [la creaste](#4-créala-en-fabric). Abre su **Settings** (Configuración), pulsa **Edit credentials** (Editar credenciales) e inicia sesión otra vez |
| La consulta se corta a los pocos minutos | Cada consulta tiene unos cuatro minutos, y tres si pasa por una puerta de enlace. Elige una tabla más pequeña, o dile a Claude que traiga menos filas, como las del último año |
| La capacidad está llena, o en pausa | Habla con quien la lleva, y prueba más tarde |

#### Al compartir el informe

| Ves | Qué hacer |
|---|---|
| Te sale un botón que dice Try free (Probar gratis) | Tu cuenta es gratuita, y hace falta la prueba de Power BI. No cuesta nada, y [está contada aquí](#2-crea-tu-área-de-trabajo) |
| Alguien abre el informe, y no ve datos, o le salen errores | Ábrelo tú. ¿Te pasa igual? A la tarjeta le falta [un permiso](#2-dile-qué-puede-leer). ¿Tú lo ves bien? Mira que siga [en su rol](#3-pon-a-cada-persona-en-su-rol), y que el modelo [use tu conexión](#4-haz-que-el-modelo-use-la-tarjeta), con la casilla de SSO sin marcar. ¿Es el informe de Producción? Repásalo allí, que tiene [su propia tarjeta](#7-ábrela-a-los-demás) |
| Alguien veía sus datos, y ya no | Puede que alguien haya cambiado el modelo en Fabric. O que se borrara, y se hiciera otra vez: así vuelve sin nadie en sus roles, y sin tu conexión. En los tres puntos del modelo, abre **Security** (Seguridad). ¿Esa persona ya no está en su rol? Ponla otra vez. Y en **Settings** (Configuración), mira que en **Maps to** (Asignación) siga tu conexión. ¿No está? [Elígela otra vez](#4-haz-que-el-modelo-use-la-tarjeta) |
| Alguien lo ve todo, y no debería | Mira que esté en su rol, y no en otro. Y en tu área, en **Manage access** (Administrar acceso), que no tenga la llave de Admin, de Member o de Contributor |
| Alguien no puede ni abrirlo | Mira que se lo hayas [compartido](#5-comparte-el-informe), a su nombre o a su grupo. Y su licencia: está contada en ese mismo paso, en «¿No te deja compartirlo?» |
| Fabric no te deja compartirlo | Mira tu llave del área: tiene que ser la de Admin o la de Member. Y tu licencia de Power BI: [está contada aquí](#5-comparte-el-informe), en «¿No te deja compartirlo?» |
| Todos los gráficos dicen «Hubo un problema con uno o más campos», también a ti | A la tarjeta le falta un permiso. [Repasa los dos](#2-dile-qué-puede-leer): que entre en el lakehouse, y que lea la tabla. ¿Están? Espera cinco minutos y, en los tres puntos del modelo, pulsa **Refresh now** (Actualizar ahora). Un permiso puede tardar hasta dos horas |
| Un gráfico le dice a un rol «Error al capturar los datos de este objeto visual», y a los demás no | Usa una columna que ese rol tiene cerrada. [Hazle otro informe](#3-hazle-otro-informe-a-la-barra), sin ella |
| Le has quitado un permiso a alguien, y sigue entrando | Puede tardar hasta dos horas. ¿Sigue igual? Tiene otro: mira [las dos listas](#5-comparte-una-pieza-no-el-área) |
| Claude dice que no ha podido comprobar los roles | Están puestos, pero faltan por probar. Lo haces tú en Fabric, con [Test as role](#11-compruébalo-con-otra-persona) (Probar como rol), y antes de compartir el informe. Solo funciona si el modelo ya [usa la tarjeta](#4-haz-que-el-modelo-use-la-tarjeta) |
| Claude dice que un rol no ve lo que decía el plan | No lo compartas todavía. Puede que los datos se estuvieran cargando a la vez: pídele que lo compruebe otra vez. ¿Alguien ha cambiado el modelo en Fabric? Te lo dice, y te pregunta si ese cambio se puede perder. Antes de cambiarlo, Claude guarda una copia |
| En tu warehouse, de pronto no ves filas | No se ha borrado nada: la [regla de las filas](#4-y-a-cada-uno-sus-filas) también te filtra a ti. Falta tu nombre en la lista, con «Todo» |

#### Al ponerlo en orden

| Ves | Qué hacer |
|---|---|
| Un botón de Fabric no sale, o sale en gris | Lo normal es que lo lleve otra persona, o que se pague aparte. Mira [quién pone cada cosa](#23-la-chuleta) |
| Claude no cambia la descripción de una pieza | Alguien la escribió en Fabric, y esa se queda. ¿Prefieres la de Claude? Díselo |
| Algo no sale en el catálogo | ¿Es una pieza? [Mira el filtro](#9-búscalo-en-el-catálogo): la lista empieza solo con los datos, y los informes no salen. Si sigue sin salir, puede que no tengas permiso. ¿Es la descripción de un informe? No está en su ficha: sale con el buscador de arriba del todo. ¿Es otra descripción? Puede tardar unos minutos: actualiza la página. Si sigue igual, pregúntale a Claude: «¿qué piezas no tienen descripción?» |
| Ha salido un informe o un modelo que no has hecho tú | En tu área personal, los crea la pestaña [Govern (Administrar)](#10-mira-qué-te-falta). Los que se llaman `Usage Metrics` son de las [métricas de uso](#18-retira-un-informe-y-después-bórralo). Déjalos como están |
| Tu pipeline no sale en Monitor (Supervisión) | Cambia el tiempo en **Time** (Hora) o, en la página de siempre, en **Filter** (Filtro). Y pulsa **Refresh** o **Reload** (Actualizar) |
| Has borrado una pieza sin querer | ¿Un cuaderno, un lakehouse o un pipeline? Mira en la [papelera](#17-lo-que-vuelve-y-lo-que-no): están allí unos días. Si habías compartido el lakehouse, compártelo otra vez. El pipeline vuelve con su horario y su correo. ¿El informe? Pídele a Claude que lo monte otra vez. ¿El modelo? Pídele los dos, el modelo y el informe. Si lo repartiste en la [etapa 6](#6-quién-ve-qué), repite sus pasos de Fabric: los roles vuelven sin nadie. ¿Era de Producción? Escribe «llévalo a producción»: Claude ve lo que falta, y te dice qué hacer. Si te ha hecho un pipeline nuevo, ponle otra vez [su horario y su correo](#8-ponla-en-marcha-cada-noche) |
| Alguien no puede abrir un Excel que salió de Fabric | Lleva una [etiqueta](#7-un-cartel-no-un-candado) con cifrado, y esa persona no tiene permiso. Pregunta a quien lleva las etiquetas en tu empresa |

#### Con tus versiones

| Ves | Qué hacer |
|---|---|
| No guarda, porque ha visto una contraseña, una clave o un correo | Te dice la celda y la línea. Quítalo de allí, y pídeselo otra vez. Si era de verdad, cámbiala primero donde se usa |
| Has vuelto a otra versión, y el informe dice lo mismo | Es normal: ha vuelto el código, y los datos no. Escribe: «repite la carga completa» |
| Dejaste un cuaderno abierto en el navegador al volver, y Fabric te avisa de que otro usuario ha guardado cambios | Pulsa **View changes** (Ver cambios), y quédate con la **Saved version** (Versión guardada). La otra te devolvería el cambio. La próxima vez, cierra la pestaña antes de volver |
| No ha cambiado nada, y el número es otro | No es el código: son los datos. Pregunta: «¿qué trajo la última carga?» |
| No puede volver a esa versión | Desde entonces ha cambiado algo más que el código. Claude te dice qué, y a cuáles sí puedes |
| Se cortó a mitad de volver | No se pierde nada. Escribe: «sigue», y acaba lo que faltaba |
| Dice que tu carpeta ya tenía un repositorio | Lo hiciste tú, o alguien, con otro programa, y no lo toca. Sigue con él, o copia el proyecto a otra carpeta, sin su carpeta `.git` |
| Al subir, dice que el repositorio es público, o que no está vacío | No ha subido nada. ¿Es público? En GitHub, pulsa **Settings**. Abajo del todo, pulsa **Change visibility** y **Change to private**. ¿No está vacío? Crea otro sin README ni nada más, y dale esa dirección. Después, pídeselo otra vez |
| Al subir, no se abre la ventana de GitHub, o dice que no puedes entrar | ¿Ha subido? Está bien: tu ordenador ya conocía tu cuenta. Si no, mira que la dirección sea la de tu página. ¿Lo es? Pega en el terminal la línea que te da Claude, `git credential-manager github login`, y entra con la cuenta que creó el repositorio. Después, dile «ya está» |

#### Al llevarlo a Producción

| Ves | Qué hacer |
|---|---|
| Has llevado un cambio, está mal, y la gente ya lo ve | No lo arregles a mano en Producción. [Vuelve atrás en Pruebas](#21-vuelve-a-la-última-versión-buena), míralo allí, y llévalo otra vez |
| Las piezas están bien, y los datos de Producción no | No vuelvas a ninguna versión: los datos no van en ellas. [Esto es lo que toca](#22-si-es-una-tabla-se-arregla-en-la-tabla): cargarlos otra vez o, si no puedes, arreglar la tabla |
| Se cortó a la mitad, o cerraste la ventana | No se hace nada dos veces. Escribe: «llévalo a producción», y sigue por donde iba |
| Claude dice que a Pruebas le falta un paso | Acábalo primero en Pruebas, y mira su informe. Después, escribe: «llévalo a producción» |
| Claude no monta nada: las dos áreas escribirían en el mismo sitio | Tu resultado va a un warehouse que ya tenías. Dile a dónde va lo de Producción. Lo más fácil: «a uno nuevo» |
| Alguien ha cambiado una pieza en Producción | Si llevas la tuya, ese cambio se pierde. ¿Lo quieres? Hazlo también en Pruebas. ¿Se puede perder? Díselo: antes de llevar la tuya, Claude guarda una copia |
| Los totales de las dos áreas no son iguales | ¿Una tiene un fichero que la otra no? Es normal: [cada área tiene sus datos](#12-llega-el-fichero-de-hoy). Si no es eso, escribe: «compara Pruebas y Producción» |
| Claude avisa de que algo ya no se ejecuta solo en Producción | Si una pieza se escribe otra vez, su horario se queda. Se pierde si se borra y se hace de nuevo, o si alguien lo quita o lo apaga. [Ponlo otra vez](#8-ponla-en-marcha-cada-noche), y también su correo |
| Claude dice que Producción lee Pruebas por un acceso directo (shortcut) | No lo ha hecho la guía, y Claude no lo toca. Pregunta para qué es a quien lo hizo, y que lo quite del lakehouse de Producción |

#### Al mejorarlo

| Ves | Qué hacer |
|---|---|
| Elegiste un estilo, y el informe sigue blanco y azul | Pulsa la tecla **F5**. Si sigue igual, díselo a Claude: «el informe sigue sin estilo» |
| Elegiste un enfoque, y falta un KPI | A tus datos les falta algo. [Mira qué necesita](#13-los-diez-enfoques-uno-por-uno). ¿Lo tienes, con otro nombre? Dile a Claude cómo se llama esa columna |
| Un KPI dice un número raro | Puede que una columna sea otra cosa. Pregunta: «¿qué has entendido de mis columnas?», y corrígelo con tus palabras |
| Alguien abre el informe nuevo, y todos los gráficos dan error | La tarjeta no puede leer las tablas nuevas. [Dale permiso](#8-si-lo-van-a-ver-otros) |
| La hoja sale en blanco | Pulsa **View report** (Ver informe), arriba |
| Con la lista puesta, alguien no ve nada | Le falta su fila en la lista, o su sitio en el rol. [Hacen falta las dos cosas](#6-entra-alguien-y-otra-persona-se-va). ¿Es de otra empresa? [Mira su caso](#7-compruébalo-antes-de-repartirlo) |
| **Write DAX queries** no está, o sale en gris | En español está dentro de **Open** (Abrir): **Abrir en la vista de consulta DAX**. Si sale en gris, es un ajuste de tu área. [Está contado aquí](#9-a-tu-modelo-con-dax) |
| No sale **Org app** (Aplicación de la organización) | Puede estar apagado en tu empresa. [Está contado aquí](#2-monta-la-aplicación) |
| El informe va lento | No toques nada todavía. Primero, [mide qué gráfico tarda](#4-mide-antes-de-tocar) |
| Un acceso directo ha dejado de funcionar | Puede que alguien haya borrado el original, o que le haya cambiado el nombre. [Está contado aquí](#2-si-alguien-borra-el-original) |

#### En equipo, con Git o con botones

| Ves | Qué hacer |
|---|---|
| GitHub te sale en gris | Está apagado un ajuste de tu organización. En el [paso 12](#12-fabric-y-git-para-equipos) tienes qué pedir, y a quién |
| Te pregunta qué lado manda | Ahí ya había algo. Pulsa **Cancel**, y elige otra carpeta |
| **Commit** sale apagado | Alguien ha guardado antes que tú. Pulsa **Update all** (Actualizar todo), y prueba otra vez |
| Un día deja de sincronizar | Habrá caducado tu token. [Haz otro](#13-une-tu-área-con-un-repositorio), y ponlo en **Source control** (Control de código fuente), en **Accounts** |
| En tu área nueva, la carga falla en bronze | Mira los [nombres de los dos ficheros](#15-un-área-para-cada-persona), y la carpeta donde están |
| Un informe enseña los números de otra área | Su modelo lee de allí: lleva escrita la dirección, y viaja con ella. En tu área nueva, [cámbiala en el modelo](#15-un-área-para-cada-persona). En una canalización, con [un parámetro y una regla](#15-la-trampa-mira-de-dónde-lee-el-modelo). ¿Publicas desde Git? Mira los [dos ficheros](#17-publica-desde-git-con-fabric-cicd): `PROD` tiene que ser igual en los dos, y los códigos, los de Pruebas |
| Tu área no sale al elegirla en la canalización | Mira tres cosas: que la administras tú, que tiene capacidad de Fabric, y que no está ya en otra canalización |
| Has puesto la regla, y todo sigue igual | No hace nada hasta el siguiente viaje. Sube el modelo otra vez, y actualízalo |
| Un cuaderno de Producción usa la carpeta de Pruebas | Allí falta [activar su conjunto de valores](#16-la-biblioteca-de-variables). Esa elección no viaja |
| El viaje falla en `azure/login` | Microsoft no reconoce a tu repositorio. [El nombre](#19-publica-y-mira-de-dónde-lee) tiene que ser igual, letra por letra |
| Fabric no te deja crear una pieza, y dice que solo se pueden abrir unos cuantos elementos al mismo tiempo | Tienes demasiadas pestañas abiertas dentro de Fabric, en la fila de arriba. Cierra alguna, y prueba otra vez |
| Fabric no te deja borrar un área | Está en una canalización. Ábrela, y en los tres puntos de esa parada, pulsa **Unassign workspace** (Anulación de asignación del área de trabajo) |

¿Sigue sin salir? [Cuéntamelo](https://github.com/LargoLujan/fabric-starter/issues), con el aviso que ves y sin datos tuyos.

### Qué decirle a Claude

Escribe `/` en el chat, y te enseña los diez comandos de la guía:

| Comando | Para qué |
|---|---|
| `/fabric-starter:new-project` | Empezar un proyecto |
| `/fabric-starter:new-data` | Cargar solo lo nuevo |
| `/fabric-starter:table-care` | Ponerle un horario, cuidar las tablas y saber qué ha fallado |
| `/fabric-starter:live-data` | Ver los datos en directo |
| `/fabric-starter:data-rules` | Que cada persona vea lo suyo, y decir qué es cada pieza |
| `/fabric-starter:save-versions` | Guardar versiones, ver qué ha cambiado y volver atrás |
| `/fabric-starter:to-production` | Montar Producción, y llevar allí cada cambio |
| `/fabric-starter:report-style` | Elegir qué cuenta tu informe, y con qué colores |
| `/fabric-starter:better-model` | Comparar un mes con el anterior, y ver qué parte es de cada cosa |
| `/fabric-starter:print-report` | Tener una hoja para imprimir, o un PDF |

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

#### Quién ve qué, y qué es cada pieza

| Quieres… | Escribe |
|---|---|
| Saber cómo está ahora | «¿quién puede ver qué?» |
| Que cada persona vea su parte | «la cocina, solo la comida. La barra, solo la bebida. La gestoría, todo» |
| Cerrarle una columna a un rol, y abrirla | «que la barra no vea las ventas», y «que la barra vea las ventas otra vez» |
| Los cinco pasos en Fabric, con sus enlaces | «dame los enlaces para compartirlo» |
| Quitar los roles, [en su orden](#17-deshazlo-en-su-orden) | «quita los roles» |
| Saber qué piezas no tienen descripción | «¿qué piezas no tienen descripción?» |
| Que las escriba Claude | «ponle una descripción a cada pieza» |

#### Tus versiones

| Quieres… | Escribe |
|---|---|
| Guardar cómo está hoy | «guarda una versión», y su nombre |
| Saber qué ha cambiado | «¿qué ha cambiado desde la última versión?» |
| Verlas todas | «enséñame el historial» |
| Volver a lo que funcionaba | «vuelve a la versión 1, y repite la carga completa» |
| Tener una copia en otro sitio | «sube mis versiones a GitHub» |

#### Producción

| Quieres… | Escribe |
|---|---|
| Montarla, o llevar un cambio | «llévalo a producción» |
| Cargar los datos del día | «ha llegado el fichero de hoy. Cárgalo en Producción», y su ruta |
| Dejarlos subidos para la noche | «sube el fichero de hoy a Producción», y su ruta |
| Quedarte tranquilo | «compara Pruebas y Producción» |
| Que la vean los demás | «dame los enlaces para compartir Producción» |
| Que se cargue sola | «quiero que Producción se cargue sola cada noche» |
| Volver atrás, si sale mal | «en Pruebas, vuelve a la última versión buena, y repite la carga completa». Míralo allí, y después: «llévalo a producción» |
| Arreglar los datos, si las piezas están bien. [Mira antes esto](#22-si-es-una-tabla-se-arregla-en-la-tabla) | «en Producción, repite la carga completa» |
| Borrarla, y [solo a ella](#cámbialo-o-bórralo) | «borra Producción» |

#### Lo que cuenta el informe, y sus colores

| Quieres… | Escribe |
|---|---|
| Saber qué números salen de tus datos | «¿qué enfoques encajan con mis datos?» |
| Elegir uno | «el de ventas en tienda» |
| Un objetivo | «quiero vender 250 al día» |
| Un KPI que no está | «añade Precio medio, que es Ventas entre Unidades» |
| Volver a la página de siempre | «quítale el enfoque» |
| Verlo en los doce estilos | «enséñame mi informe en los doce estilos», y abre `styles.html` |
| Elegir un estilo | «ponle el de Verde bosque» |
| Los colores de tu marca | «con estos colores: #1F5FA8 y #E07B26» |
| Los de tu logo | «saca los colores de mi logo», y el nombre del fichero |
| Verlo en oscuro, o con otra letra | «ponlo en oscuro», y «con la letra Georgia» |
| Los mismos colores en otro informe | «dame el tema en un fichero» |
| Dejarlo sin colores | «quítale el estilo» |

#### El modelo que contesta más

| Quieres… | Escribe |
|---|---|
| Saber qué contesta hoy tu modelo | «¿qué me puede contestar mi modelo?» |
| Comparar con el mes pasado | «¿vendo más que el mes pasado?» |
| Ver qué parte es de cada cosa | «¿qué parte es de cada producto?» |
| Solo una de las cuentas nuevas | «solo el mes anterior» |
| Saber si las cuentas están bien | «comprueba la estrella» |
| Meter en ella los datos nuevos, sin pipeline | «actualiza la estrella» |
| Que siga un cambio de tu proyecto | «rehaz la estrella» |
| Que quien mira elija cómo se divide un gráfico | «que se pueda elegir: producto, categoría o mes» |

#### El informe para imprimir

| Quieres… | Escribe |
|---|---|
| Una hoja con tus totales | «quiero una hoja para imprimir» |
| El PDF de un mes | «dame el PDF de noviembre, solo la bebida» |
| Otra forma | «ponla apaisada», «una fila para cada mes» o «sin separar por categoría» |
| Que quepa otro total, o que pregunte otra cosa | «añade las unidades», y «que pregunte también por el producto» |
| Saber si está bien sumada | «¿la hoja dice lo mismo que mi modelo?» |
| Volver a escribirla | «he cambiado mi proyecto: pon la hoja al día» |

#### Una sola regla para todos

| Quieres… | Escribe |
|---|---|
| Pasar de los roles a una lista | «quiero una lista de personas», con `/fabric-starter:data-rules` |
| Dar o quitar acceso | «he cambiado la lista» |
| Saber si la lista funciona | «¿funciona la lista?» |
| Saber si hay otra puerta abierta | «¿está cerrado de verdad?» |
| Que no se lleven los datos a Excel | «que no se pueda exportar» |
| Volver a un rol para cada grupo | «quiero volver a los roles» |

#### Preguntar a tus datos

| Quieres… | Escribe |
|---|---|
| Que te escriba una consulta | «escríbeme en SQL cuánto he vendido cada mes de cada categoría» |
| Entender una consulta antes de lanzarla | «explícame esta consulta, línea a línea», y la pegas |
| Pasarla a otro idioma | «pásamela a DAX, para mi modelo» |
| Arreglar una que da error | «me da este error», y lo pegas. El error, y no las filas |

#### Usar datos de otro sitio

| Quieres… | Escribe |
|---|---|
| Saber si te conviene copiar | «mis clientes ya están en otro lakehouse: ¿los copio, o hago un acceso directo?» |
| Saber si Producción lee de Pruebas | «compara Pruebas y Producción» |

### Las palabras

Por orden alfabético. Las que tienen enlace están contadas con un ejemplo.

| Palabra | Qué es |
|---|---|
| [Acceso directo (shortcut)](#1-acerca-tu-tabla-gold) | Lleva a una tabla que está en otro sitio, y no la copia. Como los iconos de tu escritorio |
| [Actualización incremental](#7-que-solo-se-recarguen-los-días-nuevos) | Que un modelo de importación guarde lo viejo, y traiga solo los últimos días. En las tablas se llama carga incremental |
| [Analizador de buenas prácticas (Best Practice Analyzer)](#20-antes-de-publicar-que-alguien-lo-mire) | Busca malas costumbres en tu modelo. Como el corrector de los textos |
| [Analizador de rendimiento (Performance Analyzer)](#4-mide-antes-de-tocar) | El reloj de Power BI: dice qué gráfico tarda, y en qué |
| [API](#una-api) | Una ventanilla donde un programa le pide datos a otro |
| [Aplicación (org app)](#2-monta-la-aplicación) | Un sitio con varios informes, un menú y un solo enlace. Como una tienda: la gente ve el escaparate, y no el almacén |
| [Área de trabajo](#1-mira-qué-tienes) | La carpeta de Fabric donde está tu proyecto |
| [Biblioteca de variables (variable library)](#16-la-biblioteca-de-variables) | Una pieza del área, con los valores que cambian en cada sitio. Los de un sitio son un conjunto de valores (value set) |
| [Bronze, silver y gold](#2-las-tres-capas-bronze-silver-y-gold) | Las tres capas: lo que llega, lo limpio y lo sumado. También se llama arquitectura medallion |
| [Calendario del modelo](#1-por-qué-hace-falta-otro-modelo) | Una tabla con una fila por cada día. Con ella, el modelo sabe cuál es el mes anterior |
| [Canalización de implementación (deployment pipeline)](#14-con-botones-la-canalización-de-implementación) | Lleva las piezas de un área a otra, con botones. Como un montacargas entre dos cocinas: cada parada es una fase (stage), y subir algo es implementarlo (deploy). No es el pipeline que mueve los datos |
| Capacidad | La potencia de cálculo que tienes en Fabric. Como la potencia de la luz |
| [Carga completa](#1-cuatro-maneras-de-escribir-en-una-tabla) | Traerlo todo cada vez. Como fotocopiar el libro entero |
| [Carga incremental](#1-cuatro-maneras-de-escribir-en-una-tabla) | Traer solo lo nuevo. Como fotocopiar la página nueva |
| [Centro de tiempo real (Real-Time hub)](#9-el-centro-de-tiempo-real) | La página con todo lo que no para de llegar, y con lo que pasa en tus piezas. Como el panel de una estación |
| [Checkpoint](#7-envía-más-ventas-y-ponte-al-día) | El punto de lectura del cuaderno, en los datos en directo |
| [CI/CD](#1-qué-viaja-y-qué-no) | Pasar los cambios de pruebas a producción sin romper nada |
| [Clave](#1-cuatro-maneras-de-escribir-en-una-tabla) | La columna que no se repite nunca. Como la matrícula de un coche |
| CLI de Fabric | El programa del terminal que habla con Fabric. Se escribe `fab` |
| [Código de color](#1-qué-cambia-y-qué-no) | Seis letras o números que dicen un color exacto, como #6B4226. Como la referencia de un bote de pintura |
| [Commit e historial](#1-partidas-guardadas) | Una versión guardada, y la lista de todas, en orden. Commit es la palabra que sale en los botones de Fabric y de GitHub |
| [Conexión](#2-crea-la-conexión-si-te-hace-falta) | Una dirección con su inicio de sesión, guardados en Fabric |
| [Conflicto](#14-guarda-trae-y-deshaz) | Dos personas han cambiado la misma pieza, y hay que elegir una |
| [Consulta (query)](#1-qué-idioma-para-cada-sitio) | Una pregunta escrita, en SQL, en KQL o en DAX. Te contesta con una tabla |
| [Contacto y dueño (owner)](#4-pon-a-quién-preguntar) | A quién se le pregunta por un informe, y quién creó la pieza |
| [Contraste](#8-no-te-fíes-solo-del-ojo) | Cuánto se distingue la letra de lo que tiene detrás |
| [Copy job](#5-elige-cómo-se-traen) | Una lista de tablas que se copian tal como están |
| CSV | Una tabla escrita como texto. Se abre con Excel |
| [Cuaderno (notebook)](#1-cuatro-palabras-que-vas-a-ver) | Una página con código, que se ejecuta de arriba abajo |
| [Dataflow Gen2](#5-elige-cómo-se-traen) | El Power Query de Excel, dentro de Fabric |
| [DAX](#2-hazle-tú-una-pregunta) | El idioma de las cuentas de Power BI |
| [Dimensión](#2-quieres-recordar-cómo-era-antes) | Una tabla que describe cosas: productos, clientes, tiendas |
| [Direct Lake](#16-los-otros-ficheros) | El modelo lee tus tablas de Fabric, sin copiarlas |
| [Disponibilidad en OneLake](#1-una-tabla-del-eventhouse) | El interruptor que saca las tablas de un Eventhouse, para leerlas desde otro sitio |
| [Dominio, tag y flujo de tareas](#11-cuatro-maneras-de-ordenar) | Tres maneras de ordenar. Un grupo de áreas, como una planta de unos grandes almacenes. Una palabra para filtrar, como cocina. Y un dibujo que haces tú, con los pasos de tu proyecto |
| [Duplicado (mirroring)](#7-duplicar-una-base-entera) | Una copia de una base de datos entera, que Fabric hace y pone al día sin ti. Como un espejo |
| Elemento (item) | Como llama Fabric a lo que aquí llamo pieza: un cuaderno, un modelo, un informe |
| [Enfoque](#1-qué-cambia-y-qué-no) | Lo que cuenta un informe: qué números, con qué gráficos y en qué orden |
| [Entidad de servicio (service principal)](#15-qué-cierra-cada-puerta-y-cuál-es-tu-caso) | La cuenta de una aplicación, para que entre con la suya y no con la tuya |
| [Estilo](#1-qué-cambia-y-qué-no) | Cómo se ve un informe: los colores, el fondo y la letra |
| [Etiqueta de confidencialidad](#7-un-cartel-no-un-candado) | Dice lo delicada que es una pieza. Es un cartel, no un candado. Viene de [Purview](#8-pon-la-etiqueta), la herramienta de Microsoft que protege los datos de una empresa, y se paga aparte |
| [Evento](#2-tres-palabras-que-vas-a-ver) | Algo que ha pasado, con su hora. Como un ticket |
| [Eventhouse](#3-los-tres-caminos) | Una base de datos hecha para eventos, que contesta rápido |
| [Eventstream](#3-los-tres-caminos) | La puerta de entrada de los eventos. Los recibe de uno en uno |
| [fabric-cicd](#17-publica-desde-git-con-fabric-cicd) | Un programa que publica en Fabric lo que hay en una carpeta de Git |
| [Federación (OIDC)](#19-publica-y-mira-de-dónde-lee) | Dos programas se reconocen entre ellos, sin contraseña |
| [Git](#1-partidas-guardadas) | El programa que guarda tus versiones, en tu ordenador. Claude Code también lo usa para descargar esta guía |
| [GitHub](#10-crea-tu-repositorio-en-github) | Una página web que guarda una copia de tus versiones. Como una caja fuerte fuera de casa |
| [GitHub Actions](#17-publica-desde-git-con-fabric-cicd) | Ejecuta órdenes en un ordenador de GitHub. Con un [entorno (environment)](#20-antes-de-publicar-que-alguien-lo-mire), nada pasa hasta que alguien dice que sí. En Azure DevOps se llama Azure Pipelines |
| [Gobernanza](#7-orden-y-confianza) | Cuidar los datos: quién puede ver cada uno, de dónde viene y cuál es el bueno |
| [GRANT, DENY y máscara](#14-en-un-warehouse-los-permisos-con-sql) | Los permisos de un warehouse, con SQL. GRANT da, y DENY niega. La máscara tapa un dato sin quitarlo: como el ticket, que solo enseña los últimos números de tu tarjeta del banco |
| [Grupo de cálculo](#9-que-elija-quien-mira) | Una cuenta que sirve para todos los totales, como «el mes anterior». Se escribe una vez |
| [Grupo de seguridad](#3-quién-llama-y-hasta-dónde-pasa) | Una lista de personas. Cambias la lista, y en Fabric no tocas nada |
| [Identificador](#6-dos-totales-iguales-no-bastan) | El código de un área o de una pieza, que no se repite. Como la dirección de un sobre |
| [Import y DirectQuery](#4-de-dónde-lee-los-datos) | Las otras dos maneras de leer de un modelo: con una copia, o preguntando cada vez |
| [Informe paginado (paginated report)](#1-la-pantalla-y-la-hoja) | Un informe hecho para el papel. Su tabla sigue en la hoja siguiente, con sus títulos otra vez |
| [Inicio de sesión único (SSO)](#9-por-qué-los-demás-no-ven-datos) | El modelo lee los datos con la cuenta de quien está mirando |
| Inquilino (tenant) | El espacio de tu empresa en Microsoft. Si trabajas para dos, tienes dos |
| [JSON](#2-envía-cada-venta-en-json) | Una manera de escribir datos: cada nombre, con su valor |
| Kafka y AMQP | Otras dos maneras de enviar eventos a un Eventstream |
| [KPI](#1-qué-cambia-y-qué-no) | Un número que dice si algo va bien. Como el termómetro |
| [KQL](#12-mira-las-consultas-del-eventhouse) | El idioma para preguntar a un Eventhouse |
| [Lakehouse](#1-cuatro-palabras-que-vas-a-ver) | Donde se guardan tus ficheros y tus tablas. Como tu nevera |
| [Licencia](#1-cinco-maneras-de-que-lo-vean) | Lo que tu cuenta puede hacer en Power BI. Para repartir hace falta una de pago, como Power BI Pro, o su prueba gratuita |
| [Linaje](#12-sigue-el-dibujo-el-linaje) y [análisis de impacto](#13-antes-de-cambiar-algo-mira-el-impacto) | Un dibujo que une cada pieza con la que le da los datos. Y la lista de lo que cuelga de una, para mirarla antes de cambiarla |
| [Llave del área](#4-las-cuatro-llaves-del-área) | Admin, Member, Contributor o Viewer. Vale para todo lo que hay dentro del área. Fabric lo llama rol |
| [Marca de agua (watermark)](#9-una-venta-llega-tarde) | Hasta dónde se ha leído. En directo, una hora: lo que pasó antes ya no se espera |
| [Medida](#1-por-qué-hace-falta-otro-modelo) | Un total con nombre, que se calcula cuando alguien mira |
| [Métricas de uso](#18-retira-un-informe-y-después-bórralo) | Cuántas veces se ha abierto un informe, en los últimos 30 días |
| [Microlote](#2-tres-palabras-que-vas-a-ver) | Recoger de una vez lo que ha llegado. Como el autobús |
| [Modelo compuesto](#9-un-modelo-con-tablas-de-dos-sitios) | Junta tablas que se leen de maneras distintas. Como una comida con tu guiso y un postre comprado |
| [Modelo en estrella](#1-por-qué-hace-falta-otro-modelo) | Lo que pasó, en el centro. Alrededor, aquello por lo que lo miras |
| [Modelo semántico](#1-cuatro-palabras-que-vas-a-ver) | Tus fórmulas, cada una con su nombre. Si lo usan muchos informes, es un [modelo compartido](#16-los-otros-ficheros) |
| [Monitor (Supervisión)](#15-mira-si-ha-ido-bien-monitor) | La página de Fabric donde ves qué se ha ejecutado, y cómo acabó |
| [Objetivo](#1-qué-cambia-y-qué-no) | El número con el que te quedas a gusto. Lo pones tú |
| [OData](#ninguno-quiero-practicar-con-una-conexión) | Una manera estándar de pedir tablas por la web |
| [OneLake y su catálogo](#9-búscalo-en-el-catálogo) | El disco de Fabric, donde están los datos. Su catálogo te dice qué hay, y dónde. Como el de una biblioteca |
| [Papelera del área (recycle bin)](#17-lo-que-vuelve-y-lo-que-no) | Guarda unos días algunas de las piezas que borras. Un informe, no: la ventana de borrar te lo dice |
| [Parámetro de campo](#9-que-elija-quien-mira) | Deja que quien mira elija cómo se divide un gráfico |
| [Parámetro de un informe](#5-elige-qué-sale-en-ella) | Lo que una hoja pregunta antes de abrirse, como las fechas |
| [Parámetro y regla de implementación (deployment rule)](#15-la-trampa-mira-de-dónde-lee-el-modelo) | Un hueco con nombre, que se rellena aparte. Y la nota que dice con qué se rellena al llegar a Producción |
| Parquet | Un fichero que guarda una tabla en poco sitio. No se abre con Excel |
| [PBIP, PBIT y PBIDS](#16-los-otros-ficheros) | Tres ficheros de Power BI Desktop. El proyecto, abierto en ficheros de texto: es el bueno para Git. La plantilla: el informe montado, sin datos. Y la dirección de los datos, sin la llave |
| [Permiso de crear (Build)](#9-que-otra-persona-haga-su-propio-informe) | Deja hacer informes nuevos con tu modelo, sin cambiarlo. Como prestar tu cocina: cada uno hace su plato, y nadie toca tus recetas |
| [Pipeline](#1-cuatro-palabras-que-vas-a-ver) | La lista de pasos, con un solo botón. En español, canalización |
| Power BI | El programa de Microsoft que hace los informes. Está dentro de Fabric |
| Power Query | La herramienta de Excel para traer y cambiar datos con botones |
| [Proyecto de base de datos (`.sqlproj`)](#16-los-otros-ficheros) | El plano de una base de datos: qué tablas hay, y cómo son |
| [Pruebas y Producción](#1-qué-viaja-y-qué-no) | Tus dos áreas. En una cambias cosas, y las miras antes que nadie. La otra es la que usa la gente: ahí solo llega lo que ya has comprobado |
| [Público (audience)](#3-un-público-para-cada-grupo) | Unas personas, y lo que sale en su menú de la aplicación. Dice qué piezas ven, y no qué filas |
| [Puerta de enlace (gateway)](#3-pregunta-si-hace-falta-una-puerta-de-enlace) | El programa que deja pasar los datos de tu empresa hasta Fabric |
| Python | El idioma en que está escrita la guía. Solo hay que instalarlo |
| [Rama (branch) y pull request](#15-un-área-para-cada-persona) | Una copia aparte, para probar sin tocar la buena. Y pedir que la miren, antes de juntarla. Como dar a leer un borrador |
| [Regla de aviso (Activator)](#10-que-te-avise-él) | Un correo, o una carga, que salta cuando pasa algo. Como la alarma del horno |
| [Regla dinámica (dynamic RLS)](#1-un-rol-para-cada-grupo-o-una-lista) | La misma regla para todos: mira quién ha entrado, y busca en una lista lo que le toca. Como el portero con la lista de invitados |
| [Relación](#1-por-qué-hace-falta-otro-modelo) | La línea que une dos tablas de un modelo, por algo que está en las dos |
| [Repositorio](#1-partidas-guardadas) | La carpeta de tu proyecto, con todas sus versiones dentro. Su hoja de presentación se llama README |
| [Respaldo (fallback)](#3-cuál-de-los-dos-tienes-y-cuánto-le-cabe) | Pasar a DirectQuery cuando no se puede de la otra manera. Como bajar por la escalera cuando no va el ascensor |
| [RESTORE](#22-si-es-una-tabla-se-arregla-en-la-tabla) | La orden que deja una tabla como estaba otro día |
| [Rol del modelo, o seguridad por filas (RLS)](#6-dile-a-claude-quién-mira-el-informe) | Un nombre y un filtro: «Cocina, solo la comida». Cada persona ve solo sus filas. Como los buzones de un portal. ¿Son muchas? Entonces, un solo rol con una [regla dinámica](#13-una-sola-regla-para-todos), que mira en una tabla qué le toca a cada una |
| [SCD tipo 2](#2-quieres-recordar-cómo-era-antes) | Guardar el historial: lo de ahora, y lo de antes con sus fechas |
| [Seguridad de OneLake](#13-da-solo-unas-tablas) | Qué tablas y qué carpetas puede leer cada persona, por la puerta de los ficheros |
| [Seguridad por objetos (OLS)](#12-cierra-una-columna) | Le cierra una columna a un rol. Para él, es como si no existiera |
| [Sello (endorsement)](#5-los-tres-sellos) | Una marca que dice: este es el bueno. En Fabric se llama aprobación |
| [Spark](#3-los-tres-caminos) | El motor de los cuadernos |
| [SQL analytics endpoint](#2-abre-una-hoja-de-sql) | La puerta de un lakehouse por la que se pregunta en SQL. Por ella, las tablas solo se leen |
| [SQL](#6-di-dónde-se-queda-el-resultado) | El idioma para preguntar a las tablas |
| [Streaming](#2-tres-palabras-que-vas-a-ver) | Tratar los eventos según llegan. Como una cinta que no para |
| [Suscripción](#9-que-llegue-sola-al-correo) | Un encargo para que un informe llegue solo al correo. Lleva lo que ve quien la crea |
| [Tabla de hechos](#1-por-qué-hace-falta-otro-modelo) | Una fila por cada cosa que pasó, como una venta. Está en el centro de la estrella |
| [Tabla puente (bridge table)](#10-cuando-los-dos-lados-tienen-varios) | Una fila por cada pareja, para unir dos tablas cuando los dos lados tienen varios |
| [Tarjeta (workspace identity)](#9-por-qué-los-demás-no-ven-datos) | La cuenta de tu área, que no es de ninguna persona. Con ella, el modelo lee los datos para los demás. Como la del camarero que va al almacén por ti |
| [Tema](#1-qué-cambia-y-qué-no) | El fichero donde Power BI guarda los colores y la letra de un informe. Como un uniforme |
| Terminal | La ventana donde se pegan órdenes. Aquí, solo para instalar |
| [Token](#13-une-tu-área-con-un-repositorio) | Una llave para que un programa entre en un sitio. Se trata como una contraseña |
| [Tramo (window)](#5-contesta-a-sus-preguntas) | Un rato que se suma aparte. Como hacer caja cada cinco minutos |
| Vista previa (preview) | Algo que Microsoft todavía está probando. Puede cambiar |
| [Vista, función y procedimiento almacenado](#7-guárdala-con-un-nombre) | Tres maneras de guardar una consulta con un nombre: tal cual, con un hueco, o varias seguidas |
| [Warehouse](#6-di-dónde-se-queda-el-resultado) | Un almacén de datos, para quien consulta con SQL. Como una biblioteca |
| [XMLA](#16-los-otros-ficheros) | La puerta de servicio de un modelo: por ahí entran otros programas |

### Tus datos y tus contraseñas

- **Las contraseñas se escriben en Fabric,** nunca en el chat. ¿Se te ha escapado una? Cámbiala.
- **Claude ve los nombres de las columnas, sus tipos, los recuentos y los totales.** En un fichero, los nombres son su primera fila. Si algo falla, ve también el mensaje del error. El programa no enseña tus filas, y la guía le pide a Claude que no las lea. Es una regla, no una barrera: no abras tus ficheros en VS Code ni los arrastres al chat.
- **Al repartir el informe, Claude ve algo más:** los valores de las columnas por las que puedes repartirlo, como Comida y Bebida, y cuántas personas entran en tu área de trabajo. Cuántas, y no quiénes.
- **Lo que escribes en el chat, y lo que Claude lee, pasa por Anthropic,** la empresa que lo hace. Por eso, si son datos del trabajo, pide permiso antes.
- **Tus ficheros van a tu lakehouse,** en tu Fabric. Quien tenga acceso a tu área de trabajo puede ver esos datos. De los que cargas más adelante queda también una copia en la carpeta de tu proyecto, en tu ordenador.
- **Tus versiones llevan el código y el plan,** y no los datos. No salen de tu ordenador hasta que pides subirlas. Si las subes, que el repositorio sea privado: ahí se lee cómo se llaman tus tablas, y también tu nombre de usuario de Windows.
- **Lo que escribes en la página web de la guía** no sale de tu navegador, y se borra al cerrar la pestaña.

### Qué cuesta, y qué gasta

VS Code, Git, Python, la CLI de Fabric y esta guía son gratuitos. Se pagan dos cosas, y una más si compartes el informe:

- **Claude.** Un plan de pago, o una cuenta de Claude Console. El plan Pro cuesta unos 20 dólares al mes, más impuestos, en diciembre de 2026.
- **Fabric.** La prueba gratuita dura 60 días. Después, lo que no es de Power BI deja de abrirse, y se guarda 14 días más. Para seguir hace falta una capacidad de pago, que normalmente pone tu empresa.
- **Power BI, para compartir el informe, o para la hoja que se imprime.** Hace falta una licencia de pago, como Power BI Pro, o la prueba gratuita de Power BI. Si tu capacidad es menor de F64, también la necesita quien lo mira. La capacidad de la prueba gratuita de Fabric puede ser F4 o F64.

> **¿Ha empezado sola una prueba de Power BI?** Pasa con una cuenta gratuita, al editar un informe. Dura 60 días, y no pide la tarjeta del banco. [Así se quita](#2-crea-tu-área-de-trabajo).

**Cuidado:** una capacidad de pago nueva viene con el exceso de capacidad encendido (*Capacity overage*). Lo que te pasas se cobra al triple, hasta un tope. Se apaga en sus ajustes.

Cada carga gasta capacidad mientras trabaja. Al terminar, no. Con Producción, los datos ocupan el doble. Las cargas no tienen por qué hacerse dos veces: [el horario va solo en Producción](#8-ponla-en-marcha-cada-noche). Con los datos en directo, mira esto:

| Pieza | Cuándo gasta |
|---|---|
| El cuaderno de los datos en directo | Mientras está encendido, aunque no llegue nada |
| Un Eventstream | Mientras llegan ventas, y hasta dos horas después. En pausa también, si tu aplicación sigue enviando |
| Un Eventhouse | Mientras llegan ventas, o alguien pregunta. Después se para solo |

### Cámbialo, o bórralo

Tu proyecto es una carpeta de tu ordenador, dentro de `proyectos-fabric`. Tiene `plan.json`, que es lo que acordaste, y `fabric`, con los ficheros de cada pieza. Tus [versiones](#8-tus-versiones-con-git) están ahí mismo. Y [Producción](#9-de-pruebas-a-producción) tiene su carpeta al lado: la del café es `Ventas café - producción`.

**Para cambiarlo,** díselo a Claude: otro total, otra manera de verlo u otro gráfico. Cambia el plan, y vuelve a montar solo los pasos que hacen falta. ¿Tienes Producción? Cámbialo en Pruebas, y llévalo allí.

**Para borrarlo,** escribe «bórralo todo». La guía le pide a Claude que antes te enseñe la lista, y que espere a tu sí. Solo borra las piezas que creó el proyecto: nunca tu origen, ni una tabla que ya estaba. ¿Lo has compartido? Deja antes de compartirlo, [en su orden](#17-deshazlo-en-su-orden). ¿Tienes Producción? Va primero, y aparte: «borra Producción».

**Lo que haya dentro también se va.** Si el proyecto creó un lakehouse, un warehouse, una base de datos SQL o un Eventhouse, se borra entero, también lo que hayas puesto tú. Saca antes lo que quieras guardar. Y con el modelo se van todos sus informes, también los que hayas hecho tú.

**Lo que pusiste tú se queda.** La tarjeta y su conexión, las áreas de trabajo y el repositorio de GitHub no los creó Claude. Si ya no los quieres, [quítalos tú](#2-quita-lo-que-hiciste-tú). El repositorio se borra en su página de GitHub: en **Settings**, abajo del todo, en **Danger Zone**, pulsa **Delete this repository**.

**Cuidado:** no borres por tu cuenta la carpeta del proyecto. En ella están la lista de lo que Claude creó, y tus versiones. Sin ella no reconoce sus piezas, y tendrías que borrarlas tú en Fabric, una a una.

### Qué se ha probado

**De principio a fin, en Fabric:**

- El café, con el resultado en un lakehouse, en un warehouse y en una base de datos SQL
- Los orígenes de [esta lista](#4-qué-he-probado-y-qué-no)
- Las cargas de la etapa 4, con el segundo día del café, y el horario, que arranca solo. Con silver, de las tres maneras: actualizada (merge), con filas añadidas (append) y reescrita entera (overwrite). Con gold, de dos: reescrita entera y actualizada
- El cuidado de las tablas: juntar ficheros (OPTIMIZE), borrar los viejos (VACUUM), y su horario
- Preguntar cómo han ido las cargas: cuando todas habían ido bien, y cuando una había fallado de verdad
- Volver a encender un horario apagado. El mío lo había apagado yo, a mano
- Los tres caminos de la etapa 5
- Las etapas 6 a 9, menos lo que dice cada una al principio
- Las etapas 10, 11, 13 y 14, menos lo que dice cada una al principio
- Lo que se puede torcer: un paso a medias, quedarse sin red, y una pieza que alguien cambió en Fabric

Con cada origen, los totales eran iguales en silver, en gold y en el modelo. Lo que he probado de la etapa 6 en adelante ha sido con la versión 1.6.1 de `fab`. Y con la 1.9.0, la última en diciembre de 2026, lo principal: montar un café entero, cargar, guardar una versión, llevarla a Producción y borrarlo todo.

**Sin probar todavía:**

- La hoja para imprimir (etapa 12) y la aplicación (etapa 15), enteras. De las etapas 16 y 17, casi todos los botones: al principio de cada una pone cuáles he pulsado
- Que otra persona abra tu informe con su cuenta (etapas 6 y 9). Lo he mirado con la mía, y con **Test as role** (Probar como rol)
- Poner una etiqueta de confidencialidad, y quedarse con la pieza de quien ya no está (etapa 7)
- Crear la cuenta y el repositorio en GitHub, entrar allí por primera vez, el trabajo en equipo con Git, y los otros ficheros del paso 16 (etapa 8)
- Publicar desde Git (etapa 9)
- Dejar de compartir el informe (etapas 6 y 9)
- Que el modelo lea con la tarjeta, si tu resultado está en un warehouse o en una base de datos SQL (etapas 6 y 9)
- Los orígenes marcados así en [esa misma lista](#4-qué-he-probado-y-qué-no)
- Las cargas de la etapa 4, si tus datos son una tabla de Fabric y la traes con una copia en un pipeline
- Las cargas de la etapa 4, si el resultado va a un sitio que ya tenías: tu lakehouse, tu warehouse o tu base de datos SQL
- Una aplicación que envíe ventas con Kafka o con AMQP
- Los datos en directo con un cuaderno, si el resultado está en un warehouse. Y de cualquier manera, si está en una base de datos SQL

Funciona mejor con Sonnet o con Opus. Con Haiku, empieza siempre con el comando `/fabric-starter:new-project`.

### Si preparas el DP-700 o el DP-600

Son dos exámenes de Microsoft sobre Fabric: el DP-700, para quien mueve y prepara los datos; el DP-600, para quien monta modelos e informes. Esta guía no es un curso para aprobarlos. Es un proyecto de verdad, y por el camino practicas buena parte de lo que piden:

| Etapa | Qué practicas, con las palabras del examen | DP-700 | DP-600 |
|---|---|---|---|
| 2 | Cargar con PySpark, agrupar y sumar, datos repetidos o que faltan, un pipeline, un modelo semántico | Sí | Sí |
| 3 | Crear una conexión, elegir entre cuaderno, pipeline y Dataflow, elegir dónde se guarda, unir tablas | Sí | Sí |
| 4 | Cargas completas e incrementales, dimensiones que cambian, horarios, avisos por correo, cuidar las tablas, buscar por qué falla | Sí | |
| 5 | Datos en directo: Eventstream, Spark, KQL, ventanas y datos que llegan tarde | Sí | Solo KQL |
| 6 | Permisos del área y de cada pieza; por filas, columnas, objetos y ficheros; máscara de datos; seguridad de OneLake | Sí | Sí |
| 7 | Etiquetas de confidencialidad, aprobación (*endorsement*), catálogo de OneLake, análisis de impacto, registros de auditoría y ajustes del área | Sí | Sí |
| 8 | Control de versiones, proyectos de base de datos, ficheros `.pbip`, `.pbit` y `.pbids`, modelos compartidos, Direct Lake y el punto de conexión XMLA | Sí | Sí |
| 9 | Canalizaciones de implementación | Sí | Sí |
| 11 | Un esquema en estrella, relaciones, DAX con variables, grupos de cálculo, parámetros de campo, y elegir el modo de almacenamiento | Solo la estrella | Sí |
| 13 | Seguridad dinámica por filas en un modelo, y quién puede exportar los datos | | Sí |
| 14 | Seleccionar, filtrar y agregar datos con el editor de consultas visual, SQL, KQL y DAX; vistas, funciones y procedimientos almacenados | Solo SQL y KQL | Sí |
| 15 | Un proyecto de Power BI Desktop (`.pbip`), piezas que se reutilizan (`.pbit`, `.pbids` y modelos compartidos), y permisos de cada pieza | | Sí |
| 16 | Modos de almacenamiento, Direct Lake y su respaldo, rendimiento de los informes y de DAX, formato grande, actualización incremental, modelos compuestos y tablas puente | | Sí |
| 17 | Accesos directos de OneLake, duplicar bases de datos (*mirroring*), la integración de OneLake de un Eventhouse y de un modelo, el centro de tiempo real y las alertas de Activator | Sí | Todo, menos las alertas |

**Lo que piden y aquí no está:** afinar a fondo un warehouse o Spark. Duplicar una base de datos en Fabric (*mirroring*) y lanzar una carga cuando pasa algo (disparadores por eventos) están contados en la [etapa 17](#17-datos-de-otro-sitio-sin-copiarlos), pero no montados. Del DP-600, los modelos compuestos, las tablas puente y la actualización incremental de un modelo están contados en la [etapa 16](#16-cuando-tu-modelo-crece), pero no montados.

La lista entera y al día es la de Microsoft: [DP-700](https://learn.microsoft.com/es-es/credentials/certifications/resources/study-guides/dp-700) y [DP-600](https://learn.microsoft.com/es-es/credentials/certifications/resources/study-guides/dp-600). Miré la versión del 19 de octubre de 2026.

### Lo que viene

Esto es lo siguiente, y ya lo estoy preparando:

- **Lo nuevo, en Producción.** La estrella, la hoja y la lista de personas, que ahora se quedan en Pruebas. Y la aplicación, que con el comando de la guía todavía no viaja.
