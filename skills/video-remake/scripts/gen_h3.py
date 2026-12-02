#!/usr/bin/env python3
"""engine = h3：关键帧（首尾 + 段内锚点）+ 控制视频（白模）→ 用户自己部署的 MiniMax H3（ComfyUI）→ gen/<段>.mp4。
一般不直接跑，用 gen.py（它按 project.json 的 engine 转过来）。在工程根目录跑。

  python3 gen.py print [A B]                              看每段用哪些帧、多长、提示词（不连机器）
  python3 gen.py run [--only A,B] [--steps 8] [--tag t1]  生成；已有的不重跑。--tag 给试验起名（gen/A_t1.mp4），不覆盖正式结果
      --strength 1.0     控制强度（贴不住原片动作就加到 1.2–1.5；新造型被原片轮廓框死就降到 0.6–0.8）
      --control-end 1.0  控制管到去噪的哪一步（0.6 = 只管前 60%：大动作跟原片，细节放开）
      --no-control       不用控制视频（只靠首尾帧 + 提示词，对比用）
      --no-anchors       不钉段内锚点
      --redo A           把旧结果挪进 gen/_old/ 再重跑
      --allow-busy       H3 机器上有别人的任务时也跑
      --port 8190        指定用哪个 ComfyUI 实例
  python3 gen.py cancel [D,E]                             把还在排队的任务撤掉（关键帧要重做时用）
  python3 gen.py down                                     停掉自己起的 ComfyUI

每段的首帧 = 上一段的尾帧（同一张图），所以接缝处画面是连续的。帧优先级：keys/user/（用户自己做的）> keys/new/。
"""
import hashlib, json, shutil, sys, time
from pathlib import Path
from common import ROOT, FPS, project, size, plan, load, keyname, opt, flag, only
import h3_client as h3

P = project(); W, H = size(P); WORLD = load("world.json")
SEED = P.get("seed", 20261201)
JOB = P.get("job") or "vr_" + __import__("hashlib").sha1(str(ROOT).encode()).hexdigest()[:10]
TAG = opt("--tag", "")
CAM_DEFAULT = "The camera move is fast, smooth and continuous."
SOUND_DEFAULT = "Natural ambience that fits the scene."


def key(f):
    for d in ("user", "new"):
        p = ROOT / f"keys/{d}/{keyname(f)}.png"
        if p.exists(): return p
    return None


def style_of(s, D):
    st = s.get("style")
    return WORLD.get("styles", {}).get(st, st) if st else WORLD["style"]


def prompt_for(s, D):
    T = (s["len"] - 1) / FPS
    return (
        "For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced. "
        f"At {T:.2f} seconds into the target video, <Picture 2> (from [Shot 1]) is fully referenced.\n\n"
        f"integrated_multimodal_description: [Shot 1] {style_of(s, D)}. One continuous unbroken shot with no cuts. "
        f"The video begins exactly from <Picture 1> and ends exactly on <Picture 2>. "
        f"{s.get('cam', CAM_DEFAULT)} {s.get('desc', '')} "
        "People, costumes, props and buildings keep the look they have in <Picture 1> and <Picture 2>. Nobody speaks. "
        + ("The location, background, light and every object stay exactly as they are; only the people are new. " if s.get("keep_scene", WORLD.get("keep_scene")) else "") +
        "No subtitles, captions, logos, watermarks or on-screen text of any kind appear.\n\n"
        f"overall_soundscape: {s.get('sound', WORLD.get('sound', SOUND_DEFAULT))}\n\nnon_diegetic_music: N/A"
    ).replace("  ", " ")


def tasks(O):
    D = plan(); out = []
    for i, s in enumerate(D["segments"]):
        if O and s["id"] not in O: continue
        a, b = s["start"], s["start"] + s["len"] - 1
        anchors = [] if flag("--no-anchors") else sorted(k["f"] for k in D["keys"] if k.get("anchor") and a < k["f"] < b)
        out.append({"id": s["id"] + (f"_{TAG}" if TAG else ""), "seg": s["id"], "start": a, "length": s["len"], "first": a, "last": b, "anchors": anchors,
                    "prompt": prompt_for(s, D), "seed": SEED + i * 101 + int(opt("--seed-add", "0")),
                    "strength": float(opt("--strength", str(s.get("control_strength", 1.0)))),
                    "control_end": float(opt("--control-end", str(s.get("control_end", 1.0)))),
                    "control": not flag("--no-control") and not s.get("no_control"),
                    "keep_scene": bool(s.get("keep_scene", WORLD.get("keep_scene"))), "grow": int(s.get("mask_grow", WORLD.get("mask_grow", 24)))})
    return out


