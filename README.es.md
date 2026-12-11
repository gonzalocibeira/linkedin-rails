[English](README.md) · [Español](README.es.md) · [Licencia MIT](LICENSE)

<img src="assets/wordmark.png" width="396" height="162" alt="LinkedIn Rails">

# LinkedIn Rails

LinkedIn Rails es un sistema editorial asistido por agentes para LinkedIn. Conecta tu contexto, ideas, borradores, recursos visuales y métricas en un mismo flujo de trabajo, con aprobación humana en cada etapa.

Está pensado para Codex y Claude Code y combina trece skills, un espacio de conocimiento portátil y una herramienta local en Python. Creas publicaciones a partir de tu experiencia y con tu propia voz, y apruebas qué se guarda, qué está listo y qué se programa.

![Cómo funciona LinkedIn Rails](skills/li-rails-help/assets/rails-map-es.png)

Imágenes de resumen: [Español](skills/li-rails-help/assets/rails-map-es.png) · [English](skills/li-rails-help/assets/rails-map.png). La ayuda muestra el idioma solicitado o el de la conversación. Los nombres de las skills son iguales en ambos idiomas.

## Cómo se conectan las partes

| Capa | Función |
| --- | --- |
| **Skills del agente** | Son los puntos de entrada para configurar el perfil, planificar, escribir, crear recursos visuales, revisar, investigar, actualizar, analizar y programar. Guían al agente en cada tarea. |
| **Espacio de conocimiento** | Conserva tu perfil, fuentes, preferencias de escritura, decisiones e historial de aprobaciones entre sesiones. Un contrato Markdown versionado enlaza los borradores completos, los recursos visuales y los informes. |
| **Herramienta local en Python** | Valida estados y versiones del contenido, aplica cambios aprobados, registra resultados y permite recuperar escrituras locales interrumpidas. |

El flujo editorial lleva las ideas por la escritura, los recursos visuales, la revisión y la programación. La investigación aporta evidencia y temas; las métricas ayudan a proponer mejoras y experimentos. Las conclusiones aprobadas alimentan la siguiente ronda de planificación. La memoria compartida y las aprobaciones separadas para guardar, validar la versión final y programar conectan estas etapas entre sesiones.

Invocas las skills dentro de Codex o Claude Code. El agente aporta las capacidades de escritura, investigación, renderizado y navegador; el espacio de trabajo y la herramienta local mantienen la continuidad y la coherencia de los registros. Las acciones se ejecutan cuando las solicitas y siguen el flujo de aprobación.

## Skills: puntos de entrada al flujo

| Skill | Qué hace |
| --- | --- |
| [`li-rails-start`](skills/li-rails-start/SKILL.md) | Crea tu espacio de trabajo a partir de un perfil de LinkedIn o CV, métricas, contexto opcional y una exportación de contexto de otro agente. |
| [`li-rails-help`](skills/li-rails-help/SKILL.md) | Explica el sistema editorial y sus skills, y muestra el mapa fijo del flujo en tu idioma. |
| [`li-rails-set-schedule`](skills/li-rails-set-schedule/SKILL.md) | Define frecuencia semanal, mezcla de contenidos, horarios, zona horaria y excepciones por fecha. |
| [`li-rails-ideas`](skills/li-rails-ideas/SKILL.md) | Propone ideas con respaldo y mantiene una reserva de temas que no dependen de la actualidad. |
| [`li-rails-draft`](skills/li-rails-draft/SKILL.md) | Escribe o revisa una publicación completa, respetando los hechos y tus preferencias de escritura. |
| [`li-rails-draft-schedule`](skills/li-rails-draft-schedule/SKILL.md) | Prepara borradores para la cantidad de semanas que indiques, siguiendo el calendario guardado. |
| [`li-rails-asset`](skills/li-rails-asset/SKILL.md) | Produce imágenes, GIFs o carruseles PDF y revisa los archivos exportados. |
| [`li-rails-review`](skills/li-rails-review/SKILL.md) | Revisa textos y recursos visuales y recoge tu aprobación de versiones concretas. |
| [`li-rails-research`](skills/li-rails-research/SKILL.md) | Investiga fuentes actuales, prácticas de publicación y temas relevantes para tu perfil. |
| [`li-rails-update`](skills/li-rails-update/SKILL.md) | Incorpora o corrige hechos, contexto, decisiones sobre qué compartir y preferencias reutilizables. |
| [`li-rails-analyze`](skills/li-rails-analyze/SKILL.md) | Analiza exportaciones y propone mejoras, temas y experimentos medibles. |
| [`li-rails-post-schedule`](skills/li-rails-post-schedule/SKILL.md) | Programa publicaciones aprobadas en tu perfil personal mediante un navegador y verifica cada resultado. |
| [`li-rails-status`](skills/li-rails-status/SKILL.md) | Muestra el calendario, los pendientes, las aprobaciones, la distribución de contenidos y los próximos pasos. |

