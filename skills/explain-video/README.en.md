# explain-video

[中文](README.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português](README.pt-BR.md)

Turns a concept into a **narrated explainer video**: discussion → explanation outline → HTML slides → narration script →
TTS voice → subtitles → background music → Playwright screen recording → ffmpeg composition.

No digital human, no avatar. **One HTML file is the source of the whole video**; both the picture and the narration are derived from it.

> The skill's own instructions and reference docs (`SKILL.md`, `references/`) are written in Chinese. Claude follows them whatever language you talk to it in.

## Why HTML instead of PowerPoint or a video editor

|  | Drag-and-drop tools | This pipeline |
|---|---|---|
| Change one word | Open the app, edit by hand, export again | Edit a text file, rerun the script |
| Make a second video | Drag everything again | Swap the content file; the template stays |
| Diff / roll back | No | Yes, it is just a pile of text files |

The price is that the first time you have to write the CSS yourself, which is slower than dragging slides around — but that is a one-off cost.

## Usage

Once installed (see the [root README](../../README.en.md#installation)), just tell Claude Code:

> Make me an explainer video about XXX

It first settles the **explanation outline** with you (about 8 slides, one `role` each). After you confirm, it produces
the HTML and the narration script, and a single command runs the remaining five steps.

You can also rerun just one part:

```bash
S=~/.claude/skills/minli-skill/skills/explain-video/scripts

bash $S/build_video.sh presentations/<slug>                       # the whole pipeline
bash $S/build_video.sh presentations/<slug> --tts say             # get it running with nothing to install
bash $S/build_video.sh presentations/<slug> --only mix,compose --bgm-volume 0.12   # only redo the audio mix
bash $S/build_video.sh presentations/<slug> --from record         # the picture changed: from screen recording onward
```

## Voice: three options, swappable at any time

The **voice is the easiest part of the pipeline to replace** — everything downstream only looks at the **measured duration** of the final wav,
not at who read it. So start with whatever runs and upgrade later:

| Engine | What to install | Result |
|---|---|---|
| `--tts say` | Nothing (ships with macOS) | Robotic voice, good for checking that the pipeline works |
| `--tts edge` | `pip install edge-tts` | Free neural voices, good enough |
| `--tts voicebox` | Run the Voicebox app locally | Voice cloning, closest to your own voice |

The default is `--tts auto`: Voicebox if it is reachable, otherwise edge-tts, otherwise `say`.

## Dependencies

```bash
pip install playwright pillow && python -m playwright install chromium
brew install ffmpeg
```

Developed and run on macOS (Apple Silicon). The Python / ffmpeg parts are cross-platform;
only `--tts say` is macOS-specific.

## Known shortcomings (V0)

To be honest about it, this is a first version:

1. **HTML quality is hit-or-miss** — with the same template, the layout looks right one time and a bit loose the next; the animations are generic fade-and-slide, with no real design to them.
2. **The narration is flat** — TTS lacks intonation; a cloned voice trained only on Chinese samples gives itself away
   on English words such as HTML / TTS / Whisper.
3. **No digital human, no lip sync** — the picture is slides turning plus a voice-over.

All three are engineering problems, not problems with the approach. The inputs item 3 needs (a clean voice track +
a per-sentence timeline) are already produced by this pipeline, so a digital human is a **new stage added at the end**, not a rewrite.

## Design notes

- **Audio duration is the master clock.** The `data-duration` written in the script is only an estimate; what counts is how long the TTS actually takes.
  The slide timeline, the subtitles and the recording length are all scaled to the measured `voice.wav`, never the other way round.
- **Subtitle timestamps are worked backward from the final audio, not forward from the script.** Durations estimated from character counts match for the first few sentences
  and then drift further and further.
- **Don't run ASR on your own script.** The text is already known; the only thing missing is the **timing**.
  Spreading the known text over the measured duration by character weight puts each sentence within about 0.3 s, which is more accurate than ASR and never gets a word wrong.

More pitfalls are recorded under "Things that will bite you" in `SKILL.md`.
