# wechat-publish-template

[中文](README.md) · [English](README.en.md) · **日本語** · [한국어](README.ko.md) · [Português](README.pt-BR.md)

[![Skill 1 つでレイアウト作業を 30 分減らす — 本当に使える Skill の作り方 完全チュートリアル](assets/post-cover.jpg)](https://x.com/MinLiBuilds/status/2055980925452968351?s=20)

**関連チュートリアル**：[本当に使える Skill の作り方 完全チュートリアル — WeChat 公式アカウントの記事レイアウトを分解する](https://x.com/MinLiBuilds/status/2055980925452968351?s=20) · [@MinLiBuilds](https://x.com/MinLiBuilds)

Markdown の下書きを、WeChat 公式アカウントのエディターにそのまま貼り付けられる HTML へ一発で変換します。「個人テック風」のビジュアルシステム（オレンジと黒のサイバーパンク：メインのオレンジ `#FF5722` + 深い黒 `#0A0A0A` + 薄いグレー `#F5F5F5`）で統一されます。

これは [Claude Code Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) で、合う意図を Claude が読み取ったときに自動で起動します。

> この Skill 自体の指示書とリファレンス（`SKILL.md`、`references/`）は中国語で書かれています。Claude にはどの言語で話しかけても、その内容に沿って動きます。

> **補足**：この Skill に入っているスタイルは 1 種類（オレンジと黒のサイバーパンク）だけで、主に「WeChat 公式アカウント向けのビジュアル規約を Claude Code Skill にまとめる方法」を示す**教材用のサンプル**です。fork してカラーパレット、block テンプレート、トリガーの言い回しを変え、自分のスタイルを作ってください。手を入れる入口は `SKILL.md` + `assets/template.html` + `references/wechat-html-constraints.md` です。

## インストール

この Skill は [**minli-skill**](../../README.ja.md) コレクションの一部で、コレクションと一緒に入ります：

```bash
cd ~
git clone https://github.com/limin112/minli-skill.git .claude/skills/minli-skill
```

この Skill だけが欲しい場合は、このフォルダーだけを `~/.claude/skills/wechat-publish-template/` にコピーします。

インストールの詳細（Windows での注意点を含む）は[コレクションの README](../../README.ja.md#インストール) を参照してください。次に Claude Code を起動したときから有効になります。

## 使い方

Claude Code でこう言います：

- 「`/path/to/draft.md` を WeChat 公式アカウント用に変換して」
- 「WeChat 公式アカウントのテンプレートを当てて / 記事のレイアウトをして」
- Markdown をそのまま貼り付けて「WeChat 公式アカウントの記事にして」

生成物：独立した HTML ファイル 1 つ（既定は `<元の名前>.wechat.html`）。すべて inline style で、`<style>` / `<script>` / `class` はありません。

公開の手順：

1. 生成された HTML をブラウザーで開く
2. `Cmd+A` で全選択 → `Cmd+C` でコピー
3. WeChat 公式アカウントのエディターに貼り付ける
4. 画像はエディターでアップロードし直す（HTML 内はプレースホルダーだけです）

## ビジュアルスタイル

- **メインカラー**：`#FF5722`（オレンジ）
- **背景**：`#0A0A0A`（深い黒） / `#F5F5F5`（薄いグレー）
- **本文の文字**：`#1A1A1A`
- **本文の幅**：`max-width: 677px`（WeChat 公式アカウントでの最適値）

この Skill が出力するスタイルはこの 1 種類だけです。Claude が「スタイルの自由演技」でトークンを無駄にしないための、意図的な制約です。別のスタイルが欲しければ、**fork してカラーパレットと block テンプレートを変える**だけです（上の「補足」を参照）。

## Markdown → block の対応

| Markdown のパターン | 対応する block |
| --- | --- |
| 文書の最初の `#` 見出し | `cover`（表紙） |
| タイトル直後の 1-3 文の書き出し | `intro`（リード文） |
| `##` 第 2 レベルの見出し | `numbered-heading`（01/02/03 と自動採番） |
| 普通の段落 | `paragraph` |
| `>` 引用 | `quote` |
| 「结论 / 重点」（結論 / 要点）というキーワードを含む段落 | `callout-key`（要点カード） |
| ` ``` ` コードブロック | `code`（行番号 + ダーク） |
| 1-3 ステップの番号付きリスト | `steps`（3 列のカード） |
| `![alt](url)` | `figure`（プレースホルダー。手動で再アップロード） |
| `- [x]` タスクリスト | `checklist`（2 列のチェック） |
| 文末の「## 总结」（まとめ） | `summary` |
| 文末のフォロー案内 | `cta-follow`（黒地の CTA） |

block ごとの標準的な書き方は `assets/template.html` にあります。

## ファイル構成

```
.
├── SKILL.md                              # skill のメタデータ + ワークフロー（Claude が読むのはこれ）
├── assets/
│   └── template.html                     # すべての block の参照実装
├── references/
│   └── wechat-html-constraints.md        # WeChat 公式アカウントのエディターの HTML 制限早見表
└── evals/
    └── evals.json                        # skill-creator の評価ケース
```

## WeChat 公式アカウントの HTML 制限

WeChat 公式アカウントのエディターは HTML に厳しい制限をかけていますが、この Skill はそれを回避済みです：

- `<style>` ブロックなし、外部 CSS なし、`class` なし（すべて inline）
- JS なし、疑似要素（`::before` / `::after`）なし、`transform` なし
- 画像はエディターからアップロードする必要があり、外部リンクの画像は取り除かれます
- リンクはプレーンテキストにされます（WeChat のホワイトリストを除く）

詳しくは `references/wechat-html-constraints.md` を参照してください。

## License

MIT
