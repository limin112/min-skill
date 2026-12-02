#!/usr/bin/env python3
"""engine = manual，或用户自己接的平台（用户配置 engines.<名字>.command）。一般不直接跑，用 gen.py。在工程根目录跑。

  python3 gen.py print [01 02]                     每段的提示词、首尾帧、要生成几秒
  python3 gen.py run [--only 01,02] [--redo 03]    见下
  python3 gen.py run --retime                      不重新生成，只把已有的原始片段重新变速对齐

manual（什么平台都行，网页也行）：
  run 给每段写一个包 gen/pack/<段>/：first.*（首帧）、last.*（尾帧）、prompt.txt、说明.txt，有的话还有 control.mp4（白模）、
  anchor_fNNNN.*（段内锚点）、ref_*.png（定妆图，加 --refs）。用户拿去任何平台生成，把结果放进这个包里（文件名随便），
  再跑一次 run：脚本把它收成 gen/<段>_raw.mp4，变速对齐成 gen/<段>.mp4。关键帧或提示词改过的段，旧片子会挪进 gen/_old/、包会重写。

自己接的平台（configure.py --engine <名字> --command '...'）：
  run 给每段跑一次这条命令，命令把片子写到 {out}。能用的占位符：
    {first} {last}      首帧、尾帧的图片路径
    {prompt} {prompt_file}   提示词（一个参数）/ 存着提示词的文件
    {seconds} {frames} {fps} {width} {height}   要多长、多大（配置里有 durations 时 {seconds} 是挑好的那一档）
    {control}           这一段的白模视频（命令里写了它，就当这个平台是照控制视频逐帧生成的：不去尾、不挑时长）
    {refs}              定妆图路径，逗号隔开（加 --refs 时）    {model} project.json 的 model    {id} 段名    {out} 结果写到哪
  命令退出码非 0 或没写出 {out} 算失败，日志在 gen/log/<段>.log。密钥由命令自己从环境变量读；配置里的 env_file 会先载入。
"""
import json, math, os, re, shlex, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from common import ROOT, FPS, project, size, load, opt, flag, engine, keyname
import segs

P = project(); W, H = size(P); WORLD = load("world.json"); E = engine()
STATE = ROOT / "gen/any_state.json"
VIDEO = (".mp4", ".mov", ".webm", ".mkv", ".m4v")


def load_state(): return json.loads(STATE.read_text()) if STATE.exists() else {}
def save_state(st): STATE.parent.mkdir(exist_ok=True); STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1))


def tasks(names=()):
    exact = E["type"] == "command" and E.get("control")
    return segs.tasks(E, W, H, WORLD, names, durations=None if exact else E.get("durations"), max_refs=int(E.get("max_refs", 4)))


def retire(sid):
    """旧片子不删，挪进 gen/_old/"""
    old = ROOT / "gen/_old"; stamp = time.strftime("%m%d_%H%M%S")
    for p in (ROOT / f"gen/{sid}_raw.mp4", ROOT / f"gen/{sid}.mp4"):
        if p.exists(): old.mkdir(parents=True, exist_ok=True); p.rename(old / f"{p.stem}_{stamp}.mp4")


def finish(t, st):
    raw, out = ROOT / f"gen/{t['id']}_raw.mp4", ROOT / f"gen/{t['id']}.mp4"
    if out.exists() and out.stat().st_mtime >= raw.stat().st_mtime and not flag("--retime"):
        print(f"  = {t['id']} 已有", flush=True); return
    sp, cut = segs.retime(raw, out, t["len"], t["keep_tail"])
    st.setdefault(t["id"], {})["speed"] = round(sp, 2); save_state(st)
    print(f"  ✓ {t['id']} → gen/{t['id']}.mp4" + (f"（{sp:.2f} 倍速" + (f"，去掉结尾停住的 {cut} 帧" if cut else "") + "）" if abs(sp - 1) > 0.02 or cut else ""), flush=True)


