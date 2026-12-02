# FreeToken-Bots v1.1

[中文](README.md) · [English](README.en.md) · **日本語** · [한국어](README.ko.md) · [Português](README.pt-BR.md)

**無料モデルのレーダー + 利用枠の管理 + 費用ゼロのルーティング**。OpenRouter と OpenCode Zen に対応しています。

2 つのプラットフォームの無料モデルは、公式に認められている使い方が異なります。FreeToken-Bots はそれぞれのルールに沿って接続します：

| 提供元 | 公式のルール | FreeToken-Bots での使い方 |
|---|---|---|
| **OpenRouter** の無料モデル（`:free`） | 自分の API key を使えば、どのクライアントからでも呼び出せる | ローカルの OpenAI 互換**ルーター**：どの Agent からでも接続でき、利用枠切れ・レート制限・障害のときは無料モデルの間だけで自動的に切り替えます。**有料モデルに切り替わることは決してありません** |
| **OpenCode Zen** の無料モデル（`*-free`、`big-pickle`） | 公式ドキュメント：「Free-tier chat models require OpenCode; use paid models or Go from other clients.」OpenCode クライアントの中でしか使えず、key は不要 | **OpenCode** をインストールしてそのまま使います。ほかの Agent は `ftb delegate "タスク"` で**タスク全体**を OpenCode に任せます |

さらに毎日 2 つのプラットフォームをスキャンし、新しく無料になったモデル、無料でなくなったモデル、期間限定の無料、匿名モデルを記録して日次レポートを作ります。

- Python 標準ライブラリだけで動きます。Python ≥ 3.9、`pip install` は不要
- 有料のモデルカタログや監視サービスには依存しません。データはすべて 2 つのプラットフォームの公式公開 API から取得します
- 既定では `127.0.0.1` だけで待ち受け、Agent の設定は書き換えません（あなたが明示的に確認した場合を除く）
- OpenCode クライアントになりすましません。Zen の無料モデルを API に包んでほかの Agent に使わせることもしません

> この Skill 自体の指示書（`SKILL.md`）は中国語で書かれています。Claude にはどの言語で話しかけても、その内容に沿って動きます。

---

## 目次

