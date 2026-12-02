# min-skill

[中文](README.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português](README.pt-BR.md)

A collection of the [Claude Code Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) and command-line tools I use myself. Pick what you need; there is no need to install everything.

by [@MinLiBuilds](https://x.com/MinLiBuilds)

> The skills' own instructions (`SKILL.md` and the reference docs) are written in Chinese. Claude follows them whatever language you talk to it in. The tools' READMEs under `tools/` are in Chinese only.

## What's inside

Two kinds of things, installed in different ways.

Skills: live under `skills/`. Once Claude Code has loaded them, they are triggered automatically when a request calls for them.

| Skill | What it does | Companion article |
|---|---|---|
| [**explain-video**](skills/explain-video/README.en.md) | Turns a concept into a **narrated explainer video**: discussion → explanation outline → HTML slides → narration script → TTS voice → subtitles → BGM → screen recording → composition | "Building a narrated-video pipeline by hand, from zero" |
| [**freetoken-bots**](skills/FreeToken-Bots/README.en.md) | **Free-model radar + zero-cost routing**: scans the free models on OpenRouter and OpenCode Zen every day (newly free / no longer free / limited-time / anonymous) and records free quotas and rate limits. OpenRouter free models go through a local OpenAI-compatible router (Chat Completions + Responses API) that any agent can connect to; it switches among free models only and never touches a paid model. OpenCode Zen free models are, per the official rule, used only inside OpenCode, and other agents hand tasks to OpenCode with `ftb delegate`. Tested with Pi, Codex CLI and OpenCode | [Getting OpenRouter's free flagship models for nothing](https://x.com/MinLiBuilds/status/2108204485478953149?s=20) |
| [**wechat-publish-template**](skills/wechat-publish-template/README.en.md) | Converts Markdown into HTML that can be pasted straight into the WeChat Official Account editor (orange-and-black cyberpunk style) | [A complete tutorial on building a Skill that actually works](https://x.com/MinLiBuilds/status/2055980925452968351?s=20) |
| [**handwriting-stand-up**](skills/handwriting-stand-up/README.en.md) | Turns a **screen recording / photo of handwriting** into a single-file HTML sequel: the characters **stand up** from the paper in 3D, a story with little medieval figures plays out in front of them, and everything falls back onto the paper at the end | — |
| [**digital-human-koubo**](skills/digital-human-koubo/README.en.md) | **Any article → a locally generated digital-human explainer video**: reads the article and writes a multi-character narration script with one declarative visual per segment (figures with highlights, rolling numbers, terminal, flow, tags, quotes…) → local text-to-image for the characters (optionally with your own character LoRA) → MiniMax H3 (Turbo 8 steps, two GPUs) generates "picture + native voice" segment by segment → whisper listens back → a generic Remotion template renders the video. Four color themes (magic / tech / warm / epic) + a score synthesized in code; multiple characters on screen, multiple languages, bilingual subtitles. Example: an article about LoRA training → a 3.5-minute explainer | [Any article → a local digital-human explainer](https://x.com/MinLiBuilds/status/2114876477267386417?s=20) · [final video](skills/digital-human-koubo/examples/ep01-moss-lora/ep01.mp4) · [MOSS-Image character LoRA tutorial](https://x.com/MinLiBuilds/status/2114617833787470247?s=20) |
| [**hdr-video**](skills/hdr-video/README.en.md) | Converts an ordinary video (or a section of it) to **HLG HDR** (10-bit HEVC); on an HDR screen, highlights such as clouds, the sun and reflections on water "glow". It can also produce a **side-by-side comparison with SDR on the left and HDR on the right**. Pure ffmpeg + a 3D LUT it generates itself (no zscale dependency), parameters chosen from the measured brightness distribution, output flags self-checked | — |
| [**copyKakasi**](skills/copy-kakasi/README.en.md) | **Reshoot a video shot by shot, changing only the actor** (yourself, an adult who has explicitly consented, or a fictional AI character): cut into shots → face swap / mask and repaint → shot-by-shot approval on an infinite canvas → generation in first/last-frame mode on a self-hosted MiniMax H3 → color grading and joining. You specify the H3 address yourself | [The "Fen Jue" Skill: remaking a music video frame by frame](https://x.com/MinLiBuilds/status/2118188301123514550) |
| [**videoRemake**](skills/video-remake/README.en.md) | **Give it a video, talk it over for a minute, get a different version back**: camera move and pacing follow the source while the content is replaced wholesale — a new world (modern street → ancient palace / medieval Europe), a new art style (ninja anime), a new cast (same scene, different person), or a trip through ink wash, comics and oil painting. Every beat is pinned by a keyframe repainted from the source frame (people in the source become gray mannequins first), and each segment is generated, aligned to its frame count in the source and joined. **Video generation is not tied to a platform**: your own GPU and a local model, any video platform's API, or generating by hand in a web UI and dropping the clips back in. Each project gets a node-graph board page | — |

Tools: live under `tools/`. They are standalone command-line programs that Claude Code does not load; install them by hand following each tool's README.

| Tool | What it does | For |
|---|---|---|
| [**uu-term-bridge**](tools/uu-term-bridge) | Lets the terminal list in the NetEase UU Remote mobile app see and take over every iTerm2 tab on your Mac; a terminal opened from the phone pops up automatically on the Mac | [1 minute: native mobile support for open-source models](https://x.com/MinLiBuilds/status/2096238709381476424?s=20) |
| [**deep-live-cam-web**](tools/deep-live-cam-web) | A web workbench for **live face swapping from a single photo**: switch between photos in a library with one click, pop-out window for OBS, fixed picture delay for lip sync. Runs locally on Apple Silicon Macs (CoreML, 720p at 21 fps measured on an M5) and can also connect to a server with an NVIDIA GPU | Mac / Linux + NVIDIA |

## Installation

### Just one skill

Copy that folder into `~/.claude/skills/`; you don't need the whole repository:

```bash
cd ~
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p .claude/skills
cp -r /tmp/min-skill/skills/explain-video .claude/skills/explain-video
```

The same goes for `freetoken-bots`, `wechat-publish-template`, `handwriting-stand-up`, `digital-human-koubo`, `hdr-video`, `copy-kakasi` and `video-remake`. Restart Claude Code for it to take effect.

### All skills at once

`cd` to your home directory first, then clone with a relative path (this avoids the problem of `~` not being expanded on Windows):

```bash
cd ~
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

It takes effect after restarting Claude Code: the skills under `skills/` are loaded together, and `tools/` is not loaded. To verify:

```bash
claude plugin details minli-skill
#   Skills (8)  copy-kakasi, digital-human-koubo, explain-video, freetoken-bots, handwriting-stand-up, hdr-video, video-remake, wechat-publish-template
```

> **Windows cmd.exe users**: change step 1 to `cd /d %USERPROFILE%` and run step 2 as is (modern git accepts `/` as the path separator).
>
> ⚠️ **Don't write `git clone ... ~/...`** — `~` is not expanded in Windows cmd or PowerShell, and a folder literally named `~` is created in the current directory.
>
> If the clone fails with `could not create work tree dir`, `.claude/skills/` does not exist. Create it first with `mkdir -p .claude/skills` (`mkdir .claude\skills` in cmd), then clone.

To enable it for the **current project** only, clone into the project (no cd needed):

```bash
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

To update: `cd ~/.claude/skills/minli-skill && git pull`.
To remove it: just delete that directory (`claude plugin disable minli-skill@skills-dir` disables it without deleting).

### Just one tool

Clone anywhere, go into the tool's directory and follow its README:

```bash
git clone https://github.com/limin112/min-skill.git
cd min-skill/tools/uu-term-bridge
./install.sh --dry-run   # see what it would do first
./install.sh
```

Every tool ships with an `uninstall.sh`; run it and everything is cleaned up.

## How to use

There are no commands to remember for skills. Say what you need, and Claude triggers the matching skill:

- "Make me an explainer video about XXX" → `explain-video`
- "Turn `draft.md` into a WeChat article" → `wechat-publish-template`
- "Make the handwriting in this video stand up and tell a story" → `handwriting-stand-up`
- "Turn this article into an explainer video" / "Explain this link with a digital human" / "Make a digital-human narration" → `digital-human-koubo`
- "Make this video HDR" / "Convert SDR to HDR and show them side by side" → `hdr-video`

Tools are used as described in their own READMEs and have nothing to do with Claude Code.

The README in each directory has its detailed usage, dependencies and known shortcomings.

## Repository layout

```
min-skill/
├── .claude-plugin/plugin.json      ← lets the whole folder be loaded as one skill collection
├── skills/                         ← skills loaded by Claude Code
│   ├── copy-kakasi/                ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   ├── digital-human-koubo/        ← SKILL.md + scripts/ + references/ + templates/ + assets/ + examples/
│   ├── explain-video/              ← SKILL.md + scripts/ + references/
│   ├── FreeToken-Bots/             ← SKILL.md + bin/ + freetoken_bots/ + scripts/ + examples/ + tests/
│   ├── handwriting-stand-up/       ← SKILL.md + engine/ + scripts/ + references/ + examples/
│   ├── hdr-video/                  ← SKILL.md + scripts/ + references/
│   ├── video-remake/               ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   └── wechat-publish-template/    ← SKILL.md + assets/ + references/ + evals/
└── tools/                          ← standalone tools, not skills, installed by hand
    ├── deep-live-cam-web/          ← install.sh + start.sh + remote.sh + web_server.py + index.html
    └── uu-term-bridge/             ← install.sh + bin/ + test/
```

Every additional folder with a `SKILL.md` under `skills/` is one more skill; no configuration needs to change. Things under `tools/` are not affected by this mechanism.

> This repository used to be called `wechat-publish-template` and later `minli-skill`. GitHub redirects the old addresses here automatically;
> if you cloned the old way into `~/.claude/skills/minli-skill`, `git pull` gets you the latest.

## License

MIT. `tools/deep-live-cam-web` is the exception: it is under AGPL-3.0 (the same as the upstream Deep-Live-Cam it calls); see the LICENSE in that directory.
