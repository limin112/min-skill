"""video-remake 公共部分：工程文件、ffmpeg、出图通道。脚本都在工程根目录跑。"""
import json, os, re, subprocess, sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    sys.exit("缺 Pillow：pip3 install -r <本 skill>/requirements.txt")

SKILL = Path(__file__).resolve().parent.parent
ROOT = Path.cwd()
FPS = 24                              # 工程里一律 24 帧/秒：原片先转成它，各段生成后也对齐到它
MIN_LEN, MAX_LEN = 124, 362           # 只在用 H3 时检查：它的训练区间（约 5–15 秒），帧数是 17k+5
MAX_IMAGES = 5                        # Codex 一次最多看 5 张图
RIGHTS = {"own", "licensed", "public-domain", "study-only"}
OK_JOB = re.compile(r"^[A-Za-z0-9_-]+$")


def config_path():
    return Path(os.environ.get("VIDEO_REMAKE_CONFIG") or Path.home() / ".config/video-remake/config.json")


def config():
    p = config_path()
    return json.loads(p.read_text()) if p.exists() else {}


def load(name, need=True):
    p = ROOT / name
    if not p.exists():
        if need: sys.exit(f"工程里没有 {name}（在工程根目录跑；格式见 references/config.md）")
        return None
    try: return json.loads(p.read_text())
    except ValueError as e: sys.exit(f"{name} 不是合法 JSON：{e}")


def project():
    P = load("project.json")
    if P.get("source_rights") not in RIGHTS:
        sys.exit(f"project.json 的 source_rights 要写 {' / '.join(sorted(RIGHTS))} 之一（问过用户再写）")
    return P


def size(P=None):
    W, H = (P or project()).get("size", [1024, 576])
    if W % 32 or H % 32: sys.exit(f"project.json 的 size {W}x{H} 要是 32 的倍数")
    return W, H


BUILTIN_ENGINES = ("h3", "opendesign", "manual")


def engine(need=True):
    """用什么生成视频。skill 不绑定任何一家：project.json 的 engine（或用户配置的 default_engine）写名字。
      manual      什么平台都行：导出每段的首帧、尾帧、提示词，用户自己去生成，把片子放回来
      <自己起的名>  用户配置 engines.<名字>.command 里的一条命令（任何平台的接口、本地模型）
      h3          自带的适配：用户自己部署的 MiniMax H3（ComfyUI），吃控制视频和段内锚点
      opendesign  自带的适配：Open Design 媒体接口上的视频模型
    → {"name", "type", "control"（吃不吃控制视频）, "anchors"（吃不吃段内锚点）, ...用户配置里的项}；还没定时 need=False 返回 None。"""
    c = config(); custom = c.get("engines", {})
    name = os.environ.get("VIDEO_REMAKE_ENGINE") or (load("project.json", need=False) or {}).get("engine") or c.get("default_engine")
    if not name:
        if not need: return None
        sys.exit("还没定用什么生成视频。问用户，然后写进 project.json 的 engine（或 configure.py --default-engine）：\n"
                 "  manual      什么平台都行：脚本导出每段的首帧、尾帧、提示词，你去平台上生成，把片子放回来\n"
                 "  <名字>      你自己接的平台或本地模型：configure.py --engine <名字> --command '...'\n"
                 "  h3          自己部署的 MiniMax H3（ComfyUI）\n"
                 "  opendesign  Open Design 媒体接口\n"
                 + (f"  已经配置过的：{', '.join(custom)}\n" if custom else "") + "细节见 references/engines.md")
    if name in custom:
        e = {"jobs": 1, **custom[name], "name": name, "type": "command"}
        if not e.get("command"): sys.exit(f"用户配置里 engines.{name} 没有 command（configure.py --engine {name} --command '...'）")
        e["control"] = "{control}" in e["command"]; e["anchors"] = False
    elif name in BUILTIN_ENGINES:
        e = {"name": name, "type": name, "control": name == "h3", "anchors": name == "h3"}
    else:
        sys.exit(f"project.json 的 engine 写的是 {name}：自带的有 {' / '.join(BUILTIN_ENGINES)}，"
                 f"用户配置里的有 {', '.join(custom) or '（还没有）'}。接别的平台：configure.py --engine {name} --command '...'")
    return e


