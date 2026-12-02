# handwriting-stand-up

[中文](README.md) · [English](README.en.md) · **日本語** · [한국어](README.ko.md) · [Português](README.pt-BR.md)

**手書き文字の画面収録**（または手書き文字の写真）を渡すと、**1 ファイルの HTML でできた「続編」**を作ります：

1. まず iPhone のモックアップの中で元の動画を再生します。
2. 動画の最後のフレームがそのままベクターの輪郭線に切り替わり、メモアプリの画面が消えて、紙面が果てしない舞台になります。
3. 手書きの文字が 1 つずつ**立ち上がり**、厚みのある 3D の黒インクになります。
4. 文字の前で約 90 秒の小さな物語が始まります。中世写本の欄外画風の小人たち、カタツムリの審判、字幕、合成した効果音とリュートの音楽。
5. 最後にすべてが紙の上に倒れて戻り、スマホの中へ帰っていきます。メモには欄外の小さな絵がいくつか増えています。

> この Skill 自体の指示書とリファレンス（`SKILL.md`、`references/`）は中国語で書かれています。Claude にはどの言語で話しかけても、その内容に沿って動きます。

![preview](examples/opus5/preview.jpg)

完成品は [`examples/opus5/opus5.html`](examples/opus5/opus5.html)（ダウンロードしてブラウザで開くだけ）。手書きの「Opus5」が立ち上がり、ダリオとアルトマンという 2 人の中世の小人が、この 1 枚の紙をめぐって 3 ラウンド戦います。

## 使い方

インストール後（[リポジトリのルート README](../../README.ja.md#インストール) を参照）、動画か写真を Claude Code に渡して、そのまま言います：

> この動画の手書き文字を立ち上がらせて、XX の物語にして

すると、輪郭を取ってピースに分ける → ピースと支点を確認してもらう → 物語を一緒に決める → `story.js` を書く → スクリーンショットで自己チェック（横向き + 縦向き）→ 1 つの HTML にまとめる、という流れで進みます。

手動でも実行できます：

```bash
H=~/.claude/skills/minli-skill/skills/handwriting-stand-up

python3 $H/scripts/prepare.py recording.mp4 --out ~/stand-up/demo   # 輪郭取り、ピース分け、プロジェクト生成
open ~/stand-up/demo/trace_check.png                                # ピースと支点（破線）を確認
# ~/stand-up/demo/assets/story.js を編集 —— CAST / LINES を変えれば新しい物語になる
(cd $H/scripts && npm i playwright-core)                            # スクリーンショットツールの依存関係。一度だけ入れる
node $H/scripts/shot.js ~/stand-up/demo --times 6,24,37.4,62.5,66,90
python3 $H/scripts/build.py ~/stand-up/demo                         # → dist/demo.html
node $H/scripts/record.js ~/stand-up/demo --out demo_16x9.mp4       # 任意：1920×1080 の動画を書き出す（音声付き）
node $H/scripts/record.js ~/stand-up/demo --size 540x960 --dpr 2 --out demo_9x16.mp4   # 縦向き 1080×1920
```

動画の書き出しは**1 フレームずつレンダリング**する（タイムラインは任意のフレームへ正確に飛べます）ので、コマ落ちしません。合成した効果音と音楽はオフラインで音声トラックにレンダリングして一緒に合成します。

## ピース分けがおかしいとき

`trace_check.png` ではピースごとに色と番号が付き、破線は立ち上がるときに紙へ「蝶番」のように留まる線です。

| 症状 | パラメーター |
|---|---|
| 2 文字が 1 つのピースになった / 1 文字が分かれた | `--cuts x1,x2`（元画像のピクセルで、その x の位置で切ります）|
| ピースが細かすぎる | `--max-pieces 5` または `--merge-gap 20` |
| 破線が文字のベースラインにない | `--pivots y1,y2,...`（ピースごとに 1 つ）|
| ボタンやステータスバーが文字として拾われた | `--roi x,y,w,h` |
| 文字が全部拾えていない / 背景まで拾われた | `--thresh 150` |

縦向きの画面収録では、既定で上下 11% のシステム UI を飛ばし、最初のフレームからすでにある暗い部分（静的な UI）を取り除きます。

## 物語の書き方

`story.js` は、そのまま動く完成した物語が最初から入っています（2 人の騎士がこの 1 枚の紙を奪い合う、3 ラウンド）。位置はすべて「手書き文字 + リング」を基準に計算するので、どんな文字に替えても動きます。

- いちばん手軽：冒頭の `CAST`（名前、配色、髪型、帽子、ひげ、眼鏡、手に持つ本）と `LINES`（字幕の 1 行 1 行）だけを変えれば、別の物語になります。
- 筋書きを変える：`S.knight / S.writeIn / S.shot / S.caption / S.card / S.lights / S.rock / S.finale` という道具一式で組み直します。API の全体は [`references/story-api.md`](references/story-api.md) にあります。

キャラクターの見た目は選べます：髪型 `curly / short / long / bald`、帽子 `crown / helmet / beret`、ひげ、眼鏡、グローブか素手、胸の紋章、手に持つ小さな本（題名は 1〜3 文字）。

## 依存関係

```bash
pip install opencv-python numpy
brew install ffmpeg
(cd scripts && npm i playwright-core)    # スクリーンショットの自己チェックにだけ必要。このマシンに Chrome/Chromium が必要
```

まとめるときに、物語で使う文字だけに**サブセット化**した源ノ明朝などのフォントを Google Fonts からダウンロードして埋め込みます（数十 KB）。オフラインなら `--no-fonts` を付けてシステムフォントを使います。

## 既知の弱点

- **濃いインクと明るい紙**を前提にしています。カラーの筆跡や暗い背景では `--thresh` を手で調整してください。
- キャラクターの骨格は「欄外の小人」の 1 種類だけです（着せ替えはできますが、動物や別の体型にはできません）。ほかにはカタツムリが 1 匹いるだけです。
- 各ピースは SVG を 18 層重ねて厚みを出しています。ピース数は 8 以下がおすすめで、長すぎる一文は負荷が高くなります。
- [GSAP](https://gsap.com) を使っています（`engine/gsap.min.js`、その無料ライセンスに従います）。
