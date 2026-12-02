# wechat-publish-template

[中文](README.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português](README.pt-BR.md)

[![One Skill saves 30 minutes of layout work — a complete tutorial on building a Skill that actually works](assets/post-cover.jpg)](https://x.com/MinLiBuilds/status/2055980925452968351?s=20)

**Companion tutorial**: [A complete tutorial on building a Skill that actually works — taking WeChat article layout apart](https://x.com/MinLiBuilds/status/2055980925452968351?s=20) · [@MinLiBuilds](https://x.com/MinLiBuilds)

Converts a Markdown draft in one step into HTML you can paste straight into the WeChat Official Account editor, with a consistent "personal tech" visual system (orange-and-black cyberpunk: primary orange `#FF5722` + deep black `#0A0A0A` + light gray `#F5F5F5`).

This is a [Claude Code Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview); Claude triggers it automatically when it recognizes a matching intent.

> The skill's own instructions and reference docs (`SKILL.md`, `references/`) are written in Chinese. Claude follows them whatever language you talk to it in.

> **Note**: this skill ships with a single style (orange-and-black cyberpunk) and is mainly a **teaching example** of "how to package a WeChat article visual spec as a Claude Code Skill". You are welcome to fork it and change the palette, the block templates and the trigger phrases to make your own style — `SKILL.md` + `assets/template.html` + `references/wechat-html-constraints.md` are where to start.

## Installation

This skill is part of the [**minli-skill**](../../README.en.md) collection and is installed along with it:

```bash
cd ~
git clone https://github.com/limin112/minli-skill.git .claude/skills/minli-skill
```

If you only want this one skill, copy this folder by itself to `~/.claude/skills/wechat-publish-template/`.

For installation details (including Windows notes), see the [collection README](../../README.en.md#installation). It takes effect the next time Claude Code starts.

## Usage

In Claude Code, say:

- "Turn `/path/to/draft.md` into a WeChat article"
- "Apply the WeChat template / do the WeChat article layout"
- Paste a block of Markdown and say "make this a WeChat article"

Output: one standalone HTML file (`<original name>.wechat.html` by default), all inline styles, no `<style>` / `<script>` / `class`.

Publishing:

1. Open the generated HTML in a browser
2. `Cmd+A` to select all → `Cmd+C` to copy
3. Paste into the WeChat Official Account editor
4. Images have to be uploaded again in the editor (the HTML only has placeholders)

## Visual style

- **Primary color**: `#FF5722` (orange)
- **Background**: `#0A0A0A` (deep black) / `#F5F5F5` (light gray)
- **Body text**: `#1A1A1A`
- **Body width**: `max-width: 677px` (the best value for WeChat articles)

The skill outputs only this one style — a deliberate constraint, so Claude doesn't burn tokens on "free styling". For another style, **fork it and change the palette and block templates** (see the "Note" above).

## Markdown → block mapping

| Markdown pattern | Block |
| --- | --- |
| The first `#` heading in the document | `cover` |
| 1-3 opening sentences after the title | `intro` (lead) |
| `##` second-level heading | `numbered-heading` (auto-numbered 01/02/03) |
| Ordinary paragraph | `paragraph` |
| `>` quote | `quote` |
| Paragraph containing the keywords "结论 / 重点" (conclusion / key point) | `callout-key` (key-point card) |
| ` ``` ` code block | `code` (line numbers + dark theme) |
| Numbered list of 1-3 steps | `steps` (three-column cards) |
| `![alt](url)` | `figure` (placeholder, re-upload by hand) |
| `- [x]` task list | `checklist` (two-column checkboxes) |
| "## 总结" (Summary) at the end | `summary` |
| Follow prompt at the end | `cta-follow` (CTA on black) |

The canonical markup for every block is in `assets/template.html`.

## File layout

```
.
├── SKILL.md                              # skill metadata + workflow (this is what Claude reads)
├── assets/
│   └── template.html                     # reference implementation of every block
├── references/
│   └── wechat-html-constraints.md        # cheat sheet of the WeChat editor's HTML restrictions
└── evals/
    └── evals.json                        # skill-creator eval cases
```

## WeChat HTML restrictions

The WeChat Official Account editor restricts HTML heavily; this skill already works around that:

- No `<style>` blocks, no external CSS, no `class` (everything inline)
- No JS, no pseudo-elements (`::before` / `::after`), no `transform`
- Images must be uploaded through the editor; external image links are stripped
- Links are stripped to plain text (except for WeChat's whitelist)

See `references/wechat-html-constraints.md` for details.

## License

MIT
