# TechRadar 利用ガイド

[TechRadar](../README.md) / [简体中文](guide.md) · [English](guide.en.md) · **日本語** · [한국어](guide.ko.md) · [Español](guide.es.md) · [Français](guide.fr.md)

[処理の流れ](#処理の流れ) · [論理 ER 図](#論理-er-図)

TechRadar は 7 つの公開情報源を巡回し、ブラウザーで読める日報を作ります。毎日の厳選記事とデモ付きプロジェクトは、アカウント登録や API キー、常駐サーバーなしで利用できます。

## 最初の日報を作る

```bash
git clone https://github.com/Ryan-J-H-Improving/TechRadar.git
cd TechRadar
python radar.py
```

Python 3.10 以降を使い、リポジトリのルートで実行します。macOS や Linux では必要に応じて `python3` に読み替えてください。Windows では ZIP を展開して `refresh.cmd` をダブルクリックする方法もあります。Codex 付属の Python があれば優先し、なければ PATH 上の Python を使います。

初回はインターネット接続が必要です。**`daily/index.html`** をブラウザーで開きます。画面の基本表示は簡体字中国語です。中国語の要約を有効にするまでは、記事のタイトルと概要を原文で表示します。更新後はタブを再読み込みしてください。

| 画面の表示 | 操作 |
| --- | --- |
| 今日精选・今日の厳選記事 | タイトルを押すと原文の概要、点数の内訳、試せる課題が開きます。`/` で検索できます。 |
| 项目发现・プロジェクト | デモの種類で絞り込み、スター数や最終プッシュ日で並べ替えます。説明文を押すと全文が開きます。 |
| 我的收藏・ブックマーク | 「收藏」で保存し、「导出收藏」で Markdown に書き出します。 |
| 未读精选・未読記事 | 「标为已读」で既読にします。ギャラリーの閲覧は記事の進捗に含まれません。 |

## 記事の選び方

OpenAI、Google AI、Hugging Face Blog、GitHub Changelog、arXiv cs.AI の RSS から各最大 80 件を読みます。GitHub では `ai-agent` トピックでスターが 50 を超えるリポジトリを更新順に 30 件、Hugging Face ではトレンド上位 30 モデルを取得します。日付にはリポジトリの最終プッシュ日とモデルの作成日を使います。

当日の記事は 30 点で、1 日ごとに 1 点ずつ下がります。関心のあるテーマに一致するごとに 10 点を加算します。同じテーマは 1 回だけです。2 日前の記事が 2 テーマに一致すると **28 + 20 = 48 点** です。日付不明の鮮度点は 0 点で、30 日を超える記事は除きます。日付の比較は UTC 基準です。

タイトルまたはクエリを除いた URL で重複を統合します。異なる情報源を優先し、同じ情報源は最大 4 件です。スター数やデモは得点に影響しません。プレプリントや作者の主張は原文でご確認ください。

## デモとプロジェクト

選定後に README とモデルカードから動画、GIF、画像、体験ページを探します。ギャラリー用には厳選済みのリポジトリを除き、所有者ごとに 1 件、最大 16 件を確認します。ページ内表示、動画や GIF、オンライン体験、形式の豊富さを順に優先し、同条件ならスター数を使います。

解析には Python 標準ライブラリを使い、リポジトリのコードを実行しません。ギャラリーやプレビューを開くと外部の配信先に接続します。画像が構成図の場合やリンク切れの場合もあります。再利用する前に原文とライセンスを確認してください。

通常の更新では URL とプロジェクトの日付が同じなら、前回の解析結果を 6 時間再利用できます。取得に失敗した場合は前回の素材を使うことがあります。「采集与筛选」で取得数、再利用数、失敗数を確認できます。

| コマンド | 動作 |
| --- | --- |
| `python radar.py --render-only` | 既存の JSON からオフラインで HTML のみを再生成します。 |
| `python radar.py --demos-only` | 日報のアーカイブを保ったまま、現在の項目のデモを再取得します。 |
| `python radar.py --discover-only` | 厳選記事を保ったまま、GitHub プロジェクトを選び直します。 |

## テーマと中国語要約

```bash
python radar.py --topics 智能体 数据工程 部署推理 --keep 30
```

下表の最初の 3 項目が初期設定です。コマンドには中国語の値をそのまま指定してください。毎回の設定を変えるには `radar.py` の `DEFAULT` を編集します。

| 指定値 | テーマ |
| --- | --- |
| `智能体` | エージェント |
| `数据工程` | データエンジニアリング |
| `模型评测` | モデル評価 |
| `部署推理` | デプロイと推論 |
| `多模态` | マルチモーダル |

```bash
python radar.py --model MODEL_NAME
```

中国語の一文要約を使う場合はローカルで Ollama を起動し、`MODEL_NAME` をインストール済みの中国語対応モデル名に置き換えます。Windows の起動スクリプトは `TECHRADAR_MODEL` も参照します。要約が必要なタイトルと概要だけを `127.0.0.1:11434` に送ります。内容が変わらなければ前回の要約を再利用できます。Ollama が失敗すると原文表示に戻ります。`local.json` がある場合はその設定が優先されます。

## 選んだ記事を詳しく読む

**分析アシスタント**で連携先と言語を選びます。初期値はブラウザーの最優先言語です。分析用の表示と質問文は 9 言語に対応します。それ以外は英語の操作画面を使い、希望言語での回答を依頼します。この設定は個別分析に適用されます。

**詳しく分析**は初期設定では質問文をコピーします。Codex への下書き入力や、`{prompt}` を含む信頼できる HTTPS の URL も指定できます。連携先にはタイトル、原文 URL、質問文が渡ります。URL に秘密鍵を入れないでください。自動送信の有無は連携先によります。

### Windows で自動分析を使う

Codex デスクトップにログインし、PATH 上の `codex.exe` が `exec --web-search live` に対応することを確認します。最初の日報を作った後に実行します。

```powershell
python interest.py --install
python radar.py --render-only
```

ローカルの HTML を開き、ブラウザーで `techradar-explain` の起動を許可します。読み取り専用の分析でも Codex の利用枠を消費します。起動しない場合は約 20 秒後に再試行できます。**分析中**は同じ項目を重複実行できません。ページを閉じても処理は続き、分析が完了して CLI が終了すると会話が開きます。失敗時や 15 分のタイムアウト後は再試行できます。自動で開かない場合は**分析を見る**を押してください。

移動前に元のフォルダーで `python interest.py --uninstall` を実行し、HTML を再生成します。`analysis_i18n.json` と `interest.py` は同じフォルダーに置きます。

## 処理の流れ

緑は今日の厳選記事、青は同じ GitHub 候補から選ぶ別枠のギャラリーです。「詳しく分析」を押した項目だけが対象になります。初期設定では質問文をコピーします。

```mermaid
flowchart TD
    A["7 つの情報源から並行取得"] --> B["採点して重複を除く"]
    B -->|"候補なし"| C["前回の日報を維持"]
    B --> D["厳選記事は最大 5 件"]
    A -->|"GitHub の候補"| E["厳選分を除き所有者ごとに 1 件"]
    D --> E
    E --> F["README を最大 16 件解析"]
    F --> G["デモ付きプロジェクトは最大 6 件"]
    D --> H["デモと任意の中国語要約を追加"]
    H --> I["ローカルで日報を生成"]
    G --> I
    I -.->|"クリック時のみ"| J["選んだ項目を分析"]
    classDef picks fill:#def7f0,stroke:#0d8469,color:#093c34
    classDef shelf fill:#e2eeff,stroke:#527fbb,color:#153c6c
    classDef output fill:#103448,stroke:#103448,color:#ffffff
    class D,H picks
    class E,F,G shelf
    class I output
```

## 論理 ER 図

ブラウザー 1 つとローカル環境 1 つを想定しています。`PK` は論理上の識別子、`FK` は参照先を示す項目です。二重線はちょうど 1 件、丸は省略可、三つ又は複数件を表します。掲載項目とデモ素材は JSON 配列に格納され、データベースは不要です。

```mermaid
erDiagram
    EDITION["日報"] {
        date day
        string time
    }
    ENTRY["掲載項目"] {
        string url FK
        string source
        string title
    }
    RESOURCE["リソース"] {
        string url PK
    }
    MEDIA["デモ素材"] {
        string kind
        string url
        boolean inline
    }
    READING["閲覧状態"] {
        string url PK, FK
        object saved
        boolean read
    }
    LOCAL_KEY["ローカル ID"] {
        string key PK
        string url FK
    }
    CHAT["会話"] {
        string key PK, FK
        string language PK
        string id
    }
    STATUS["最新の状態"] {
        string key PK, FK
        string phase
        string language
        array ready
    }
    EDITION ||--|{ ENTRY : "掲載する"
    RESOURCE ||--o{ ENTRY : "登場する"
    ENTRY ||--o{ MEDIA : "添付する"
    RESOURCE ||--o| READING : "記録する"
    RESOURCE ||--o| LOCAL_KEY : "割り当てる"
    LOCAL_KEY ||--o{ CHAT : "言語別に保存"
    LOCAL_KEY ||--o| STATUS : "通知する"
```

| 保存先 | データの対応関係 |
| --- | --- |
| `daily/latest.json` | 各日報の `rows` は厳選記事 1〜5 件、`projects` はプロジェクト 0〜6 件です。各項目の `demos` は最大 5 件。`url` は原文、`demos[].url` は素材のリンクです。 |
| `localStorage` · `techradar.v1` | `saved[url]` は保存時の内容、`read[url]` は既読状態です。両者は独立しており、日報が更新されても残ります。 |
| `.interest/items.json` | ローカル連携を有効にすると、ランダムな `key` がタイトルと原文の URL に対応します。同じ URL では同じキーを使います。 |
| `.interest/<key>.json` · `<key>.status.js` | `sessions[言語コード]` に完了済みの会話 ID を保存します。状態ファイルには処理段階、言語、時刻、完了した言語の一覧だけが入り、会話 ID や本文は含まれません。 |

昨日ギャラリーにあったプロジェクトが今日の厳選記事に移っても、URL が同じならブックマークは残ります。日本語の分析は再表示でき、フランス語で初めて依頼すると別の会話が作成されます。

## 保存と定期実行

- 通常更新では `daily/index.html` と `daily/latest.json` を置き換え、日付別の Markdown を `daily/archive/` に保存します。標準の保存期間は 30 日です。`--keep 0` なら期限はありません。ブラウザーや保存先を変える前にブックマークを書き出してください。
- PowerShell で `.\install-startup.ps1` を実行すると `TechRadar-DailyEdge` が現地時間の朝 8 時に登録されます。起動できなかった場合は正午前までに補完し、Edge は朝 1 回だけ開きます。停止するにはタスク スケジューラで無効にします。
- GitHub の **Actions → Daily TechRadar → Run workflow** でモデルなしの日報を作れます。成果物の保存期間は 7 日です。定期実行は初期状態で無効です。自分のリポジトリで `.github/workflows/daily.yml` の定期実行用の 2 行を有効にすると毎日 21:15 UTC に動きます。
- 「采集与筛选」で「本期无更新」は配信 0 件、「获取失败」は取得または解析の失敗です。一部の情報源が使えない場合、前回の厳選記事のうち過去 3 日以内のものを補います。すべて取得できない場合は前の日報を残します。
- `daily/`、`.interest/`、`local.json`、認証情報は公開しないでください。生成した HTML には分析を起動できる識別子が含まれる場合があります。公開ワークフローの成果物にも注意してください。オフラインテストは `python -m unittest -v` で実行します。
