#!/usr/bin/env python3
"""美术：定妆图 + 关键帧重绘（Codex 出图）。在工程根目录跑。

  python3 art.py cast [--only emperor,arrow] [--jobs 3]     world.json 里每个角色/道具/场景出一张定妆图 → cast/<id>.png
  python3 art.py keys [--only 0,140] [--jobs 4] [--dry]      plan.json 里每个关键帧：原帧 → 新世界观的同构图帧 → keys/new/fNNNN.png
  python3 art.py sheet                                       检验拼图 qc/cast.jpg、qc/keys.jpg（上原片、下新帧）

关键帧重绘的原则：机位、透视、每样东西的位置和轮廓都不动，只把"它是什么"换掉。这样原片的深度图还能贴住新画面。
已有结果不重做；要重做先删文件，或 --redo。
"""
import concurrent.futures as cf, shutil, sys
from pathlib import Path
from common import ROOT, load, plan, project, size, keyname, make_image, image_why, model_canvas, pad_to_canvas, crop_from_canvas, sheet, opt, flag, only, ffmpeg

P = project(); W, H = size(P); WORLD = load("world.json")
CAST = WORLD.get("cast", {})
NO_TEXT = "No text, no captions, no logos, no watermarks, no borders."


def style_for(key=None):
    """整片一个画风；关键帧可以用 style 字段单独指定（穿越画风的片子每个关键帧一种）"""
    s = (key or {}).get("style")
    if s: return WORLD.get("styles", {}).get(s, s)
    return WORLD["style"]


def cast_prompt(cid, c):
    kind = c.get("kind", "character")
    if kind == "prop":
        return (f"Create a prop design sheet on a plain light-grey studio background: {c['desc']} "
                f"Show the same single prop in three views side by side: side view, three-quarter view, and seen from directly behind. "
                f"Visual style: {c.get('style') or WORLD['style']}. Consistent design in all three views. {NO_TEXT}")
    if kind == "set":
        return (f"Create a film set design sheet (场景定妆): {c['desc']} "
                f"Show the same set twice side by side: on the left a wide view from the front at eye level, as an approaching camera would see it, "
                f"on the right a three-quarter view from one side. Same architecture, furniture, colours and materials in both. There are no people in it. "
                f"Visual style: {c.get('style') or WORLD['style']}. {NO_TEXT}")
    return (f"Create a character costume-and-makeup test sheet (定妆照) on a plain light-grey studio background: {c['desc']} "
            f"This is a fictional character, not a real person. Show the same character twice side by side: on the left a waist-up portrait facing the camera, "
            f"on the right a full-body three-quarter view. Same face, hair, costume and props in both. "
            f"Visual style: {c.get('style') or WORLD['style']}. {NO_TEXT}")


def do_cast(cid):
    c = CAST[cid]; out = ROOT / f"cast/{cid}.png"
    if out.exists() and not flag("--redo"): return cid, "已有"
    canvas = (1536, 1024)
    ok = make_image([], cast_prompt(cid, c), out, ROOT / f"qc/log/cast_{cid}.log", canvas)
    return cid, "✓" if ok else "✗ " + image_why(ROOT / f"qc/log/cast_{cid}.log")


def key_prompt(k, clay=False):
    refs = [r for r in k.get("cast", []) if r in CAST]
    ref_txt = " ".join(f"Attached image {i + 2} is the design sheet of {CAST[r].get('name', r)}: wherever {CAST[r].get('name', r)} appears, "
                       f"match that design exactly (face, hair, costume, colours, materials)." for i, r in enumerate(refs))
    if k.get("recompose"):
        # 这一帧的动作在新世界里和原片不是一回事（甩飞镖 → 拉弓）：不锁构图，只借原帧的视线方向和光线，前景重新摆。
        # 白模贴不住这种帧，所以只适合放在段的首帧，或者不用控制视频的时候。
        return (
            "Create a NEW frame of a continuous video shot. The first attached image is the original frame at this moment: take from it only the direction the camera "
            "is looking, the horizon, the lens and the light. The foreground action is staged afresh as described below; do not copy the original foreground. "
            f"World: {WORLD['setting']} Visual style: {style_for(k)}. "
            + ("The pale grey clay statues in the first image only mark where the original people stood: ignore their poses, and no statue, clay or grey figure may remain. " if clay else "") +
            f"Staging of this frame: {k['edit']} "
            f"{ref_txt} "
            "Nothing from the original era may appear: " + WORLD.get("purge", "no modern objects") + ". "
            "Keep everything important away from the far left and right edges: they will be cropped off. "
            f"{NO_TEXT}"
        ).replace("  ", " ")
    hero = WORLD.get("hero")
    hero_txt = (f"The object the camera is following ({hero['was']}) becomes {hero['now']} — at the same position, the same size on screen and the same direction of travel. "
                if hero and not k.get("no_hero") else "")
    return (
        "EDIT the first attached image; do not create a new composition. It is one frame of a continuous video shot. "
        f"Re-imagine the whole frame in this world: {WORLD['setting']} "
        f"Visual style: {style_for(k)}. "
        "KEEP EXACTLY as in the first image: the camera position, lens, perspective lines and horizon; the position, size, pose, silhouette and "
        "facing direction of every person and every object; the depth layout (what is near, what is far); the direction of light; and any motion blur or speed streaks. "
        "Nothing moves, nothing is added in empty areas, nothing is removed — each thing stays where it is and turns into its counterpart in the new world. "
        f"{hero_txt}"
        f"{CLAY_TXT if clay else ''}"
        f"What changes in this frame: {k['edit']} "
        f"{ref_txt} "
        "Everything from the original era must be gone: " + WORLD.get("purge", "no modern objects") + ". "
        "The thin strips at the very edges of the first image are mirrored padding: just continue the scene naturally there. "
        f"{NO_TEXT}"
    ).replace("  ", " ")


