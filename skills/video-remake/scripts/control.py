#!/usr/bin/env python3
"""深度白模和抠人：要一台装了 Depth Anything 3 和 SAM3 的 ComfyUI（configure.py --host ...；不需要 H3 模型）。
控制视频：原片 → 深度图视频（"白模"：只留形体和运动，不带原片的颜色、材质、脸）。在工程根目录跑。

  python3 control.py depth [--res 756]      在 ComfyUI 机器上用 Depth Anything 3 把 ref/ref.mp4 整段转成深度 → ctrl/depth.mp4
  python3 control.py people [--what person:16] 在 ComfyUI 机器上用 SAM3 把人抠出来 → ctrl/people.mp4（白 = 人）。关键帧重绘前把人换成灰模用，也给"只换人"模式当遮罩
  python3 control.py split                  按 plan.json 切成每段一个 → ctrl/<段>.mp4，并出检验图 qc/control.jpg（上原片、下白模）
  python3 control.py preview                原片 | 白模 左右对照视频 → qc/control_preview.mp4

人物不想被原片的发型、衣服轮廓框住时，在 plan.json 的段里写 "control_strength" 调低，或 "control_end" 让控制只管前半程去噪。
"""
import sys, time
from pathlib import Path
from common import ROOT, FPS, project, size, plan, keyname, ffmpeg, probe, sheet, opt
import h3_client as h3

P = project(); W, H = size(P)
JOB = P.get("job") or "vr_" + __import__("hashlib").sha1(str(ROOT).encode()).hexdigest()[:10]
REF = ROOT / "ref/ref.mp4"; DEPTH = ROOT / "ctrl/depth.mp4"


def depth_graph(res):
    m = h3.conf()["models"]
    return {
        "1": {"class_type": "LoadVideo", "inputs": {"file": f"{JOB}/ref.mp4"}},
        "2": {"class_type": "GetVideoComponents", "inputs": {"video": ["1", 0]}},
        "3": {"class_type": "LoadDA3Model", "inputs": {"model_name": m["depth"], "weight_dtype": "default"}},
        "4": {"class_type": "DA3Inference", "inputs": {"da3_model": ["3", 0], "image": ["2", 0], "resolution": res, "resize_method": "lower_bound_resize", "mode": "mono"}},
        "5": {"class_type": "DA3Render", "inputs": {"da3_geometry": ["4", 0], "output": "depth", "output.normalization": "v2_style", "output.apply_sky_clip": False}},
        "6": {"class_type": "CreateVideo", "inputs": {"images": ["5", 0], "fps": float(FPS)}},
        "7": {"class_type": "SaveVideo", "inputs": {"video": ["6", 0], "filename_prefix": f"{JOB}/depth", "format": "mp4", "format.codec": "h264", "codec": "h264"}},
    }


