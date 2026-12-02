#!/usr/bin/env python3
"""用 Open Design 媒体接口上的视频模型（MAGI-2、Wan、Seedance…）逐段生成：没有自己的 H3 机器时的另一条路。在工程根目录跑。

  python3 gen_od.py models                                  这个密钥能用哪些视频模型，各自支持的时长、比例、参考图数
  python3 gen_od.py print [01 02]                           看每段的提示词、首尾帧、会生成几秒、变速多少
  python3 gen_od.py run [--only 01,02] [--redo 03] [--model magi-2] [--jobs 4] [--refs]
  python3 gen_od.py run --retime                            不重新生成，只把已有的原始片段重新变速对齐（改了脚本或 plan 里的 rest 之后）

project.json 写 "engine": "opendesign"，可选 "model": "magi-2"（默认）。
密钥放环境变量 OPENDESIGN_API_KEY，或者用户配置里 opendesign.env_file 指向的文件（里面一行 OPENDESIGN_API_KEY=...）。密钥不进工程、不进仓库。

和 gen.py（H3）的区别：
- 只有首帧 + 尾帧，没有控制视频，也没有段内锚点：两张关键帧之间的动作是模型自己编的。所以段要切短，每个节拍一张关键帧，一段只讲一件事。
- 模型只出固定的几种时长（MAGI-2 是 4 或 5 秒）。脚本挑不短于这一段的最短时长，生成后变速到这一段在原片里的长度，首尾帧还是落在原来的帧号上。
- 按秒计费。同样的任务不会重复提交：gen/od_state.json 记着任务号，中断了再跑一次 run 会接着等，不会多扣钱。
- 工作区有并发上限：超了接口返回 429，脚本等一会儿再交，不用管。

--refs：把这一段首尾帧里出现的定妆图也当参考图传上去（模型支持多张参考图时）。默认不传：首尾帧里已经有这些角色了。
"""
import hashlib, json, os, re, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path
from common import ROOT, FPS, config, project, size, plan, load, keyname, opt, flag, only, ffmpeg, probe

P = project(); W, H = size(P); WORLD = load("world.json")
BASE = os.environ.get("OPENDESIGN_BASE_URL", "https://amr-link.open-design.ai").rstrip("/")
MODEL = opt("--model") or P.get("model", "magi-2")
STATE = ROOT / "gen/od_state.json"
CAM_DEFAULT = "The camera move is smooth and continuous."


# ---------------- 接口 ----------------
def api_key():
    k = os.environ.get("OPENDESIGN_API_KEY")
    f = config().get("opendesign", {}).get("env_file")
    if not k and f and Path(f).expanduser().exists():
        m = re.search(r"^\s*OPENDESIGN_API_KEY\s*=\s*['\"]?([^'\"\s]+)", Path(f).expanduser().read_text(), re.M)
        k = m[1] if m else None
    if not k:
        sys.exit("没有 Open Design 的密钥。设环境变量 OPENDESIGN_API_KEY，或在用户配置里写 opendesign.env_file（指向一个含 OPENDESIGN_API_KEY=... 的文件）。")
    return k


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None


def http(method, url, data=None, headers=None, timeout=120, redirect=True):
    """→ (状态码, 响应体 bytes, 响应头)。连不上返回 (0, 错误信息, {})"""
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    opener = urllib.request.build_opener() if redirect else urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(req, timeout=timeout) as r: return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e: return e.code, e.read(), dict(e.headers)
    except (urllib.error.URLError, OSError) as e: return 0, str(e).encode(), {}


def api(method, path, body=None, idem=None, timeout=120):
    h = {"Authorization": f"Bearer {api_key()}"}
    data = None
    if body is not None: data = json.dumps(body, ensure_ascii=False).encode(); h["Content-Type"] = "application/json"
    elif method == "POST": data = b""
    if idem: h["Idempotency-Key"] = idem
    code, raw, _ = http(method, BASE + path, data, h, timeout)
    try: return code, json.loads(raw)
    except ValueError: return code, {"error": raw.decode("utf-8", "replace")[:300]}