def plan():
    """plan.json：segments（分段）+ keys（关键帧）。检查相邻两段共用一帧；段的长度按所用的生成方式检查。"""
    D = load("plan.json"); segs = D["segments"]
    h3 = (engine(need=False) or {}).get("type") == "h3"
    for i, s in enumerate(segs):
        L = s["len"]
        if h3 and ((L - 5) % 17 or not MIN_LEN <= L <= MAX_LEN):
            sys.exit(f"段 {s['id']} 的 len={L}：用 H3 时要是 17k+5，且在 {MIN_LEN}–{MAX_LEN} 之间（124、141、158、175、192…）")
        if L < 12:
            sys.exit(f"段 {s['id']} 的 len={L}：太短了，至少 12 帧（半秒）")
        if i and s["start"] != segs[i - 1]["start"] + segs[i - 1]["len"] - 1 and not s.get("cut"):
            sys.exit(f"段 {s['id']} 的 start={s['start']}：一镜到底时要等于上一段最后一帧（{segs[i-1]['start'] + segs[i-1]['len'] - 1}），"
                     "这样两段共用一张关键帧、接缝看不出来；原片这里本来就是硬切的话写 \"cut\": true")
    return D


def keyname(f): return f"f{int(f):04d}"


def run(args, **kw):
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True, **kw)
    if r.returncode != 0: sys.exit(f"命令失败：{' '.join(str(a) for a in args)[:200]}\n{r.stderr.strip()[-800:]}")
    return r.stdout


def ffmpeg(*args): return run(["ffmpeg", "-v", "error", "-y", *args])


def probe(path):
    """不依赖 ffprobe：从 ffmpeg -i 的输出里读时长、尺寸、帧率"""
    t = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t); v = re.search(r"Video:.*? (\d{2,5})x(\d{2,5})[ ,].*?([\d.]+) fps", t)
    if not d or not v: sys.exit(f"读不出视频信息：{path}")
    return {"duration": int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), "w": int(v[1]), "h": int(v[2]), "fps": float(v[3]),
            "audio": "Audio:" in t}


# ---------- 字体 / 拼图 ----------
FONTS = ["/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/PingFang.ttc",
         "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
         "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"]


def font(px):
    for f in FONTS:
        if Path(f).exists():
            try: return ImageFont.truetype(f, px)
            except OSError: pass
    return ImageFont.load_default()


def sheet(rows, out, cell_w=384, title=None):
    """rows: [[(图片路径或 None, 标签), ...], ...] → 一张检验拼图"""
    rows = [r for r in rows if r]
    if not rows: return
    first = next((Image.open(p) for r in rows for p, _ in r if p and Path(p).exists()), None)
    if first is None: return
    ch = round(cell_w * first.height / first.width); lab = 22; cols = max(len(r) for r in rows); top = 30 if title else 0
    S = Image.new("RGB", (cols * cell_w, top + len(rows) * (ch + lab)), (18, 18, 18)); d = ImageDraw.Draw(S); f = font(15)
    if title: d.text((8, 5), title, fill=(255, 220, 120), font=font(18))
    for y, r in enumerate(rows):
        for x, (p, t) in enumerate(r):
            if p and Path(p).exists():
                S.paste(ImageOps.fit(Image.open(p).convert("RGB"), (cell_w, ch), Image.LANCZOS), (x * cell_w, top + y * (ch + lab)))
            d.text((x * cell_w + 5, top + y * (ch + lab) + ch + 2), t, fill=(230, 230, 230), font=f)
    Path(out).parent.mkdir(parents=True, exist_ok=True); S.save(out, quality=88)