## Instalación

Clona el repositorio y copia **las trece carpetas juntas**. Las plantillas compartidas y la herramienta local están dentro de `li-rails-start`; las demás skills dependen de esos recursos.

```sh
git clone https://github.com/gonzalocibeira/linkedin-rails.git
cd linkedin-rails
```

Para Codex:

```sh
mkdir -p "$HOME/.agents/skills"
cp -R skills/li-rails-* "$HOME/.agents/skills/"
```

Para Claude Code:

```sh
mkdir -p "$HOME/.claude/skills"
cp -R skills/li-rails-* "$HOME/.claude/skills/"
```

Para usarlas en un solo proyecto, copia las carpetas dentro de `.agents/skills/` o `.claude/skills/` de ese proyecto. Abre una nueva sesión del agente después de instalarlas. Estas skills reemplazan a `linkedin-post` y `linkedin-visual`: elimina sus carpetas instaladas si usabas la versión anterior. Los nombres antiguos no tienen alias de compatibilidad.

La herramienta local requiere Python 3.9 o superior y una base de zonas horarias IANA en el sistema. No tiene dependencias de Python de terceros. El agente necesita lectores adecuados para tus archivos, búsqueda web para investigar información actual, herramientas de renderizado para los recursos visuales y automatización del navegador con inicio de sesión a cargo del usuario para programar publicaciones. Las herramientas disponibles dependen del entorno. La herramienta local no navega, no genera imágenes ni interpreta por sí sola cualquier formato de exportación.

## Primeros pasos

Ejemplos para Codex:

```text
Usa $li-rails-start para configurar mi perfil con este CV.
Usa $li-rails-set-schedule para tres publicaciones semanales: dos serias y una más ligera el viernes.
Usa $li-rails-ideas para proponer cinco enfoques a partir de mi trabajo reciente.
Usa $li-rails-draft-schedule para preparar las próximas dos semanas.
Usa $li-rails-asset para crear un carrusel para post-….
Usa $li-rails-review para revisar estos borradores y sus recursos visuales.
Usa $li-rails-post-schedule para programar las publicaciones listas de la próxima semana.
Usa $li-rails-analyze para comparar estas dos exportaciones de actividad.
Usa $li-rails-status para mostrar qué falta para las próximas dos semanas.
```

En Claude Code, usa `/li-rails-start`, `/li-rails-draft-schedule` o el nombre de la skill correspondiente con una barra inicial, seguido de tu pedido. Los parámetros se expresan en lenguaje natural.

El inicio solicita una exportación completa de tu perfil de LinkedIn o un CV, métricas, contexto libre opcional y una exportación de otro agente. Incluye un prompt fijo para copiar en ese agente y espera su respuesta o una indicación explícita de omitirla. Puedes omitir las métricas y el contexto del agente; el perfil o CV es obligatorio. Las propuestas iniciales y las preferencias inferidas se muestran para que las revises.

## Tu espacio de trabajo

La ubicación predeterminada es `linkedin-rails/<username>/li-rails-<username>.md`, dentro del directorio desde el que trabajas. Cada perfil tiene su propia carpeta. El [contrato versionado](skills/li-rails-start/references/workspace-contract.md) define secciones fijas de Markdown con datos JSON. La [plantilla principal](skills/li-rails-start/references/master-template.md) y la [plantilla de publicación](skills/li-rails-start/references/post-template.md) muestran todos los campos. Las referencias técnicas están en inglés.

El archivo principal guarda tu perfil, fuentes, estrategia, voz, preferencias visuales, límites sobre qué compartir, frecuencia, ideas, índice de publicaciones, conclusiones de investigación y métricas, experimentos y aprobaciones. Los archivos complementarios contienen los borradores completos, los recursos visuales y los informes detallados. Copia todo el espacio de trabajo al cambiar de agente. Los archivos originales se referencian, salvo que elijas conservar copias.

Los espacios de trabajo personales creados dentro de este repositorio están excluidos de Git. Evita incluir información privada en las contribuciones. Las pruebas y los ejemplos usan datos ficticios.

## Aprobaciones y programación

Cada cambio que se guarda en el espacio de trabajo requiere revisión. Antes de aprobarlo puedes ver borradores y recursos visuales temporales. La aprobación parcial de un lote guarda solo los elementos y dependencias seleccionados. Si la versión revisada cambió, hace falta una nueva revisión.