def new_idem():
    return "vela_" + uuid.uuid4().hex      # 官方客户端的格式。带横线的 UUID 会被接口当成 invalid_request 拒掉


def video_models():
    code, r = api("GET", "/api/v1/media/models")
    if code != 200: sys.exit(f"查模型失败（HTTP {code}）：{r.get('error')}")
    return {m["model"]: m for m in r.get("models", []) if m.get("kind") == "video"}


def caps():
    ms = video_models()
    if MODEL not in ms: sys.exit(f"这个密钥下没有视频模型 {MODEL}。能用的：{', '.join(ms)}")
    return ms[MODEL].get("capabilities", {}), ms[MODEL].get("description", "")


# ---------------- 状态 ----------------
def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {"assets": {}, "segs": {}}


def save_state(st):
    STATE.parent.mkdir(exist_ok=True); STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1))


# ---------------- 帧 ----------------
def key_file(f):
    """这一帧传给模型的图。优先级：keys/user > keys/raw 的原始分辨率（出图模型给的比工程尺寸大，裁成同样的构图）> keys/new"""
    n = keyname(f)
    u = ROOT / f"keys/user/{n}.png"
    if u.exists(): return u
    new, raw = ROOT / f"keys/new/{n}.png", ROOT / f"keys/raw/{n}.png"
    if not new.exists(): return None
    if not raw.exists() or WORLD.get("keep_scene"): return new
    out = ROOT / f"gen/od_frames/{n}.jpg"
    if out.exists() and out.stat().st_mtime >= raw.stat().st_mtime: return out
    from PIL import Image
    im = Image.open(raw).convert("RGB"); w, h = im.size
    if W / H < w / h: nw = round(h * W / H); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = round(w * H / W); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    if im.width < W: return new
    out.parent.mkdir(parents=True, exist_ok=True); im.save(out, quality=95)
    return out


def upload(path, st):
    """图片 → 资产号。三步：要上传地址 → PUT 文件 → commit。同一个文件 6 小时内不重复传"""
    data = Path(path).read_bytes(); sha = hashlib.sha1(data).hexdigest()
    a = st["assets"].get(sha)
    if a and time.time() - a["at"] < 6 * 3600 and api("GET", f"/api/v1/media/assets/{a['id']}")[1].get("status") == "ready": return a["id"]
    mime = "image/png" if str(path).lower().endswith(".png") else "image/jpeg"
    code, r = api("POST", "/api/v1/media/uploads", {"size_bytes": len(data), "mime_type": mime})
    if code not in (200, 201) or not r.get("upload_url"): sys.exit(f"要上传地址失败（HTTP {code}）：{r.get('error')}")
    for _ in range(3):
        c2, body, _h = http("PUT", r["upload_url"], data, {"Content-Type": mime}, 300)
        if c2 in (200, 201, 204): break
        time.sleep(3)
    else: sys.exit(f"上传 {Path(path).name} 失败（HTTP {c2}）：{body[:200]!r}")
    c3, r3 = api("POST", f"/api/v1/media/uploads/{r['asset_id']}/commit")
    if c3 not in (200, 201) or r3.get("status") != "ready": sys.exit(f"提交 {Path(path).name} 失败（HTTP {c3}）：{r3}")
    st["assets"][sha] = {"id": r["asset_id"], "at": time.time(), "file": str(Path(path).relative_to(ROOT))}; save_state(st)
    return r["asset_id"]


# ---------------- 任务 ----------------
def style_of(s):
    stl = s.get("style")
    return WORLD.get("styles", {}).get(stl, stl) if stl else WORLD["style"]


