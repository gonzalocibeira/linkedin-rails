[English](README.md) · [Español](README.es.md) · [Licencia MIT](LICENSE)

<img src="assets/wordmark.png" width="396" height="162" alt="LinkedIn Rails">

# LinkedIn Rails

Trece skills para crear y gestionar publicaciones de LinkedIn a partir de tu experiencia y con tu propia voz. Un archivo de contexto conecta tu perfil, las ideas, el calendario, los borradores, la investigación y las métricas. Tú apruebas qué se guarda, qué está listo y qué se programa.

![Cómo funciona LinkedIn Rails](skills/li-rails-help/assets/rails-map-es.png)

Imágenes de resumen: [Español](skills/li-rails-help/assets/rails-map-es.png) · [English](skills/li-rails-help/assets/rails-map.png). La ayuda muestra el idioma solicitado o el de la conversación. Los nombres de las skills son iguales en ambos idiomas.

## Skills

| Skill | Qué hace |
| --- | --- |
| [`li-rails-start`](skills/li-rails-start/SKILL.md) | Crea tu espacio de trabajo a partir de un perfil de LinkedIn o CV, métricas, contexto opcional y una exportación de contexto de otro agente. |
| [`li-rails-help`](skills/li-rails-help/SKILL.md) | Explica las skills y muestra el mapa fijo del flujo de trabajo. |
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

## Desarrollo y verificación

```sh
python3 -m unittest discover -s tests -v
python3 tools/check_suite.py
```

Las pruebas cubren aprobaciones ficticias, transacciones de archivos, calendarios, métricas y comprobantes simulados del navegador. No inician sesión ni suben o programan publicaciones reales. Los [escenarios de aceptación](tests/scenarios.md) cubren decisiones de conversación que una prueba local no puede demostrar por sí sola.

Los SVG y PNG en inglés y español se reconstruyen con `python3 tools/build_artwork.py`. La exportación PNG usa `rsvg-convert`, de librsvg. Es una dependencia de creación de los recursos, no de uso de las skills. La ayuda muestra la imagen fija correspondiente al idioma sin volver a renderizarla.

La identidad incluye el [logo](assets/logo.svg), el [símbolo transparente](assets/mark.svg), el [símbolo monocromo](assets/mark-mono.svg) y las versiones con nombre para fondos [claros](assets/wordmark.svg), [oscuros](assets/wordmark-dark.svg) y [transparentes](assets/wordmark-transparent.svg), con sus PNG correspondientes. El símbolo aprobado de comillas y vías aparece en todos los iconos y en ambos resúmenes. Las letras están convertidas en trazados en el [original vectorial](assets/brand-lettering.svg), por lo que el logo no depende de fuentes instaladas.

Las posibles ampliaciones son `sync`, para conciliar cambios externos; `campaign`, para series conectadas; y `repurpose`, para reutilizar material más extenso. No forman parte de esta versión de trece skills.

## Contribuciones y licencia

Para proponer un cambio de comportamiento, incluye un pedido de ejemplo ficticio o sin información sensible, el resultado esperado y las verificaciones relevantes. Indica las limitaciones, en especial si el entorno no tiene alguna herramienta necesaria.

Distribuido bajo la [Licencia MIT](LICENSE).
