# copyKakasi

[中文](README.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português](README.pt-BR.md)

**Reshoot a video shot by shot, changing only the actor — to you.** A [Claude Code](https://claude.com/claude-code) Skill: composition, camera position, action, pacing and music all follow the source, while the actor becomes you, an adult who has explicitly consented, or a fictional AI character. It currently runs end to end on a local MiniMax H3 + Codex (gpt-image). A remote video API works the same way — swap out the first/last-frame generation step — but none is built into the repository yet.

> The skill's own instructions and reference docs (`SKILL.md`, `references/`) are written in Chinese. Claude follows them whatever language you talk to it in.

▶ **Demo**: [demo.mp4](examples/demo.mp4) (30 s · 1080p · 9 MB) · **Tweet**: [https://x.com/MinLiBuilds/status/2118188301123514550](https://x.com/MinLiBuilds/status/2118188301123514550)

```
source ─▶ cut into shots ─▶ pick shots, trim the song ─▶ grab first/last frames ─▶ face swap / mask and repaint (image model)
                                                │  infinite-canvas review page: approve or comment shot by shot
                                                ▼
final video + comparison ◀─ join, add the song ◀─ color grade to remove the greasy look ◀─ H3 generates each shot in first/last-frame mode
```

Why the result is stable: the face-swapped first and last frames are **pinned** to frame 0 and the final frame, so composition, blocking and lighting match the source, and H3 only has to fill in the motion in between.

## Limits of use — read first
- **People**: the actor can only be replaced with yourself, an adult who has explicitly consented, or a fictional AI character. No minors, no public figures, no real people without consent. The user is responsible.

The MIT license covers only the code in this repository; see [NOTICE.md](NOTICE.md). This is not legal advice.

## Requirements
| | Requirement |
|---|---|
| Control side | macOS (full feature set); on Linux the regression tests pass, but there is no OCR for reading subtitles and it has not been run on real footage yet; Python ≥ 3.10, FFmpeg (libx264) |
| Video generation | **Your own NVIDIA GPU + MiniMax H3 (ComfyUI)**, on this machine or one you can ssh into. [Setup guide](references/h3-setup.md) |
| Face-swap images | [Codex CLI](https://github.com/openai/codex) (default), or [any image service that implements a simple interface](references/image-providers.md) |

**No GPU**: cutting shots, picking shots and face swapping all work, and you can see the results on the review page. Video generation has to wait until you have H3 or have hooked up a remote video API yourself.

## Installation
```bash
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p ~/.claude/skills && cp -R /tmp/min-skill/skills/copy-kakasi ~/.claude/skills/
pip3 install -r ~/.claude/skills/copy-kakasi/requirements.txt
```

## Point it at your H3
The repository contains no machine addresses. Claude asks you once on first use and remembers the answer; you can also configure it yourself:
```bash
S=~/.claude/skills/copy-kakasi/scripts
python3 $S/configure.py --host my-gpu --comfy-root /path/to/ComfyUI --ports 8188,8190   # an ssh alias
python3 $S/configure.py --host local  --comfy-root /path/to/ComfyUI --ports 8188        # or right on this machine
python3 $S/doctor.py --h3                                                                # check
```
The configuration is stored in `~/.config/copy-kakasi/config.json` (mode 600).

## Usage
In Claude Code, say:
> Use copyKakasi to reshoot `src/my_video.mp4` shot by shot with me as the lead; my photos are in `cast/`.

The workflow has 4 checkpoints and stops at each one to show you the result. Once the final video is done you can comment per shot ("no talking in this shot", "the motion is too fast") and only those shots are redone.

You can also run it by hand without Claude Code: the commands are in [SKILL.md](SKILL.md), and config templates are in [examples/minimal/](examples/minimal/).

## Directory layout
| Path | Contents |
|---|---|
| `SKILL.md` | Workflow, hard rules, rework lookup table |
| `references/` | Config fields, H3 setup, image backends, how to write prompts, common pitfalls |
| `scripts/` | `scan` shot cutting · `build_ref` editing · `keys` frame grabbing · `faces` face swap · `qa_paste` / `qa_h3` quality checks · `review` review page · `h3_fl` generation · `finish` final video · `doctor` / `configure` environment |
| `tests/` | Regression tests using a fake ssh, a fake ComfyUI and a fake image service; no GPU needed |

## Tests
Run from this directory:
```bash
pip3 install -r requirements-dev.txt
python3 scripts/doctor.py --fetch-models   # optional: without the download, the joint-related cases are skipped
python3 -m pytest tests
```

## License
The code and docs of this skill are under [MIT](LICENSE). Third-party components are listed in [NOTICE.md](NOTICE.md).
