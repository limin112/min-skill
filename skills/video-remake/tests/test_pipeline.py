"""回归测试：不需要显卡、不连 H3、不调出图。用 ffmpeg 生成一段测试视频，跑通拆片 → 分段校验 → 工作流构建 → 拼片 → 节点图。
在本 skill 目录下跑：python3 -m pytest tests
"""
import json, os, shutil, subprocess, sys
from pathlib import Path
import pytest

S = Path(__file__).resolve().parent.parent / "scripts"
pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="没有 ffmpeg")


def run(proj, script, *args, ok=True):
    env = {**os.environ, "VIDEO_REMAKE_CONFIG": str(proj / "user_config.json")}
    r = subprocess.run([sys.executable, str(S / script), *args], cwd=proj, capture_output=True, text=True, env=env)
    if ok: assert r.returncode == 0, r.stdout + r.stderr
    return r


@pytest.fixture()
def proj(tmp_path):
    p = tmp_path / "proj"; (p / "src").mkdir(parents=True)
    src = p / "src/clip.mp4"      # 12 秒、30fps、带声音的测试片
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=12",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=12", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(src)], check=True)
    (p / "project.json").write_text(json.dumps({"title": "t", "source": str(src), "source_rights": "own", "size": [320, 192], "job": "vr_test"}))
    (p / "world.json").write_text(json.dumps({"setting": "a test world", "style": "test style", "purge": "nothing",
                                              "hero": {"was": "the ball", "now": "a red kite"},
                                              "cast": {"kite": {"kind": "prop", "label": "风筝", "name": "the kite", "desc": "A red kite."}}}))
    (p / "plan.json").write_text(json.dumps({
        "segments": [{"id": "A", "start": 0, "len": 124, "desc": "d1", "cam": "c1"}, {"id": "B", "start": 123, "len": 141, "desc": "d2"}],
        "keys": [{"f": 0, "edit": "e0", "cast": ["kite"]}, {"f": 60, "anchor": True, "edit": "e60"}, {"f": 123, "edit": "e123"}, {"f": 263, "edit": "e263"}]}))
    (p / "user_config.json").write_text(json.dumps({"h3": {"host": "local", "comfy_root": "/nonexistent/ComfyUI", "ports": [8188]}}))
    return p


def test_prep_and_keys(proj):
    out = run(proj, "prep.py", "ref").stdout
    assert "288 帧" in out and "有音轨" in out          # 12 秒 × 24fps
    assert (proj / "ref/ref.mp4").exists() and (proj / "ref/audio.wav").exists() and (proj / "qc/overview.jpg").exists()
    run(proj, "prep.py", "keys")
    assert sorted(f.name for f in (proj / "keys/src").glob("*.png")) == ["f0000.png", "f0060.png", "f0123.png", "f0263.png"]
    from PIL import Image
    assert Image.open(proj / "keys/src/f0000.png").size == (320, 192)


@pytest.mark.parametrize("bad, msg", [
    ({"len": 120}, "17k+5"),                 # 帧数不在 H3 的格子上
    ({"start": 130}, "共用一张关键帧"),        # 一镜到底时两段没有共用帧
])
def test_plan_is_validated(proj, bad, msg):
    D = json.loads((proj / "plan.json").read_text()); D["segments"][1].update(bad)
    (proj / "plan.json").write_text(json.dumps(D))
    r = run(proj, "gen.py", "print", ok=False)
    assert r.returncode != 0 and msg in r.stderr + r.stdout


def test_missing_boundary_key(proj):
    run(proj, "prep.py", "ref")
    D = json.loads((proj / "plan.json").read_text()); D["keys"] = [k for k in D["keys"] if k["f"] != 123]
    (proj / "plan.json").write_text(json.dumps(D))
    r = run(proj, "prep.py", "keys", ok=False)
    assert r.returncode != 0 and "123" in r.stderr + r.stdout


def test_source_rights_required(proj):
    P = json.loads((proj / "project.json").read_text()); P["source_rights"] = "whatever"
    (proj / "project.json").write_text(json.dumps(P))
    r = run(proj, "prep.py", "ref", ok=False)
    assert r.returncode != 0 and "source_rights" in r.stderr + r.stdout


