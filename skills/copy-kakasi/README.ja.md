# copyKakasi

[中文](README.md) · [English](README.en.md) · **日本語** · [한국어](README.ko.md) · [Português](README.pt-BR.md)

**動画を 1 ショットずつ撮り直し、出演者だけをあなたに入れ替えます。** [Claude Code](https://claude.com/claude-code) の Skill です。構図、カメラ位置、動き、テンポ、音楽はすべて元動画のまま、出演者をあなた自身、明確に同意した成人、または AI による架空のキャラクターに置き換えます。現在はローカルの MiniMax H3 + Codex（gpt-image）で最後まで動作を確認しています。リモートの動画 API でも考え方は同じで、最初と最後のフレームから生成するステップを差し替えれば使えますが、リポジトリにはまだ組み込まれていません。

> この Skill 自体の指示書とリファレンス（`SKILL.md`、`references/`）は中国語で書かれています。Claude にはどの言語で話しかけても、その内容に沿って動きます。

▶ **デモ**：[demo.mp4](examples/demo.mp4)（30 秒 · 1080p · 9 MB）· **ツイート**：[https://x.com/MinLiBuilds/status/2118188301123514550](https://x.com/MinLiBuilds/status/2118188301123514550)

```
元動画 ─▶ ショット分割 ─▶ ショット選び・曲のカット ─▶ 最初と最後のフレームを取得 ─▶ 顔の入れ替え / マスクして描き直し（画像モデル）
                                                │  無限キャンバスの確認ページ：ショットごとに承認またはコメント
                                                ▼
完成動画 + 比較動画 ◀─ 結合・曲を付ける ◀─ てかりを抑える色調整 ◀─ H3 が最初と最後のフレームからショットごとに生成
```

なぜ安定するのか：顔を入れ替えた最初と最後のフレームを、第 0 フレームと最終フレームに**固定**します。構図、立ち位置、光は元動画と同じになり、H3 はその間の動きを補うだけです。

## 利用上の線引き（先に読んでください）
- **人物**：入れ替え先にできるのは、あなた自身、本人が明確に同意した成人、AI による架空のキャラクターだけです。未成年、著名人、同意のない実在の人物は扱いません。責任は利用者にあります。

MIT ライセンスが対象とするのはこのリポジトリのコードだけです。詳しくは [NOTICE.md](NOTICE.md) を参照してください。これは法的助言ではありません。

## 必要なもの
| | 要件 |
|---|---|
| 操作する側 | macOS（全機能）。Linux は回帰テストは通りますが、字幕を読む OCR がなく、実素材ではまだ試していません。Python ≥ 3.10、FFmpeg（libx264） |
| 動画生成 | **自分の NVIDIA GPU + MiniMax H3（ComfyUI）**。このマシン上、または ssh できるマシン上。[デプロイ手順](references/h3-setup.md) |
| 顔入れ替えの画像生成 | [Codex CLI](https://github.com/openai/codex)（既定）、または[簡単なインターフェースを実装した任意の画像サービス](references/image-providers.md) |

**GPU がない場合**：ショット分割、ショット選び、顔の入れ替えはできますし、確認ページで結果も見られます。動画生成のステップは、H3 を用意するか、リモートの動画 API を自分でつなぐまで待つことになります。

## インストール
```bash
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p ~/.claude/skills && cp -R /tmp/min-skill/skills/copy-kakasi ~/.claude/skills/
pip3 install -r ~/.claude/skills/copy-kakasi/requirements.txt
```

## 自分の H3 を指定する
リポジトリにはマシンのアドレスは一切入っていません。初回に Claude が一度だけ尋ね、以後は覚えています。自分で設定することもできます：
```bash
S=~/.claude/skills/copy-kakasi/scripts
python3 $S/configure.py --host my-gpu --comfy-root /path/to/ComfyUI --ports 8188,8190   # ssh のエイリアス
python3 $S/configure.py --host local  --comfy-root /path/to/ComfyUI --ports 8188        # またはこのマシン上
python3 $S/doctor.py --h3                                                                # 確認
```
設定は `~/.config/copy-kakasi/config.json`（パーミッション 600）に保存されます。

## 使い方
Claude Code でこう言います：
> copyKakasi で `src/my_video.mp4` をショットごとに撮り直して。主役は私に変えて、写真は `cast/` にあります。

全体で 4 つのチェックポイントがあり、そのたびに止まって見せてくれます。完成後はショット単位でコメントでき（「このショットはしゃべらないで」「動きが速すぎる」）、そのショットだけをやり直します。

Claude Code を使わずに手動で実行することもできます。コマンドは [SKILL.md](SKILL.md)、設定のテンプレートは [examples/minimal/](examples/minimal/) にあります。

## ディレクトリ構成
| パス | 内容 |
|---|---|
| `SKILL.md` | 手順、越えてはいけない線、やり直しの対応表 |
| `references/` | 設定項目、H3 のデプロイ、画像生成の経路、プロンプトの書き方、よくある落とし穴 |
| `scripts/` | `scan` ショット分割 · `build_ref` 編集 · `keys` フレーム取得 · `faces` 顔の入れ替え · `qa_paste` / `qa_h3` 品質チェック · `review` 確認ページ · `h3_fl` 生成 · `finish` 完成動画 · `doctor` / `configure` 環境 |
| `tests/` | 回帰テスト。偽の ssh、偽の ComfyUI、偽の画像サービスを使うので GPU は不要です |

## テスト
このディレクトリで実行します：
```bash
pip3 install -r requirements-dev.txt
python3 scripts/doctor.py --fetch-models   # 任意：ダウンロードしない場合、joint 関連のケースはスキップ
python3 -m pytest tests
```

## ライセンス
この Skill のコードとドキュメントは [MIT](LICENSE) です。サードパーティのコンポーネントは [NOTICE.md](NOTICE.md) を参照してください。
