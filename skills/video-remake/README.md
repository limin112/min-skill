# videoRemake

**给一段视频，聊几句，出另一个版本。** 一个 [Claude Code](https://claude.com/claude-code) Skill：镜头运动、节奏、每个节拍的时间点都照原片，内容整个换掉——换世界观、换画风、换完整角色，或者一路穿越不同的画风。

它管的是**怎么做出来**，不绑定任何视频模型或平台：生成视频这一步用什么由你定——自己的显卡和本地模型、任何视频平台的接口、或者在网页上手工生成再把片子放回来。

*Give it a video and a sentence; it remakes the video with the same camera move and timing but a different world, art style or cast. The skill is the method, not a platform: the video-generation step is pluggable (your own GPU and local model, any video platform's API via a one-line command, or manual export/import through any web UI). Docs are in Chinese.*

```
原片 ─▶ 拆片、看节拍 ─▶ 和你定节拍对照表 ─▶ 定妆图 ─▶ 逐张重绘关键帧（原片的人先换成灰模）
  │                                                        │  节点图管理页：逐张看、写意见
  └─▶ 深度白模（可选：模型吃控制视频时用）──────────────────────▼
成片 + 对照版 ◀─ 对齐、拼接、配原片声音 ◀─ 逐段生成：每段首尾钉在关键帧上（用你选的模型或平台）
```

为什么对得上：每个节拍钉一张**照原帧重绘的关键帧**，相邻两段共用同一张，接缝处是同一张图；每段生成后对齐到它在原片里的帧数，所以每个节拍落在原片的同一帧上。视频模型能吃控制视频时，再把原片转成**深度白模**（只留"谁在哪、多大、往哪动"，不带颜色、材质和脸）一起给它，段内的动作也跟着原片走。

## 能做什么
| 你说 | 它做 |
|---|---|
| "改成古代射箭，射进皇宫到皇帝面前" | **换世界观**：每个节拍换成那个时代形状相近的东西（泡泡糖 → 吹糖人，公交车 → 大马车，小巷 → 宫墙夹道）|
| "做成日本忍者动漫风" | **换世界观 + 换画风** |
| "场景别动，把这个人换成一位老爷爷" | **换完整角色**：只有人物区域重新生成，背景是原片原样 |
| "让它一路飞进水墨、漫画、油画里" | **穿越画风**：每张关键帧一种画风，段内自动过渡 |

同一段 30 秒的原片（一镜到底、跟着一枚飞镖飞）实测做了：古代皇宫版、欧洲中世纪版、日本忍者动漫版、穿越画风版，和一段只换人的测试。

## 使用边界，先看
- **原片**：只处理你有权使用的视频。别人的作品没有授权时只做个人学习研究，成片不要公开发布或商用。不去水印，不绕过平台下载限制。
- **人**：新角色只能是 AI 虚构角色、你本人、本人明确同意的成年人。不做公众人物，不做未成年真人。原片里的人默认先换成灰模（只剩姿势的灰色雕像）再重绘，他们的脸不会带进新片。
- **模型和平台**：用哪个视频模型、哪个平台是你的选择，它们各有各的协议（能用的地区、能不能商用、要不要标注）和内容审核。用外部平台时，重绘好的关键帧和提示词会上传到那个平台。公开发布要标明机器生成。

MIT 协议只覆盖这个仓库的代码，详见 [NOTICE.md](NOTICE.md)。这不是法律意见。

## 需要什么
| | 要求 |
|---|---|
| 控制端 | macOS / Linux，Python ≥ 3.10，FFmpeg（libx264），`pip3 install -r requirements.txt` |
| 出图 | [Codex CLI](https://github.com/openai/codex)（定妆图和关键帧；自己做的图放进 `keys/user/` 也行）|
| 生成视频 | **你选**，见下表。要求只有一条：能按「首帧 + 尾帧 + 提示词」出一段视频 |
| 深度白模、抠人（可选）| 一台装了 Depth Anything 3 和 SAM3 的 ComfyUI。没有也能做，只是原片的人不换灰模、生成时只靠首尾帧 |

| 生成视频用什么 | 工程里写 | 说明 |
|---|---|---|
| 任何平台的网页 / App | `"engine": "manual"` | skill 给每段导出一个包（首帧、尾帧、提示词、说明），你去生成，把片子放回包里，它收回来对齐。不用配置 |
| 任何平台的接口、本地模型 | `"engine": "<你起的名字>"` | 登记一条"生成一段"的命令，之后全自动。Claude 可以照那个平台的文档帮你写这条命令 |
| 自己部署的 MiniMax H3 | `"engine": "h3"` | 自带的适配。吃深度白模和段内锚点，动作逐帧贴原片。[要装什么](references/h3-setup.md) |
| Open Design 媒体接口 | `"engine": "opendesign"` | 自带的适配，按秒计费 |

怎么选、怎么接一个新平台：[references/engines.md](references/engines.md)。

## 安装
```bash
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p ~/.claude/skills && cp -R /tmp/min-skill/skills/video-remake ~/.claude/skills/
pip3 install -r ~/.claude/skills/video-remake/requirements.txt
S=~/.claude/skills/video-remake/scripts
python3 $S/doctor.py                      # 查本机，列出能用哪些方式生成视频
```
生成方式按需配置（都存在 `~/.config/video-remake/config.json`，权限 600；仓库里没有任何机器地址和密钥）：
```bash
# 接一个平台或本地模型：一条命令生成一段，{out} 是片子写到哪
python3 $S/configure.py --engine myapi --durations 5,10 --jobs 2 \
  --command 'python3 /path/to/my_platform.py --first {first} --last {last} --prompt-file {prompt_file} --seconds {seconds} --out {out}'
# 自己的 ComfyUI（H3 生成，或只做深度白模和抠人）：ssh 别名，或 --host local
python3 $S/configure.py --host my-gpu --comfy-root /path/to/ComfyUI --ports 8188,8190
python3 $S/doctor.py --engine h3
# 工程没写 engine 时默认用哪一种
python3 $S/configure.py --default-engine manual
```

实测参考：一段 30 秒、一镜到底的原片，关键帧出图约 10 分钟。用吃控制视频的本地模型（两张 48G 的 4090）切 5 段，生成约 20 分钟；用只吃首尾帧、一次最长 5 秒的在线模型切 10 段，每段 3–6 分钟，一段段排队。

## 使用
在 Claude Code 里说：
> 用 videoRemake 把 `src/clip.mp4` 改成古代射箭：一支箭射出去，飞进皇宫，到皇帝面前。

它会先问你用什么生成视频，给你一张节拍对照表，之后在定妆、关键帧、成片三处停下来给你看。每个工程有一页 `board.html`（节点图：原帧 → 关键帧 → 白模 → 视频段 → 成片），可以逐个节点写意见再导出给它，只重做那几处。

不用 Claude Code 也能手动跑，命令见 [SKILL.md](SKILL.md)，配置模板在 [examples/minimal/](examples/minimal/)。

## 目录结构
| 路径 | 内容 |
|---|---|
| `SKILL.md` | 流程、红线、四种做法、返工对照表 |
| `references/` | 配置字段、提示词写法、各种生成方式和怎么接新平台、自己部署 ComfyUI、实测踩过的坑 |
| `scripts/` | `prep` 拆片 · `art` 定妆和关键帧 · `control` 深度白模和抠人 · `gen` 生成（按 `engine` 转给 `gen_any` / `gen_h3` / `gen_od`，共用 `segs`）· `finish` 成片和检验图 · `board` 节点图 · `doctor` / `configure` 环境 |
| `examples/minimal/` | 三个 json 的模板 |
| `tests/` | 回归测试：配置校验、拆片、各种生成方式（导出包、自己接的命令、对齐）、拼片、节点图 |

## 测试
在本目录下跑（不需要显卡，不连任何机器和平台，不调出图；要 ffmpeg）：
```bash
pip3 install -r requirements-dev.txt
python3 -m pytest tests
```

## 协议
代码和文档用 [MIT](LICENSE)。第三方组件见 [NOTICE.md](NOTICE.md)。