def test_pad_and_crop_round_trip(proj, tmp_path):
    sys.path.insert(0, str(S))
    os.chdir(proj)
    import importlib, common; importlib.reload(common)
    from PIL import Image
    src = tmp_path / "a.png"; Image.new("RGB", (1024, 768), (10, 200, 30)).save(src)
    pad = tmp_path / "p.png"; common.pad_to_canvas(src, pad, 1024, 768)
    w, h = Image.open(pad).size
    assert abs(w / h - 1.5) < 0.01                       # 4:3 补成 3:2
    out = tmp_path / "o.png"; Image.open(pad).resize((1536, 1024)).save(out); common.crop_from_canvas(out, 1024, 768)
    assert Image.open(out).size == (1024, 768)
    pad2 = tmp_path / "p2.png"; common.pad_to_canvas(src, pad2, 1152, 640)      # 16:9 → 上下补
    w, h = Image.open(pad2).size
    assert abs(w / h - 1.5) < 0.01 and w == 1152


def test_key_prompt_and_print(proj):
    run(proj, "prep.py", "ref"); run(proj, "prep.py", "keys")
    out = run(proj, "art.py", "keys", "--dry", "--only", "0").stdout
    assert "EDIT the first attached image" in out and "a red kite" in out and "design sheet of the kite" in out
    out = run(proj, "gen.py", "print").stdout
    assert "段 A" in out and "锚点 [60]" in out and "<Picture 2>" in out and "还没有关键帧" in out


def test_workflow_graph(proj):
    run(proj, "prep.py", "ref"); run(proj, "prep.py", "keys")
    code = ("import sys, json; sys.argv=['gen.py']; sys.path.insert(0, %r); import gen, h3_client as h3; c=h3.conf(); t=gen.tasks(set())[0]\n"
            "g=gen.workflow(c, t, 8); k={**t, 'keep_scene': True}; g2=gen.workflow(c, k, 8); n={**t, 'control': False}; g3=gen.workflow(c, n, 20)\n"
            "print(json.dumps([sorted({v['class_type'] for v in x.values()}) for x in (g, g2, g3)]))") % str(S)
    env = {**os.environ, "VIDEO_REMAKE_CONFIG": str(proj / "user_config.json")}
    r = subprocess.run([sys.executable, "-c", code], cwd=proj, capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    a, b, c = json.loads(r.stdout.strip().splitlines()[-1])
    for need in ("MiniMaxH3ImageToVideo", "MiniMaxH3AddGuide", "MiniMaxH3FunControlNetApply", "MiniMaxH3TurboSampler", "ModelPatchLoader"):
        assert need in a
    assert "ImageToMask" in b and "GrowMask" in b and "ImageToMask" not in a          # 只换人时才接遮罩
    assert "MiniMaxH3FunControlNetApply" not in c and "KSampler" in c and "MiniMaxH3TurboSampler" not in c


def test_cut_compare_board(proj):
    run(proj, "prep.py", "ref"); run(proj, "prep.py", "keys")
    (proj / "gen").mkdir(); (proj / "keys/new").mkdir(parents=True)
    for f in (proj / "keys/src").glob("*.png"): shutil.copy(f, proj / "keys/new" / f.name)
    for sid, a, n in (("A", 0, 124), ("B", 123, 141)):          # 用原片切片冒充生成结果（带一条静音轨）
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(proj / "ref/ref.mp4"), "-f", "lavfi", "-i", "anullsrc=r=32000:cl=stereo",
                        "-vf", f"select='between(n\\,{a}\\,{a + n - 1})',setpts=N/24/TB", "-frames:v", str(n), "-r", "24",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(proj / f"gen/{sid}.mp4")], check=True)
    out = run(proj, "finish.py", "cut").stdout
    assert "264 帧" in out and "声音：source" in out            # 124 + 141 − 1（共用帧只留一次）
    run(proj, "finish.py", "cut", "--audio", "gen"); run(proj, "finish.py", "cut", "--audio", "mix")
    run(proj, "finish.py", "seams"); run(proj, "finish.py", "strip", "--step", "48"); run(proj, "finish.py", "compare")
    assert (proj / "qc/seams.jpg").exists() and (proj / "out/t_对照.mp4").exists() and list((proj / "qc").glob("result_*.jpg"))
    out = run(proj, "board.py").stdout
    html = (proj / "board.html").read_text()
    assert "board.html" in out and '"id": "seg_A"' in html and "keys/new/f0060.png" in html and "out/t.mp4" in html


def test_cancelled_segment_blocks_cut(proj):
    run(proj, "prep.py", "ref")
    r = run(proj, "finish.py", "cut", ok=False)
    assert r.returncode != 0 and "还没生成" in r.stderr + r.stdout
