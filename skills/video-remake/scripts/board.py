#!/usr/bin/env python3
"""节点图管理页：一个工程一页，把原片、定妆图、关键帧、白模（有的话）、各段视频、成片连成一张图。在工程根目录跑。

  python3 board.py [--open]      → board.html（和素材放在一起，用相对路径；双击就能看）

画布可以拖动、滚轮缩放；点节点放大看图 / 播视频、看它用的提示词；每个节点能写意见，「导出意见」复制成 JSON 贴回给 Claude。
没做出来的节点显示成虚线框，一眼能看出卡在哪一步。每跑完一步重新生成一次这一页。
"""
import html, json, subprocess, sys
from pathlib import Path
from common import ROOT, FPS, load, plan, project, keyname, flag, engine

P = project(); D = plan(); WORLD = load("world.json"); CAST = WORLD.get("cast", {})
SEGS = D["segments"]; KEYS = sorted(D["keys"], key=lambda k: k["f"])
TITLE = P.get("title", "remake"); ENGINE = engine(need=False) or {}
CTRL = bool(ENGINE.get("control")) or any((ROOT / f"ctrl/{s['id']}.mp4").exists() for s in SEGS)      # 没有白模、生成时也不用它的工程：不画这一排
CW, GAP = 300, 70                      # 列宽、列间距
ROW = {"cast": 0, "src": 330, "key": 640, "ctrl": 960, "seg": 1290, "out": 1680}


def rel(p):
    p = Path(p)
    return str(p.relative_to(ROOT)) if p.exists() else None


def first(*paths):
    for p in paths:
        if Path(p).exists(): return rel(p)
    return None