# ---------------- manual ----------------
def write_pack(t):
    d = ROOT / f"gen/pack/{t['id']}"; d.mkdir(parents=True, exist_ok=True)
    for old in d.iterdir():                       # 上一版的首尾帧、锚点、参考图清掉；用户放进来的视频留着
        if old.suffix.lower() not in VIDEO or old.name == "control.mp4": old.unlink()
    shutil.copy(t["first"], d / f"first{t['first'].suffix}"); shutil.copy(t["last"], d / f"last{t['last'].suffix}")
    (d / "prompt.txt").write_text(t["prompt"] + "\n")
    lines = [f"段 {t['id']}：这一段在原片里是 {t['secs']:.2f} 秒（{t['len']} 帧）。",
             f"1. 在你用的平台上选「首尾帧」模式：首帧 first{t['first'].suffix}，尾帧 last{t['last'].suffix}，提示词 prompt.txt，比例 {W // math.gcd(W, H)}:{H // math.gcd(W, H)}。",
             f"2. 时长选不短于 {t['secs']:.1f} 秒的最短一档（多出来的会变速对齐回去；比 {t['secs'] * segs.FAST:.0f} 秒还长就太多了）。",
             "3. 生成的视频放进这个文件夹，文件名随便。然后再跑一次 gen.py run。"]
    if t["control"]:
        shutil.copy(t["control"], d / "control.mp4")
        lines.append("可选：control.mp4 是原片这一段的深度白模。平台能吃控制视频（深度 / 视频转视频）时带上，动作和节奏会更贴原片。")
    for f in t["anchors"]:
        k = segs.key_file(f, W, H, WORLD)
        if k: shutil.copy(k, d / f"anchor_{keyname(f)}{k.suffix}"); lines.append(f"可选：anchor_{keyname(f)}{k.suffix} 是这一段第 {(f - t['start']) / FPS:.2f} 秒的画面，平台支持中间帧时放上。")
    for p in t["refs"]:
        shutil.copy(p, d / f"ref_{p.name}"); lines.append(f"可选：ref_{p.name} 是定妆图，平台支持参考图时带上。")
    (d / "说明.txt").write_text("\n".join(lines) + "\n")


def incoming(sid):
    """用户放进包里的片子（最新的一个）"""
    d = ROOT / f"gen/pack/{sid}"
    fs = [p for p in d.iterdir() if p.suffix.lower() in VIDEO and p.name != "control.mp4"] if d.exists() else []
    return max(fs, key=lambda p: p.stat().st_mtime) if fs else None


def run_manual(T, redo):
    st = load_state(); waiting = []
    for t in T:
        sig = segs.sig_of(t); rec = st.get(t["id"], {}); raw = ROOT / f"gen/{t['id']}_raw.mp4"
        if rec.get("sig") != sig or t["id"] in redo:
            stale = bool(rec.get("sig")) or t["id"] in redo
            if stale:                                 # 关键帧或提示词改过：旧片子和旧包里的结果都不算数了
                retire(t["id"]); inc = incoming(t["id"])
                while inc:
                    (ROOT / "gen/_old").mkdir(parents=True, exist_ok=True)
                    inc.rename(ROOT / f"gen/_old/{t['id']}_pack_{time.strftime('%m%d_%H%M%S')}_{inc.name}"); inc = incoming(t["id"])
            write_pack(t); st[t["id"]] = {"sig": sig, "at": time.strftime("%F %T")}; save_state(st)
            if stale: print(f"  ↻ {t['id']} 的关键帧或提示词变了：包已重写，旧片子在 gen/_old/", flush=True)
        inc = incoming(t["id"])
        if inc and (not raw.exists() or inc.stat().st_mtime > raw.stat().st_mtime): shutil.copy(inc, raw)
        if raw.exists(): finish(t, st)
        else: waiting.append(t)
    for t in T:
        for m in segs.notes(t, E): print(f"  ⚠ 段 {t['id']}：{m}", flush=True)
    if waiting:
        print(f"\n还差 {len(waiting)} 段（共 {sum(t['secs'] for t in waiting):.0f} 秒的画面）。每段一个包，照里面的 说明.txt 做：")
        for t in waiting: print(f"  gen/pack/{t['id']}/   {t['secs']:.2f} 秒")
        print("片子放回各自的包里后，再跑一次 gen.py run。")
    else: print("各段都齐了：finish.py cut")


