# hdr-video

[中文](README.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português](README.pt-BR.md)

Turns an ordinary (SDR) video, or a section of it, into a **10-bit HEVC / HLG / BT.2020** HDR file: on an HDR screen, clouds, the sun, reflections on water
and metallic highlights "glow". It can also make a **side-by-side comparison**: SDR on the left and HDR on the right, in a single file.

Pure ffmpeg plus a 3D LUT it generates itself, with **no dependency on zscale / libplacebo / drawtext** (Homebrew's ffmpeg often ships without them).

> The skill's own instructions and reference docs (`SKILL.md`, `references/`) are written in Chinese. Claude follows them whatever language you talk to it in.

## What it does

```
SDR mp4 ──hdr_tune.py──▶ predict the brightness distribution of each preset for this footage, pick parameters
        │
        ├─hdr_clip.sh──▶ out_hdr.mp4      (HEVC 10-bit, HLG, source resolution and frame rate)
        └─hdr_sbs.sh───▶ out_compare.mp4  (1920×1080, SDR left / HDR right, each a full picture)
                            │
                    hdr_stats.py: measure the brightness of the actual file, compare with the prediction
```

When a script finishes it checks the HLG / BT.2020 / 10-bit flags of its own output and exits non-zero if they are wrong.

## Requirements

- ffmpeg (with libx265) and ffprobe
- python3 + numpy
- Pillow (optional, only for the labels in the split-screen video; without it there are no labels)

## Usage

```bash
S=skills/hdr-video/scripts      # once installed under ~/.claude/skills/ this is ~/.claude/skills/hdr-video/scripts

python3 -I $S/hdr_tune.py in.mp4 --ss 0 --t 10                 # predict first, pick parameters
$S/hdr_clip.sh in.mp4 0 10 out_hdr.mp4 --white 650 --knee 0.35 --power 1.8
$S/hdr_sbs.sh  in.mp4 0 10 out_compare.mp4 --white 650 --knee 0.35 --power 1.8
python3 -I $S/hdr_stats.py out_hdr.mp4 --scale 480:270         # measure the actual file
```

More in [SKILL.md](SKILL.md): what the parameters mean, how to choose them, pitfalls already hit.
[references/hdr-scenes.md](references/hdr-scenes.md): which scenes suit HDR, plus a ready-to-use scene prompt.

## Notes

- **The result depends on the footage.** For beige cards, text or slides, converting to HDR only makes the "paper" brighter; they are a poor fit.
- The output only shows its effect on an **HDR screen** (Mac XDR, iPhone) opened with QuickTime / Photos. In an ordinary player it looks gray and reds shift toward orange; that is expected.
- If the source is already HDR, the scripts refuse (exit code 2).
- The look has not been verified on a true HDR screen, nor whether HDR survives uploading to the various platforms; see "已验证 / 没验证" (verified / not verified) at the end of SKILL.md.
