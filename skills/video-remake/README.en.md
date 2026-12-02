# videoRemake

[中文](README.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português](README.pt-BR.md)

**Give it a video, talk it over for a minute, get a different version back.** A [Claude Code](https://claude.com/claude-code) Skill: the camera move, the pacing and the timing of every beat follow the source, while the content is replaced wholesale — a new world, a new art style, a new cast, or a trip through several art styles in one take.

It covers **how to make it**, and is not tied to any video model or platform: you decide what generates the video — your own GPU and a local model, any video platform's API, or generating by hand in a web UI and dropping the clips back in.

> The skill's own instructions and reference docs (`SKILL.md`, `references/`) are written in Chinese. Claude follows them whatever language you talk to it in.

```
source ─▶ split, find the beats ─▶ agree on a beat mapping table ─▶ character sheets ─▶ repaint keyframes one by one (people in the source become gray mannequins first)
  │                                                        │  node-graph board page: review each one, leave notes
  └─▶ depth-map control video (optional: for models that take a control video) ──▼
final video + comparison ◀─ align, join, add the source audio ◀─ generate segment by segment: each one pinned to keyframes at both ends (with the model or platform you chose)
```

Why it lines up: every beat is pinned by a **keyframe repainted from the source frame**, and two neighboring segments share the same keyframe, so the seam is one and the same image. Each generated segment is then aligned to the number of frames it has in the source, so every beat lands on the same frame as in the source. If the video model takes a control video, the source is also turned into a **depth-map control video** (it keeps only "who is where, how big, moving which way" — no color, no material, no faces) and passed along, so the motion inside each segment follows the source too.

## What it can do
| You say | It does |
|---|---|
| "Make it ancient archery: the arrow flies into the palace and stops in front of the emperor" | **New world**: every beat is swapped for something of similar shape from that era (bubble gum → blown-sugar figurine, bus → horse-drawn carriage, alley → a lane between palace walls) |
| "Make it a Japanese ninja anime" | **New world + new art style** |
| "Keep the scene, replace this person with an old man" | **New cast**: only the person's region is regenerated; the background is the source, untouched |
| "Let it fly through ink wash, comics and oil painting" | **Style journey**: one art style per keyframe, with automatic transitions inside each segment |

The same 30-second source (a single continuous shot following a flying dart) has been remade as: an ancient Chinese palace version, a medieval Europe version, a Japanese ninja anime version, a style-journey version, and a cast-swap-only test.

## Limits of use — read first
- **Source video**: only process videos you have the right to use. Without permission, someone else's work is for personal study only; don't publish the result or use it commercially. No watermark removal, no bypassing platform download restrictions.
- **People**: a new character can only be a fictional AI character, yourself, or an adult who has explicitly consented. No public figures, no real minors. By default, people in the source are replaced with gray mannequins (gray statues that keep only the pose) before repainting, so their faces never reach the new video.
- **Models and platforms**: which video model and which platform you use is your choice. Each has its own terms (available regions, commercial use, labeling requirements) and its own content moderation. When you use an external platform, the repainted keyframes and prompts are uploaded to it. Label the result as machine-generated when you publish it.

The MIT license covers only the code in this repository; see [NOTICE.md](NOTICE.md). This is not legal advice.

## Requirements
| | Requirement |
|---|---|
| Control side | macOS / Linux, Python ≥ 3.10, FFmpeg (libx264), `pip3 install -r requirements.txt` |
| Images | [Codex CLI](https://github.com/openai/codex) (character sheets and keyframes; you can also put your own images in `keys/user/`) |
| Video generation | **Your choice**, see the table below. The only requirement: it can produce a clip from "first frame + last frame + prompt" |
| Depth map, people matting (optional) | A ComfyUI with Depth Anything 3 and SAM3 installed. It works without one too; people in the source just aren't replaced with mannequins, and generation relies on the first and last frame only |

| What generates the video | In the project | Notes |
|---|---|---|
| Any platform's web UI / app | `"engine": "manual"` | The skill exports a pack per segment (first frame, last frame, prompt, instructions). You generate it, drop the clip back into the pack, and the skill picks it up and aligns it. No configuration |
| Any platform's API, a local model | `"engine": "<a name you pick>"` | Register one command that "generates one segment"; everything is automatic after that. Claude can write the command for you from that platform's docs |
| Self-hosted MiniMax H3 | `"engine": "h3"` | Built-in adapter. Takes the depth-map control video and in-segment anchor frames, so the motion tracks the source frame by frame. [What to install](references/h3-setup.md) |
| Open Design media API | `"engine": "opendesign"` | Built-in adapter, billed per second |

How to choose, and how to hook up a new platform: [references/engines.md](references/engines.md).

## Installation
```bash
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p ~/.claude/skills && cp -R /tmp/min-skill/skills/video-remake ~/.claude/skills/
pip3 install -r ~/.claude/skills/video-remake/requirements.txt
S=~/.claude/skills/video-remake/scripts
python3 $S/doctor.py                      # check this machine and list the ways you can generate video
```
Configure a generation method as needed (everything is stored in `~/.config/video-remake/config.json`, mode 600; the repository contains no machine addresses or keys):
```bash
# Hook up a platform or a local model: one command generates one segment; {out} is where the clip is written
python3 $S/configure.py --engine myapi --durations 5,10 --jobs 2 \
  --command 'python3 /path/to/my_platform.py --first {first} --last {last} --prompt-file {prompt_file} --seconds {seconds} --out {out}'
# Your own ComfyUI (H3 generation, or just the depth map and matting): an ssh alias, or --host local
python3 $S/configure.py --host my-gpu --comfy-root /path/to/ComfyUI --ports 8188,8190
python3 $S/doctor.py --engine h3
# Which method to use when a project doesn't set engine
python3 $S/configure.py --default-engine manual
```

For reference, measured on a 30-second single-shot source: keyframe images take about 10 minutes. With a local model that takes a control video (two 48 GB 4090s), 5 segments generate in about 20 minutes; with an online model that takes only the first and last frame and tops out at 5 seconds per clip, it is 10 segments at 3–6 minutes each, queued one after another.

## Usage
In Claude Code, say:
> Use videoRemake to turn `src/clip.mp4` into ancient archery: an arrow is shot, flies into the palace and stops in front of the emperor.

It first asks what you want to generate the video with and gives you a beat mapping table, then stops to show you the result at three points: character sheets, keyframes, and the final video. Each project has a `board.html` page (a node graph: source frames → keyframes → depth map → video segments → final video) where you can leave notes on individual nodes and export them back to Claude, so only those parts are redone.

You can also run it by hand without Claude Code: the commands are in [SKILL.md](SKILL.md), and config templates are in [examples/minimal/](examples/minimal/).

## Directory layout
| Path | Contents |
|---|---|
| `SKILL.md` | Workflow, hard rules, the four kinds of remake, rework lookup table |
| `references/` | Config fields, how to write prompts, the generation methods and how to hook up a new platform, hosting your own ComfyUI, pitfalls found in real runs |
| `scripts/` | `prep` splitting · `art` character sheets and keyframes · `control` depth map and matting · `gen` generation (dispatched by `engine` to `gen_any` / `gen_h3` / `gen_od`, all sharing `segs`) · `finish` final video and check sheets · `board` node graph · `doctor` / `configure` environment |
| `examples/minimal/` | Templates for the three json files |
| `tests/` | Regression tests: config validation, splitting, the generation methods (export packs, user-registered commands, alignment), joining, node graph |

## Tests
Run from this directory (no GPU, no connection to any machine or platform, no image generation; needs ffmpeg):
```bash
pip3 install -r requirements-dev.txt
python3 -m pytest tests
```

## License
Code and docs are under [MIT](LICENSE). Third-party components are listed in [NOTICE.md](NOTICE.md).