# ---------------- 自己接的命令 ----------------
def load_env():
    env = dict(os.environ); f = E.get("env_file")
    if f and Path(f).expanduser().exists():
        for m in re.finditer(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*['\"]?([^'\"\n]*)['\"]?\s*$", Path(f).expanduser().read_text(), re.M):
            env.setdefault(m[1], m[2])
    return env


def argv_for(t, out):
    (ROOT / "gen/log").mkdir(parents=True, exist_ok=True); pf = ROOT / f"gen/log/{t['id']}_prompt.txt"; pf.write_text(t["prompt"])
    v = {"first": t["first"], "last": t["last"], "prompt": t["prompt"], "prompt_file": pf, "seconds": t["duration"], "frames": t["len"], "fps": FPS,
         "width": W, "height": H, "control": t["control"] or "", "refs": ",".join(str(p) for p in t["refs"]), "model": P.get("model", ""), "id": t["id"], "out": out}
    return [re.sub(r"\{(\w+)\}", lambda m: str(v[m[1]]) if m[1] in v else m[0], a) for a in shlex.split(E["command"])]


def one(t, env):
    raw = ROOT / f"gen/{t['id']}_raw.mp4"; tmp = ROOT / f"gen/{t['id']}_raw.part.mp4"; tmp.unlink(missing_ok=True)
    log = ROOT / f"gen/log/{t['id']}.log"; argv = argv_for(t, tmp)
    try:
        with open(log, "w") as lf: r = subprocess.run(argv, cwd=ROOT, env=env, stdout=lf, stderr=subprocess.STDOUT).returncode
    except OSError as e: return f"命令跑不起来（{argv[0]}）：{e}"
    if r != 0 or not tmp.exists() or tmp.stat().st_size < 10000:
        tail = log.read_text(errors="ignore").strip().splitlines()[-3:]
        return f"退出码 {r}" + ("" if tmp.exists() else "，没有写出 {out}") + (f"：{' / '.join(tail)[:300]}" if tail else "") + f"（gen/log/{t['id']}.log）"
    tmp.rename(raw); return None


def run_command(T, redo):
    st = load_state(); todo = []; env = load_env()
    for t in T:
        t["sig"] = segs.sig_of(t, E["name"], E["command"], P.get("model", "")); rec = st.get(t["id"], {}); raw = ROOT / f"gen/{t['id']}_raw.mp4"
        if E.get("control") and not t["control"]: sys.exit(f"段 {t['id']} 没有 ctrl/{t['id']}.mp4：这条命令要控制视频，先跑 control.py depth / split")
        if raw.exists() and rec.get("sig") == t["sig"] and t["id"] not in redo: finish(t, st)
        else:
            if raw.exists() or (ROOT / f"gen/{t['id']}.mp4").exists(): retire(t["id"])
            todo.append(t)
    for t in T:
        for m in segs.notes(t, E): print(f"  ⚠ 段 {t['id']}：{m}", flush=True)
    if flag("--retime") or not todo: return 0
    print(f"{E['name']}：要生成 {len(todo)} 段、共 {sum(t['duration'] for t in todo):.0f} 秒，同时跑 {E['jobs']} 个", flush=True)
    bad = 0
    with ThreadPoolExecutor(max_workers=max(1, int(opt("--jobs", str(E["jobs"]))))) as ex:
        fut = {ex.submit(one, t, env): t for t in todo}
        for f in as_completed(fut):
            t = fut[f]; err = f.result()
            if err: print(f"  ✗ {t['id']} {err}", flush=True); bad += 1; continue
            st[t["id"]] = {"sig": t["sig"], "at": time.strftime("%F %T")}; save_state(st); finish(t, st)
    return bad


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "print": segs.show(tasks([a for a in sys.argv[2:] if not a.startswith("--")]), E)
    elif cmd == "run":
        redo = set(opt("--redo", "").split(",")) - {""}; T = tasks(redo)
        sys.exit(1 if (run_manual if E["type"] == "manual" else run_command)(T, redo) else 0)
    else: sys.exit(__doc__)


if __name__ == "__main__":
    main()