# ---------- 出图 ----------
def model_canvas(W, H):
    """图像模型稳定支持的画布：横 3:2、竖 2:3、方 1:1。挑离目标比例最近的"""
    a = W / H
    return (1536, 1024) if a > 1.2 else (1024, 1536) if a < 0.83 else (1024, 1024)


def pad_to_canvas(src, dst, W, H):
    """把一帧补成模型画布的比例（镜像补边），出图后再把补的边裁掉 —— 这样画面里每样东西的位置和原帧对得上，控制视频才贴得住"""
    cw, ch = model_canvas(W, H); im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    if W / H < cw / ch: nw, nh = round(H * cw / ch), H
    else: nw, nh = W, round(W * ch / cw)
    C = Image.new("RGB", (nw, nh)); x0, y0 = (nw - W) // 2, (nh - H) // 2
    C.paste(im, (x0, y0))
    if x0:
        C.paste(ImageOps.mirror(im).crop((W - x0, 0, W, H)), (0, 0)); C.paste(ImageOps.mirror(im).crop((0, 0, nw - W - x0, H)), (x0 + W, 0))
    if y0:
        C.paste(ImageOps.flip(im).crop((0, H - y0, W, H)), (0, 0)); C.paste(ImageOps.flip(im).crop((0, 0, W, nh - H - y0)), (0, y0 + H))
    Path(dst).parent.mkdir(parents=True, exist_ok=True); C.save(dst)


def crop_from_canvas(p, W, H):
    """出图结果（模型画布比例）→ 裁掉补边 → W×H"""
    im = Image.open(p).convert("RGB"); w, h = im.size
    if W / H < w / h: nw = round(h * W / H); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = round(w * H / W); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im.resize((W, H), Image.LANCZOS).save(p)


def image_why(log):
    t = Path(log).read_text(errors="ignore") if Path(log).exists() else ""
    if "at capacity" in t: return "出图满载（Selected model is at capacity）：等一会儿再跑"
    if "num_last_images_to_include" in t: return "一次带的图超过 5 张"
    err = [l for l in t.splitlines() if "ERROR" in l or "error:" in l.lower()]
    return (err[-1] if err else t.strip().splitlines()[-1] if t.strip() else "没有输出")[:200]


def make_image(images, prompt, out, log, canvas):
    """出图（Codex CLI）。images 为空 = 文生图；第一张是要改的图，后面是参考。结果是模型画布尺寸，调用方自己裁。
    out 写在工程目录里；旧文件先删，不会把上次的残留当成这次成功。"""
    conf = config().get("image", {}); out = Path(out).resolve(); log = Path(log)
    out.parent.mkdir(parents=True, exist_ok=True); log.parent.mkdir(parents=True, exist_ok=True); out.unlink(missing_ok=True)
    full = (f"{prompt}\n\nUse the image generation tool. Output size {canvas[0]}x{canvas[1]}. "
            f"Save the final image file as {out.relative_to(ROOT)} in the current directory (copy or move it there), then reply with just the path.")
    models = [conf.get("model", "")] + [m for m in conf.get("fallback_models", []) if m]
    for m in models:
        args = ["codex", "exec", "-s", "workspace-write", "--skip-git-repo-check"] + (["-m", m] if m else [])
        for f in images[:MAX_IMAGES]: args += ["-i", str(f)]
        args.append("-")
        for _ in range(2):
            with open(log, "w") as lf:
                lf.write(f"[prompt]\n{full}\n[images] {[str(i) for i in images]}\n"); lf.flush()
                try: subprocess.run(args, input=full, text=True, cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT)
                except FileNotFoundError: lf.write("ERROR: 没装 codex CLI\n"); return False
            if out.exists(): return True
            if "at capacity" not in image_why(log): return False
    return False


def opt(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def flag(name): return name in sys.argv


def only():
    return set(opt("--only", "").split(",")) - {""}
