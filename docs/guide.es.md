# Guía de TechRadar

[TechRadar](../README.md) / [简体中文](guide.md) · [English](guide.en.md) · [日本語](guide.ja.md) · [한국어](guide.ko.md) · **Español** · [Français](guide.fr.md)

[Flujo de procesamiento](#flujo-de-procesamiento) · [Diagrama ER lógico](#diagrama-er-lógico)

TechRadar reúne novedades de siete fuentes públicas en una página local. Puedes leer los destacados y explorar las demostraciones sin crear una cuenta, instalar un servidor ni obtener una clave de API.

## Primera ejecución

```bash
git clone https://github.com/Ryan-J-H-Improving/TechRadar.git
cd TechRadar
python radar.py
```

Necesitas Python 3.10 o posterior. Ejecuta los comandos desde la raíz del repositorio. En macOS o Linux puedes usar `python3`. En Windows también puedes extraer el ZIP y abrir `refresh.cmd` con un doble clic. El script busca primero la versión de Python incluida con Codex y después la del PATH.

La primera descarga requiere conexión a Internet. Abre **`daily/index.html`** en el navegador y recarga la pestaña después de cada actualización. El panel está en chino simplificado. Los títulos y extractos conservan el idioma original salvo que actives los resúmenes en chino.

| Menú | Qué puedes hacer |
| --- | --- |
| 今日精选 · Destacados | Pulsa un título para ver el extracto, el desglose de la puntuación y un ejercicio. Usa `/` para buscar. |
| 项目发现 · Proyectos | Filtra por tipo de demostración u ordena por estrellas o por el último envío de código. Pulsa la descripción para ampliarla. |
| 我的收藏 · Favoritos | Guarda con 收藏 y exporta tus notas en Markdown con 导出收藏. |
| 未读精选 · Pendientes | Usa 标为已读 para marcar un elemento como leído. La galería no afecta al progreso diario. |

## Cómo se eligen los destacados

Se leen hasta 80 entradas de cada canal RSS de OpenAI, Google AI, Hugging Face Blog, GitHub Changelog y arXiv cs.AI. GitHub aporta los 30 repositorios actualizados más recientemente con la etiqueta `ai-agent` y más de 50 estrellas. Hugging Face aporta 30 modelos en tendencia. Para calcular la antigüedad se usa la fecha del último envío de código o la fecha de creación del modelo.

Un artículo de hoy recibe 30 puntos. Pierde uno por día y gana 10 por cada tema de interés distinto que coincida. Un artículo de hace dos días que coincide con dos temas obtiene **28 + 20 = 48 puntos**. Sin fecha recibe cero puntos de actualidad. Se excluyen las entradas de más de 30 días. Las fechas se comparan en UTC.

Se eliminan duplicados por título o URL sin parámetros de consulta. La selección da prioridad a la diversidad de fuentes y admite un máximo de cuatro elementos por fuente. Las estrellas y los vídeos no suman puntos. Comprueba las afirmaciones de los autores y los resultados preliminares en la fuente original.

## Galería de proyectos

Tras elegir los destacados, TechRadar busca vídeos, GIF, imágenes y enlaces interactivos en los README y las fichas de modelos. Para la galería descarta los repositorios destacados y examina hasta 16 más, uno por propietario. Prioriza las vistas previas integradas, el contenido en movimiento, las pruebas en línea y la variedad de formatos. Las estrellas deshacen los empates.

El análisis de los documentos usa la biblioteca estándar de Python y no ejecuta código de los repositorios. Abrir la galería o una vista previa puede conectar el navegador con servidores externos. Algunas imágenes son diagramas y algunos enlaces caducan. Consulta el original y la licencia antes de reutilizar el material.

Si coinciden la URL y la fecha del proyecto, la actualización normal puede reutilizar el resultado durante seis horas. Si una petición falla, se pueden mostrar los medios anteriores. En 采集与筛选 puedes consultar cuántos documentos se examinaron, se reutilizaron o fallaron.

| Comando | Efecto |
| --- | --- |
| `python radar.py --render-only` | Reconstruye el HTML sin conexión a partir del JSON existente. |
| `python radar.py --demos-only` | Vuelve a leer la documentación de los proyectos sin cambiar el archivo histórico. |
| `python radar.py --discover-only` | Busca otros proyectos de GitHub sin cambiar los destacados. |

## Temas y resúmenes

```bash
python radar.py --topics 智能体 数据工程 部署推理 --keep 30
```

Los tres primeros temas de la tabla vienen seleccionados de forma predeterminada. Conserva los nombres chinos al escribir los comandos. Para cambiar la selección habitual, edita `DEFAULT` en `radar.py`.

| Valor para el comando | Tema |
| --- | --- |
| `智能体` | Agentes |
| `数据工程` | Ingeniería de datos |
| `模型评测` | Evaluación de modelos |
| `部署推理` | Despliegue e inferencia |
| `多模态` | Sistemas multimodales |

```bash
python radar.py --model MODEL_NAME
```

Para obtener resúmenes de una frase en chino, inicia Ollama en tu equipo y sustituye `MODEL_NAME` por un modelo instalado que admita chino. Los scripts de Windows también leen `TECHRADAR_MODEL`. Solo se envían a `127.0.0.1:11434` los títulos y extractos pendientes. Si el contenido no ha cambiado, se puede reutilizar el resumen anterior. Si Ollama falla, se conserva el texto original. Si existe `local.json`, su configuración tiene prioridad.

## Análisis de un elemento

En **Asistente de análisis** puedes elegir proveedor e idioma. Se toma primero el idioma preferido del navegador. Los controles y las preguntas de análisis tienen nueve traducciones. Para los demás idiomas se usa una plantilla en inglés que pide responder en el idioma preferido. Esta opción solo afecta al análisis bajo demanda.

**Analizar** copia la pregunta de forma predeterminada. También puedes preparar un borrador en Codex o indicar una URL HTTPS de confianza que incluya `{prompt}`. El servicio recibe el título, el enlace y las instrucciones. No pongas credenciales en la URL. El envío automático depende del proveedor.

### Modo automático en Windows

Inicia sesión en la aplicación de escritorio de Codex y comprueba que `codex.exe` esté en el PATH y admita `exec --web-search live`. Después de generar la primera edición, ejecuta estos comandos.

```powershell
python interest.py --install
python radar.py --render-only
```

Abre el HTML local y permite que el navegador inicie `techradar-explain`. La sesión de solo lectura consume cuota de Codex. Si no se inicia, vuelve a intentarlo al cabo de unos 20 segundos. Mientras aparece **Analizando**, se bloquean las solicitudes repetidas para ese elemento. Puedes cerrar la página. La conversación se abre al terminar el análisis y salir el proceso de línea de comandos. Si falla o se agotan los 15 minutos, puedes reintentar. Si la conversación no se abre, pulsa **Ver análisis**.

Antes de mover la instalación, ejecuta `python interest.py --uninstall` en el directorio anterior y vuelve a generar el HTML. Mantén `analysis_i18n.json` junto a `interest.py`.

## Flujo de procesamiento

El verde marca los destacados. El azul muestra la galería, que usa los mismos candidatos de GitHub. Solo se prepara una solicitud al pulsar **Analizar** en una tarjeta. Por defecto se copia la pregunta.

```mermaid
flowchart TD
    A["Consultar 7 fuentes en paralelo"] --> B["Puntuar y eliminar duplicados"]
    B -->|"Sin resultados válidos"| C["Conservar la edición anterior"]
    B --> D["Hasta 5 destacados"]
    A -->|"Candidatos de GitHub"| E["Excluir destacados, uno por propietario"]
    D --> E
    E --> F["Examinar hasta 16 README"]
    F --> G["Hasta 6 proyectos con demos"]
    D --> H["Añadir demos y resúmenes opcionales en chino"]
    H --> I["Generar la edición local"]
    G --> I
    I -.->|"Solo al pulsar"| J["Analizar un elemento"]
    classDef picks fill:#def7f0,stroke:#0d8469,color:#093c34
    classDef shelf fill:#e2eeff,stroke:#527fbb,color:#153c6c
    classDef output fill:#103448,stroke:#103448,color:#ffffff
    class D,H picks
    class E,F,G shelf
    class I output
```

## Diagrama ER lógico

El diagrama representa un navegador y una instalación. `PK` identifica un registro lógico y `FK` indica una referencia. La doble barra significa exactamente uno, el círculo indica que es opcional y la bifurcación permite varios. Las entradas y los medios se guardan en listas JSON. No hace falta una base de datos.

```mermaid
erDiagram
    EDITION["Edición"] {
        date day
        string time
    }
    ENTRY["Entrada"] {
        string url FK
        string source
        string title
    }
    RESOURCE["Recurso"] {
        string url PK
    }
    MEDIA["Multimedia"] {
        string kind
        string url
        boolean inline
    }
    READING["Estado de lectura"] {
        string url PK, FK
        object saved
        boolean read
    }
    LOCAL_KEY["Clave local"] {
        string key PK
        string url FK
    }
    CHAT["Conversación"] {
        string key PK, FK
        string language PK
        string id
    }
    STATUS["Último estado"] {
        string key PK, FK
        string phase
        string language
        array ready
    }
    EDITION ||--|{ ENTRY : "contiene"
    RESOURCE ||--o{ ENTRY : "aparece como"
    ENTRY ||--o{ MEDIA : "incluye"
    RESOURCE ||--o| READING : "registra"
    RESOURCE ||--o| LOCAL_KEY : "puede recibir"
    LOCAL_KEY ||--o{ CHAT : "agrupa por idioma"
    LOCAL_KEY ||--o| STATUS : "indica"
```

| Ubicación | Datos y relaciones |
| --- | --- |
| `daily/latest.json` | Cada edición contiene entre 1 y 5 destacados en `rows` y entre 0 y 6 proyectos en `projects`. Cada entrada admite hasta 5 elementos en `demos`. `url` apunta al original y `demos[].url` al recurso multimedia. |
| `localStorage` · `techradar.v1` | `saved[url]` conserva una copia del favorito. `read[url]` guarda la marca de lectura por separado. Ambos pueden sobrevivir a la edición. |
| `.interest/items.json` | Con el asistente local, una clave aleatoria `key` apunta al título y a la URL original. Las entradas con la misma URL comparten la clave. |
| `.interest/<key>.json` · `<key>.status.js` | `sessions[idioma]` guarda el ID de la conversación terminada. El archivo de estado contiene la fase, el idioma, la hora y los idiomas disponibles. No incluye ni el ID ni el texto del chat. |

Si un proyecto pasa de la galería de ayer a los destacados de hoy, el favorito se conserva por URL. Puedes volver a abrir el análisis en japonés y pedir otro en francés en una conversación independiente.

## Archivos, programación y diagnóstico

- Cada actualización completa sustituye `daily/index.html` y `daily/latest.json` y crea una nota Markdown con fecha en `daily/archive/`. Las notas se conservan 30 días por defecto. Usa `--keep 0` para conservarlas todas. Exporta los favoritos antes de cambiar de navegador o carpeta.
- En PowerShell, `.\install-startup.ps1` registra la tarea `TechRadar-DailyEdge` a las 08:00, hora local. Si el equipo estaba apagado, puede recuperarse la ejecución antes del mediodía. Edge se abre como máximo una vez por la mañana. Para detenerla, desactiva la tarea en el Programador de tareas.
- En GitHub, **Actions → Daily TechRadar → Run workflow** genera una edición sin modelo disponible durante siete días. La programación está desactivada. Para ejecutarla cada día a las 21:15 UTC, descomenta las dos líneas de programación de `.github/workflows/daily.yml` en tu repositorio.
- En 采集与筛选, 本期无更新 indica que el canal es válido pero está vacío. 获取失败 indica un fallo de descarga o lectura. Si falla alguna fuente, se pueden recuperar destacados de hasta tres días de antigüedad. Si ninguna ofrece datos útiles, se conserva la última edición.
- Mantén en privado `daily/`, `.interest/`, `local.json` y tus credenciales. El HTML generado puede contener identificadores que inician análisis locales. Los archivos de un flujo público pueden ser visibles para terceros. Para probar sin conexión, ejecuta `python -m unittest -v`.
