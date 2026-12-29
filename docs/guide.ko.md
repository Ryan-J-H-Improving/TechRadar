# TechRadar 사용 설명서

[TechRadar](../README.md) / [简体中文](guide.md) · [English](guide.en.md) · [日本語](guide.ja.md) · **한국어** · [Español](guide.es.md) · [Français](guide.fr.md)

[처리 흐름](#처리-흐름) · [논리 ER 다이어그램](#논리-er-다이어그램)

TechRadar는 공개 정보원 7곳에서 기술 소식을 모아 로컬 웹페이지를 만듭니다. 가입이나 API 키, 별도 서버 없이 오늘의 추천과 프로젝트 데모를 볼 수 있습니다.

## 첫 번째 일보 만들기

```bash
git clone https://github.com/Ryan-J-H-Improving/TechRadar.git
cd TechRadar
python radar.py
```

Python 3.10 이상이 필요합니다. 저장소 최상위 폴더에서 명령을 실행하세요. macOS나 Linux에서 필요하면 `python3`를 쓰세요. Windows에서는 ZIP을 푼 뒤 `refresh.cmd`를 더블 클릭해도 됩니다. 스크립트는 Codex에 포함된 Python을 먼저 찾고, 없으면 PATH에 등록된 Python을 사용합니다.

처음에는 인터넷 연결이 필요합니다. 브라우저에서 **`daily/index.html`** 을 여세요. 기본 화면은 중국어 간체입니다. 중국어 요약을 켜기 전에는 원문의 제목과 설명이 그대로 표시됩니다. 새 일보를 만든 뒤에는 탭을 새로 고치세요.

| 화면 메뉴 | 사용 방법 |
| --- | --- |
| 今日精选 · 오늘의 추천 | 제목을 누르면 원문 요약, 점수 내역과 직접 해 볼 과제가 나옵니다. `/` 로 검색하세요. |
| 项目发现 · 프로젝트 탐색 | 데모 유형으로 필터링하거나 별 개수와 최근 푸시 날짜로 정렬합니다. 설명을 누르면 전문이 펼쳐집니다. |
| 我的收藏 · 북마크 | 收藏으로 저장하고 导出收藏으로 Markdown 파일을 내보냅니다. |
| 未读精选 · 읽지 않은 추천 | 标为已读를 눌러 읽음으로 표시합니다. 프로젝트 탐색은 읽기 진도에 포함되지 않습니다. |

## 추천을 고르는 기준

OpenAI, Google AI, Hugging Face Blog, GitHub Changelog, arXiv cs.AI의 RSS에서 각각 최대 80건을 가져옵니다. GitHub에서는 `ai-agent` 주제에 별이 50개를 초과하는 저장소 중 최근 업데이트된 30개를, Hugging Face에서는 인기 모델 30개를 조회합니다. 저장소는 마지막 푸시 날짜, 모델은 생성 날짜를 기준으로 계산합니다.

오늘 올라온 글은 30점에서 시작합니다. 하루마다 1점을 빼고 일치하는 관심 주제마다 한 번씩 10점을 더합니다. 이틀 전 글이 두 주제에 해당하면 **28 + 20 = 48점** 입니다. 날짜가 없으면 최신성 점수는 0점이며 30일이 지난 항목은 제외합니다. 날짜 비교에는 UTC를 씁니다.

제목이나 쿼리 문자열을 제외한 URL이 같으면 중복을 제거합니다. 출처가 다양하도록 먼저 고르고 한 출처에서 최대 4건만 싣습니다. 별 개수와 데모는 추천 점수에 영향을 주지 않습니다. 사전 공개 논문과 제작자의 주장은 원문에서 확인하세요.

## 프로젝트와 데모

추천을 고른 뒤 저장소 루트의 README와 모델 카드에서 동영상, GIF, 이미지, 체험 링크를 찾습니다. 갤러리에서는 이미 추천한 저장소를 제외하고 소유자당 1개씩 최대 16개를 살펴봅니다. 페이지 안에서 볼 수 있는 자료, 동영상이나 GIF, 온라인 체험, 자료 유형의 다양성을 순서대로 고려합니다. 조건이 같을 때 별 개수를 비교합니다.

파서는 Python 표준 라이브러리로 동작하며 저장소 코드를 실행하지 않습니다. 갤러리와 미리보기를 열면 브라우저가 외부 미디어 서버에 접속할 수 있습니다. 이미지가 구조도일 수도 있고 링크가 만료될 수도 있습니다. 재사용 전 원문과 라이선스를 확인하세요.

일반 갱신에서는 URL과 프로젝트 날짜가 같으면 이전 스캔 결과를 6시간 동안 재사용할 수 있습니다. 요청에 실패하면 이전 자료를 대신 표시할 수 있습니다. 采集与筛选에서 확인한 문서 수와 재사용 및 실패 건수를 볼 수 있습니다.

| 명령어 | 동작 |
| --- | --- |
| `python radar.py --render-only` | 기존 JSON으로 HTML만 오프라인에서 다시 만듭니다. |
| `python radar.py --demos-only` | 보관 파일을 유지하고 이번 호의 데모를 다시 확인합니다. |
| `python radar.py --discover-only` | 오늘의 추천은 유지하고 GitHub 프로젝트를 다시 고릅니다. |

## 관심 주제와 요약

```bash
python radar.py --topics 智能体 数据工程 部署推理 --keep 30
```

기본값은 아래 표의 처음 세 항목입니다. 명령줄에는 중국어 값을 그대로 넣으세요. 기본값을 바꾸려면 `radar.py`의 `DEFAULT`를 수정하세요.

| 명령줄 값 | 관심 주제 |
| --- | --- |
| `智能体` | 에이전트 |
| `数据工程` | 데이터 엔지니어링 |
| `模型评测` | 모델 평가 |
| `部署推理` | 배포 및 추론 |
| `多模态` | 멀티모달 |

```bash
python radar.py --model MODEL_NAME
```

한 문장짜리 중국어 요약을 쓰려면 로컬 Ollama를 시작하고 `MODEL_NAME`을 설치한 중국어 지원 모델명으로 바꾸세요. Windows 시작 스크립트는 `TECHRADAR_MODEL` 환경 변수도 읽습니다. 새 요약이 필요한 제목과 설명만 `127.0.0.1:11434`로 보냅니다. 내용이 같으면 이전 요약을 재사용할 수 있습니다. Ollama가 실패하면 원문을 유지합니다. 별도 `local.json`이 있으면 그 설정이 우선합니다.

## 항목별 추가 분석

**분석 도우미**에서 서비스와 언어를 선택합니다. 기본값은 브라우저의 최우선 언어입니다. 분석 메뉴와 질문 양식은 9개 언어를 지원합니다. 그 밖의 언어는 영어 메뉴를 사용하고 선호 언어로 답변을 요청합니다. 이 설정은 개별 분석에 적용됩니다.

**추가 분석**은 기본적으로 질문을 복사합니다. Codex에 질문을 미리 채우거나 `{prompt}`를 넣은 신뢰할 수 있는 HTTPS 주소를 지정해도 됩니다. 상대 서비스에 제목, 원문 링크와 질문이 전달됩니다. URL에 비밀 키를 넣지 마세요. 자동 전송 여부는 대상 서비스에 달려 있습니다.

### Windows 자동 분석

Codex 데스크톱에 로그인하고 PATH의 `codex.exe`가 `exec --web-search live`를 지원하는지 확인합니다. 첫 일보를 만든 뒤 다음 명령을 실행하세요.

```powershell
python interest.py --install
python radar.py --render-only
```

로컬 HTML 파일을 열고 브라우저에서 `techradar-explain` 실행을 허용하세요. 읽기 전용 세션도 Codex 사용량에 포함됩니다. 실행되지 않으면 약 20초 뒤에 다시 시도하세요. **분석 중**에는 같은 항목의 중복 요청이 차단됩니다. 페이지를 닫아도 처리는 계속됩니다. 분석이 끝나고 CLI가 종료되면 대화가 열립니다. 실패하거나 15분 제한을 넘으면 다시 시도할 수 있습니다. 대화창이 자동으로 열리지 않으면 **분석 보기**를 누르세요.

폴더를 옮기기 전 원래 위치에서 `python interest.py --uninstall`을 실행하고 HTML을 다시 만드세요. `analysis_i18n.json`은 `interest.py`와 같은 위치에 두세요.

## 처리 흐름

초록색은 오늘의 추천, 파란색은 같은 GitHub 후보에서 따로 고르는 프로젝트입니다. **추가 분석**을 누른 항목만 요청 대상으로 삼습니다. 기본 동작은 질문 복사입니다.

```mermaid
flowchart TD
    A["정보원 7곳에서 병렬 수집"] --> B["점수 계산 및 중복 제거"]
    B -->|"후보 없음"| C["이전 일보 유지"]
    B --> D["오늘의 추천 최대 5건"]
    A -->|"GitHub 후보"| E["추천 제외 후 소유자당 1개"]
    D --> E
    E --> F["README 최대 16개 분석"]
    F --> G["데모가 있는 프로젝트 최대 6개"]
    D --> H["데모와 선택적 중국어 요약 추가"]
    H --> I["로컬 일보 생성"]
    G --> I
    I -.->|"클릭할 때만"| J["선택한 항목 분석"]
    classDef picks fill:#def7f0,stroke:#0d8469,color:#093c34
    classDef shelf fill:#e2eeff,stroke:#527fbb,color:#153c6c
    classDef output fill:#103448,stroke:#103448,color:#ffffff
    class D,H picks
    class E,F,G shelf
    class I output
```

## 논리 ER 다이어그램

브라우저 한 개와 로컬 설치 한 개를 기준으로 그렸습니다. `PK`는 논리 식별자, `FK`는 참조 필드입니다. 두 줄은 정확히 하나, 원은 생략 가능, 갈래는 여러 개를 뜻합니다. 항목과 데모는 JSON 배열에 들어가므로 데이터베이스가 필요 없습니다.

```mermaid
erDiagram
    EDITION["일보"] {
        date day
        string time
    }
    ENTRY["수록 항목"] {
        string url FK
        string source
        string title
    }
    RESOURCE["원문"] {
        string url PK
    }
    MEDIA["데모 자료"] {
        string kind
        string url
        boolean inline
    }
    READING["읽기 상태"] {
        string url PK, FK
        object saved
        boolean read
    }
    LOCAL_KEY["로컬 키"] {
        string key PK
        string url FK
    }
    CHAT["대화"] {
        string key PK, FK
        string language PK
        string id
    }
    STATUS["최근 상태"] {
        string key PK, FK
        string phase
        string language
        array ready
    }
    EDITION ||--|{ ENTRY : "수록"
    RESOURCE ||--o{ ENTRY : "항목으로 등장"
    ENTRY ||--o{ MEDIA : "첨부"
    RESOURCE ||--o| READING : "기록"
    RESOURCE ||--o| LOCAL_KEY : "키 발급"
    LOCAL_KEY ||--o{ CHAT : "언어별 연결"
    LOCAL_KEY ||--o| STATUS : "상태 표시"
```

| 저장 위치 | 데이터 연결 방식 |
| --- | --- |
| `daily/latest.json` | 한 호의 `rows`에는 추천 1~5건, `projects`에는 프로젝트 0~6개가 들어갑니다. 항목별 `demos`는 최대 5개입니다. `url`은 원문을, `demos[].url`은 데모 자료를 가리킵니다. |
| `localStorage` · `techradar.v1` | `saved[url]`에는 저장 당시 내용이, `read[url]`에는 읽음 표시가 저장됩니다. 두 상태는 독립적이며 다음 호에도 유지됩니다. |
| `.interest/items.json` | 로컬 도우미를 설치하면 임의의 `key`가 제목과 원문 URL을 가리킵니다. URL이 같으면 키를 재사용합니다. |
| `.interest/<key>.json` · `<key>.status.js` | `sessions[언어 코드]`에 완료된 대화 ID를 저장합니다. 상태 파일에는 단계, 언어, 시각, 완료된 언어 목록만 기록하며 대화 ID와 본문은 담지 않습니다. |

어제 갤러리에 있던 프로젝트가 오늘 추천에 등장해도 URL이 같으면 북마크가 유지됩니다. 일본어 분석은 다시 열 수 있고 처음으로 프랑스어 분석을 요청하면 별도의 대화가 생깁니다.

## 저장, 예약 실행과 문제 해결

- 전체 갱신 시 `daily/index.html`과 `daily/latest.json`을 교체하고 `daily/archive/`에 날짜별 Markdown을 저장합니다. 기본 보관 기간은 30일이며 `--keep 0`이면 계속 보관합니다. 브라우저나 파일 위치를 바꾸기 전에 북마크를 내보내세요.
- PowerShell에서 `.\install-startup.ps1`을 실행하면 `TechRadar-DailyEdge`가 현지 시각 오전 8시로 등록됩니다. 놓친 실행은 정오 전에 보충할 수 있고 Edge는 오전에 최대 한 번 열립니다. 중지하려면 작업 스케줄러에서 비활성화하세요.
- GitHub의 **Actions → Daily TechRadar → Run workflow**에서 모델 없이 만든 결과물을 7일간 내려받을 수 있습니다. 예약 실행은 기본적으로 꺼져 있습니다. 본인 저장소의 `.github/workflows/daily.yml`에서 예약 관련 두 줄의 주석을 풀면 매일 UTC 21:15에 실행됩니다.
- 采集与筛选에서 本期无更新은 새 항목이 없는 정상 피드, 获取失败는 요청 또는 파싱 오류를 뜻합니다. 일부 출처에 문제가 있으면 지난 추천 중 3일 이내의 항목을 활용합니다. 어느 출처에서도 쓸 수 있는 결과가 없으면 기존 일보를 유지합니다.
- `daily/`, `.interest/`, `local.json`과 인증 정보는 공개하지 마세요. 생성된 HTML에는 로컬 분석을 실행할 수 있는 식별자가 포함될 수 있습니다. 공개 워크플로 결과물도 다른 사용자가 볼 수 있습니다. 오프라인 테스트는 `python -m unittest -v`로 실행합니다.
