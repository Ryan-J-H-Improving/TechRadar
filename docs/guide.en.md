# TechRadar user guide

[TechRadar](../README.en.md) / [简体中文](guide.md) · **English** · [日本語](guide.ja.md) · [한국어](guide.ko.md) · [Español](guide.es.md) · [Français](guide.fr.md)

[Processing flow](#processing-flow) · [Logical ER diagram](#logical-er-diagram)

TechRadar builds a local reading list from seven public sources. Start with the five daily picks or go straight to the project gallery. You can use both without signing in, setting up a server or supplying an API key.

## First run

```bash
git clone https://github.com/Ryan-J-H-Improving/TechRadar.git
cd TechRadar
python radar.py
```

Use Python 3.10 or later and run commands in the repository root. On macOS or Linux, use `python3` if necessary. On Windows, you can also extract the ZIP and double-click `refresh.cmd`. It looks for the Python bundled with Codex first, then falls back to the one on your PATH.

Open **`daily/index.html`** in a browser. The dashboard labels are in Simplified Chinese. Source text stays in its original language unless you enable Chinese summaries. Reload the tab after refreshing the digest.

| Control | What to try |
| --- | --- |
| 今日精选 · Daily picks | Open a title for the source excerpt, score breakdown and a suggested experiment. Press `/` to search. |
| 项目发现 · Projects | Filter by media type or sort by stars or last push. Click the description to expand it. |
| 我的收藏 · Bookmarks | Save a card, then use 导出收藏 to export Markdown for your notes. |
| 未读精选 · Unread | Mark a pick as read with 标为已读. Gallery projects do not count toward daily progress. |

## Ranking and coverage

The RSS feeds cover OpenAI, Google AI, Hugging Face Blog, GitHub Changelog and arXiv cs.AI, with up to 80 entries each. GitHub supplies 30 recently updated repositories tagged `ai-agent` with more than 50 stars. Hugging Face supplies 30 trending models. Repository age uses the last push, while model age uses the creation date.

A new item earns 30 points. It loses one point per day and gains 10 per distinct matching topic you follow. For example, a two-day-old item matching two topics earns **28 + 20 = 48**. Unknown dates get zero freshness points. Entries older than 30 days are excluded. Dates are compared in UTC.

The ranker deduplicates by title or URL without query parameters, favors distinct sources and caps each source at four picks. Stars and demo quality do not affect this score. Check the original, especially for preprints and author-reported results.

## Gallery and media

After selection, TechRadar scans root README files and model cards for GIFs, videos, images and live demos. For the gallery it excludes selected repositories and checks at most 16 further repositories, one per owner. It favors inline previews, motion, live demos and format variety, with stars breaking ties.

The parser uses the Python standard library and never runs project code. Opening the gallery or a preview can send requests to external media hosts. A picture may show an architecture diagram rather than the software in use. If a preview fails, follow the source link and check the license before reuse.

A normal refresh can reuse the previous media scan for six hours when both URL and project date match. Failed requests can fall back to earlier media. **采集与筛选** shows how many documents were checked, reused or unavailable.

| Command | Effect |
| --- | --- |
| `python radar.py --render-only` | Rebuild only the HTML from the existing JSON, offline. |
| `python radar.py --demos-only` | Rescan project media for this edition without changing the archive. |
| `python radar.py --discover-only` | Find new GitHub projects and keep the current daily picks. |

## Topics and summaries

```bash
python radar.py --topics 智能体 数据工程 部署推理 --keep 30
```

The first three topics below are the defaults. Keep the Chinese names on the command line. To change the defaults for future launches, edit `DEFAULT` in `radar.py`.

| CLI value | Topic |
| --- | --- |
| `智能体` | Agents |
| `数据工程` | Data engineering |
| `模型评测` | Model evaluation |
| `部署推理` | Deployment and inference |
| `多模态` | Multimodal systems |

```bash
python radar.py --model MODEL_NAME
```

To enable one-sentence Chinese summaries, start Ollama locally and replace `MODEL_NAME` with an installed model that supports Chinese. Windows launchers also read `TECHRADAR_MODEL`. Only titles and excerpts needing a summary go to `127.0.0.1:11434`. Unchanged entries can reuse an earlier summary. If Ollama fails, check 采集与筛选 and read the source text. A separate `local.json` configuration takes precedence over Ollama.

## Analyze one item

Open **Analysis assistant** to choose a provider and language. The browser’s first language is the default. The analysis controls and prompts have nine translations. Other languages use English controls and a prompt requesting a reply in the preferred language. This setting applies to on-demand analysis.

**Analyze** copies a prompt by default. Alternatively, prefill a Codex chat or set a trusted HTTPS template containing `{prompt}`. The destination receives the title, URL and instructions. Keep secrets out of URLs. Whether a message is sent automatically depends on the provider.

### Automatic mode on Windows

Install and sign in to Codex Desktop. Make sure `codex.exe` is on PATH and supports `exec --web-search live`. After the first refresh, run the following commands.

```powershell
python interest.py --install
python radar.py --render-only
```

Open the local HTML file and approve the browser prompt for `techradar-explain`. A read-only Codex session uses account quota. If the handler does not start, retry after about 20 seconds. While **Analyzing** is visible, duplicate runs for that item are blocked. You can leave the page. The chat opens after completion and CLI exit. A failed run or a 15-minute timeout can be retried. **View analysis** reopens the saved chat if the automatic handoff fails.

Before moving the installation, run `python interest.py --uninstall` in the old directory and rebuild the HTML. Keep `analysis_i18n.json` next to `interest.py`.

## Processing flow

Green shows the daily picks. Blue shows the separate gallery drawn from the same GitHub candidates. Only a click on **Analyze** prepares a request for the selected item. By default, the page copies the prompt.

```mermaid
flowchart TD
    A["Fetch 7 sources in parallel"] --> B["Score and deduplicate"]
    B -->|"No usable picks"| C["Keep the previous edition"]
    B --> D["Up to 5 picks"]
    A -->|"GitHub candidates"| E["Exclude picks, one repo per owner"]
    D --> E
    E --> F["Scan up to 16 READMEs"]
    F --> G["Up to 6 projects with demos"]
    D --> H["Attach media and optional Chinese summaries"]
    H --> I["Build the local digest"]
    G --> I
    I -.->|"On click only"| J["Analyze one item"]
    classDef picks fill:#def7f0,stroke:#0d8469,color:#093c34
    classDef shelf fill:#e2eeff,stroke:#527fbb,color:#153c6c
    classDef output fill:#103448,stroke:#103448,color:#ffffff
    class D,H picks
    class E,F,G shelf
    class I output
```

## Logical ER diagram

The diagram covers one browser and one installation. `PK` marks a logical identifier and `FK` a reference. Double bars mean exactly one, a circle means optional and a fork means many. Entries and media are nested JSON arrays. No database is required.

```mermaid
erDiagram
    EDITION["Edition"] {
        date day
        string time
    }
    ENTRY["Entry"] {
        string url FK
        string source
        string title
    }
    RESOURCE["Resource"] {
        string url PK
    }
    MEDIA["Media"] {
        string kind
        string url
        boolean inline
    }
    READING["Reading state"] {
        string url PK, FK
        object saved
        boolean read
    }
    LOCAL_KEY["Local key"] {
        string key PK
        string url FK
    }
    CHAT["Chat"] {
        string key PK, FK
        string language PK
        string id
    }
    STATUS["Latest status"] {
        string key PK, FK
        string phase
        string language
        array ready
    }
    EDITION ||--|{ ENTRY : "contains"
    RESOURCE ||--o{ ENTRY : "appears as"
    ENTRY ||--o{ MEDIA : "has"
    RESOURCE ||--o| READING : "tracks"
    RESOURCE ||--o| LOCAL_KEY : "may receive"
    LOCAL_KEY ||--o{ CHAT : "indexes by language"
    LOCAL_KEY ||--o| STATUS : "reports"
```

| Storage | Data and links |
| --- | --- |
| `daily/latest.json` | Each edition has 1–5 picks in `rows` and 0–6 projects in `projects`. An entry has up to five `demos`. Its `url` points to the source, while `demos[].url` points to media or a demo. |
| `localStorage` · `techradar.v1` | `saved[url]` holds a snapshot of the bookmark. `read[url]` tracks reading independently. Both can outlive the edition. |
| `.interest/items.json` | When the local assistant is installed, a random `key` points to a title and source URL. Entries with the same URL reuse the key. |
| `.interest/<key>.json` · `<key>.status.js` | `sessions[language]` stores the completed chat ID. The status file contains the phase, language, timestamp and list of completed languages. It carries no chat IDs or text. |

A project might appear in the gallery yesterday and in today’s picks. Its bookmark follows the URL. You can reopen a completed Japanese analysis or request a separate conversation in French.

## Files, scheduling and troubleshooting

- A full refresh replaces `daily/index.html` and `daily/latest.json` and writes dated Markdown under `daily/archive/`. The default retention period is 30 days. Use `--keep 0` to keep all generated notes. Export bookmarks before switching browsers or file locations.
- In PowerShell, `.\install-startup.ps1` registers `TechRadar-DailyEdge` for 08:00 local time. A missed run can catch up before noon. Edge opens at most once each morning. Disable the task in Task Scheduler to stop it.
- On GitHub, **Actions → Daily TechRadar → Run workflow** builds a model-free artifact retained for seven days. Scheduling is off by default. In your own copy, uncomment both schedule lines in `.github/workflows/daily.yml` for 21:15 UTC.
- In 采集与筛选, 本期无更新 means a valid empty feed and 获取失败 indicates a fetch or parsing error. With partial outages, picks up to three days old may fill gaps. If no source returns usable results, the previous edition stays in place.
- Keep `daily/`, `.interest/`, `local.json` and secrets private. Generated HTML can include identifiers that start local analysis. Public workflow artifacts may be visible to others. Run `python -m unittest -v` for offline tests.
