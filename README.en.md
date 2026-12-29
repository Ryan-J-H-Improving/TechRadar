<div align="center">

# TechRadar

**Five tech picks a day, a gallery of GitHub demos, and one small experiment to try.**

[简体中文](README.md) · [Quick start](#quick-start) · [How it works](#how-it-works) · [MIT](LICENSE)

</div>

TechRadar turns engineering announcements, papers, new models and GitHub activity into a local HTML page. Open a card to see the original source, why it was picked and what to try next.

**Python 3.10+** · Standard library · No API key required · No language model needed for collection, ranking or demo discovery

![TechRadar with a source filter, a daily reading list, project demos and on-demand analysis](docs/preview.png)

<sub>The dashboard is in Simplified Chinese. The preview shows sample Chinese summaries. By default, titles and excerpts stay in their source language.</sub>

## Quick start

```bash
git clone https://github.com/Ryan-J-H-Improving/TechRadar.git
cd TechRadar
python radar.py
```

Open **`daily/index.html`** in your browser. Use `python3` if needed. On Windows you can also [download the ZIP](https://github.com/Ryan-J-H-Improving/TechRadar/archive/refs/heads/main.zip), extract it and double-click `refresh.cmd`. Refreshing the feed requires internet access.

| In the dashboard | What you can do |
| --- | --- |
| 今日精选 · Daily picks | Read up to five items, inspect the score and try a small exercise. Press `/` to search. |
| 项目发现 · Project gallery | Browse up to six additional GitHub projects. Preview images, GIFs and videos, or open a hosted demo. |
| 进一步分析 · Analyze | Copy a research prompt, send it to a custom assistant or use the optional Windows Codex integration. |
| 我的收藏 · Bookmarks | Export saved items to Markdown. Bookmarks and read status stay in your browser. |

## How it works

TechRadar reads OpenAI, Google AI, Hugging Face Blog, GitHub Changelog, arXiv cs.AI, GitHub repository search and Hugging Face model trends. Each item earns up to 30 points for freshness and 10 points per distinct topic match. Titles and canonicalized links are deduplicated. The daily list prioritizes source diversity, with at most four picks per source.

The gallery searches GitHub's recently updated `ai-agent` repositories with more than 50 stars. It excludes daily picks and scans up to 16 READMEs, one per owner. Previewable media, motion, live demos and format variety take priority over star count. The reader never runs repository code. Viewing previews can contact third-party media hosts.

```bash
python radar.py --discover-only    # Refresh the project gallery
python radar.py --demos-only       # Rescan media for the current edition
python radar.py --render-only      # Rebuild HTML from the existing JSON
python -m unittest -v              # Run offline tests
```

## Optional analysis

Analysis is opt-in. Under **讲解助手** you can choose a provider and override the browser's preferred language. The analysis interface and prompts include nine translations. For other languages, the English prompt requests an answer in your preferred language.

On Windows, install and sign in to Codex Desktop first. If `codex.exe` is on PATH and supports live web search, run these commands after generating the first digest.

```powershell
python interest.py --install
python radar.py --render-only
```

This registers the per-user `techradar-explain` protocol. Starting an analysis sends the selected title, link and instructions to Codex and uses your account quota. The page shows progress until the CLI exits and the chat opens. Repeat requests reuse completed chats by URL and language. Run `python interest.py --uninstall` before moving the installation.

Keep `daily/`, `.interest/`, `local.json` and credentials private. See the [Chinese guide](docs/guide.md) for Ollama summaries, scheduling, data retention and source limits.

## License

[MIT](LICENSE) for the source code. Linked content and media belong to their respective owners.