1. **Guardar** conserva borradores de trabajo, hechos, informes, ideas o recursos visuales.
2. **Aprobar la versión final** marca como `ready` el texto y los archivos exactos revisados.
3. **Autorizar la programación** permite enviar a LinkedIn un lote concreto, con cuenta, contenido, archivos, fechas y zona horaria definidos.

Cambiar el material que se publicará invalida su aprobación final. El agente solo envía contenido al navegador después de obtener autorización para programarlo. Cada estado `scheduled` necesita una confirmación observada. Que llegue la fecha prevista no marca automáticamente una publicación como publicada. Ante un envío incierto, el agente se detiene y revisa la cola antes de reintentar. Los resultados confirmados y sus comprobantes se conservan aunque el lote quede incompleto.

La herramienta local valida datos, dependencias, huellas del contenido y versiones de archivos. Las skills obtienen tu consentimiento real; la herramienta no puede autenticarlo de forma independiente. El [protocolo de aprobación](skills/li-rails-start/references/approval-protocol.md) y la [interfaz de la herramienta](skills/li-rails-start/references/helper-interface.md) explican el funcionamiento.

La programación mediante navegador admite perfiles personales. El agente comprueba las capacidades actuales de LinkedIn y la zona horaria del dispositivo al ejecutar la tarea. Los límites y controles de la interfaz no se consideran permanentes. Sin herramientas de navegador adecuadas, la revisión puede preparar un paquete aprobado para publicar manualmente.

## Qué hace el código Python

Las skills usan la herramienta Python para mantener la coherencia de los archivos locales y del estado del flujo de trabajo. El agente interpreta tus datos, escribe publicaciones, investiga temas, crea recursos visuales y opera el navegador. Python se ocupa de las comprobaciones repetibles y las operaciones sobre archivos que acompañan esas tareas. En el uso habitual, el agente ejecuta la herramienta por ti.

### De una propuesta a un cambio aprobado

1. **Preparar una propuesta.** `proposal create` coloca los cambios y archivos candidatos en el directorio temporal del sistema, fuera de tu espacio de trabajo guardado, y registra las huellas de los archivos actuales. Las propuestas para guardar incluyen el archivo principal propuesto completo, una revisión de cambios y vistas previas de borradores y recursos. Los archivos guardados permanecen sin cambios.
2. **Registrar tu selección.** Después de que apruebes elementos concretos y un alcance (`save`, `editorial` o `schedule`), el agente registra tu respuesta real. La herramienta comprueba que la aprobación corresponda al lote revisado, que las dependencias estén seleccionadas y que los archivos no hayan cambiado desde la revisión. Si cambiaron, hace falta una nueva propuesta y aprobación.
3. **Aplicar los cambios seleccionados.** `proposal apply` reconstruye el resultado a partir de las operaciones elegidas, valida el contrato y sus referencias y escribe los archivos bajo un bloqueo del espacio de trabajo. Registra la aprobación, incrementa la revisión y añade una entrada al historial. La aprobación editorial guarda una huella del material exacto que se publicará; guardar cambios en el texto o los archivos adjuntos invalida ese estado de preparación.
4. **Registrar resultados del navegador.** La autorización de programación vincula la cuenta, el contenido, los archivos y los horarios de publicación. El agente realiza y verifica la acción en el navegador. `record-result` compara el resultado observado con esa autorización y registra su evidencia y estado. Crear o aprobar un manifiesto no programa por sí solo una publicación.

El agente debe obtener tu consentimiento real y verificar los resultados externos. La herramienta comprueba los registros de aprobación y evidencia que recibe; no puede autenticar por sí sola a quien aprueba ni inspeccionar LinkedIn.

### Transacciones y recuperación

Antes de reemplazar archivos, la herramienta conserva su contenido anterior, el contenido propuesto y un registro de transacción dentro de `.rails/transactions/`. Cada archivo se reemplaza de forma atómica; el registro sigue el progreso del lote completo. Una interrupción puede dejar un lote incompleto que debe recuperarse antes de continuar escribiendo.

`recover` revierte las transacciones locales incompletas cuando todos los archivos afectados siguen coincidiendo con su huella anterior o nueva esperada. Se detiene si encuentra cambios posteriores o una copia de respaldo dañada, para no sobrescribir trabajo ajeno a la transacción. Opera sobre archivos locales; las acciones ya confirmadas en LinkedIn se mantienen.

Los comprobantes de programación verificados se conservan antes de actualizar el estado principal. Si LinkedIn confirma una programación pero falla la escritura local, recupera la transacción si hace falta y vuelve a registrar el comprobante conservado para reparar los registros. Revisa el comprobante y la cola antes de reintentar una acción en el navegador para evitar programar dos veces la misma publicación.

