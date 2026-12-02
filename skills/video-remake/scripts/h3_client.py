"""连接用户自己部署的 ComfyUI（engine = h3 用它生成；control.py 用它做深度白模和抠人）：SSH 到 GPU 机器，或者就在本机。

地址全部来自用户配置（configure.py 写入），这里不写任何默认地址。
host 可以是一个 ssh 别名、一组别名（依次试，比如局域网优先、VPN 备用），或 "local"（ComfyUI 就在这台机器上）。
和 ComfyUI 的 HTTP 通信都在那台机器上用 curl 发出去，所以本机不需要能直连它的端口。
"""
import hashlib, json, os, re, shlex, shutil, subprocess, sys, time
from pathlib import Path
from common import config, config_path, SKILL

SSH_OPTS = ["-o", "ConnectTimeout=20", "-o", "ServerAliveInterval=10", "-o", "BatchMode=yes"]
DEFAULTS = {
    "comfy_host": "127.0.0.1",
    "models": {"fl2va": "minimax_h3_fl2va_pruned_int8_convrot.safetensors",
               "control": "minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot.safetensors",   # models/model_patches
               "depth": "depth_anything_3_mono_large.safetensors",                                   # models/geometry_estimation
               "sam3": "sam3.1_multiplex_fp16.safetensors",                                          # models/checkpoints（只在抠人时用）
               "text_encoder": "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
               "video_vae": "minimax_h3_video_vae_fp16.safetensors",
               "audio_vae": "minimax_h3_audio_vae_fp32.safetensors"},
    "accel": {"lora": "minimax_h3_turbo_v4_step600_ema.safetensors", "strength": 1.0},
    "solo_need_mb": 40000,    # 空闲显存够这么多就独占（{dynvram}=0）
    "share_need_mb": 14000,   # 够这么多就共存（{dynvram}=1），再少不在这张卡上起
}
_conf = _host = None


def conf():
    global _conf
    if _conf is None:
        c = config().get("h3", {})
        host = os.environ.get("VIDEO_REMAKE_H3_HOST") or c.get("host")
        if not host or not c.get("comfy_root") or not c.get("ports"):
            sys.exit(f"还没配置自己的 ComfyUI 机器（{config_path()}）。问用户要它的 ssh 别名（或 local）和 ComfyUI 路径，然后：\n"
                     f"  python3 {SKILL}/scripts/configure.py --host <ssh别名|local> --comfy-root <ComfyUI路径> --ports 8188\n"
                     "没有这样的机器也能做：生成视频换一种方式（project.json 的 engine，见 references/engines.md）；"
                     "深度白模和抠人跳过，world.json 写 \"people\": \"source\"。部署见 references/h3-setup.md")
        _conf = {**DEFAULTS, **c, "host": host, "ports": [int(p) for p in c["ports"]],
                 "models": {**DEFAULTS["models"], **c.get("models", {})}, "accel": {**DEFAULTS["accel"], **c.get("accel", {})}}
    return _conf


def comfy(): return conf()["comfy_root"].rstrip("/")
def state_file(): return f"{comfy()}/.video_remake_servers.json"


def host():
    """第一个连得上的地址；local 不走 ssh"""
    global _host
    if _host: return _host
    h = conf()["host"]; cands = h if isinstance(h, list) else [h]
    for c in cands:
        if c == "local": _host = c; return c
        if subprocess.run(["ssh", *SSH_OPTS, "-o", "ConnectTimeout=8", c, "true"], capture_output=True).returncode == 0:
            _host = c; return c
    sys.exit(f"连不上 ComfyUI 机器（试过 {', '.join(cands)}）。检查网络和 ssh 配置，或 python3 {SKILL}/scripts/configure.py --host <别名> 改地址")


def is_local(): return host() == "local"


def rsh(cmd, data=None, check=True):
    args = ["bash", "-c", cmd] if is_local() else ["ssh", *SSH_OPTS, host(), cmd]
    r = subprocess.run(args, input=data, capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f"ComfyUI 机器上的命令失败：{cmd[:120]}\n{r.stderr.strip()[-800:]}")
    return r.stdout


def api(port, path, payload=None):
    url = shlex.quote(f"http://{conf()['comfy_host']}:{port}{path}")
    if payload is None: out = rsh(f"curl -s -m 30 {url}", check=False)
    else: out = rsh(f"curl -s -m 60 -H 'Content-Type: application/json' --data-binary @- {url}", data=json.dumps(payload, ensure_ascii=False), check=False)
    try: return json.loads(out)
    except ValueError: return None


def put(local, remote):
    if is_local(): shutil.copy(local, remote)
    else: subprocess.run(["scp", "-q", *SSH_OPTS, str(local), f"{host()}:{shlex.quote(remote)}"], check=True)


def get(remote, local):
    if is_local(): shutil.copy(remote, local)
    else: subprocess.run(["scp", "-q", *SSH_OPTS, f"{host()}:{shlex.quote(remote)}", str(local)], check=True)


# ---------------- 服务 ----------------
def live_ports():
    return [p for p in conf()["ports"] if api(p, "/system_stats")]


def queue_ids(ports):
    """这些实例上正在跑和排队的任务 id"""
    ids = set()
    for p in ports:
        q = api(p, "/queue") or {}
        ids |= {x[1] for x in q.get("queue_running", []) + q.get("queue_pending", [])}
    return ids