def build():
    nodes, edges = [], []
    col = {k["f"]: i for i, k in enumerate(KEYS)}
    x_of = lambda f: 420 + col[f] * (CW + GAP)
    state = {}
    for name in ("state.json", "od_state.json", "any_state.json"):         # 各种生成方式各记各的
        if (ROOT / "gen" / name).exists():
            d = json.loads((ROOT / "gen" / name).read_text()); state.update(d.get("segs", d))
    dy = 0 if CTRL else ROW["seg"] - ROW["ctrl"]                            # 没有白模那一排时，下面的往上挪

    nodes.append({"id": "source", "kind": "video", "title": "原片", "sub": f"{SEGS[-1]['start'] + SEGS[-1]['len']} 帧 · 24fps", "x": 40, "y": ROW["src"], "w": 320,
                  "src": first(ROOT / "ref/ref.mp4"), "group": "src"})
    # 定妆图：排在第一排，连到用它的关键帧
    for i, (cid, c) in enumerate(CAST.items()):
        nodes.append({"id": f"cast_{cid}", "kind": "image", "title": "定妆 · " + c.get("label", cid), "sub": c.get("kind", "character"),
                      "x": 420 + i * (CW + GAP + 120), "y": ROW["cast"], "w": CW + 100, "src": first(ROOT / f"cast/{cid}.png"), "text": c.get("desc", ""), "group": "cast"})
    for k in KEYS:
        n = keyname(k["f"]); x = x_of(k["f"])
        nodes.append({"id": f"src_{n}", "kind": "image", "title": f"原帧 f{k['f']}", "sub": f"{k['f'] / FPS:.2f}s", "x": x, "y": ROW["src"], "w": CW,
                      "src": first(ROOT / f"keys/src/{n}.png"), "group": "src"})
        nodes.append({"id": f"key_{n}", "kind": "image", "title": ("★ " if k.get("anchor") else "") + f"关键帧 f{k['f']}", "sub": k.get("label", ""), "x": x, "y": ROW["key"], "w": CW,
                      "src": first(ROOT / f"keys/user/{n}.png", ROOT / f"keys/new/{n}.png"), "text": k.get("edit", ""), "group": "key",
                      "badge": "用户帧" if (ROOT / f"keys/user/{n}.png").exists() else ""})
        edges.append([f"src_{n}", f"key_{n}", "src"])
        for cid in k.get("cast", []):
            if cid in CAST: edges.append([f"cast_{cid}", f"key_{n}", "cast"])
    for s in SEGS:
        a, b = s["start"], s["start"] + s["len"] - 1
        xa, xb = x_of(a), x_of(b); w = 380; x = (xa + xb + CW) / 2 - w / 2
        if CTRL:
            nodes.append({"id": f"ctrl_{s['id']}", "kind": "video", "title": f"白模 · 段 {s['id']}", "sub": f"帧 {a}–{b}", "x": x, "y": ROW["ctrl"], "w": w,
                          "src": first(ROOT / f"ctrl/{s['id']}.mp4"), "group": "ctrl"})
        st = state.get(s["id"], {})
        sub = f"{s['len']} 帧 · {s['len'] / FPS:.1f}s" + (f" · {st['steps']} 步 · 控制 {st.get('strength')}" if st.get("steps") else "") + (f" · {st['speed']} 倍速" if st.get("speed") else "")
        nodes.append({"id": f"seg_{s['id']}", "kind": "video", "title": f"段 {s['id']}", "sub": sub, "x": x, "y": ROW["seg"] - dy, "w": w,
                      "src": first(ROOT / f"gen/{s['id']}.mp4"), "text": (s.get("desc", "") + ("\n\n镜头：" + s["cam"] if s.get("cam") else "") + ("\n\n声音：" + s["sound"] if s.get("sound") else "")),
                      "group": "seg"})
        if CTRL: edges.append(["source", f"ctrl_{s['id']}", "ctrl"]); edges.append([f"ctrl_{s['id']}", f"seg_{s['id']}", "ctrl"])
        for k in KEYS:
            if k["f"] in (a, b) or (k.get("anchor") and a < k["f"] < b): edges.append([f"key_{keyname(k['f'])}", f"seg_{s['id']}", "key"])
        edges.append([f"seg_{s['id']}", "final", "seg"])
    mid = (x_of(KEYS[0]["f"]) + x_of(KEYS[-1]["f"]) + CW) / 2
    nodes.append({"id": "final", "kind": "video", "title": "成片", "sub": TITLE, "x": mid - 520, "y": ROW["out"] - dy, "w": 480, "src": first(ROOT / f"out/{TITLE}.mp4"), "group": "out"})
    cmp = sorted((ROOT / "out").glob(f"{TITLE}_对照*.mp4"), key=lambda p: p.stat().st_mtime)      # 三联、左右、带标记的：有哪个放哪个，取最新的
    nodes.append({"id": "compare", "kind": "video", "title": "对照（原片 · 成片）", "sub": cmp[-1].stem.split("_对照")[-1].strip("_") if cmp else "", "x": mid + 40, "y": ROW["out"] - dy, "w": 720,
                  "src": rel(cmp[-1]) if cmp else None, "group": "out"})
    edges.append(["final", "compare", "seg"])
    rows = [["定妆", ROW["cast"]], ["原片帧", ROW["src"]], ["重绘关键帧", ROW["key"]]] + ([["白模（控制视频）", ROW["ctrl"]]] if CTRL else []) + \
           [["生成的视频段" + (f"（{ENGINE['name']}）" if ENGINE else ""), ROW["seg"] - dy], ["成片", ROW["out"] - dy]]
    return {"title": TITLE, "nodes": nodes, "edges": edges, "rows": rows, "world": {"setting": WORLD.get("setting", ""), "style": WORLD.get("style", "")}}


