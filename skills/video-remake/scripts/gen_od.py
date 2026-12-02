#!/usr/bin/env python3
"""engine = opendesign：Open Design 媒体接口上的视频模型（按秒计费）。一般不直接跑，用 gen.py（它按 project.json 的 engine 转过来）。

  python3 gen.py models                                  这个密钥能用哪些视频模型，各自支持的时长、比例、参考图数
  python3 gen.py print [01 02]                           看每段的提示词、首尾帧、会生成几秒、变速多少
  python3 gen.py run [--only 01,02] [--redo 03] [--model <模型名>] [--jobs 4] [--refs]
  python3 gen.py run --retime                            不重新生成，只把已有的原始片段重新变速对齐（改了 plan 里的 rest 之后）

project.json 可选 "model"（不写就用接口列出的第一个视频模型）。
密钥放环境变量 OPENDESIGN_API_KEY，或者用户配置里 opendesign.env_file 指向的文件（里面一行 OPENDESIGN_API_KEY=...）。密钥不进工程、不进仓库。

- 只有首帧 + 尾帧。模型只出固定的几档时长：脚本挑不短于这一段的最短档，生成后变速到这一段在原片里的长度。
- 同样的任务不会重复提交：gen/od_state.json 记着任务号，中断了再跑一次 run 会接着等，不会多扣钱。
- 工作区有并发上限：超了接口返回 429，脚本等一会儿再交，不用管。
- --refs：把这一段首尾帧里出现的定妆图也当参考图传上去（模型支持多张图时）。默认不传：首尾帧里已经有这些角色了。
"""
import hashlib, json, os, re, sys, time, urllib.error, urllib.request, uuid
from pathlib import Path
from common import ROOT, config, project, size, load, opt, flag, engine
import segs

NEED = not (len(sys.argv) > 1 and sys.argv[1] == "models")          # models 只查接口，不在工程目录里也能跑
P = project() if NEED else (load("project.json", need=False) or {})
W, H = size(P) if NEED else (0, 0); WORLD = load("world.json", need=NEED) or {}
BASE = os.environ.get("OPENDESIGN_BASE_URL", "https://amr-link.open-design.ai").rstrip("/")
E = engine() if NEED else {"name": "opendesign", "type": "opendesign"}; MODEL = opt("--model") or P.get("model")
STATE = ROOT / "gen/od_state.json"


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
    # 这个格式不在公开文档里，是照官方客户端发的请求来的：带横线的 UUID 会被接口当成 invalid_request 拒掉。
    # 哪天提交全部报 400 invalid_request，先查这里。
    return "vela_" + uuid.uuid4().hex


def video_models():
    code, r = api("GET", "/api/v1/media/models")
    if code != 200: sys.exit(f"查模型失败（HTTP {code}）：{r.get('error')}")
    return {m["model"]: m for m in r.get("models", []) if m.get("kind") == "video"}


def caps():
    global MODEL
    ms = video_models()
    if not ms: sys.exit("这个密钥下没有视频模型")
    if not MODEL: MODEL = next(iter(ms))
    if MODEL not in ms: sys.exit(f"这个密钥下没有视频模型 {MODEL}。能用的：{', '.join(ms)}")
    return ms[MODEL].get("capabilities", {}), ms[MODEL].get("description", "")


# ---------------- 状态 ----------------
def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {"assets": {}, "segs": {}}


def save_state(st):
    STATE.parent.mkdir(exist_ok=True); STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1))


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
def tasks(C, names=()):
    return segs.tasks(E, W, H, WORLD, names, durations=C.get("durations", {}).get("values", [5]), max_refs=max(0, C.get("max_input_images", 2) - 2))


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
    print(f"{MODEL}：{desc}\n")
    segs.show(tasks(C, [a for a in sys.argv[2:] if not a.startswith("--")]), E)


def do_run():
    C, desc = caps(); T = tasks(C); st = load_state(); redo = set(opt("--redo", "").split(",")) - {""}
    jobs = int(opt("--jobs", "4")); ratio = nearest_ratio(C.get("ratios", {}).get("values", [])); res = C.get("resolutions", {}).get("default")
    print(f"{MODEL}：{desc}\n比例 {ratio}，分辨率 {res}", flush=True)
    pending, running, bad = [], {}, 0
    for t in T:
        t["sig"] = segs.sig_of(t, MODEL); prev = st["segs"].get(t["id"], {}); raw = ROOT / f"gen/{t['id']}_raw.mp4"
        same = prev.get("sig") == t["sig"] and t["id"] not in redo
        if same and raw.exists() and prev.get("status") == "succeeded":
            if not (ROOT / f"gen/{t['id']}.mp4").exists() or flag("--retime"): segs.retime(raw, ROOT / f"gen/{t['id']}.mp4", t["len"], t["keep_tail"])
            print(f"  = {t['id']} 已经生成过，跳过", flush=True)
        elif same and prev.get("task_id") and prev.get("status") not in ("failed", "cancelled"):
            running[t["id"]] = t; t["task_id"] = prev["task_id"]; print(f"  … {t['id']} 上次交过（任务 {prev['task_id']}），接着等", flush=True)
        else:
            idem = prev["idem"] if same and prev.get("status") == "new" and prev.get("idem") else new_idem()      # 上次交到一半断了：沿用幂等键，接口不会建第二个任务
            st["segs"][t["id"]] = {"sig": t["sig"], "idem": idem, "status": "new", "model": MODEL, "duration": t["duration"]}; save_state(st); pending.append(t)
    for t in T:
        for m in segs.notes(t, E): print(f"  ⚠ 段 {t['id']}：{m}", flush=True)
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
            sp, cut = segs.retime(raw, ROOT / f"gen/{sid}.mp4", t["len"], t["keep_tail"]); rec["speed"] = round(sp, 2); save_state(st)
            print(f"  ✓ {sid} → gen/{sid}.mp4（{sp:.2f} 倍速" + (f"，去掉结尾停住的 {cut} 帧" if cut else "") + f"，原始片段 gen/{sid}_raw.mp4）", flush=True)
    sys.exit(1 if bad else 0)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"models": do_models, "print": do_print, "run": do_run}.get(cmd, lambda: sys.exit(__doc__))()


if __name__ == "__main__":
    main()