def flow_of(i, segs):
    """接缝处的运动要连得上：这一段的前后还有别的段时，告诉模型开头已经在动、结尾不要停。
    段上写 "rest": "start" / "end" / "both" 表示原片在那一头本来就是静止的（主体被接住、镜头停下）。"""
    s = segs[i]; rest = s.get("rest", "")
    out = []
    if i > 0 and not s.get("cut") and rest not in ("start", "both"):
        out.append("This is the middle of a longer shot: in the very first frame the camera and the action are already moving at full speed; there is no start from rest and no acceleration.")
    if i < len(segs) - 1 and not segs[i + 1].get("cut") and rest not in ("end", "both"):
        out.append("The motion carries straight through the last frame at the same speed: the camera does not slow down, ease out or settle at the end, because the shot continues after it.")
    return " ".join(out)


def prompt_for(s, flow=""):
    return (f"{style_of(s)}. One continuous unbroken shot with no cuts. The video begins exactly on the first-frame image and ends exactly on the last-frame image. "
            f"{s.get('cam', CAM_DEFAULT)} {s.get('desc', '')} {flow} "
            "People, costumes, props and buildings keep the look they have in the first and last frames. Nobody speaks. "
            "No subtitles, captions, logos, watermarks or on-screen text of any kind appear. "
            f"Sound: {s.get('sound', WORLD.get('sound', 'natural ambience that fits the scene'))} No music.").replace("  ", " ")


def pick(values, want):
    """不短于 want 秒的最短时长；都不够长就用最长的"""
    vs = sorted(values); ok = [v for v in vs if v >= want - 0.25]
    return ok[0] if ok else vs[-1]


def nearest_ratio(values):
    best, bd = None, 9
    for v in values:
        m = re.match(r"^(\d+):(\d+)$", v)
        if not m: continue
        d = abs(int(m[1]) / int(m[2]) - W / H)
        if d < bd: best, bd = v, d
    return best


def tasks(C, names=()):
    D = plan(); want = only() | set(names); out = []
    by_f = {k["f"]: k for k in D["keys"]}
    for i, s in enumerate(D["segments"]):
        if want and s["id"] not in want: continue
        a, b = s["start"], s["start"] + s["len"] - 1
        fa, fb = key_file(a), key_file(b)
        if not fa or not fb: sys.exit(f"段 {s['id']} 缺首帧或尾帧的关键帧（f{a} / f{b}）：plan.json 的 keys 里要有，并跑过 art.py keys")
        secs = (s["len"] - 1) / FPS
        refs = []
        if flag("--refs"):
            for cid in dict.fromkeys(by_f.get(a, {}).get("cast", []) + by_f.get(b, {}).get("cast", [])):
                p = ROOT / f"cast/{cid}.png"
                if p.exists(): refs.append(p)
            refs = refs[:max(0, C.get("max_input_images", 2) - 2)]
        out.append({"id": s["id"], "len": s["len"], "secs": secs, "first": fa, "last": fb, "refs": refs, "prompt": prompt_for(s, flow_of(i, D["segments"])), "keep_tail": s.get("rest") in ("end", "both") or i == len(D["segments"]) - 1,
                    "duration": pick(C.get("durations", {}).get("values", [5]), secs)})
    if not out: sys.exit("没有要跑的段（--only 写的段名对吗）")
    return out


def sig_of(t):
    h = hashlib.sha1()
    for x in (MODEL, t["prompt"], str(t["duration"]), *(hashlib.sha1(Path(p).read_bytes()).hexdigest() for p in (t["first"], t["last"], *t["refs"]))): h.update(x.encode())
    return h.hexdigest()[:16]