PAGE = r"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__ · 节点图</title>
<style>
:root{--bg:#14161a;--dot:#262a31;--node:#20242b;--line:#343a44;--text:#e6e8eb;--dim:#8b93a1;
 --src:#6b7a90;--cast:#c9944a;--key:#4f9d7a;--ctrl:#8d8d8d;--seg:#5b86d6;--out:#c75f7a}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--text);font:13px/1.45 -apple-system,"PingFang SC","Hiragino Sans GB",sans-serif;overflow:hidden}
#bar{position:fixed;z-index:20;top:0;left:0;right:0;height:46px;display:flex;align-items:center;gap:14px;padding:0 16px;background:rgba(20,22,26,.92);border-bottom:1px solid var(--line);backdrop-filter:blur(6px)}
#bar h1{font-size:15px;margin:0;font-weight:600}#bar .sp{flex:1}
.lg{display:flex;align-items:center;gap:5px;color:var(--dim);font-size:12px}.lg i{width:10px;height:10px;border-radius:3px;display:inline-block}
button{background:#2a2f38;color:var(--text);border:1px solid var(--line);border-radius:6px;padding:5px 11px;font:inherit;cursor:pointer}button:hover{background:#343a45}
#view{position:absolute;inset:46px 0 0 0;overflow:hidden;cursor:grab;background-image:radial-gradient(var(--dot) 1px,transparent 1px);background-size:24px 24px}
#view.drag{cursor:grabbing}#world{position:absolute;left:0;top:0;transform-origin:0 0}
svg#wires{position:absolute;left:0;top:0;overflow:visible;pointer-events:none}
path.w{fill:none;stroke-width:2;opacity:.55}path.w.hi{opacity:1;stroke-width:3.5}path.w.lo{opacity:.08}
.node{position:absolute;background:var(--node);border:1px solid var(--line);border-radius:9px;box-shadow:0 4px 14px rgba(0,0,0,.35)}
.node.miss{border-style:dashed;background:transparent;box-shadow:none}.node.hi{border-color:#fff}.node.lo{opacity:.25}
.hd{display:flex;align-items:center;gap:7px;padding:6px 9px;border-bottom:1px solid var(--line);border-radius:9px 9px 0 0;cursor:pointer}
.hd b{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.hd span{color:var(--dim);font-size:11.5px;white-space:nowrap;margin-left:auto}
.hd i{width:9px;height:9px;border-radius:50%;flex:none}.bd{padding:6px}
.bd img,.bd video{display:block;width:100%;border-radius:5px;background:#000;cursor:zoom-in}
.ph{height:120px;display:flex;align-items:center;justify-content:center;color:var(--dim);font-size:12px}
.badge{font-size:10.5px;background:#3d4350;border-radius:4px;padding:0 5px;margin-left:4px;color:#ffd98a}
.note{width:100%;margin-top:6px;background:#181b20;color:var(--text);border:1px solid var(--line);border-radius:5px;padding:4px 6px;font:inherit;font-size:12px;resize:none;height:26px}
.note:focus{height:60px;outline:1px solid #5b86d6}.note.has{border-color:#c9944a}
.rowlab{position:absolute;left:40px;color:var(--dim);font-size:12px;letter-spacing:.08em}
#lb{position:fixed;inset:0;z-index:50;background:rgba(0,0,0,.88);display:none;align-items:center;justify-content:center;gap:22px;padding:30px}
#lb.on{display:flex}#lb .m{max-width:68vw;max-height:90vh}#lb .m img,#lb .m video{max-width:68vw;max-height:88vh;border-radius:8px;display:block}
#lb .t{width:min(380px,26vw);max-height:88vh;overflow:auto;color:#cfd3d9;font-size:13px;white-space:pre-wrap}#lb .t h3{margin:0 0 8px;font-size:15px;color:#fff}
#toast{position:fixed;z-index:60;bottom:22px;left:50%;transform:translateX(-50%);background:#2a2f38;border:1px solid var(--line);border-radius:8px;padding:8px 14px;display:none}
</style></head><body>
<div id="bar"><h1>__TITLE__</h1>
<span class="lg"><i style="background:var(--src)"></i>原片</span><span class="lg"><i style="background:var(--cast)"></i>定妆</span>
<span class="lg"><i style="background:var(--key)"></i>关键帧</span><span class="lg"><i style="background:var(--ctrl)"></i>白模</span>
<span class="lg"><i style="background:var(--seg)"></i>视频段</span><span class="lg"><i style="background:var(--out)"></i>成片</span>
<span class="sp"></span><span class="lg" id="stat"></span><button id="fit">适应窗口</button><button id="exp">导出意见</button></div>
<div id="view"><div id="world"><svg id="wires"></svg></div></div>
<div id="lb"><div class="m"></div><div class="t"></div></div><div id="toast"></div>
<script>
const G=__DATA__;const KEY='vr-board:'+G.title;
const world=document.getElementById('world'),view=document.getElementById('view'),wires=document.getElementById('wires');
const COL={src:'--src',cast:'--cast',key:'--key',ctrl:'--ctrl',seg:'--seg',out:'--out'};
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
let notes={};try{notes=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
const el={};
G.rows.forEach(([t,y])=>{
  const d=document.createElement('div');d.className='rowlab';d.style.top=(y-24)+'px';d.textContent=t;world.appendChild(d)});
for(const n of G.nodes){
  const d=document.createElement('div');d.className='node'+(n.src?'':' miss');d.style.cssText=`left:${n.x}px;top:${n.y}px;width:${n.w}px`;
  const media=!n.src?`<div class="ph">还没有</div>`:n.kind==='video'?`<video src="${encodeURI(n.src)}" muted loop playsinline preload="metadata"></video>`:`<img src="${encodeURI(n.src)}" loading="lazy">`;
  d.innerHTML=`<div class="hd"><i style="background:${css(COL[n.group])}"></i><b></b><span></span></div><div class="bd">${media}<textarea class="note" placeholder="意见…"></textarea></div>`;
  d.querySelector('b').textContent=n.title;d.querySelector('span').textContent=n.sub||'';
  if(n.badge){const b=document.createElement('em');b.className='badge';b.textContent=n.badge;d.querySelector('b').after(b)}
  const ta=d.querySelector('.note');ta.value=notes[n.id]||'';ta.classList.toggle('has',!!ta.value);
  ta.addEventListener('input',()=>{if(ta.value.trim())notes[n.id]=ta.value;else delete notes[n.id];ta.classList.toggle('has',!!ta.value.trim());try{localStorage.setItem(KEY,JSON.stringify(notes))}catch(e){};stat()});
  ta.addEventListener('pointerdown',e=>e.stopPropagation());ta.addEventListener('wheel',e=>e.stopPropagation());
  const v=d.querySelector('video');if(v){d.addEventListener('mouseenter',()=>v.play().catch(()=>{}));d.addEventListener('mouseleave',()=>v.pause())}
  const m=d.querySelector('img,video');if(m)m.addEventListener('click',e=>{if(!moved)open(n)});
  d.querySelector('.hd').addEventListener('click',()=>{if(!moved)focus(n.id)});
  world.appendChild(d);el[n.id]=d}
function draw(){let s='';for(const [a,b,g] of G.edges){const A=el[a],B=el[b];if(!A||!B)continue;
  const x1=A.offsetLeft+A.offsetWidth/2,y1=A.offsetTop+A.offsetHeight,x2=B.offsetLeft+B.offsetWidth/2,y2=B.offsetTop,dy=Math.max(60,(y2-y1)*.5);
  s+=`<path class="w" data-a="${a}" data-b="${b}" stroke="${css(COL[g])}" d="M${x1},${y1} C${x1},${y1+dy} ${x2},${y2-dy} ${x2},${y2}"/>`}
  wires.innerHTML=s}
let cur=null;function focus(id){cur=cur===id?null:id;const near=new Set([cur]);
  if(cur)for(const [a,b] of G.edges){if(a===cur)near.add(b);if(b===cur)near.add(a)}
  for(const k in el){el[k].classList.toggle('hi',k===cur);el[k].classList.toggle('lo',!!cur&&!near.has(k))}
  wires.querySelectorAll('path').forEach(p=>{const on=p.dataset.a===cur||p.dataset.b===cur;p.classList.toggle('hi',!!cur&&on);p.classList.toggle('lo',!!cur&&!on)})}
let sc=.5,tx=20,ty=20,moved=false;const apply=()=>world.style.transform=`translate(${tx}px,${ty}px) scale(${sc})`;
function fit(){let w=0,h=0;for(const n of G.nodes){const d=el[n.id];w=Math.max(w,n.x+n.w);h=Math.max(h,n.y+d.offsetHeight)}
  sc=Math.min(view.clientWidth/(w+80),view.clientHeight/(h+60),1);tx=(view.clientWidth-w*sc)/2;ty=14;apply()}
view.addEventListener('wheel',e=>{e.preventDefault();const r=view.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top;
  const mouseWheel=e.deltaX===0&&Math.abs(e.deltaY)>=50;   // 鼠标滚轮 / 触控板捏合 = 缩放；触控板双指滑 = 平移
  if(e.ctrlKey||e.metaKey||mouseWheel){const k=Math.exp(-e.deltaY*(e.ctrlKey?.01:.0015)),n=Math.min(3,Math.max(.08,sc*k));tx=mx-(mx-tx)*n/sc;ty=my-(my-ty)*n/sc;sc=n}
  else{tx-=e.deltaX;ty-=e.deltaY}apply()},{passive:false});
let dr=null;view.addEventListener('pointerdown',e=>{dr={x:e.clientX,y:e.clientY,tx,ty};moved=false;view.classList.add('drag')});
window.addEventListener('pointermove',e=>{if(!dr)return;const dx=e.clientX-dr.x,dy=e.clientY-dr.y;if(Math.abs(dx)+Math.abs(dy)>4)moved=true;tx=dr.tx+dx;ty=dr.ty+dy;apply()});
window.addEventListener('pointerup',()=>{dr=null;view.classList.remove('drag');setTimeout(()=>moved=false,0)});
const lb=document.getElementById('lb');function open(n){const m=lb.querySelector('.m'),t=lb.querySelector('.t');
  m.innerHTML=n.kind==='video'?`<video src="${encodeURI(n.src)}" controls autoplay loop></video>`:`<img src="${encodeURI(n.src)}">`;
  t.innerHTML='<h3></h3><div></div>';t.querySelector('h3').textContent=n.title+(n.sub?' · '+n.sub:'');t.querySelector('div').textContent=(n.text||'')+'\n\n'+n.src;lb.classList.add('on')}
lb.addEventListener('click',e=>{if(e.target===lb){lb.classList.remove('on');lb.querySelector('.m').innerHTML=''}});
window.addEventListener('keydown',e=>{if(e.key==='Escape'){lb.classList.remove('on');lb.querySelector('.m').innerHTML='';if(cur)focus(cur)}});
function stat(){const done=G.nodes.filter(n=>n.src).length;document.getElementById('stat').textContent=`${done}/${G.nodes.length} 个节点已完成 · ${Object.keys(notes).length} 条意见`}
function toast(s){const t=document.getElementById('toast');t.textContent=s;t.style.display='block';setTimeout(()=>t.style.display='none',2600)}
document.getElementById('fit').onclick=fit;
document.getElementById('exp').onclick=()=>{const out=JSON.stringify({project:G.title,notes},null,1);
  (navigator.clipboard?navigator.clipboard.writeText(out):Promise.reject()).then(()=>toast('已复制，贴回给 Claude'),()=>{prompt('复制下面的内容贴回给 Claude',out)})};
window.addEventListener('load',()=>{draw();fit();stat()});window.addEventListener('resize',fit);
document.querySelectorAll('img,video').forEach(m=>m.addEventListener(m.tagName==='IMG'?'load':'loadedmetadata',()=>{draw()}));
</script></body></html>"""


if __name__ == "__main__":
    data = build()
    page = PAGE.replace("__TITLE__", html.escape(TITLE)).replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    out = ROOT / "board.html"; out.write_text(page)
    done = sum(1 for n in data["nodes"] if n["src"])
    print(f"board.html：{done}/{len(data['nodes'])} 个节点已有内容")
    if flag("--open"): subprocess.run(["open", str(out)])
