<div align="center">

# TechRadar · 个人技术雷达

**每天读 5 条技术动态，看项目演示，选一个小实验。**

[English](README.en.md) · [快速开始](#快速开始) · [筛选规则](#这五条是怎么选的) · [处理流程](docs/guide.md#处理流程) · [逻辑 ER 图](#逻辑-er-图) · [MIT](LICENSE)

**使用指南 · Guides**

[简体中文](docs/guide.md) · [English](docs/guide.en.md) · [日本語](docs/guide.ja.md) · [한국어](docs/guide.ko.md) · [Español](docs/guide.es.md) · [Français](docs/guide.fr.md)

</div>

TechRadar 把官方博客、论文、GitHub 仓库和模型更新整理成一张本地网页。点开标题，能看到原文、入选理由，以及一个可以动手验证的建议。想找工具时，切到独立的「项目发现」看演示。

**Python 3.10+** · 标准库即可运行 · 无需 API 密钥 · 采集、排序和演示识别均不调用大模型

![TechRadar 桌面版，左侧按来源筛选，右侧展示每日精选、项目演示和按需分析入口](docs/preview.png)

<sub>界面预览使用公开条目和示例中文概述。默认显示来源标题和摘要，可选用本地模型生成中文概述。</sub>

## 快速开始

[下载 ZIP](https://github.com/Ryan-J-H-Improving/TechRadar/archive/refs/heads/main.zip) 并解压。Windows 用户可以双击 `refresh.cmd`。也可以在终端运行下面的命令。

```bash
git clone https://github.com/Ryan-J-H-Improving/TechRadar.git
cd TechRadar
python radar.py
```

用浏览器打开 **`daily/index.html`**。第一次运行需要联网。macOS 和 Linux 上如果命令名为 `python3`，请用它替代 `python`。

## 从一条消息到一个实验

| 你想做什么 | 在哪里操作 |
| --- | --- |
| 快速读完今天的更新 | **今日精选**最多 5 条。按 `/` 搜索，点标题看评分和「动手试试」。 |
| 先看工具能做什么 | **项目发现**另选最多 6 个 GitHub 项目，从作者的 README 里找动图、视频、配图和在线体验。 |
| 核实一个技术主张 | **进一步分析**默认复制带原文链接的提问。可接入自定义助手或 Windows 本机 Codex。 |
| 留下可复用的笔记 | **我的收藏**支持导出 Markdown。已读状态和收藏保存在当前浏览器。 |

例如，看到一个声称能改善检索效果的项目，可以先看作者演示，再准备三条你知道答案的查询。分别记录原方法和新方法的前三条返回结果，检查哪次检索真正找到了证据。

## 这五条是怎么选的

1. **采集** OpenAI、Google AI、Hugging Face Blog、GitHub Changelog、arXiv cs.AI、GitHub 仓库和 Hugging Face 模型。
2. **打分** 最近 30 天的内容按时效计分，今天 30 分，每过一天减 1 分。每命中一个不同的关注方向加 10 分。默认关注智能体、数据工程、模型评测。
3. **去重** 按标题或去掉查询参数的链接合并重复项。优先覆盖不同来源，每个来源最多 4 条。星数和点赞数不计入日报分数。

项目发现单独排序。同一仓库不会同时占据两个版块。优先展示能在页内预览、有动态演示或在线体验的项目，条件相同时再看星数。**演示由作者提供，入选分数衡量新鲜度与主题匹配度。** [查看来源范围、缓存和限制](docs/guide.md#数据范围与排序)

## 按自己的习惯使用

```bash
# 修改本次关注方向，保留 14 天的 Markdown 归档
python radar.py --topics 数据工程 部署推理 多模态 --keep 14

# 只更新项目发现，保留这期精选
python radar.py --discover-only

# 只重建页面，无需联网
python radar.py --render-only
```

- [本地概述与主题配置](docs/guide.md#自定义) · 可选 Ollama。日常刷新不会自动发起深度分析。
- [按需讲解](docs/guide.md#进一步分析) · 讲解语言跟随浏览器，可手动选择。本机 Codex 完成后自动打开对话，相同条目和语言复用已有分析。
- [归档与定时运行](docs/guide.md#数据保存与定时运行) · Windows 可设置上午刷新。也可通过 GitHub Actions 手动生成日报。

## 逻辑 ER 图

用原文网址把不同日期的条目、浏览器收藏和本机分析关联起来。一个网址可以有多种语言的讲解，每种语言复用一个已完成的对话。图中的实体对应 JSON 文件和浏览器存储，无需数据库。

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

[查看采集与筛选流程](docs/guide.md#处理流程) · [查看字段与文件的对应关系](docs/guide.md#逻辑-er-图)

## 贡献

欢迎提交带最小样例的 issue 或 PR，尤其是漏掉的演示、重复资讯和失效订阅源。运行 `python -m unittest -v` 可离线测试。请勿提交 `daily/`、`.interest/`、`local.json` 或密钥。

源码采用 [MIT 许可](LICENSE)。链接内容及演示素材的权利归各自作者所有。