def clay_frame(f):
    """原帧里的人 → 灰模（灰色雕像：只剩姿势和朝向，没有颜色，脸模糊到认不出）。出图模型看不到原来的人长什么样，只能照姿势重新画。
    要 ctrl/people.mp4（control.py people）和 ctrl/depth.mp4（control.py depth）。没有就返回 None，按原帧重绘。"""
    pm, dm = ROOT / "ctrl/people.mp4", ROOT / "ctrl/depth.mp4"
    if WORLD.get("people", "clay") != "clay" or not pm.exists() or not dm.exists(): return None
    import numpy as np
    from PIL import Image, ImageFilter
    n = keyname(f); t = ROOT / "keys/clay"; t.mkdir(parents=True, exist_ok=True)
    mp, dp = t / f"{n}_mask.png", t / f"{n}_depth.png"
    ffmpeg("-i", pm, "-vf", f"select=eq(n\\,{f})", "-frames:v", "1", mp); ffmpeg("-i", dm, "-vf", f"select=eq(n\\,{f})", "-frames:v", "1", dp)
    src = Image.open(ROOT / f"keys/src/{n}.png").convert("RGB").resize((W, H))
    mask = Image.open(mp).convert("L").resize((W, H)); m = np.asarray(mask, np.float32) / 255
    if m.mean() < 0.002: return None                      # 这一帧里没有人
    d = np.asarray(Image.open(dp).convert("L").resize((W, H)).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    inside = m > 0.5
    # 灰色雕像：留下原片人物的明暗（看得出姿势、手、朝向），去掉颜色，再按人物大小模糊 —— 脸只剩一团影子，认不出是谁
    r = float(np.clip(0.022 * np.sqrt(inside.sum()), 3, 14))
    g = np.asarray(src.convert("L").filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
    lo, hi = np.percentile(g[inside], [2, 98]); g = np.clip((g - lo) / max(hi - lo, 0.05), 0, 1)
    lo, hi = np.percentile(d[inside], [2, 98]); d = np.clip((d - lo) / max(hi - lo, 0.02), 0, 1)
    gy, gx = np.gradient(d); k = 18.0                      # 深度当高度场，加一点浮雕感
    nx, ny, nz = -gx * k, -gy * k, np.ones_like(d); ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    relief = np.clip((nx * -0.45 + ny * -0.55 + nz * 0.70) / ln, 0, 1)
    shade = 0.34 + 0.50 * g + 0.14 * relief
    clay = np.stack([shade * 232, shade * 229, shade * 222], -1)
    soft = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
    soft = np.where(m[..., None] > 0.5, np.maximum(soft, 0.999), soft)
    out = np.asarray(src, np.float32) * (1 - soft) + clay * soft
    o = t / f"{n}.png"; Image.fromarray(out.clip(0, 255).astype("uint8")).save(o)
    return o


def paste_scene_back(f, out):
    """场景不动、只换人：重绘结果只留人物遮罩（放大一圈）里面的部分，外面贴回原帧，保证背景和原片一个像素不差"""
    from PIL import Image, ImageFilter
    mp = ROOT / f"keys/clay/{keyname(f)}_mask.png"
    if not mp.exists(): return
    g = int(WORLD.get("mask_grow", 24))
    m = Image.open(mp).convert("L").resize((W, H)).filter(ImageFilter.MaxFilter(2 * (g // 2) + 1)).filter(ImageFilter.MaxFilter(2 * (g // 2) + 1)).filter(ImageFilter.GaussianBlur(5))
    src = Image.open(ROOT / f"keys/src/{keyname(f)}.png").convert("RGB").resize((W, H))
    Image.composite(Image.open(out).convert("RGB"), src, m).save(out)


CLAY_TXT = ("Every person in the first image has been replaced by a pale grey clay statue with smoothed-out features: a placeholder that shows only the pose — "
            "where the body, head, arms, hands and fingers are and which way the person faces. It carries no identity, no colours and no costume to keep. "
            "Paint a complete new person of the new world over each statue, matching its pose exactly — the same head direction, the same arm and hand positions "
            "(an arm reaching toward the camera stays reaching toward the camera), the same size and place — with a newly invented face, hair and costume "
            "(or the design sheet's, where one is given for that person). No statue, clay or grey figure may remain anywhere. ")


def do_key(k):
    n = keyname(k["f"]); out = ROOT / f"keys/new/{n}.png"
    if out.exists() and not flag("--redo"): return n, "已有"
    src = ROOT / f"keys/src/{n}.png"
    if not src.exists(): return n, "✗ 没有原帧（先跑 prep.py keys）"
    clay = None if k.get("keep_people") else clay_frame(k["f"])
    pad = ROOT / f"keys/pad/{n}.png"; pad_to_canvas(clay or src, pad, W, H)
    refs = [ROOT / f"cast/{r}.png" for r in k.get("cast", []) if r in CAST]
    miss = [str(r.name) for r in refs if not r.exists()]
    if miss: return n, f"✗ 缺定妆图 {miss}（先跑 art.py cast）"
    raw = ROOT / f"keys/raw/{n}.png"
    ok = make_image([pad, *refs], key_prompt(k, bool(clay)), raw, ROOT / f"qc/log/key_{n}.log", model_canvas(W, H))
    if not ok: return n, "✗ " + image_why(ROOT / f"qc/log/key_{n}.log")
    out.parent.mkdir(parents=True, exist_ok=True); shutil.copy(raw, out); crop_from_canvas(out, W, H)
    if WORLD.get("keep_scene"): paste_scene_back(k["f"], out)
    return n, "✓"


def pool(fn, items, jobs):
    bad = 0
    with cf.ThreadPoolExecutor(jobs) as ex:
        for name, msg in ex.map(fn, items):
            print(f"  {name}: {msg}", flush=True); bad += msg.startswith("✗")
    return bad


def make_sheets():
    ids = [c for c in CAST if (ROOT / f"cast/{c}.png").exists()]
    if ids: sheet([[(ROOT / f"cast/{c}.png", CAST[c].get("label", c)) for c in ids[i:i + 3]] for i in range(0, len(ids), 3)], ROOT / "qc/cast.jpg", 640, "定妆图")
    ks = sorted(plan()["keys"], key=lambda k: k["f"]); rows = []
    for i in range(0, len(ks), 6):
        part = ks[i:i + 6]
        rows.append([(ROOT / f"keys/src/{keyname(k['f'])}.png", f"原片 f{k['f']} · {k['f'] / 24:.2f}s") for k in part])
        rows.append([(ROOT / f"keys/new/{keyname(k['f'])}.png", ("★ " if k.get("anchor") else "") + k.get("label", "")) for k in part])
    sheet(rows, ROOT / "qc/keys.jpg", 384, "关键帧：上 = 原片，下 = 重绘（★ = 段内锚点）")
    cl = [k for k in ks if (ROOT / f"keys/clay/{keyname(k['f'])}.png").exists()]
    if cl:
        rows = []
        for i in range(0, len(cl), 6):
            part = cl[i:i + 6]
            rows.append([(ROOT / f"keys/src/{keyname(k['f'])}.png", f"原片 f{k['f']}") for k in part])
            rows.append([(ROOT / f"keys/clay/{keyname(k['f'])}.png", "人换成灰模（出图模型看到的）") for k in part])
            rows.append([(ROOT / f"keys/new/{keyname(k['f'])}.png", "重绘") for k in part])
        sheet(rows, ROOT / "qc/people.jpg", 384, "人物灰模检验：出图模型只看到姿势，看不到原片的脸和衣服。逐张比一比重绘的姿势和原帧是否一致")
        print("人物灰模检验图：qc/people.jpg")
    print("检验图：qc/cast.jpg  qc/keys.jpg")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    O = only()
    if cmd == "cast":
        ids = [c for c in CAST if not O or c in O]
        bad = pool(do_cast, ids, int(opt("--jobs", "3"))); make_sheets(); sys.exit(1 if bad else 0)
    elif cmd == "keys":
        ks = [k for k in plan()["keys"] if not O or str(k["f"]) in O]
        if flag("--dry"):
            for k in ks: print(f"--- f{k['f']}\n{key_prompt(k)}\n")
            sys.exit(0)
        bad = pool(do_key, ks, int(opt("--jobs", "4"))); make_sheets(); sys.exit(1 if bad else 0)
    elif cmd == "sheet": make_sheets()
    else: sys.exit(__doc__)
