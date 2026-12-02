#!/usr/bin/env python3
"""检查环境。哪里都能跑；在工程目录里跑会顺带检查这个工程选的生成方式。

  python3 doctor.py                  本机：ffmpeg、Pillow / numpy、Codex CLI；列出能用哪些方式生成视频
  python3 doctor.py --engine <名字>   再细查这一种（h3：连机器查显卡、ComfyUI、节点、模型、队列；opendesign：密钥能不能用；自己接的：命令在不在）
  python3 doctor.py --comfy          只查 ComfyUI 机器（深度白模、抠人要用它；--h3 是同一个意思）
"""
import json, os, shlex, shutil, subprocess, sys
from pathlib import Path

ok = True


def line(good, what, hint=""):
    global ok
    ok = ok and good
    print(("  ✓ " if good else "  ✗ ") + what + (f"  → {hint}" if hint and not good else ""))


print("本机")
line(bool(shutil.which("ffmpeg")), "ffmpeg", "装 ffmpeg（要带 libx264）")
if shutil.which("ffmpeg"):
    enc = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    line("libx264" in enc, "ffmpeg 带 libx264", "换一个带 libx264 的 ffmpeg")
for mod, pip in (("PIL", "pillow"), ("numpy", "numpy")):
    try: __import__(mod); line(True, pip)
    except ImportError: line(False, pip, f"pip3 install {pip}")
line(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]}", "要 3.10 以上")
line(bool(shutil.which("codex")), "Codex CLI（出图）", "装并登录 https://github.com/openai/codex")

from common import config, config_path, engine, load, opt, BUILTIN_ENGINES

c = config(); h = c.get("h3", {}); custom = c.get("engines", {})
have = bool(h.get("host") and h.get("comfy_root") and h.get("ports"))
od_key = bool(os.environ.get("OPENDESIGN_API_KEY")) or bool(c.get("opendesign", {}).get("env_file") and Path(c["opendesign"]["env_file"]).expanduser().exists())
try: cur = (engine(need=False) or {}).get("name")
except SystemExit as e: cur = None; line(False, "工程选的生成方式", str(e).splitlines()[0])
want = opt("--engine") or ("h3" if "--h3" in sys.argv or "--comfy" in sys.argv else None)

print(f"\n用什么生成视频（用户配置 {config_path()}）")
mark = lambda n: "  ← 这个工程用的" if n == cur else ""
print("  ✓ manual：不用配置，导出每段的包，自己去任何平台生成" + mark("manual"))
for n, e in custom.items():
    exe = (shlex.split(e.get("command", "")) or [""])[0]
    line(bool(shutil.which(exe) or Path(exe).expanduser().exists()) or n != (want or cur), f"{n}：{e.get('command', '')[:70]}" + mark(n), f"命令 {exe} 找不到")
print(("  ✓ " if have else "  – ") + "h3：自己部署的 ComfyUI + MiniMax H3" + ("" if have else "（没配置）") + mark("h3"))
print(("  ✓ " if od_key else "  – ") + "opendesign：Open Design 媒体接口" + ("" if od_key else "（没有密钥）") + mark("opendesign"))
if not cur: print("  还没定用哪一种：问用户，写进工程的 project.json（\"engine\"），或 configure.py --default-engine <名字>")
if have and h["host"] != "local" and (want or cur) == "h3": line(bool(shutil.which("ssh")), "ssh")
if (want or cur) == "h3" and not have: line(False, "h3 的配置", "问用户 ComfyUI 在哪，然后 configure.py --host <ssh别名|local> --comfy-root <路径> --ports 8188")
if (want or cur) == "opendesign":
    line(od_key, "opendesign 的密钥", "设环境变量 OPENDESIGN_API_KEY，或 configure.py --od-env-file <文件>")
    if od_key and want == "opendesign":
        os.environ["VIDEO_REMAKE_ENGINE"] = "opendesign"
        r = subprocess.run([sys.executable, str(Path(__file__).parent / "gen_od.py"), "models"], capture_output=True, text=True, cwd=Path.cwd())
        line(r.returncode == 0, "opendesign 接口连得上、密钥有效", (r.stderr or r.stdout).strip()[-200:])
        if r.returncode == 0: print("      " + r.stdout.strip().replace("\n", "\n      "))