def tail_hold(raw):
    """模型常常提前几帧就到了尾帧，然后停在那儿不动（实测 MAGI-2 每段结尾有 6–8 帧几乎静止）。接起来每个接缝都会顿一下。
    → 返回"真正到达尾帧"的那一帧的序号：它后面那些不动的帧不要。"""
    import subprocess, numpy as np
    w, h = 96, 72
    buf = subprocess.run(["ffmpeg", "-v", "error", "-i", str(raw), "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    A = np.frombuffer(buf, dtype=np.uint8).astype(np.float32).reshape(-1, h * w)
    if len(A) < 12: return len(A) - 1
    d = np.abs(A[1:] - A[:-1]).mean(axis=1); still = max(0.6, 0.08 * float(np.median(d)))
    e = len(A) - 1
    while e > len(A) // 2 and d[e - 1] < still: e -= 1          # 从最后一帧往前退，直到画面还在动的地方
    return e


def retime(raw, out, n, keep_tail=False):
    """模型给的片段（固定时长、它自己的帧率）→ 这一段在原片里的长度：n 帧、24fps，第一帧和最后一帧对齐。
    结尾停住不动的那几帧先去掉（keep_tail：原片这里本来就是静止的，不去）。"""
    i = probe(raw); last = round(i["duration"] * i["fps"]) - 1
    e = last if keep_tail else min(last, tail_hold(raw))
    k = ((n - 1) / FPS) / (e / i["fps"])
    vf = f"trim=end_frame={e + 1},setpts=(PTS-STARTPTS)*{k:.6f},fps={FPS},tpad=stop_mode=clone:stop_duration=1"
    args = ["-i", raw, "-vf", vf, "-frames:v", str(n)]
    if i["audio"]:
        sp, chain = 1 / k, []
        while sp > 2.0: chain.append("atempo=2.0"); sp /= 2
        while sp < 0.5: chain.append("atempo=0.5"); sp *= 2
        chain.append(f"atempo={sp:.6f}")
        args += ["-af", ",".join(chain), "-t", f"{n / FPS:.4f}", "-c:a", "aac", "-b:a", "192k"]
    ffmpeg(*args, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out)
    return 1 / k, last - e


def download(task_id, dst):
    h = {"Authorization": f"Bearer {api_key()}"}
    code, body, hd = http("GET", f"{BASE}/api/v1/media/videos/tasks/{task_id}/content", None, h, 600, redirect=False)
    if code in (301, 302, 303, 307, 308) and hd.get("Location"):       # 成品在存储服务上：跳过去时不带密钥
        code, body, hd = http("GET", hd["Location"], None, {}, 600)
    if code != 200 or len(body) < 10000: return False
    dst.parent.mkdir(exist_ok=True); dst.write_bytes(body); return True


def do_models():
    for name, m in video_models().items():
        c = m.get("capabilities", {})
        print(f"{name}：时长 {sorted(c.get('durations', {}).get('values', []))} 秒，比例 {c.get('ratios', {}).get('values')}，"
              f"分辨率 {c.get('resolutions', {}).get('values')}，最多 {c.get('max_input_images')} 张图\n    {m.get('description', '')}")


def do_print():
    C, desc = caps()
    for t in tasks(C, [a for a in sys.argv[2:] if not a.startswith("--")]):
        print(f"=== 段 {t['id']}：原片 {t['secs']:.2f} 秒（{t['len']} 帧）→ 生成 {t['duration']} 秒，约 {t['duration'] / t['secs']:.2f} 倍速\n"
              f"首帧 {t['first'].relative_to(ROOT)}  尾帧 {t['last'].relative_to(ROOT)}" + (f"  参考 {[p.name for p in t['refs']]}" if t["refs"] else "") + f"\n{t['prompt']}\n")


def do_run():
    C, desc = caps(); T = tasks(C); st = load_state(); redo = set(opt("--redo", "").split(",")) - {""}
    jobs = int(opt("--jobs", "4")); ratio = nearest_ratio(C.get("ratios", {}).get("values", [])); res = C.get("resolutions", {}).get("default")
    print(f"{MODEL}：{desc}\n比例 {ratio}，分辨率 {res}", flush=True)
    pending, running, bad = [], {}, 0
    for t in T:
        t["sig"] = sig_of(t); prev = st["segs"].get(t["id"], {}); raw = ROOT / f"gen/{t['id']}_raw.mp4"
        same = prev.get("sig") == t["sig"] and t["id"] not in redo
        if same and raw.exists() and prev.get("status") == "succeeded":
            if not (ROOT / f"gen/{t['id']}.mp4").exists() or flag("--retime"): retime(raw, ROOT / f"gen/{t['id']}.mp4", t["len"], t["keep_tail"])
            print(f"  = {t['id']} 已经生成过，跳过", flush=True)
        elif same and prev.get("task_id") and prev.get("status") not in ("failed", "cancelled"):
            running[t["id"]] = t; t["task_id"] = prev["task_id"]; print(f"  … {t['id']} 上次交过（任务 {prev['task_id']}），接着等", flush=True)
        else:
            idem = prev["idem"] if same and prev.get("status") == "new" and prev.get("idem") else new_idem()      # 上次交到一半断了：沿用幂等键，接口不会建第二个任务
            st["segs"][t["id"]] = {"sig": t["sig"], "idem": idem, "status": "new", "model": MODEL, "duration": t["duration"]}; save_state(st); pending.append(t)
    print(f"共 {len(T)} 段：这次要新生成 {len(pending)} 段、{sum(t['duration'] for t in pending)} 秒（按秒计费），接着等 {len(running)} 段，其余已有", flush=True)
    wait_until, told = 0, False
    while pending or running:
        while pending and len(running) < jobs and time.time() >= wait_until:
            t = pending[0]; rec = st["segs"][t["id"]]
            imgs = [{"asset_id": upload(t["first"], st), "role": "first_frame"}, {"asset_id": upload(t["last"], st), "role": "last_frame"}]
            imgs += [{"asset_id": upload(p, st), "role": "reference"} for p in t["refs"]]
            body = {"model": MODEL, "prompt": t["prompt"], "images": imgs, "duration": t["duration"]}
            if ratio: body["ratio"] = ratio
            if res: body["resolution"] = res
            code, r = api("POST", "/api/v1/media/videos/tasks", body, idem=rec["idem"])     # 连接断了重发时用同一个幂等键，不会重复扣费
            tid = r.get("task_id") or r.get("id")
            if code == 429:
                if not told: print(f"  并发已满（{len(running)} 个在跑），等空位再交剩下的 {len(pending)} 段", flush=True); told = True
                wait_until = time.time() + 20; break
            if code in (0, 500, 502, 503, 504, 520, 522, 524): wait_until = time.time() + 15; print(f"  {t['id']} 提交时接口出错（HTTP {code}），稍后用同一个幂等键重试", flush=True); break
            pending.pop(0)
            if code not in (200, 201, 202) or not tid:
                print(f"  ✗ {t['id']} 提交被拒（HTTP {code}）：{r.get('error') or r}", flush=True); rec["status"] = "rejected"; save_state(st); bad += 1
                if code == 402: sys.exit("余额不足，后面的段没有提交。")
                continue
            t["task_id"] = tid; running[t["id"]] = t; rec.update(task_id=tid, status="queued", at=time.strftime("%F %T")); save_state(st)
            print(f"  已提交 {t['id']}（{t['duration']} 秒，任务 {tid}）", flush=True)
        time.sleep(10)
        for sid, t in list(running.items()):
            code, r = api("GET", f"/api/v1/media/videos/tasks/{t['task_id']}"); status = r.get("status")
            if status not in ("succeeded", "failed", "cancelled"): continue
            del running[sid]; rec = st["segs"][sid]; rec["status"] = status; save_state(st); told = False
            if status != "succeeded": print(f"  ✗ {sid} {status}：{json.dumps(r, ensure_ascii=False)[:300]}", flush=True); bad += 1; continue
            raw = ROOT / f"gen/{sid}_raw.mp4"
            if not download(t["task_id"], raw): print(f"  ✗ {sid} 生成好了但下载失败，再跑一次 run 会重新下", flush=True); rec["status"] = "queued"; save_state(st); bad += 1; continue
            sp, cut = retime(raw, ROOT / f"gen/{sid}.mp4", t["len"], t["keep_tail"]); rec["speed"] = round(sp, 2); save_state(st)
            print(f"  ✓ {sid} → gen/{sid}.mp4（{sp:.2f} 倍速" + (f"，去掉结尾停住的 {cut} 帧" if cut else "") + f"，原始片段 gen/{sid}_raw.mp4）", flush=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"models": do_models, "print": do_print, "run": do_run}.get(cmd, lambda: sys.exit(__doc__))()
