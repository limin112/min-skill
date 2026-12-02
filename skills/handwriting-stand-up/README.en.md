# handwriting-stand-up

[中文](README.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português](README.pt-BR.md)

Give it a **screen recording of handwriting** (or a photo of handwriting) and it builds a **single-file HTML "sequel"**:

1. Your original video plays inside an iPhone mockup first;
2. The last frame of the video switches seamlessly to vector strokes, the Notes UI fades out, and the paper becomes an endless stage;
3. The handwritten characters **stand up** one by one, turning into thick 3D black ink;
4. A short story of about 90 seconds plays out in front of them: little figures in the style of medieval manuscript marginalia, a snail referee, captions, synthesized sound effects and a lute score;
5. At the end everything falls back onto the paper and returns into the phone, and the note has gained a few marginal drawings.

> The skill's own instructions and reference docs (`SKILL.md`, `references/`) are written in Chinese. Claude follows them whatever language you talk to it in.

![preview](examples/opus5/preview.jpg)

See the finished piece at [`examples/opus5/opus5.html`](examples/opus5/opus5.html) (download it and open it in a browser): the handwritten "Opus5" stands up, and two medieval little men, Dario and Altman, fight three rounds over this sheet of paper.

## Usage

Once installed (see the [root README](../../README.en.md#installation)), hand the video or photo to Claude Code and just say:

> Make the handwriting in this video stand up and tell a story about XX

It will: trace and split the strokes → have you confirm the pieces and pivots → settle the story with you → write `story.js` → check its own screenshots (landscape + portrait) → pack everything into one HTML.

You can also run it by hand:

```bash
H=~/.claude/skills/minli-skill/skills/handwriting-stand-up

python3 $H/scripts/prepare.py recording.mp4 --out ~/stand-up/demo   # trace, split into pieces, generate the project
open ~/stand-up/demo/trace_check.png                                # check the pieces and pivots (dashed lines)
# Edit ~/stand-up/demo/assets/story.js — changing CAST / LINES gives you a new story
(cd $H/scripts && npm i playwright-core)                            # dependency of the screenshot tool, install once
node $H/scripts/shot.js ~/stand-up/demo --times 6,24,37.4,62.5,66,90
python3 $H/scripts/build.py ~/stand-up/demo                         # → dist/demo.html
node $H/scripts/record.js ~/stand-up/demo --out demo_16x9.mp4       # optional: export a 1920×1080 video (with audio)
node $H/scripts/record.js ~/stand-up/demo --size 540x960 --dpr 2 --out demo_9x16.mp4   # portrait 1080×1920
```

Video export is rendered **frame by frame** (the timeline can jump to any exact frame), so no frames are dropped; the synthesized sound effects and music are rendered offline into an audio track and muxed in.

## When the pieces are wrong

In `trace_check.png` every piece has its own color and number, and the dashed line is where it is "hinged" to the paper when it stands up.

| Symptom | Parameter |
|---|---|
| Two characters treated as one piece / one character split apart | `--cuts x1,x2` (in source-image pixels; cuts at these x positions) |
| Too many small pieces | `--max-pieces 5` or `--merge-gap 20` |
| The dashed line is not on the baseline of the character | `--pivots y1,y2,...` (one per piece) |
| Buttons or the status bar treated as handwriting | `--roi x,y,w,h` |
| Strokes missing / background picked up | `--thresh 150` |

For portrait recordings, the top and bottom 11% (system UI) are skipped by default, and dark content already present in the first frame (static UI) is removed.

## Writing the story

Out of the box, `story.js` is a complete story that runs as is (two knights fight over this sheet of paper, three rounds). Every position is computed relative to "the handwriting + the ring", so it works with any handwriting.

- Least effort: change only `CAST` at the top (names, colors, hairstyle, hat, beard, glasses, the book in hand) and `LINES` (each caption), and you have a different story.
- A new plot: rearrange it with the toolkit `S.knight / S.writeIn / S.shot / S.caption / S.card / S.lights / S.rock / S.finale`; the full API is in [`references/story-api.md`](references/story-api.md).

Character options: hairstyle `curly / short / long / bald`, hat `crown / helmet / beret`, beard, glasses, boxing gloves or bare hands, a crest on the chest, a small book in hand (title of 1–3 characters).

## Dependencies

```bash
pip install opencv-python numpy
brew install ffmpeg
(cd scripts && npm i playwright-core)    # only needed for the screenshot check; requires Chrome/Chromium on this machine
```

When packing, fonts such as Source Han Serif are downloaded from Google Fonts **subsetted** to the characters the story uses and embedded (a few dozen KB); offline, add `--no-fonts` to use system fonts.

## Known shortcomings

- Assumes **dark ink on light paper**; colored strokes or a dark background need `--thresh` tuned by hand.
- There is only one skeleton, the "marginal little man" (it can change outfits but not become an animal or another body type), plus a single snail.
- Each piece is 18 stacked SVG layers to get its thickness; keep it to ≤ 8 pieces, as a long sentence gets heavy on performance.
- Uses [GSAP](https://gsap.com) (`engine/gsap.min.js`, under its free license).
