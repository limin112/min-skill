# videoRemake

**给一段视频，聊几句，出另一个版本。** 一个 [Claude Code](https://claude.com/claude-code) Skill：镜头运动、节奏、每个节拍的时间点都照原片，内容整个换掉——换世界观、换画风、换完整角色，或者一路穿越不同的画风。目前在本地 MiniMax H3（ComfyUI）+ Codex（gpt-image）上跑通；**没有显卡**也能跑，生成这一步改走 OpenDesign Go 接口上的 MAGI-2。

*Give it a video and a sentence; it remakes the video with the same camera move and timing but a different world, art style or cast. Tested end to end with a self-hosted MiniMax H3 (ComfyUI) + Codex (gpt-image); without a GPU, the generation step can use MAGI-2 via the OpenDesign Go API instead. Docs are in Chinese.*

```
原片 ─▶ 拆片、看节拍 ─▶ 和你定节拍对照表 ─▶ 定妆图 ─▶ 逐张重绘关键帧（原片的人先换成灰模）
  │                                                        │  节点图管理页：逐张看、写意见
  └─▶ 深度白模（控制视频）───────────────────────────────────▼
成片 + 三联对照 ◀─ 拼接、配原片声音 ◀─ H3：首尾帧 + 段内锚点 + 白模控制，逐段生成
```

为什么对得上：原片转成**深度白模**当控制视频，只留"谁在哪、多大、往哪动"，不带颜色、材质和脸。新画面的每个节拍都落在原片的同一帧上；相邻两段共用同一张关键帧，接缝看不出来。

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
- **模型**：MiniMax H3 社区协议不覆盖欧盟、英国、韩国、美国；本地生成内容商用需另行取得授权；公开发布要标明机器生成。

MIT 协议只覆盖这个仓库的代码，详见 [NOTICE.md](NOTICE.md)。这不是法律意见。

## 需要什么
| | 要求 |
|---|---|
| 控制端 | macOS / Linux，Python ≥ 3.10，FFmpeg（libx264），`pip3 install -r requirements.txt` |
| 视频生成（二选一） | **A. 你自己的 NVIDIA 显卡 + MiniMax H3（ComfyUI ≥ 0.38）**，在本机或能 ssh 的机器上，另需 Fun ControlNet、Depth Anything 3、SAM3。[装什么、怎么装](references/h3-setup.md)<br>**B. 没有显卡：OpenDesign Go 的 API Key**，用 MAGI-2 等视频模型生成，见下面「没有显卡」 |
| 出图 | [Codex CLI](https://github.com/openai/codex) |

实测：两张 48G 的 4090 上，30 秒的片子（5 段）视频生成约 20 分钟，关键帧出图约 10 分钟。走 MAGI-2 时 30 秒切成 8–10 段，每段 3–6 分钟，工作区有并发上限时一段段排队跑。

## 安装
```bash
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p ~/.claude/skills && cp -R /tmp/min-skill/skills/video-remake ~/.claude/skills/
pip3 install -r ~/.claude/skills/video-remake/requirements.txt
S=~/.claude/skills/video-remake/scripts
python3 $S/configure.py --host my-gpu --comfy-root /path/to/ComfyUI --ports 8188,8190   # ssh 别名；或 --host local
python3 $S/doctor.py --h3                                                                # 检查节点和模型
```
仓库里没有任何机器地址；配置存在 `~/.config/video-remake/config.json`（权限 600）。

### 没有显卡：用 MAGI-2
在 OpenDesign Go 控制台创建 API Key，放进环境变量（或用 `configure.py --od-env-file <文件>` 指向一个含这一行的文件）：
```bash
export OPENDESIGN_API_KEY=...
python3 $S/gen_od.py models      # 在工程目录里跑：这个 Key 能用哪些视频模型、各自的时长
```
工程的 `project.json` 写 `"engine": "opendesign"`（可选 `"model": "magi-2"`），其余步骤不变，生成那一步换成 `gen_od.py`。

和 H3 的区别：
- MAGI-2 一条最长 5 秒。skill 按原片的节拍切段，每段首尾帧都钉在重绘好的关键帧上，相邻两段共用同一张，生成后变速对齐原片的时间点再拼起来。
- 只用首帧和尾帧，没有深度白模控制，两张关键帧之间的动作由模型自己补，所以要一个节拍一张关键帧、一段只讲一件事。
- 原片的人换灰模那一步要用 H3 上的抠人模型；没有 H3 时在 `world.json` 写 `"people": "source"`。
- 按秒计费，`run` 开跑前会打印总秒数。中断了再跑一次 `run` 会接着等，同一个任务不会重复提交。

## 使用
在 Claude Code 里说：
> 用 videoRemake 把 `src/clip.mp4` 改成古代射箭：一支箭射出去，飞进皇宫，到皇帝面前。

它会先给你一张节拍对照表，之后在定妆、关键帧、成片三处停下来给你看。每个工程有一页 `board.html`（节点图：原帧 → 关键帧 → 白模 → 视频段 → 成片），可以逐个节点写意见再导出给它，只重做那几处。

不用 Claude Code 也能手动跑，命令见 [SKILL.md](SKILL.md)，配置模板在 [examples/minimal/](examples/minimal/)。

## 目录结构
| 路径 | 内容 |
|---|---|
| `SKILL.md` | 流程、红线、四种做法、返工对照表 |
| `references/` | 配置字段、提示词写法、H3 部署、实测踩过的坑 |
| `scripts/` | `prep` 拆片 · `art` 定妆和关键帧 · `control` 深度白模和抠人 · `gen` 生成 · `finish` 成片和检验图 · `board` 节点图 · `doctor` / `configure` 环境 |
| `examples/minimal/` | 三个 json 的模板 |
| `tests/` | 回归测试：配置校验、拆片、工作流构建、拼片、节点图 |

## 测试
在本目录下跑（不需要显卡，不连 H3，不调出图；要 ffmpeg）：
```bash
pip3 install -r requirements-dev.txt
python3 -m pytest tests
```

## 协议
代码和文档用 [MIT](LICENSE)。第三方组件见 [NOTICE.md](NOTICE.md)。