def do_depth():
    if not REF.exists(): sys.exit("先跑 prep.py ref")
    (ROOT / "ctrl").mkdir(exist_ok=True)
    ports = h3.start_servers(1); port = ports[0]; c = h3.comfy()
    h3.rsh(f"mkdir -p {c}/input/{JOB}"); h3.put(REF, f"{c}/input/{JOB}/ref.mp4")
    pid = h3.submit(port, depth_graph(int(opt("--res", "756"))), JOB)
    print(f"已入队（:{port}），整段 {round(probe(REF)['duration'] * FPS)} 帧转深度…", flush=True)
    hist = h3.wait(port, pid, every=8, tick=lambda t: print(f"  … {t:.0f}s", flush=True) if int(t) % 60 < 8 else None)
    if not hist: sys.exit(1)
    files = h3.outputs_of(hist)
    if not files: sys.exit("跑完了但没有输出文件")
    h3.get(f"{c}/output/{files[-1]}", DEPTH)
    # 统一成 ref 的尺寸和帧数
    tmp = ROOT / "ctrl/_depth_raw.mp4"; DEPTH.rename(tmp)
    ffmpeg("-i", tmp, "-vf", f"fps={FPS},scale={W}:{H}:flags=bicubic,format=gray", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-an", DEPTH); tmp.unlink()
    print(f"✓ ctrl/depth.mp4（{round(probe(DEPTH)['duration'] * FPS)} 帧）。接着跑 control.py split")


def people_graph(what):
    m = h3.conf()["models"]
    return {
        "1": {"class_type": "LoadVideo", "inputs": {"file": f"{JOB}/ref.mp4"}},
        "2": {"class_type": "GetVideoComponents", "inputs": {"video": ["1", 0]}},
        "3": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": m["sam3"]}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 1], "text": what}},
        "5": {"class_type": "SAM3_Detect", "inputs": {"model": ["3", 0], "image": ["2", 0], "conditioning": ["4", 0], "threshold": 0.5, "refine_iterations": 2, "individual_masks": False}},
        "6": {"class_type": "GrowMask", "inputs": {"mask": ["5", 0], "expand": 6, "tapered_corners": True}},
        "7": {"class_type": "MaskToImage", "inputs": {"mask": ["6", 0]}},
        "8": {"class_type": "CreateVideo", "inputs": {"images": ["7", 0], "fps": float(FPS)}},
        "9": {"class_type": "SaveVideo", "inputs": {"video": ["8", 0], "filename_prefix": f"{JOB}/people", "format": "mp4", "format.codec": "h264", "codec": "h264"}},
    }


def do_people():
    if not REF.exists(): sys.exit("先跑 prep.py ref")
    (ROOT / "ctrl").mkdir(exist_ok=True); what = opt("--what", "person:16")       # SAM3 的写法：词:最多找几个，逗号隔开多个词（"person:16, dog:2"）
    port = int(opt("--port", "0")) or h3.start_servers(1)[0]; c = h3.comfy()
    h3.rsh(f"mkdir -p {c}/input/{JOB}"); h3.put(REF, f"{c}/input/{JOB}/ref.mp4")
    pid = h3.submit(port, people_graph(what), JOB)
    print(f"已入队（:{port}），整段抠「{what}」…", flush=True)
    hist = h3.wait(port, pid, every=8, tick=lambda t: print(f"  … {t:.0f}s", flush=True) if int(t) % 60 < 8 else None)
    if not hist: sys.exit(1)
    files = h3.outputs_of(hist)
    if not files: sys.exit("跑完了但没有输出文件")
    tmp = ROOT / "ctrl/_people_raw.mp4"; out = ROOT / "ctrl/people.mp4"; h3.get(f"{c}/output/{files[-1]}", tmp)
    ffmpeg("-i", tmp, "-vf", f"fps={FPS},scale={W}:{H}:flags=bicubic,format=gray", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-an", out); tmp.unlink()
    print(f"✓ ctrl/people.mp4（{round(probe(out)['duration'] * FPS)} 帧）。art.py keys 会自动把关键帧里的人换成灰模再重绘")


def do_split():
    if not DEPTH.exists(): sys.exit("先跑 control.py depth")
    D = plan(); rows = []
    for s in D["segments"]:
        a, n = s["start"], s["len"]; o = ROOT / f"ctrl/{s['id']}.mp4"
        ffmpeg("-i", DEPTH, "-vf", f"select='between(n\\,{a}\\,{a + n - 1})',setpts=N/{FPS}/TB", "-frames:v", str(n), "-r", str(FPS),
               "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-an", o)
        got = round(probe(o)["duration"] * FPS)
        extra = ""
        if (ROOT / "ctrl/people.mp4").exists():      # "场景不动、只换人"时用：人物遮罩 + 原片这一段
            for src, name in ((ROOT / "ctrl/people.mp4", "mask"), (REF, "src")):
                ffmpeg("-i", src, "-vf", f"select='between(n\\,{a}\\,{a + n - 1})',setpts=N/{FPS}/TB", "-frames:v", str(n), "-r", str(FPS),
                       "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-an", ROOT / f"ctrl/{s['id']}_{name}.mp4")
            extra = " + 遮罩、原片段"
        print(f"  ctrl/{s['id']}.mp4：帧 {a}–{a + n - 1}（{got} 帧）{extra}" + ("" if got == n else f"  ⚠ 应该是 {n} 帧"))
    ks = sorted({k["f"] for k in D["keys"]}); (ROOT / "qc/tmp").mkdir(parents=True, exist_ok=True)
    for f in ks:
        ffmpeg("-i", DEPTH, "-vf", f"select=eq(n\\,{f})", "-frames:v", "1", ROOT / f"qc/tmp/d_{keyname(f)}.png")
    for i in range(0, len(ks), 6):
        rows.append([(ROOT / f"keys/src/{keyname(f)}.png", f"原片 f{f}") for f in ks[i:i + 6]])
        rows.append([(ROOT / f"qc/tmp/d_{keyname(f)}.png", "白模（深度）") for f in ks[i:i + 6]])
    sheet(rows, ROOT / "qc/control.jpg", 384, "控制视频检验：上 = 原片，下 = 白模。白模里只有形体和远近，没有颜色、材质和脸")
    print("检验图：qc/control.jpg")


def do_preview():
    o = ROOT / "qc/control_preview.mp4"
    ffmpeg("-i", REF, "-i", DEPTH, "-filter_complex", "[0:v][1:v]hstack=inputs=2,scale=iw/2:ih/2", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", o)
    print("qc/control_preview.mp4")


if __name__ == "__main__":
    {"depth": do_depth, "people": do_people, "split": do_split, "preview": do_preview}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