- [5 分で始める](#5-分で始める)
- [3 つの使い方](#3-つの使い方)
- [コマンド一覧](#コマンド一覧)
- [各 Agent への接続](#各-agent-への接続)
- [ftb delegate：どの Agent からでも Zen の無料モデルを使う](#ftb-delegateどの-agent-からでも-zen-の無料モデルを使う)
- [無料枠：実測したもの、ドキュメントにあるもの、不明なもの](#無料枠実測したものドキュメントにあるもの不明なもの)
- [安全設計：なぜお金がかからないのか](#安全設計なぜお金がかからないのか)
- [日次レポートと定期スキャン](#日次レポートと定期スキャン)
- [設定](#設定)
- [既知の制限](#既知の制限)
- [テスト](#テスト)

---

## 5 分で始める

```bash
# 1. コードを取得（必要なのはこのフォルダーだけ）
git clone https://github.com/limin112/min-skill.git
cd min-skill/skills/FreeToken-Bots
ln -s "$PWD/bin/ftb" ~/.local/bin/ftb      # 任意：ftb を PATH に置く。置かない場合は python3 scripts/ftb.py

# 2. 初回セットアップ：OpenRouter の key を設定 + OpenCode をインストール（どちらも先に確認します）
ftb setup

# 3. スキャンして確認
ftb scan
ftb models                                 # どれがルーター経由で使え、どれが OpenCode の中だけか
ftb doctor

# 4a. OpenRouter の無料モデル：ルーターを起動すれば、どの Agent からでも接続できる
ftb serve                                  # http://127.0.0.1:8787/v1、モデルには auto を指定
ftb run codex -- exec "このリポジトリを説明して"     # サーバーを立てずに、直接 ftb run でも可

# 4b. Zen の無料モデル：OpenCode の中で使う、またはほかの Agent から OpenCode に委任する
opencode                                   # /models で opencode/*-free を選ぶ
ftb delegate "README にインストール手順の節を追加して" --dir ~/my-repo
```

### 初回セットアップ：`ftb setup`

1. **OpenRouter API key**：ブラウザーで https://openrouter.ai/settings/keys を開くかどうかを尋ね、そのあと key を貼り付けます（画面には表示されません）。`~/.freetoken-bots/keys.env`（パーミッション 600）に保存し、`GET /api/v1/key` で一度だけ無料で検証します。
2. **OpenCode**：入っていなければ、インストールするかどうかを尋ねます（npm があれば `npm install -g opencode-ai`、なければ公式スクリプト `curl -fsSL https://opencode.ai/install | bash`）。**Zen の無料モデルは、OpenCode の中では key が一切要りません。**

- `ftb` のコマンドを初めて実行すると、`ftb setup` の実行を促されます。skill として使う場合も、初回インストール時に Agent が尋ねます。
- 環境変数 `OPENROUTER_API_KEY` は `keys.env` より優先されます。すでに export 済みなら `ftb setup --from-env` で保存できます。`keys.env` に保存しておくと cron / launchd からも読めるのが利点です。
- OpenRouter の key を設定しない場合：その無料モデルは引き続きスキャンされレポートにも載りますが、ルーティングには参加しません。

> OpenCode の API key（https://opencode.ai/console/account → Personal API Keys）について：これは**有料**の Console モデルと OpenCode Go のためのものです。無料モデルはほかのクライアントから呼び出せないと公式に明記されているので、FreeToken-Bots はこの key を必要とせず、使うこともありません。

## 3 つの使い方

```
             ┌──────────────── OpenRouter の無料モデル（key が必要）
 任意の Agent ─┤ ftb ルーター（auto、無料モデルの間で自動切り替え）
             │
 OpenCode ───┼──────────────── OpenCode Zen の無料モデル（OpenCode に内蔵、key 不要）
             └── ftb ルーター経由で OpenRouter の無料モデルも使える（ftb opencode setup）

 Pi / Codex / Hermes / Grokbot / Claude Code ...
   └─ shell: ftb delegate "タスク" ──> OpenCode が Zen の無料モデルでタスク全体をこなし、結果を返す
```

1. **任意の Agent → ルーター → OpenRouter の無料モデル**：Agent 自身の対話ループを無料モデルで回します。
2. **OpenCode を直接使う**：Zen の無料モデルがそのまま使えます。`ftb opencode setup` のあとは、OpenCode の中で `freetoken/auto`（OpenRouter の無料モデル）も選べます。
3. **ほかの Agent から OpenCode に委任する**：`ftb delegate` はまとまったタスクを 1 つ OpenCode に渡します。OpenCode は指定されたディレクトリで自分のツールを使って作業し、結果を出力します。メインの Agent はタスクの切り分けと結果の確認を担当します。

## コマンド一覧

| コマンド | 役割 |
|---|---|
| `ftb setup [--from-env] [--no-browser]` | 初回セットアップ：OpenRouter の key + OpenCode のインストール |
| `ftb scan [--provider openrouter\|opencode]` | カタログを取得し、変化を記録し、当日のレポートを作る |
| `ftb models [--tools] [--provider p] [--all] [--json]` | 無料モデルの一覧：ツール呼び出し、コンテキスト、終了日、ルーター経由で使えるか / OpenCode の中だけか |
| `ftb report [--hours 24] [--json]` | 変化のレポート |
| `ftb quota [--no-live] [--json]` | 各プラットフォームの利用枠の状態。項目ごとにデータの出どころを明記 |
| `ftb probe --model <key> [--tools]` / `ftb probe --all [--limit N]` | OpenRouter の無料モデルを実際に試しに呼び出す |
| `ftb route [--tools] [--model m]` | 切り替え順だけを表示し、リクエストは送らない |
| `ftb serve [--host h] [--port p]` | ルーターを起動 |
| `ftb status` | ルーターの稼働状況、各プラットフォームが使えるか、クールダウン中のモデル |
| `ftb opencode status\|install\|setup [--yes]` | OpenCode のインストール状況と、クライアントで使える Zen の無料モデル。`setup` = インストール + OpenRouter の無料モデルを OpenCode に追加 |
| `ftb delegate "タスク" [--dir d] [--model m] [--json]` | タスク全体を OpenCode に渡し、無料モデルで完了させる |
| `ftb agents` | Agent の対応表 |
| `ftb agent <id> [--apply [--dry-run] [--target f] [--force]]` | 指定した Agent の接続設定を表示。`--apply` でその JSON 設定にマージ |
| `ftb run <agent\|コマンド> -- <引数>` | 設定ファイルを変えずに、Agent をルーター経由で実行 |
| `ftb schedule [--time 08:00] [--install cron\|launchd]` | 毎日のスキャンの定期実行 |
| `ftb init` | `~/.freetoken-bots/config.json` を生成 |

### ルーターのエンドポイント

| エンドポイント | 説明 |
|---|---|
| `GET /v1/models` | `auto` + 現在呼び出せるすべての OpenRouter 無料モデル（ID は `openrouter/xxx:free` の形） |
| `POST /v1/chat/completions` | OpenAI Chat Completions。ストリーミング、ツール呼び出し、画像入力に対応 |
| `POST /v1/responses` | OpenAI Responses API（Codex CLI が使用）。内部で Chat Completions に変換 |
| `GET /ftb/status` | 各プラットフォームの可用性、クールダウン中のモデル、今日の使用量 |
| `GET /health` | ヘルスチェック |
| `POST /v1/messages` | 501 を返します。Anthropic Messages は未実装です |

モデル名には次のものを指定できます：
- `auto`：いちばん合う無料モデルを自動で選ぶ
- 具体的な key（例：`openrouter/google/gemma-4-31b-it:free`）：それを優先して使い、使えないときは既定でほかの無料モデルに切り替えます（`routing.pinned_fallback: false` で無効にできます）
- Agent が既定で送ってくる名前（Codex は既定で `gpt-5` を送ります）：知らない名前は `auto` として扱い、候補はすべて無料モデルです
- 既知の**有料**モデル：400 を返します。Zen の無料モデル（`opencode/...`）：400 を返し、「OpenCode の中でしか使えない」と説明します

各レスポンスには、`x-ftb-model`（実際に使ったモデル）と `x-ftb-attempts`（試行回数）のレスポンスヘッダーが付きます。

## 各 Agent への接続

| Agent | ルーター（OpenRouter 無料） | プロトコル | Zen の無料モデル |
|---|---|---|---|
| **OpenCode** | ✅ 実測（1.19.6） | Chat Completions | ✅ ネイティブ、実測 |
| **Pi** | ✅ 実測（1.6.0） | Chat Completions | `ftb delegate` 経由 |
| **Codex CLI** | ✅ 実測（0.163.0） | Responses API | `ftb delegate` 経由 |
| 任意の OpenAI 互換クライアント / SDK | ✅ 実測（curl、Python） | Chat Completions | — |
| shell を実行できる任意の Agent（Grokbot、Muse、Dot、Hermes、Claude Code…） | カスタムの OpenAI エンドポイントに対応しているか次第 | — | ✅ `ftb delegate`、実測（OpenCode 1.19.6 + 本物の Zen `beam-free`） |
| Aider | 📄 公式ドキュメントに沿って設定、このマシンでは未実行 | Chat Completions | `ftb delegate` 経由 |
| Cline / Roo Code | 📄 公式ドキュメントに沿って設定、このマシンでは未実行 | Chat Completions | `ftb delegate` 経由 |
| Hermes Agent | 📄 公式ドキュメントに沿って設定、このマシンでは未実行 | Chat Completions | `ftb delegate` 経由 |
| Gemini CLI | ❌ Gemini API しか受け付けないため未実装 | — | `ftb delegate` 経由 |
| Claude Code | ❌ Anthropic Messages のアダプターが必要。当面は対応しません | — | `ftb delegate` 経由 |

ルーターの「実測」とは、`tests/integration_agents.py` でその Agent の本物のバイナリを動かすことを指します。偽のモデルが Agent に自分の shell ツールで `echo FTB_TOOL_OK` を実行させ、Agent が実行して結果を送り返し、ツール呼び出しのループ全体が通って初めて合格です。Agent はそれぞれ隔離した HOME で動かすので、実際の設定を読み書きすることはありません。

先に `ftb serve` を実行します（または `ftb run` を使います）。ルーターは既定では key を要求しないので、Agent 側には任意の値（たとえば `ftb-local`）を入れれば足ります。`FTB_ROUTER_KEY` を設定した場合は、ルーターがそれを検証します。

### OpenCode

```bash
ftb opencode setup                 # 未インストールなら入れる。OpenRouter の key があれば provider "freetoken" を opencode.json に追加（先に確認、先にバックアップ）
opencode                           # /models：opencode/*-free（Zen 無料）または freetoken/auto（OpenRouter 無料、ftb serve が必要）
ftb run opencode -- run "このリポジトリを説明して"   # どのファイルも書き換えない方法（OPENCODE_CONFIG_CONTENT で注入）
```

例：[examples/opencode.json](examples/opencode.json)。

### Pi

```bash
ftb agent pi --apply --dry-run     # 先に何が書かれるかを見る
ftb agent pi --apply               # ~/.pi/agent/models.json にマージ（自動バックアップ、追加するのは freetoken の 1 項目だけ）
pi --provider freetoken --model auto
```

生成される provider は `api: "openai-completions"` を使い、すべてのモデルの `cost` は 0 です。例：[examples/pi-models.json](examples/pi-models.json)。

### Codex CLI

Codex は 0.16x 以降 `wire_api = "responses"` しか受け付けません（`chat` はそのままエラーになります）。そのためルーターには Responses ↔ Chat Completions の変換が組み込まれています。テキスト、画像、関数ツール、custom（自由形式）ツール、ツール呼び出しの結果、ストリーミング出力、使用量はすべて変換されます。`web_search` などのホスト型ツールとツールの名前空間は捨てられます。

```bash
ftb run codex -- exec "このディレクトリのファイルを一覧にして"   # 設定ファイルは変えない
```

設定ファイルに書く場合（Codex 0.16x の profile は単独の `<名前>.config.toml` に置く必要があり、`config.toml` の `[profiles.x]` に書くと拒否されます）：

```toml
# ~/.codex/config.toml に追記
[model_providers.freetoken]
name = "FreeToken-Bots"
base_url = "http://127.0.0.1:8787/v1"
wire_api = "responses"
env_key = "FTB_ROUTER_KEY"
```

```toml
# ~/.codex/free.config.toml
model_provider = "freetoken"
model = "auto"
model_context_window = 128000
```

```bash
export FTB_ROUTER_KEY=ftb-local
codex --profile free
```

### Aider / Cline / Roo Code / Hermes Agent / そのほか

```bash
ftb run aider      # = aider --model openai/auto --openai-api-base http://127.0.0.1:8787/v1 --openai-api-key ftb-local
```

- Cline / Roo Code：設定 → API Provider で **OpenAI Compatible** を選び、Base URL `http://127.0.0.1:8787/v1`、API Key `ftb-local`、Model ID `auto`。
- Hermes Agent：`hermes model` でカスタムの OpenAI 互換エンドポイントを選び、同じアドレスとモデル `auto` を入れます（設定の書式はこのマシンでは未検証です）。
- そのほか：`export OPENAI_BASE_URL=http://127.0.0.1:8787/v1 OPENAI_API_KEY=ftb-local` として、モデルに `auto` を指定します。または `ftb run <コマンド>`。例：[examples/curl.sh](examples/curl.sh)、[examples/openai_sdk.py](examples/openai_sdk.py)。

**Agent を追加するには**：[freetoken_bots/agents.py](freetoken_bots/agents.py) の `AGENTS` に 1 件足すだけです。ルーターにもコアのロジックにも手を入れる必要はありません。

## ftb delegate：どの Agent からでも Zen の無料モデルを使う

```bash
ftb delegate "tests/test_api.py の失敗しているテストを直して" --dir ~/my-repo
ftb delegate "docs/ ディレクトリを要約して" --dir ~/my-repo --json      # {ok, model, output, attempts} を出力。Agent が解析しやすい
ftb delegate "..." --model opencode/big-pickle            # モデルを指定（最新カタログにある無料モデルに限る）
```

- OpenCode が `--dir` の中で自分のツール（ファイルの読み書き、コマンド実行）を使ってタスク全体をこなし、最終的な回答を stdout に出力します。
- 既定のモデル選択：最新の Zen カタログにある無料モデル ∩ このマシンの OpenCode クライアントが提供するモデル。ツール呼び出しに対応するものを優先します。失敗（利用枠切れ、レート制限、サーバーエラー）したら次の無料モデルに替えます。OpenRouter の key を設定してあれば、最後に `freetoken/auto` も試します。
- **作業を始めたあとで失敗した場合は、モデルを替えてやり直すことはしません**（すでにファイルを書き換えている可能性があるため）。そのまま失敗を返し、どうするかはメインの Agent に委ねます。
- 無料モデルだけを受け付けます。`--model` で有料モデルを指定すると拒否されます。
- まとまった仕事を丸ごと渡す（「この機能を実装して」「このバグを直して」）のに向いていて、1 文ずつモデルを呼ぶ用途には向きません。
- Grokbot / Hermes / Claude Code などで使うには：そのルールやプロンプトに「トークンを節約したいサブタスクは、shell で `ftb delegate "<タスク>" --dir <リポジトリ> --json` を実行する」と書きます。

なぜ Zen の無料モデルを API にして、ほかの Agent から直接呼べるようにしないのか：無料モデルは OpenCode の中でしか使えないと公式に明記されているからです。`ftb delegate` では OpenCode 自身が作業するので、ルールに沿っています。OpenCode をモデルのプロキシにしたり、OpenCode クライアントになりすましたりするのはプラットフォームの制限を回避する行為なので、ここではやりません。

## 無料枠：実測したもの、ドキュメントにあるもの、不明なもの

`ftb quota` は項目ごとに出どころを明記します：

| データ | OpenRouter | OpenCode Zen |
|---|---|---|
| リアルタイムの利用枠（API） | `GET /api/v1/key`：limit、usage、limit_remaining、is_free_tier など | 利用枠の API は**ありません** |
| レート制限 / 枯渇（レスポンスから学習） | 429 `free-models-per-day` → プラットフォーム全体を `X-RateLimit-Reset` まで停止。`free-models-per-min` → プラットフォーム全体を約 60 秒停止。そのほかの 429 → そのモデルだけクールダウン | `ftb delegate` は制限に当たると次の無料モデルに替えます |
| ローカルのカウント（ルーターで実測） | 当日のリクエスト数、成功 / 失敗、token | — |
| ドキュメント上のポリシー（参考のみ） | 無料モデルは 1 分あたり 20 回、1 日 50 回（$10 以上のクレジットを購入したことのあるアカウントは 1000 回） | OpenCode クライアントの中でしか使えません。利用枠は非公開です |

2026-11-23 の実測：OpenCode の外から Zen の無料モデルを直接呼び出すと `429 FreeUsageLimitError` が返り、「Free models work in OpenCode」と表示されます。同じマシンの OpenCode クライアントの中では、ログインも key の設定もなしで `big-pickle`、`beam-free` のどちらも普通に使えます。

**データの扱い**：Zen ドキュメントの Privacy の節には、一部の無料モデルは無料期間中にデータを保持したり、モデルの改善に利用したりすると明記されています（Big Pickle、Tidepool Alpha Free、Iceman Free、Flint 40B Free など）。機密性の高いコードは、先に規約を確認してください。

## 安全設計：なぜお金がかからないのか

1. **無料かどうかは公式カタログだけで判断**：価格のフィールド（キャッシュ、リクエスト単位、画像、Web 検索、段階制の価格、日付で発効する価格ルールを含む）はすべて厳密に 0 でなければなりません。理解できないフィールドは一律に有料として扱います。Zen の `jev-1.13` は出力価格が 0、入力価格が $0.042 で、正しく有料と判定されます。
2. **呼び出しのたびに再確認**：リクエストを送るたび、次のモデルに切り替えるたびに、最新のカタログで無料かどうかを確認し直します。カタログが 24 時間を超えて更新されていなければ、ルーティングを拒否します（fail-closed）。
3. **課金につながり得るフィールドを除去**：OpenRouter の `models`、`provider`、`plugins`（Web プラグインは有料）、`web_search_options`、`service_tier` などを取り除きます。OpenRouter へのリクエストにはさらに `provider.max_price = 0` を付けます。
4. **有料モデルの名前は即 400**。OpenRouter の ID で `:free` が抜けている場合は、警告を出したうえで自動的に無料版に直します（`:free` が付かないものは有料版です）。
5. **402 が返っても、支払いを伴う再試行は決してしません**：402 を受けるとプラットフォーム全体を 1 時間停止します。
6. **ルーターは Zen を一切呼び出しません**。OpenCode の key も保存しません。`ftb delegate` が選ぶのは、最新カタログで価格が 0 の Zen モデルだけです。
7. **あなたの設定は変えません**：`ftb run` はファイルを書きません。`--apply` / `ftb opencode setup` は先に確認し、先にバックアップを取り、`freetoken` の 1 項目だけを追加し、元のファイルのパーミッションを保ちます。
8. **既定ではローカルだけで待ち受け**：127.0.0.1 以外にバインドするときは `FTB_ROUTER_KEY` の設定が必須で、なければ起動を拒否します。

## 日次レポートと定期スキャン

無料モデルの顔ぶれは変化が速いので、**毎日のスキャンは欠かせません**。skill が自分で定期実行することはありません：

```bash
ftb schedule                        # cron / launchd / systemd の書き方を表示
ftb schedule --install cron         # crontab に 1 行追加（毎日 08:00。既存のほかの行はそのまま）
ftb schedule --install launchd      # macOS
```

`ftb serve` の実行中は、6 時間ごとに自動で再スキャンも行います。レポートは `~/.freetoken-bots/reports/YYYY-MM-DD.md`（ローカルの日付）に、変化のイベントは `~/.freetoken-bots/changes.jsonl` に追記されます。内容：

- 新しく無料になったモデル（匿名、OpenCode の中だけ、という注記付き）
- 無料の終了 / 提供終了
- 7 日以内に終わる期間限定の無料と、公表されているすべての終了日
- 無料の条件の変化
- OpenCode Zen の無料モデル一覧（OpenCode の中だけ）
- 匿名モデル / ベースモデルが非公開のモデル（ヒューリスティック）
- 無料だが対話モデルではないもの（音声出力、判定用モデルなど）

あるプラットフォームのスキャンに失敗しても、そのモデルを誤って「提供終了」と報告することはありません。

## 設定

`ftb init` で `~/.freetoken-bots/config.json` を生成します。変えたい項目だけを書いても構いません（既定値とマージされます）。既定値の全体は [examples/config.example.json](examples/config.example.json) にあります。

| キー | 既定 | 説明 |
|---|---|---|
| `routing.prefer` | `[]` | 優先して使うモデル（完全な key または部分文字列）。並び順どおり |
| `routing.exclude` | `[]` | 決して使わないモデル（部分文字列） |
| `routing.min_context` | `32000` | コンテキストがこの値より小さいモデルは自動選択の対象外 |
| `routing.pinned_fallback` | `true` | 具体的なモデルを指定していてそれが使えないとき、ほかの無料モデルに切り替えるか |
| `routing.allow_meta_router` | `true` | `openrouter/free`（OpenRouter 自身の無料ルーター）を最後の受け皿にするか |
| `router.port` | `8787` | ポート |
| `router.catalog_max_age_hours` | `24` | カタログがこの時間を超えて古いと、ルーティングを拒否 |
| `router.max_attempts` | `6` | 1 つのリクエストで試すモデルの最大数 |
| `router.unknown_model` | `auto` | 知らないモデル名の扱い：`auto` または `reject` |
| `providers.openrouter.enforce_max_price` | `true` | OpenRouter へのリクエストに `max_price = 0` を付けるか |
| `providers.*.enabled` | `true` | 特定のプラットフォームのスキャンを止める |

環境変数：`OPENROUTER_API_KEY`（`ftb setup` で `keys.env` に保存することもできます。環境変数が優先）、`FTB_ROUTER_KEY`、`FTB_HOME`（データディレクトリ。既定は `~/.freetoken-bots`）、`FTB_CONFIG`（設定ファイルのパス）。

自動選択の並び順：`prefer` → meta ルーター以外を優先 → 最近の失敗が少ないものを優先 → パラメーター数（確認済みの ≥100B を優先。名前に含まれる数字は並べ替えにだけ使います）→ コンテキストが長いものを優先。ツール付きのリクエストはツール呼び出しに対応したモデルだけを、画像付きのリクエストは画像入力に対応したモデルだけを選びます。

## 既知の制限

- **本物の OpenRouter key でルーターを動かしたことはまだありません**：開発環境に key がないためです。カタログの取得と価格の判定は本物の API に対して実測しました。ルーティング、切り替え、ストリーミング、Responses の変換、3 つの Agent は、模擬のアップストリーム（OpenRouter のカタログとエラーの形式に合わせて実装）に対して実測しました。key を入手したら、まず `ftb probe --all --tools --limit 5` を実行することをおすすめします。
- `provider.max_price = 0` は OpenRouter のドキュメントに基づくもので、本物の key では未検証です。これが原因で「no endpoints found」が返る場合は、`providers.openrouter.enforce_max_price: false` を設定してください（無料の判定そのものは引き続き有効です）。
- Zen の無料モデルは OpenCode を通してしか使えません（公式の決まり）。`ftb delegate` はタスク単位の委任であり、1 回ずつ呼ぶモデル API としては使えません。OpenCode クライアント内の上限は公表されていません。
- `ftb delegate` は OpenCode の終了コードで成否を判断します。失敗後にモデルを替えてやり直すかどうかは「すでに出力があるか」で決め、出力があればやり直しません。
- Claude Code（Anthropic Messages の入口が必要）と Gemini CLI（Gemini プロトコルの入口が必要）は、当面ルーターには接続できませんが、どちらも `ftb delegate` は使えます。
- Responses API の変換は、ホスト型ツール（web_search、file_search など）、ツールの名前空間、暗号化された推論内容のモデルをまたいだ再生には対応していません。
- ストリーミング出力が始まったあとでアップストリームがエラーになると、継ぎ目なく切り替えることはできず、エラーをクライアントに渡すしかありません。
- 「匿名モデル」はヒューリスティックによる判定です。

## テスト

```bash
python3 -m unittest discover -s tests           # 単体 + 結合テスト 75 件、約 20 秒。ネットワークも key も不要
python3 tests/integration_agents.py             # 本物の Agent でのエンドツーエンド（PATH にあるものだけをテスト）
```

`tests/mock_upstream.py` は OpenRouter と Zen のカタログと対話のエンドポイントを模擬します。モデルごとに利用枠切れ、402、レート制限、5xx、ストリーミングの最初のチャンクでのエラーなどを返させることができ、アップストリームに送られたモデル ID をすべて記録します。テストでは、**有料モデルの ID が 1 つも送られていないこと、ルーターが Zen を一切呼び出さないこと**を検証します。`tests/test_opencode.py` は偽の `opencode` 実行ファイルを使い、`ftb delegate` のモデル選択、モデルの切り替え、やり直さないこと、`--dir` の受け渡しをテストします。

今回の結果（2026-11-23）：

```
単体/結合テスト   75 passed
pi             PASS  1.6.0             ツール呼び出しループ全体（ルーター）
codex          PASS  codex-cli 0.163.0 ftb run（-c で上書き）
codex-profile  PASS  codex-cli 0.163.0 config.toml + free.config.toml
opencode       PASS  1.19.6            ftb run（OPENCODE_CONFIG_CONTENT）
opencode-file  PASS  1.19.6            ftb agent opencode --apply
アップストリームに送られた有料モデル ID：none
ftb delegate   PASS  本物の OpenCode 1.19.6 + 本物の Zen beam-free、--dir の中にファイルを作成
```

## v0.2 からのアップグレード

- `scripts/radar.py`（scan / status / probe / sync）は残してあるので、古い cron は変更不要です。価格の判定は、より厳密な新しい実装に置き換わりました。
- 新機能はすべて `ftb` にあり、データの置き場所は `~/.pi/agent/freetoken-bots.json` から `~/.freetoken-bots/` に変わりました。
- 先に Pi を入れておく必要はなくなりました。OpenCode のインストールをおすすめします（Zen の無料モデルはその中でしか使えません）。

## ファイル構成

```
freetoken_bots/
  providers.py      2 つのプラットフォームのカタログ対応：無料の判定、プロトコル、機能、終了日、匿名の識別
  catalog.py        スキャン、保存、変化の検出、レポート、モデル ID の解決
  quota.py          使用量 / クールダウン / プラットフォーム停止の状態、エラーの分類、利用枠の情報
  routing.py        モデル選択、無料の再確認、リクエストの洗浄、アップストリーム呼び出し、自動切り替え（ルーティングするのは OpenRouter だけ）
  responses_api.py  Responses API <-> Chat Completions
  server.py         HTTP サーバー
  opencode.py       OpenCode のインストール / 状態、Zen 無料モデルの選択、ftb delegate
  agents.py         各 Agent の接続設定（データ駆動）
  cli.py            ftb コマンド
scripts/ftb.py      入口       scripts/radar.py  v0.2 互換の入口
bin/ftb             shell ラッパー
examples/           設定例
tests/              単体テスト、模擬アップストリーム、Agent のエンドツーエンドテスト
```
