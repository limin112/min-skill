#!/usr/bin/env python3
"""逐段生成视频：每段的首帧、尾帧（都是重绘好的关键帧）+ 提示词 → gen/<段>.mp4。在工程根目录跑。

用什么生成由用户定，写在 project.json 的 "engine"（或用户配置的 default_engine）。这个脚本只负责转给对应的那一种：

  manual        什么平台都行：导出每段的包，用户自己去生成，把片子放回来      （gen_any.py）
  <自己起的名>   用户接的平台或本地模型：用户配置 engines.<名字>.command        （gen_any.py）
  h3            自带的适配：用户自己部署的 MiniMax H3（ComfyUI）              （gen_h3.py）
  opendesign    自带的适配：Open Design 媒体接口上的视频模型                   （gen_od.py）

  python3 gen.py which            现在用的是哪一种、它吃不吃控制视频和段内锚点
  python3 gen.py print [A B]      每段用哪些帧、多长、提示词（不生成、不花钱）
  python3 gen.py run [--only A,B] [--redo C]
  各种方式自己的参数：python3 gen.py help

每段的首帧 = 上一段的尾帧（同一张图），所以接缝处画面是连续的。帧优先级：keys/user/（用户自己做的）> keys/new/。
怎么接一个新平台：references/engines.md。
"""
import importlib, sys
from common import engine

MOD = {"h3": "gen_h3", "opendesign": "gen_od", "command": "gen_any", "manual": "gen_any"}

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if not cmd: sys.exit(__doc__)
    E = engine()
    if cmd == "which":
        yes = lambda b: "吃" if b else "不吃"
        print(f"{E['name']}（{MOD[E['type']]}.py）：{yes(E['control'])}控制视频，{yes(E['anchors'])}段内锚点"
              + ("；manual 的包里会带上白模和锚点帧，用不用看平台" if E["type"] == "manual" else ""))
        sys.exit(0)
    m = importlib.import_module(MOD[E["type"]])
    if cmd == "help": sys.exit(f"{__doc__}\n—— 现在用的是 {E['name']} ——\n{m.__doc__}")
    m.main()