def workflow(c, t, steps):
    m = c["models"]; a = c["accel"]
    g = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": m["fl2va"], "weight_dtype": "default"}},
        "3": {"class_type": "CLIPLoader", "inputs": {"clip_name": m["text_encoder"], "type": "minimax", "device": "default"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": m["video_vae"]}},
        "5": {"class_type": "VAELoader", "inputs": {"vae_name": m["audio_vae"]}},
        "20": {"class_type": "LoadImage", "inputs": {"image": f"{JOB}/{keyname(t['first'])}.png"}},
        "21": {"class_type": "LoadImage", "inputs": {"image": f"{JOB}/{keyname(t['last'])}.png"}},
        "6": {"class_type": "MiniMaxH3ImageToVideo", "inputs": {"clip": ["3", 0], "vae": ["4", 0], "prompt": t["prompt"], "width": W, "height": H,
              "length": t["length"], "first_frame": ["20", 0], "last_frame": ["21", 0]}},
        "9": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["8", 0]}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["4", 0]}},
        "11": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["9", 1], "vae": ["5", 0]}},
        "12": {"class_type": "CreateVideo", "inputs": {"images": ["10", 0], "fps": float(FPS), "audio": ["11", 0]}},
        "13": {"class_type": "SaveVideo", "inputs": {"video": ["12", 0], "filename_prefix": f"{JOB}/{t['id']}", "format": "mp4", "format.codec": "h264", "codec": "h264"}},
    }
    cond = ["6", 0]
    for i, f in enumerate(t["anchors"]):          # 段内锚点：把这张关键帧钉在它在原片里的那一帧
        g[f"4{i}0"] = {"class_type": "LoadImage", "inputs": {"image": f"{JOB}/{keyname(f)}.png"}}
        g[f"4{i}1"] = {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": cond, "vae": ["4", 0], "latent": ["6", 1], "image": [f"4{i}0", 0], "frame_idx": f - t["start"]}}
        cond = [f"4{i}1", 0]
    model = ["1", 0]
    if steps < 20:
        g["2"] = {"class_type": "MiniMaxH3TurboLoRA", "inputs": {"model": model, "lora_name": a["lora"], "strength": a["strength"], "low_vram": False}}
    else:
        g["2"] = {"class_type": "MiniMaxH3SigmaShift", "inputs": {"model": model, "shift_video": 12.0, "shift_audio": 3.0}}
    model = ["2", 0]
    if t["control"]:                               # 控制视频接在加速 LoRA 之后（和官方工作流的顺序一样）
        g["30"] = {"class_type": "ModelPatchLoader", "inputs": {"name": m["control"]}}
        g["31"] = {"class_type": "LoadVideo", "inputs": {"file": f"{JOB}/ctrl_{t['seg']}.mp4"}}
        g["32"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["31", 0]}}
        g["33"] = {"class_type": "MiniMaxH3FunControlNetApply", "inputs": {"model": model, "model_patch": ["30", 0], "vae": ["4", 0], "strength": t["strength"],
                   "start_percent": 0.0, "end_percent": t["control_end"], "control_video": ["32", 0]}}
        if t["keep_scene"]:                        # 场景不动、只换人：遮罩里（人）重新生成，遮罩外面直接用原片
            g["34"] = {"class_type": "LoadVideo", "inputs": {"file": f"{JOB}/mask_{t['seg']}.mp4"}}
            g["35"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["34", 0]}}
            g["36"] = {"class_type": "ImageToMask", "inputs": {"image": ["35", 0], "channel": "red"}}
            g["37"] = {"class_type": "GrowMask", "inputs": {"mask": ["36", 0], "expand": t["grow"], "tapered_corners": True}}
            g["38"] = {"class_type": "LoadVideo", "inputs": {"file": f"{JOB}/src_{t['seg']}.mp4"}}
            g["39"] = {"class_type": "GetVideoComponents", "inputs": {"video": ["38", 0]}}
            g["33"]["inputs"].update(mask=["37", 0], source_video=["39", 0])
        model = ["33", 0]
    if steps < 20:   # Turbo：不要再接 SigmaShift，Turbo Sampler 自己处理音视频双时间表
        g["7"] = {"class_type": "BasicGuider", "inputs": {"model": model, "conditioning": cond}}
        g["14"] = {"class_type": "BasicScheduler", "inputs": {"model": model, "scheduler": "simple", "steps": steps, "denoise": 1.0}}
        g["15"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": t["seed"]}}
        g["16"] = {"class_type": "MiniMaxH3TurboSampler", "inputs": {}}
        g["8"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["15", 0], "guider": ["7", 0], "sampler": ["16", 0], "sigmas": ["14", 0], "latent_image": ["6", 1]}}
    else:
        g["7"] = {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": cond}}
        g["8"] = {"class_type": "KSampler", "inputs": {"model": model, "seed": t["seed"], "steps": steps, "cfg": 1.0, "sampler_name": "euler", "scheduler": "normal",
                  "positive": cond, "negative": ["7", 0], "latent_image": ["6", 1], "denoise": 1.0}}
    return g


def do_print():
    want = set(sys.argv[2:])
    for t in tasks(want):
        print(f"=== 段 {t['id']}：帧 {t['first']}–{t['last']}（{t['length']} 帧，{t['length'] / FPS:.2f} 秒）"
              f"  锚点 {t['anchors'] or '无'}  控制 {'强度 %.2f，管到 %.0f%%' % (t['strength'], t['control_end'] * 100) if t['control'] else '不用'}")
        for f in (t["first"], *t["anchors"], t["last"]):
            k = key(f); print(f"   f{f}: {k.relative_to(ROOT) if k else '✗ 还没有关键帧'}")
        print(t["prompt"], "\n")


def do_run():
    steps = int(opt("--steps", "8")); c = h3.conf(); T = tasks(only())
    redo = set(opt("--redo", "").split(",")) - {""}
    if redo: T = [t for t in tasks(redo)]
    (ROOT / "gen").mkdir(exist_ok=True)
    todo = []
    for t in T:
        out = ROOT / f"gen/{t['id']}.mp4"
        if out.exists() and t["seg"] in redo:
            old = ROOT / "gen/_old"; old.mkdir(exist_ok=True); out.rename(old / f"{t['id']}_{time.strftime('%m%d_%H%M%S')}.mp4")
        if out.exists(): print(f"  {t['id']}: 已有，跳过"); continue
        miss = [f for f in (t["first"], *t["anchors"], t["last"]) if not key(f)]
        if miss: print(f"  {t['id']}: ✗ 缺关键帧 {miss}（先跑 art.py keys）"); continue
        if t["control"] and not (ROOT / f"ctrl/{t['seg']}.mp4").exists(): print(f"  {t['id']}: ✗ 没有 ctrl/{t['seg']}.mp4（先跑 control.py depth / split）"); continue
        if t["control"] and t["keep_scene"] and not (ROOT / f"ctrl/{t['seg']}_mask.mp4").exists():
            print(f"  {t['id']}: ✗ keep_scene 要 ctrl/{t['seg']}_mask.mp4（先跑 control.py people，再 control.py split）"); continue
        todo.append(t)
    if not todo: print("没有要跑的"); return
    ports = h3.start_servers(min(len(todo), int(opt("--gpus", str(len(c["ports"]))))))
    if opt("--port"): ports = [int(opt("--port"))]            # 指定用哪个实例（做对比试验时两张卡各跑一个）
    busy = h3.queue_ids(ports)
    if busy and not flag("--allow-busy"):
        sys.exit(f"H3 机器的队列里已经有 {len(busy)} 个任务（可能是别人的）。等它跑完，或问过用户后加 --allow-busy")
    root = h3.comfy(); h3.rsh(f"mkdir -p {root}/input/{JOB}")
    sent = set()
    for t in todo:
        for f in (t["first"], *t["anchors"], t["last"]):
            if f not in sent: h3.put(key(f), f"{root}/input/{JOB}/{keyname(f)}.png"); sent.add(f)
        if t["control"]: h3.put(ROOT / f"ctrl/{t['seg']}.mp4", f"{root}/input/{JOB}/ctrl_{t['seg']}.mp4")
        if t["control"] and t["keep_scene"]:
            for name in ("mask", "src"): h3.put(ROOT / f"ctrl/{t['seg']}_{name}.mp4", f"{root}/input/{JOB}/{name}_{t['seg']}.mp4")
    log = ROOT / "gen/state.json"; state = json.loads(log.read_text()) if log.exists() else {}
    run = {}
    for i, t in enumerate(todo):
        port = ports[i % len(ports)]
        imgs = [hashlib.md5(key(f).read_bytes()).hexdigest()[:10] for f in (t["first"], *t["anchors"], t["last"])]     # 关键帧重做过，就不算同一个任务
        sig = h3.hash_of({**{k: t[k] for k in ("prompt", "first", "last", "anchors", "length", "seed", "strength", "control_end", "control", "keep_scene", "grow")}, "imgs": imgs}) + f"-{steps}"
        prev = state.get(t["id"], {})
        if prev.get("sig") == sig and prev.get("prompt_id") and t["seg"] not in redo:      # 上次投过同样的任务：还在队列里或已经跑完，就接着等，不重复投
            pp, ppid = prev["port"], prev["prompt_id"]
            if ppid in h3.queue_ids([pp]) or (h3.api(pp, f"/history/{ppid}") or {}).get(ppid):
                run[t["id"]] = (pp, ppid, time.time()); print(f"  接上次的任务 {t['id']}（:{pp}）", flush=True); continue
        pid = h3.submit(port, workflow(c, t, steps), JOB)
        run[t["id"]] = (port, pid, time.time())
        state[t["id"]] = {"prompt_id": pid, "port": port, "sig": sig, "steps": steps, "seed": t["seed"], "strength": t["strength"], "control_end": t["control_end"],
                          "control": t["control"], "anchors": t["anchors"], "at": time.strftime("%F %T")}
        log.write_text(json.dumps(state, ensure_ascii=False, indent=1))
        print(f"  已入队 {t['id']} → :{port}（{t['length']} 帧 · {steps} 步 · 锚点 {len(t['anchors'])} · 控制 {'开' if t['control'] else '关'}）", flush=True)
    bad = 0; t0 = time.time()
    while run:
        time.sleep(10)
        for tid, (port, pid, at) in list(run.items()):
            h = (h3.api(port, f"/history/{pid}") or {}).get(pid)
            if not h: continue
            del run[tid]; st = h.get("status", {})
            files = h3.outputs_of(h)
            if st.get("status_str") == "error" or not files:
                msgs = [m[1] for m in st.get("messages", []) if m[0] == "execution_error"]
                print(f"  ✗ {tid}：" + (json.dumps({k: msgs[-1].get(k) for k in ('node_type', 'exception_message')}, ensure_ascii=False)[:900] if msgs else "没有输出"), flush=True)
                bad += 1; continue
            h3.get(f"{root}/output/{files[-1]}", ROOT / f"gen/{tid}.mp4")
            state.setdefault(tid, {})["seconds"] = round(time.time() - t0); log.write_text(json.dumps(state, ensure_ascii=False, indent=1))
            print(f"  ✓ {tid}（开跑后 {time.time() - t0:.0f} 秒）→ gen/{tid}.mp4", flush=True)
    sys.exit(1 if bad else 0)


def do_cancel():
    """把还在排队的任务从 ComfyUI 队列里撤掉（只撤这个工程自己投的；已经在跑的撤不掉，等它跑完）"""
    want = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else set()
    log = ROOT / "gen/state.json"; state = json.loads(log.read_text()) if log.exists() else {}
    for tid, st in state.items():
        if want and tid not in want: continue
        q = h3.api(st["port"], "/queue") or {}
        if any(x[1] == st["prompt_id"] for x in q.get("queue_pending", [])):
            h3.api(st["port"], "/queue", {"delete": [st["prompt_id"]]}); st["prompt_id"] = None; print(f"  已撤掉 {tid}（:{st['port']}）")
        elif any(x[1] == st["prompt_id"] for x in q.get("queue_running", [])): print(f"  {tid} 正在跑，撤不掉")
    log.write_text(json.dumps(state, ensure_ascii=False, indent=1))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "print": do_print()
    elif cmd == "cancel": do_cancel()
    elif cmd == "run": do_run()
    elif cmd == "down": h3.down()
    else: sys.exit(__doc__)


if __name__ == "__main__":
    main()