if not have: print("  深度白模和抠人（control.py）要一台装了 Depth Anything 3 和 SAM3 的 ComfyUI；没有也能做：world.json 写 \"people\": \"source\"，生成时只靠首尾帧")

if want == "h3" and have:
    import h3_client as h3
    print("\nComfyUI 机器")
    host = h3.host(); line(True, f"连得上（{'本机' if host == 'local' else 'ssh'}）")
    gpus = h3.rsh("nvidia-smi --query-gpu=index,name,memory.used,memory.total --format=csv,noheader,nounits", check=False).strip().splitlines()
    line(bool(gpus), f"显卡 {len(gpus)} 张", "nvidia-smi 没有输出")
    for g in gpus:
        i, name, used, total = [x.strip() for x in g.split(",")]
        print(f"      GPU{i} {name}：已用 {used} / {total} MB" + ("  （显存小于 40G：把 project.json 的 size 调小）" if int(total) < 40000 else ""))
    ports = h3.live_ports()
    line(bool(ports), f"ComfyUI 在跑：端口 {ports or '无'}", "在 H3 机器上起 ComfyUI（动态显存模式），或配置 start_command")
    if ports:
        p = ports[0]; st = h3.api(p, "/system_stats") or {}
        ver = st.get("system", {}).get("comfyui_version", "?")
        try: vt = tuple(int(x) for x in ver.split(".")[:2])
        except ValueError: vt = (0, 0)
        line(vt >= (0, 38), f"ComfyUI {ver}", "要 ≥ 0.38（升级办法见 references/h3-setup.md）")
        m = h3.conf()["models"]
        need = {"MiniMaxH3ImageToVideo": None, "MiniMaxH3AddGuide": None, "MiniMaxH3FunControlNetApply": None, "MiniMaxH3TurboSampler": None,
                "MiniMaxH3TurboLoRA": ("lora_name", h3.conf()["accel"]["lora"]), "UNETLoader": ("unet_name", m["fl2va"]), "CLIPLoader": ("clip_name", m["text_encoder"]),
                "VAELoader": ("vae_name", m["video_vae"]), "ModelPatchLoader": ("name", m["control"]), "LoadDA3Model": ("model_name", m["depth"]),
                "DA3Inference": None, "DA3Render": None, "SAM3_Detect": None, "CheckpointLoaderSimple": ("ckpt_name", m["sam3"]), "LoadVideo": None, "SaveVideo": None}
        only_ctrl = "--comfy" in sys.argv          # 只做深度白模和抠人：不查 H3 的模型
        if only_ctrl: need = {k: v for k, v in need.items() if k in ("LoadDA3Model", "DA3Inference", "DA3Render", "SAM3_Detect", "CheckpointLoaderSimple", "LoadVideo", "SaveVideo")}
        for node, want in need.items():
            info = (h3.api(p, f"/object_info/{node}") or {}).get(node)
            if not info: line(False, f"节点 {node}", "ComfyUI 太旧，或没装 Turbo 节点"); continue
            if not want: line(True, f"节点 {node}"); continue
            key, fname = want; opts = info["input"].get("required", {}).get(key, [[]])[0]
            if isinstance(opts, str): opts = info["input"]["required"][key][1].get("options", [])
            line(fname in opts, f"模型 {fname}", "下载后放进对应目录（references/h3-setup.md），或在用户配置的 h3.models 里改文件名")
        if "VAELoader" in need:
            info = (h3.api(p, "/object_info/VAELoader") or {}).get("VAELoader", {}); opts = info.get("input", {}).get("required", {}).get("vae_name", [[]])[0]
            line(m["audio_vae"] in opts, f"模型 {m['audio_vae']}", "下载后放进 models/vae")
        busy = h3.queue_ids(ports)
        print(f"      队列里有 {len(busy)} 个任务" + ("（可能是别人的：等它跑完，或问过用户再加 --allow-busy）" if busy else ""))
        dyn = h3.rsh("ps -eo args | grep '[m]ain.py' | grep -c -- '--disable-dynamic-vram'", check=False).strip()
        line(dyn in ("", "0"), "ComfyUI 是动态显存模式", "有实例带着 --disable-dynamic-vram：带 ControlNet 的任务会爆显存，去掉这个参数重启")

print("\n都好了" if ok else "\n有 ✗ 的先处理")
sys.exit(0 if ok else 1)