### Estructura del código

El código de ejecución instalado está dentro de `li-rails-start/scripts/`:

| Archivo | Responsabilidad |
| --- | --- |
| [rails.py](skills/li-rails-start/scripts/rails.py) | Punto de entrada de la línea de comandos: dirige cada operación y devuelve resultados o errores estructurados. |
| [schema.py](skills/li-rails-start/scripts/railslib/schema.py) | Define campos, valores predeterminados, tipos, identificadores, referencias y reglas de fechas y horarios del contrato. |
| [documents.py](skills/li-rails-start/scripts/railslib/documents.py) | Lee y actualiza bloques marcados de Markdown, conserva las notas externas a esos bloques, valida archivos y calcula huellas del material de publicación. |
| [proposals.py](skills/li-rails-start/scripts/railslib/proposals.py) | Prepara lotes para revisión, aplica las aprobaciones seleccionadas, vincula manifiestos de programación y registra resultados verificados. |
| [workspace.py](skills/li-rails-start/scripts/railslib/workspace.py) | Encuentra y carga perfiles; gestiona bloqueos, reemplazos de archivos, registros de transacciones, copias de respaldo y recuperación. |
| [calendar.py](skills/li-rails-start/scripts/railslib/calendar.py) | Expande los horarios semanales y las excepciones por fecha, resuelve zonas horarias y espacios ya cubiertos, y rechaza horas locales ambiguas o inexistentes. |
| [metrics.py](skills/li-rails-start/scripts/railslib/metrics.py) | Resume métricas ya normalizadas, elimina observaciones duplicadas e informa grupos comparables, valores ausentes y limitaciones. |
| [status.py](skills/li-rails-start/scripts/railslib/status.py) | Construye el panel de solo lectura con próximas publicaciones, pendientes, propuestas sin aprobar y siguientes acciones. |

Desde una copia del repositorio puedes inspeccionar directamente un espacio de trabajo existente. Reemplaza `example` por tu nombre de usuario:

```sh
python3 skills/li-rails-start/scripts/rails.py validate --workspace linkedin-rails/example
python3 skills/li-rails-start/scripts/rails.py status --workspace linkedin-rails/example --weeks 2
```

La [interfaz de la herramienta](skills/li-rails-start/references/helper-interface.md) documenta todos los comandos, operaciones de propuestas, registros de aprobación y formatos de resultados del navegador. Los scripts de desarrollo y las pruebas se describen a continuación.

## Desarrollo y verificación

```sh
python3 -m unittest discover -s tests -v
python3 tools/check_suite.py
```

Las [pruebas del código de ejecución](tests/test_rails.py) cubren aprobaciones ficticias, transacciones de archivos, calendarios, métricas y comprobantes simulados del navegador. No inician sesión ni suben o programan publicaciones reales. Los [escenarios de aceptación](tests/scenarios.md) cubren decisiones de conversación que una prueba local no puede demostrar por sí sola.

El [verificador del conjunto de skills](tools/check_suite.py) comprueba metadatos, enlaces locales, plantillas y recursos visuales. Después prueba la herramienta instalada en directorios limpios de Codex y Claude.

Los SVG y PNG en inglés y español se reconstruyen con `python3 tools/build_artwork.py`. La exportación PNG usa `rsvg-convert`, de librsvg. Es una dependencia de creación de los recursos, no de uso de las skills. La ayuda muestra la imagen fija correspondiente al idioma sin volver a renderizarla.

La identidad incluye el [logo](assets/logo.svg), el [símbolo transparente](assets/mark.svg), el [símbolo monocromo](assets/mark-mono.svg) y las versiones con nombre para fondos [claros](assets/wordmark.svg), [oscuros](assets/wordmark-dark.svg) y [transparentes](assets/wordmark-transparent.svg), con sus PNG correspondientes. El símbolo aprobado de comillas y vías aparece en todos los iconos y en ambos resúmenes. Las letras están convertidas en trazados en el [original vectorial](assets/brand-lettering.svg), por lo que el logo no depende de fuentes instaladas.

Las posibles ampliaciones son `sync`, para conciliar cambios externos; `campaign`, para series conectadas; y `repurpose`, para reutilizar material más extenso. No forman parte de esta versión de trece skills.

## Contribuciones y licencia

Para proponer un cambio de comportamiento, incluye un pedido de ejemplo ficticio o sin información sensible, el resultado esperado y las verificaciones relevantes. Indica las limitaciones, en especial si el entorno no tiene alguna herramienta necesaria.

Distribuido bajo la [Licencia MIT](LICENSE).
