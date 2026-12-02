#!/usr/bin/env python3
"""拆原片。在工程根目录跑。

  python3 prep.py ref                 原片 → ref/ref.mp4（24fps、project.json 的 size）+ ref/audio.wav + 每秒一格的总览 qc/overview.jpg + 硬切点
  python3 prep.py scan [--step 6]     每 N 帧一格的细总览 qc/scan_*.jpg（挑分段点和关键帧用，格子上标着帧号）
  python3 prep.py keys                按 plan.json 取出所有关键帧的原帧 → keys/src/fNNNN.png + qc/keys_src.jpg
"""
import re, subprocess, sys
from pathlib import Path
from common import ROOT, FPS, project, size, plan, keyname, ffmpeg, probe, sheet, opt

P = project(); W, H = size(P)
REF = ROOT / "ref/ref.mp4"


def crop_vf():
    """原片比例和目标不一样时居中裁（project.json 的 src_crop 可以手动指定 w:h:x:y）"""
    if P.get("src_crop"): return f"crop={P['src_crop']},"
    i = probe(P["source"])
    if abs(i["w"] / i["h"] - W / H) < 0.01: return ""
    return f"crop='min(iw,ih*{W}/{H})':'min(ih,iw*{H}/{W})',"


def grab(frames, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    for f in frames:
        o = outdir / f"{keyname(f)}.png"
        if not o.exists(): ffmpeg("-i", REF, "-vf", f"select=eq(n\\,{f})", "-frames:v", "1", o)


def do_ref():
    (ROOT / "ref").mkdir(exist_ok=True); i = probe(P["source"])
    ffmpeg("-i", P["source"], "-vf", f"{crop_vf()}fps={FPS},scale={W}:{H}:flags=lanczos", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-an", REF)
    if i["audio"]: ffmpeg("-i", P["source"], "-vn", "-c:a", "pcm_s16le", "-ar", "48000", ROOT / "ref/audio.wav")
    n = round(probe(REF)["duration"] * FPS)
    t = subprocess.run(["ffmpeg", "-i", str(REF), "-vf", "select='gt(scene,0.3)',showinfo", "-f", "null", "-"], capture_output=True, text=True).stderr
    cuts = [round(float(x) * FPS) for x in re.findall(r"pts_time:([\d.]+)", t)]
    fr = list(range(0, n, FPS)); grab(fr, ROOT / "qc/tmp")
    sheet([[(ROOT / f"qc/tmp/{keyname(f)}.png", f"f{f} · {f // FPS}s") for f in fr[i:i + 6]] for i in range(0, len(fr), 6)], ROOT / "qc/overview.jpg", 384,
          f"原片总览（每秒一格）· {n} 帧 · {n / FPS:.1f} 秒 · {W}x{H}")
    print(f"ref/ref.mp4：{n} 帧（{n / FPS:.1f} 秒），{W}x{H}，{'有' if i['audio'] else '没有'}音轨")
    print(f"硬切点（帧号）：{cuts if cuts else '没有，是一镜到底'}")
    print("总览：qc/overview.jpg")


def do_scan():
    step = int(opt("--step", "6")); n = round(probe(REF)["duration"] * FPS)
    fr = list(range(0, n, step)); grab(fr, ROOT / "qc/tmp")
    per = 48
    for j in range(0, len(fr), per):
        part = fr[j:j + per]
        sheet([[(ROOT / f"qc/tmp/{keyname(f)}.png", f"f{f} · {f / FPS:.2f}s") for f in part[i:i + 8]] for i in range(0, len(part), 8)],
              ROOT / f"qc/scan_{j // per:02d}.jpg", 288, f"每 {step} 帧一格")
    print(f"qc/scan_*.jpg（{(len(fr) + per - 1) // per} 张）")


def do_keys():
    D = plan(); fs = sorted({k["f"] for k in D["keys"]})
    need = {s["start"] for s in D["segments"]} | {s["start"] + s["len"] - 1 for s in D["segments"]}
    miss = sorted(need - set(fs))
    if miss: sys.exit(f"plan.json 的 keys 里缺这些分段点的关键帧：{miss}（每段的首帧和尾帧都要有）")
    grab(fs, ROOT / "keys/src")
    sheet([[(ROOT / f"keys/src/{keyname(f)}.png", f"f{f} · {f / FPS:.2f}s") for f in fs[i:i + 6]] for i in range(0, len(fs), 6)], ROOT / "qc/keys_src.jpg", 384, "关键帧的原帧")
    print(f"keys/src：{len(fs)} 张；qc/keys_src.jpg")


if __name__ == "__main__":
    {"ref": do_ref, "scan": do_scan, "keys": do_keys}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
