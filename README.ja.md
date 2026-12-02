# min-skill

[中文](README.md) · [English](README.en.md) · **日本語** · [한국어](README.ko.md) · [Português](README.pt-BR.md)

自分で使っている [Claude Code Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) とコマンドラインツールのコレクションです。必要なものだけ選べばよく、全部入れる必要はありません。

by [@MinLiBuilds](https://x.com/MinLiBuilds)

> 各 Skill 自体の指示書（`SKILL.md` とリファレンス）は中国語で書かれています。Claude にはどの言語で話しかけても、その内容に沿って動きます。`tools/` 以下のツールの README は中国語のみです。

## 中身

2 種類のものが入っていて、入れ方が違います。

Skill：`skills/` 以下にあります。Claude Code が読み込むと、依頼の内容に応じて自動で起動します。

| Skill | できること | 関連記事 |
|---|---|---|
| [**explain-video**](skills/explain-video/README.ja.md) | 1 つの概念を**ナレーション付きの解説動画**にします：相談 → 解説の構成 → HTML スライド → ナレーション原稿 → TTS 音声 → 字幕 → BGM → 画面収録 → 合成 | 「ナレーション動画のパイプラインをゼロから手作りする」 |
| [**freetoken-bots**](skills/FreeToken-Bots/README.ja.md) | **無料モデルのレーダー + 費用ゼロのルーティング**：OpenRouter と OpenCode Zen の無料モデルを毎日スキャンし（新規 / 無料終了 / 期間限定 / 匿名）、無料枠とレート制限を記録します。OpenRouter の無料モデルはローカルの OpenAI 互換ルーター（Chat Completions + Responses API）を通し、どの Agent からでも接続できます。切り替えるのは無料モデルの間だけで、有料モデルには決して触れません。OpenCode Zen の無料モデルは公式の決まりどおり OpenCode の中だけで使い、ほかの Agent は `ftb delegate` でタスクを OpenCode に任せます。Pi、Codex CLI、OpenCode で動作を実測済み | [OpenRouter の無料フラッグシップモデルをタダで使う](https://x.com/MinLiBuilds/status/2108204485478953149?s=20) |
| [**wechat-publish-template**](skills/wechat-publish-template/README.ja.md) | Markdown を、WeChat 公式アカウントのエディターにそのまま貼り付けられる HTML に変換します（オレンジと黒のサイバーパンク風） | [本当に使える Skill の作り方 完全チュートリアル](https://x.com/MinLiBuilds/status/2055980925452968351?s=20) |
| [**handwriting-stand-up**](skills/handwriting-stand-up/README.ja.md) | **手書き文字の画面収録 / 写真**を 1 ファイルの HTML の続編にします。文字が紙から**立ち上がって** 3D になり、その前で中世の小人たちの物語が繰り広げられ、最後は紙の上に倒れて戻ります | — |
| [**digital-human-koubo**](skills/digital-human-koubo/README.ja.md) | **どんな記事でも → ローカル生成のデジタルヒューマン解説動画**：記事を読んで複数キャラクターのナレーション原稿を書き、セグメントごとに宣言的な画面を 1 つ用意します（図版の強調、数字のカウントアップ、ターミナル、フロー、タグ、名言…）→ ローカルの画像生成でキャラクターを作成（自分で学習した人物 LoRA も使えます）→ MiniMax H3（Turbo 8 ステップ、GPU 2 枚）でセグメントごとに「映像 + ネイティブ音声」を生成 → whisper で聞き直し → 汎用の Remotion テンプレートで書き出し。魔法 / テック / 温かみ / 叙事詩の 4 つの配色 + コードで合成した音楽。複数キャラクターの共演、多言語、二か国語字幕に対応。例：LoRA 学習の記事 1 本 → 3 分半の解説動画 | [どんな記事でも → ローカルのデジタルヒューマン解説](https://x.com/MinLiBuilds/status/2114876477267386417?s=20) · [完成動画](skills/digital-human-koubo/examples/ep01-moss-lora/ep01.mp4) · [MOSS-Image 人物 LoRA チュートリアル](https://x.com/MinLiBuilds/status/2114617833787470247?s=20) |
| [**hdr-video**](skills/hdr-video/README.ja.md) | 普通の動画（またはその一部）を **HLG HDR**（10-bit HEVC）に変換します。HDR ディスプレイでは雲、太陽、水面の反射といったハイライトが「光って」見えます。**左が SDR、右が HDR の左右比較**も作れます。ffmpeg と自前で生成する 3D LUT だけで動き（zscale に依存しません）、パラメーターは実測した輝度分布から選び、出力のフラグを自己チェックします | — |
| [**copyKakasi**](skills/copy-kakasi/README.ja.md) | **動画を 1 ショットずつ撮り直し、出演者だけを入れ替えます**（あなた自身、明確に同意した成人、または AI による架空のキャラクター）：ショット分割 → 顔の入れ替え / マスクして描き直し → 無限キャンバスでショットごとに確認 → 自分でデプロイした MiniMax H3 が最初と最後のフレームから生成 → 色調整して結合。H3 のアドレスは自分で指定します | [MV を 1 フレームずつ再現する「焚訣」Skill](https://x.com/MinLiBuilds/status/2118188301123514550) |
| [**videoRemake**](skills/video-remake/README.ja.md) | **動画を 1 本渡して少し話すだけで、別バージョンができあがります**：カメラの動きとテンポは元動画のまま、中身を丸ごと入れ替えます。世界観を変える（現代の街角 → 古代の宮殿 / ヨーロッパ中世）、画風を変える（忍者アニメ）、登場人物を丸ごと変える（場面はそのままで人物だけ）、あるいは水墨画・漫画・油絵の中を通り抜ける、といったことができます。各ビートに元のフレームをもとに描き直したキーフレームを固定し（描き直す前に元動画の人物をグレーのマネキンに置き換えます）、セグメントごとに生成してから元動画のフレーム数に合わせて結合します。**動画生成は特定のプラットフォームに縛られません**：自分の GPU とローカルモデル、任意の動画プラットフォームの API、Web 画面で手動生成して戻すやり方のどれでも構いません。プロジェクトごとにノードグラフの管理ページが 1 つ付きます | — |

ツール：`tools/` 以下にあります。独立したコマンドラインプログラムで、Claude Code は読み込みません。それぞれの README に従って手動でインストールします。

| ツール | できること | 対象 |
|---|---|---|
| [**uu-term-bridge**](tools/uu-term-bridge) | NetEase UU リモートのスマホアプリのターミナル一覧から、Mac の iTerm2 の各タブを見て操作できるようにします。スマホから開いた新しいターミナルは Mac 側に自動でポップアップします | [1 分で：オープンソースモデルがモバイルにネイティブ対応](https://x.com/MinLiBuilds/status/2096238709381476424?s=20) |
| [**deep-live-cam-web**](tools/deep-live-cam-web) | **写真 1 枚でリアルタイムに顔を入れ替えて配信する**ための Web ワークベンチ：写真ライブラリをワンクリックで切り替え、OBS 用のポップアップウィンドウ、口の動きを合わせるための固定の映像遅延。Apple シリコンの Mac でローカル実行でき（CoreML、M5 で 720p・21 fps を実測）、NVIDIA GPU のサーバーにも接続できます | Mac / Linux + NVIDIA |

## インストール

### skill を 1 つだけ

そのフォルダーを `~/.claude/skills/` にコピーするだけで、リポジトリ全体は要りません：

```bash
cd ~
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p .claude/skills
cp -r /tmp/min-skill/skills/explain-video .claude/skills/explain-video
```

`freetoken-bots`、`wechat-publish-template`、`handwriting-stand-up`、`digital-human-koubo`、`hdr-video`、`copy-kakasi`、`video-remake` も同じ要領です。Claude Code を再起動すると有効になります。

### すべての skill をまとめて

先にホームディレクトリへ `cd` してから、相対パスで clone します（Windows で `~` が展開されない問題を避けるためです）：

```bash
cd ~
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

Claude Code を再起動すれば有効になります。`skills/` 以下の skill はまとめて読み込まれ、`tools/` は読み込まれません。確認するには：

```bash
claude plugin details minli-skill
#   Skills (8)  copy-kakasi, digital-human-koubo, explain-video, freetoken-bots, handwriting-stand-up, hdr-video, video-remake, wechat-publish-template
```

> **Windows の cmd.exe を使う場合**：手順 1 を `cd /d %USERPROFILE%` に変え、手順 2 はそのまま実行します（最近の git はパス区切りの `/` も受け付けます）。
>
> ⚠️ **`git clone ... ~/...` とは書かないでください**——Windows の cmd と PowerShell では `~` が展開されず、カレントディレクトリに `~` という名前そのもののフォルダーが作られます。
>
> clone が `could not create work tree dir` で失敗する場合は、`.claude/skills/` が存在しません。先に `mkdir -p .claude/skills`（cmd では `mkdir .claude\skills`）で作ってから clone してください。

**いまのプロジェクト**だけで有効にしたい場合は、プロジェクトの中に clone します（cd は不要です）：

```bash
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

更新：`cd ~/.claude/skills/minli-skill && git pull`。
不要になったら：このディレクトリを削除するだけです（`claude plugin disable minli-skill@skills-dir` なら削除せずに無効化だけできます）。

### ツールを 1 つだけ

好きな場所に clone し、そのツールのディレクトリに入って README に従います：

```bash
git clone https://github.com/limin112/min-skill.git
cd min-skill/tools/uu-term-bridge
./install.sh --dry-run   # 先に何をするのかを見る
./install.sh
```

どのツールにも `uninstall.sh` が付いていて、不要になったら実行すればきれいに消えます。

## 使い方

Skill はコマンドを覚える必要がありません。やりたいことをそのまま言えば、Claude が読み取って起動します：

- 「XXX をテーマに解説動画を 1 本作って」→ `explain-video`
- 「`draft.md` を WeChat 公式アカウント用に変換して」→ `wechat-publish-template`
- 「この動画の手書き文字を立ち上がらせて、物語にして」→ `handwriting-stand-up`
- 「この記事を解説動画にして」/「このリンクをデジタルヒューマンに解説させて」/「デジタルヒューマンのナレーション動画を作って」→ `digital-human-koubo`
- 「この動画を HDR にして」/「SDR を HDR に変換して、左右で比べて」→ `hdr-video`

ツールはインストール後、それぞれの README のとおりに使います。Claude Code とは関係ありません。

詳しい使い方、依存関係、既知の弱点は、各ディレクトリの README にあります。

## このリポジトリの構成

```
min-skill/
├── .claude-plugin/plugin.json      ← フォルダー全体を 1 つの skill コレクションとして読み込ませる
├── skills/                         ← Claude Code が読み込む skill
│   ├── copy-kakasi/                ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   ├── digital-human-koubo/        ← SKILL.md + scripts/ + references/ + templates/ + assets/ + examples/
│   ├── explain-video/              ← SKILL.md + scripts/ + references/
│   ├── FreeToken-Bots/             ← SKILL.md + bin/ + freetoken_bots/ + scripts/ + examples/ + tests/
│   ├── handwriting-stand-up/       ← SKILL.md + engine/ + scripts/ + references/ + examples/
│   ├── hdr-video/                  ← SKILL.md + scripts/ + references/
│   ├── video-remake/               ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   └── wechat-publish-template/    ← SKILL.md + assets/ + references/ + evals/
└── tools/                          ← 独立したツール。skill ではなく、手動でインストール
    ├── deep-live-cam-web/          ← install.sh + start.sh + remote.sh + web_server.py + index.html
    └── uu-term-bridge/             ← install.sh + bin/ + test/
```

`skills/` 以下に `SKILL.md` を持つフォルダーが 1 つ増えるたびに skill が 1 つ増え、設定を変える必要はありません。`tools/` 以下のものはこの仕組みの影響を受けません。

> このリポジトリは以前 `wechat-publish-template`、その後 `minli-skill` という名前でした。古いアドレスは GitHub が自動的にここへリダイレクトします。
> 以前のやり方で `~/.claude/skills/minli-skill` に clone した場合は、`git pull` で最新版を取得できます。

## License

MIT。`tools/deep-live-cam-web` は例外で、AGPL-3.0 です（呼び出している上流の Deep-Live-Cam と同じ）。そのディレクトリの LICENSE を参照してください。