def _mine():
    st = rsh(f"cat {shlex.quote(state_file())} 2>/dev/null", check=False).strip()
    return json.loads(st) if st else {"servers": []}


def _save(mine):
    f = shlex.quote(state_file())
    rsh(f"echo {shlex.quote(json.dumps(mine))} > {f}" if mine["servers"] else f"rm -f {f}", check=False)


def start_servers(n):
    """保证有 n 个实例。优先用已经在跑的；不够且配了 start_command 才自己起（每张卡一个，按空闲显存挑），起了就登记，用完只停登记过的"""
    C = conf(); ports = live_ports()
    if len(ports) >= n: return ports[:n]
    if not C.get("start_command"):
        if ports: print(f"只有 {len(ports)} 个实例在跑（要 {n} 个），没配 start_command，就用这些", flush=True); return ports
        sys.exit(f"ComfyUI 没在跑（查了端口 {C['ports']}）。在那台机器上起好它，或配置 start_command 让脚本来起（见 references/h3-setup.md）")
    q = rsh("nvidia-smi --query-gpu=index,memory.free --format=csv,noheader,nounits")
    free = sorted(((int(b), int(a)) for a, b in (l.split(",") for l in q.strip().splitlines())), reverse=True)
    mine = _mine(); used = {s["gpu"] for s in mine["servers"]}
    for port in C["ports"]:
        if len(ports) >= n: break
        if port in ports: continue
        cand = [(mb, g) for mb, g in free if g not in used]
        if not cand: break
        mb, gpu = cand[0]
        if mb < C["share_need_mb"]:
            print(f"GPU{gpu} 只剩 {mb} MB（至少要 {C['share_need_mb']} MB），不在上面起实例", flush=True); used.add(gpu); continue
        dyn = 0 if mb >= C["solo_need_mb"] else 1
        cmd = C["start_command"].replace("{gpu}", str(gpu)).replace("{port}", str(port)).replace("{dynvram}", str(dyn))   # 不用 format：命令里可能有别的花括号
        m = re.search(r"pid=(\d+)", rsh(cmd))
        if not m: sys.exit("start_command 没有打印 pid=<进程号>，没法登记（见 templates/start_comfy.sh）")
        used.add(gpu); mine["servers"].append({"pid": int(m[1]), "gpu": gpu, "port": port, "dynvram": dyn, "at": time.strftime("%F %T")}); _save(mine)
        print(f"在 GPU{gpu} 上起了 ComfyUI :{port}（pid {m[1]}，{'共存' if dyn else '独占'}模式，空闲 {mb} MB）", flush=True)
        for _ in range(72):
            if api(port, "/system_stats"): ports.append(port); break
            time.sleep(5)
        else:
            print(f"  :{port} 6 分钟没起来，到那台机器上看 ComfyUI 的日志", flush=True)
    if not ports: sys.exit("一个 ComfyUI 都没起来")
    return ports


def down():
    """只停这个工具自己起的实例，而且队列空了才停"""
    mine = _mine()
    if not mine["servers"]: print("没有这个工具起的 ComfyUI，不动别人的"); return
    keep = []
    for s in mine["servers"]:
        q = api(s["port"], "/queue") or {}
        if q.get("queue_running") or q.get("queue_pending"):
            print(f":{s['port']} 队列里还有任务（可能是别人的），先不停"); keep.append(s); continue
        rsh(f"if ps -p {int(s['pid'])} -o args= 2>/dev/null | grep -q main.py; then kill {int(s['pid'])}; fi", check=False)
        print(f"已停掉 ComfyUI :{s['port']}（pid {s['pid']}，GPU{s['gpu']}），显存还回去了")
    mine["servers"] = keep; _save(mine)


def outputs_of(hist, ext=".mp4"):
    files = []
    for o in hist.get("outputs", {}).values():
        for v in o.get("videos", []) + o.get("gifs", []) + o.get("images", []):
            if v.get("filename", "").endswith(ext): files.append(f"{v.get('subfolder', '')}/{v['filename']}".lstrip("/"))
    return files


def submit(port, graph, client="video-remake"):
    """投一个任务，返回 prompt_id；节点或模型不对时把 ComfyUI 的报错原样打出来"""
    r = api(port, "/prompt", {"prompt": graph, "client_id": client})
    if not r or "prompt_id" not in r:
        sys.exit("ComfyUI 没收下任务：" + json.dumps(r, ensure_ascii=False)[:1500])
    return r["prompt_id"]


def wait(port, pid, every=10, timeout=7200, tick=None):
    """等一个任务跑完，返回它的 history 记录；失败返回 None 并打印原因"""
    t0 = time.time()
    while time.time() - t0 < timeout:
        h = (api(port, f"/history/{pid}") or {}).get(pid)
        if h:
            st = h.get("status", {})
            if st.get("status_str") == "error" or not st.get("completed", True):
                msgs = [m[1] for m in st.get("messages", []) if m[0] == "execution_error"]
                print("  ✗ ComfyUI 报错：" + (json.dumps(msgs[-1], ensure_ascii=False)[:1200] if msgs else str(st)[:400]), flush=True)
                return None
            return h
        if tick: tick(time.time() - t0)
        time.sleep(every)
    print("  ✗ 超时", flush=True); return None


def hash_of(t):
    return hashlib.sha1(json.dumps(t, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
