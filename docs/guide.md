# TechRadar 使用指南

[TechRadar](../README.md) / **简体中文** · [English](guide.en.md) · [日本語](guide.ja.md) · [한국어](guide.ko.md) · [Español](guide.es.md) · [Français](guide.fr.md)

[处理流程](#处理流程) · [逻辑 ER 图](#逻辑-er-图)

所有命令均在仓库根目录执行。

## 快速开始

Windows 解压后双击 refresh.cmd。脚本优先使用本机 Codex 自带的 Python，其次使用 PATH 中的 python。也可以在本目录使用 Python 3.10 或更新版本运行以下命令。

    python radar.py
    python -m unittest -v

打开 daily/index.html。首页每天最多显示 5 条。启用本地模型后，每条只生成一句中文概述。点击标题展开来源、阅读建议和分数构成，旧日报保留原有解读。可按来源和方向过滤，按 / 聚焦搜索，切换紧凑视图或深色模式。收藏可导出为 Markdown 放入 Obsidian。刷新后浏览器可能需要重新加载页面。

## 进一步分析

点击卡片上的“进一步分析”才发起单条讲解。右上角“讲解助手”可选择本机 Codex 自动讲解、Codex 桌面端预填、其他助手的 HTTPS 提问链接或仅复制提问。自定义网址用 {prompt} 代替完整提问，是否自动发送取决于目标网站。不要在网址里写密钥。选择仅保存在当前浏览器。未配置本机处理程序时，默认仅复制。

Windows 用户要使用自动讲解，请确保已安装并登录 Codex 桌面端，命令行可找到支持 exec --web-search live 的 codex.exe，并在应用目录执行以下命令。第二条命令只重建现有日报的 HTML，首次使用没有日报时先运行常规刷新。

    python interest.py --install
    python radar.py --render-only

**讲解语言**默认跟随浏览器的第一首选语言，随时可在“讲解助手”中指定。分析按钮、进度提示和提问模板支持简体中文、繁体中文、英语、日语、韩语、西班牙语、法语、德语和葡萄牙语。其他语言使用英语界面和模板，提问会指定用首选语言回答。每日概述仍为中文。翻译文件 `analysis_i18n.json` 需与 `interest.py` 放在同一目录。

**本机自动分析**在浏览器中打开本地 `daily/index.html` 后可用。

1. 点击“进一步分析”。首次使用可能需要允许浏览器打开 TechRadar。若取消或未收到启动确认，约 20 秒后可重试。
2. “正在分析”期间可以继续浏览、刷新或关闭页面。后台会拦截同一条目的重复请求。若分析失败或超过 15 分钟，可重试。
3. Codex 返回完成信号并退出后台进程后，自动打开对应对话。相同网址和语言可通过“查看分析”复用原对话。若自动打开失败，再点一次即可尝试打开已完成的对话。切换语言后首次分析会使用新额度。

安装在当前 Windows 用户下注册 `techradar-explain` 链接，链接只带随机编号与语言代码。本机程序核对编号后，通过标准输入将标题、原文链接和讲解要求交给只读的 Codex 会话，使用你的账号额度。旧收藏若没有本机编号，会回退为预填提问。其他助手的进度由对应应用管理。

请勿公开本机生成的 HTML、`daily/`、`.interest/`、`local.json` 或环境变量文件，它们可能包含个人配置、可触发分析的编号或聊天记录标识。卸载时在原目录运行 `python interest.py --uninstall` 并重新生成页面。更换安装目录前请先卸载关联。

## 项目发现

点击“项目发现”切换到独立画廊。程序从当次 GitHub 候选中排除已精选的仓库，每位作者最多取一个，最多检查 16 个仓库。优先展示可页内预览、有动态演示、可在线体验和素材形式丰富的项目，条件相同时优先星数多的仓库。每期最多展示 6 个。可按演示形式过滤、按星数或推送日期浏览。项目说明来自原仓库，点简介可展开。画廊独立保存在 latest.json 的 projects 字段中，不参与 rows 的精选、模型解读和进度。未获取到可用项目时可沿用上期画廊。

普通刷新同时更新两个版块。只想重选项目时，可在应用目录执行下列命令，保留原日报和归档，不运行模型。

    python radar.py --discover-only

每次更新在排名确定后读取入选 GitHub 仓库根目录的 README.md 和 Hugging Face 模型卡。使用 Python 标准库识别常见 Markdown 和 HTML 中的视频、动图、图片及在线体验链接，过滤徽章等装饰，每项最多保留 5 条。项目资料不参与评分。此步骤不调用大模型，也不下载或运行仓库代码。普通刷新会复用同一网址、项目日期不变且 6 小时内检查过的结果。部分文档读取失败时可回退到上一期同一项目的资料。

在卡片上点击“查看演示”或“查看配图”加载单项，进入“项目发现”加载画廊。浏览器将向对应媒体站点请求内容。受支持的媒体站点可在页内预览，其他 HTTPS 链接在新标签打开。配图可能是架构图或评测结果。自动识别可能遗漏非标准文档、外站动态页面或误收无关图片。外站链接可能失效，亦可通过原文核对。

仅补充当前日报的项目资料时，在应用目录执行以下命令。它跳过常规订阅源、排名和所有模型，强制重读项目文档，只更新 latest.json 与 index.html，保留日报原始时间和历史归档。所有项目文档都不可用时保留原文件。

    python radar.py --demos-only

## 处理流程

绿色分支产出今日精选，蓝色分支从同一批 GitHub 候选中筛选独立项目。只有点击「进一步分析」才会把所选条目交给讲解助手。默认模式只复制提问。

```mermaid
flowchart TD
    A["7 个来源并行采集"] --> B["按主题和时效评分、去重"]
    B -->|"无可用精选"| C["保留上期日报"]
    B --> D["最多 5 条精选"]
    A -->|"GitHub 候选"| E["排除精选，每位作者最多一个"]
    D --> E
    E --> F["扫描最多 16 份 README"]
    F --> G["最多 6 个有演示的项目"]
    D --> H["补充演示与可选中文概述"]
    H --> I["生成本地日报"]
    G --> I
    I -.->|"仅在点击后"| J["按需分析"]
    classDef picks fill:#def7f0,stroke:#0d8469,color:#093c34
    classDef shelf fill:#e2eeff,stroke:#527fbb,color:#153c6c
    classDef output fill:#103448,stroke:#103448,color:#ffffff
    class D,H picks
    class E,F,G shelf
    class I output
```

## 逻辑 ER 图

图中以一个浏览器和一套本机安装为范围。`PK` 标注逻辑标识，`FK` 标注关联字段。双竖线表示恰好一个，圆圈表示可选，分叉表示多个。条目和素材直接嵌入 JSON 数组，运行时无需数据库。

```mermaid
erDiagram
    EDITION["日报"] {
        date day
        string time
    }
    ENTRY["当期条目"] {
        string url FK
        string source
        string title
    }
    RESOURCE["资源"] {
        string url PK
    }
    MEDIA["演示素材"] {
        string kind
        string url
        boolean inline
    }
    READING["阅读状态"] {
        string url PK, FK
        object saved
        boolean read
    }
    LOCAL_KEY["本机编号"] {
        string key PK
        string url FK
    }
    CHAT["讲解会话"] {
        string key PK, FK
        string language PK
        string id
    }
    STATUS["最新状态"] {
        string key PK, FK
        string phase
        string language
        array ready
    }
    EDITION ||--|{ ENTRY : "包含"
    RESOURCE ||--o{ ENTRY : "出现为"
    ENTRY ||--o{ MEDIA : "附带"
    RESOURCE ||--o| READING : "可记录"
    RESOURCE ||--o| LOCAL_KEY : "可分配"
    LOCAL_KEY ||--o{ CHAT : "按语言关联"
    LOCAL_KEY ||--o| STATUS : "记录"
```

| 存储位置 | 内容与关联 |
| --- | --- |
| `daily/latest.json` | 每期的 `rows` 有 1–5 条精选，`projects` 有 0–6 个项目。每个条目的 `demos` 最多 5 项。`url` 对应原文，`demos[].url` 对应演示素材。 |
| `localStorage` · `techradar.v1` | `saved[url]` 保存收藏时的条目快照，`read[url]` 保存已读标记。两个状态互相独立，旧收藏可以跨期保留。 |
| `.interest/items.json` | 启用本机助手后，`key` 是随机编号，指向标题和原文网址。来自同一网址的条目复用该编号。 |
| `.interest/<key>.json` · `<key>.status.js` | `sessions[语言代码]` 的值是已完成的对话 ID。状态文件只记录阶段、当前语言、时间和已完成的语言列表。它不包含对话 ID 或正文。 |

例如，同一个项目昨天在画廊，今天入选日报。两期的条目可以不同，网址相同就能沿用收藏。已经完成的日语讲解可以重开，首次请求法语讲解则会新建对话。

## 维护

radar.py 负责采集、排序、概述调度和发布。demos.py 独立解析项目资料，local_ai.py 负责可选的本地中文概述，interest.py 负责按需讲解，旧版 evidence.py 不参与日常刷新。部署时一并携带上述模块和 page.html。执行 python -m unittest -v 运行离线回归测试。

## 自定义

    python radar.py --topics 智能体 数据工程 部署推理 --keep 30

可选主题为智能体、数据工程、模型评测、部署推理、多模态。默认前三项。要永久修改双击启动时的关注方向，编辑 radar.py 的 DEFAULT。日期按 UTC 计算。

如果存在 `local.json`，会优先使用其中配置的本地模型。未配置模型时，页面显示中文规则提示和来源摘要。需要自动中文翻译和解读时，先在本地运行 Ollama 并准备支持中文的模型，将下方 MODEL_NAME 改为已安装的模型名。

    python radar.py --model MODEL_NAME

Windows 启动脚本也能读取 TECHRADAR_MODEL 环境变量。缓存上一期相同链接、标题和摘要的解读，仅将未解读的标题和摘要分批发往本机 127.0.0.1:11434，模型输出可能出错。请使用本地模型，并核实原文。翻译失败自动回退，来源面板会提示。

## 数据范围与排序

- 官方资讯来自 OpenAI、Google AI、Hugging Face Blog 和 GitHub Changelog。论文来自 arXiv cs.AI 的 RSS，预印本未经本工具核实。
- GitHub 搜索 ai-agent 主题且超过 50 星、按更新排序的 30 个仓库。不是全站趋势榜，也不保证每个仓库有开源许可证。HF Models 取趋势接口前 30 个模型，日期为创建时间。
- RSS 每源最多读 80 条。过滤超过 30 天的记录，无日期按 30 天计。基础分为 30 减去天数，每匹配一个关注主题加 10。按标题或忽略查询参数的链接去重，每源最多 4 条，精选优先覆盖五个不同来源。例如，两天前的条目命中两个不同的关注方向，得分为 **28 + 20 = 48 分**。同一方向只加分一次。分数衡量时效与主题匹配度。
- 在「采集与筛选」查看每个来源的状态。有效 RSS 没有条目时显示“本期无更新”，请求或解析出错时显示“获取失败”。部分源不可用时可复用上期精选中该来源近三天的条目。若所有来源都没有可用结果，保留旧日报。若系统缺少可信证书，可尝试 python -m pip install certifi。不要关闭证书验证。

## 数据保存与定时运行

daily/index.html 和 latest.json 每次覆盖，daily/archive/ 内仅清理带生成标记且超过保留期的日期文件。--keep 0 表示永久保留。请把自己的笔记放在归档目录以外。收藏和已读记录只在浏览器本地存储。文件路径或浏览器改变时可能丢失，重要笔记请导出。

Windows 可用 PowerShell 执行 .\install-startup.ps1 注册 TechRadar-DailyEdge。按系统当地时间每天 08:00 运行，随夏令时调整。错过后可在上午登录或唤醒时补跑。脚本只在 08:00 至 11:59 自动刷新和打开 Edge，每天最多打开一次。中午以后不补弹。已注册后请保留项目路径。取消时在任务计划程序中禁用或删除该任务。手动双击 refresh.cmd 不受时段和次数限制。

仓库包含可选的 GitHub Actions 工作流。在 Actions 页面打开 Daily TechRadar，选择 Run workflow 手动生成无模型版，在 Actions 运行记录中下载保留 7 天的 TechRadar 产物。公开仓库的产物可能公开，请勿加入私人来源或私人内容。如需定时运行，可在自己的仓库中取消 `.github/workflows/daily.yml` 中 `schedule` 和 `cron` 两行的注释，示例时间为每天 21:15 UTC。工作流不会推送代码或发送邮件。

## 贡献

新增 RSS 源可修改 FEEDS，其他格式需扩展 parse。修改后运行单元测试，并用本地生成页验证筛选与导出。提交前排除 daily、个人资料和密钥。MIT 许可适用于源码，外部内容权利归原作者。
