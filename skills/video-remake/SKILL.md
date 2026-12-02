---
name: video-remake
description: 「videoRemake / 视频翻拍」：给一段有权使用的视频，聊几句，出另一个版本——镜头运动、节奏、每个节拍的时间点都照原片，内容整个换掉：换世界观（现代街头 → 古代皇宫、欧洲中世纪）、换画风（真人 → 动漫、水墨、黏土）、换完整角色（脸、身体、服装一起换）、或者一路穿越不同画风。流程：拆原片 → 和用户定节拍表 → 定妆图 → 逐张重绘关键帧（原片里的人先换成灰模）→ 原片转深度白模当控制视频 → 用户自己部署的 MiniMax H3（首尾帧 + 段内锚点 + Fun ControlNet）逐段生成（没有 H3 时可改用 Open Design 接口上的 MAGI-2 等模型，只用首尾帧） → 拼片配声 → 节点图管理页。触发：videoRemake、video-remake、「翻拍这个视频」「把这个视频改成古代 / 中世纪 / 动漫风」「照这个视频的运镜做一个…版本」「换成另一个世界观」「整个角色换掉」「穿越不同画风」，以及成片后按段返工。只换演员的脸、别的都不动，用 copy-kakasi。不用于：把未同意的真人、未成年人、公众人物放进去；去水印；绕过平台下载限制。
---

# videoRemake：运镜和节奏照原片，内容整个换掉

`scripts/` 靠工程里的 3 个 json 驱动，命令一律在**工程根目录**跑：`S=<本 skill>/scripts; python3 $S/xxx.py ...`

和 copy-kakasi 的区别：copy-kakasi 只换脸，中间的动作靠提示词猜；这里用**原片的深度图（白模）当控制视频**，动作和运镜由原片驱动，所以能把内容整个换掉还对得上节奏。

## 红线（开工前讲清楚）
- **原片要问来源**：`project.json` 的 `source_rights` 问过用户再写（`own` / `licensed` / `public-domain` / `study-only`）。`study-only` 要讲明：别人的作品没有授权，成片不要公开发布或商用，责任在用户。
- **新角色只能是**：AI 虚构角色、用户本人、本人明确同意的成年人。不做公众人物或"像某某"，不做未成年真人。用户给真人照片时先问是谁、有没有同意。
- **原片里的人不带进新片**：关键帧重绘前默认把人换成灰模（`control.py people`）：灰色雕像，看得出姿势和朝向，认不出是谁，出图模型看不到原来的脸。不要为了省事关掉。
- **模型协议**：MiniMax H3 社区协议不覆盖欧盟、英国、韩国、美国；本地生成内容商用要另买授权；公开发布要标明机器生成（`project.json` 写 `ai_label`）。详见 `references/h3-setup.md`。
- **不去水印、台标**，原片由用户自己提供文件。
- **H3 机器可能是共享的**：队列里有别人的任务时默认不跑，问过用户才加 `--allow-busy`；只停自己起的实例。地址只进用户配置，不写进工程文件和汇报。

## 第 0 步：环境
`python3 $S/doctor.py`（加 `--h3` 连机器查节点和模型）。没配置 H3 时用 `AskUserQuestion` 问一次在哪，**不要猜地址**：
`python3 $S/configure.py --host <ssh别名|local> --comfy-root <ComfyUI路径> --ports 8188,8190 [--comfy-host <监听地址>]`
要求：ComfyUI ≥ 0.38（Fun ControlNet Union 2.0）、H3 fl2va 底模、Turbo 节点、ControlNet、Depth Anything 3、SAM3。缺什么 `doctor.py --h3` 会列出来，装法见 `references/h3-setup.md`。出图走 Codex CLI。

## 工程目录
```
<工程>/
  project.json  world.json  plan.json     ← 格式见 references/config.md，模板在 examples/minimal/
  src/            原片
  ref/            ref.mp4（24fps、生成尺寸）  audio.wav
  cast/           定妆图 <id>.png
  keys/src/       关键帧的原帧      keys/clay/  人换成灰模后的帧（出图模型看到的）
  keys/new/       重绘的关键帧      keys/user/  用户自己做的帧（最高优先）
  ctrl/           depth.mp4（整段白模）  people.mp4（人物遮罩）  <段>.mp4
  gen/            <段>.mp4 + state.json
  out/            成片、对照版        qc/  检验图
  board.html      节点图管理页
```

## 流程（5 个检查点，到了就停下来给用户看）

### 1. 拿原片、看懂它
用户给视频文件，放进 `src/`。写 `project.json`（`source`、`source_rights`、`size`）。`size` 按原片比例选，32 的倍数，约 80 万像素：16:9 → 1152×640，4:3 → 1024×768，9:16 → 640×1152。
```
python3 $S/prep.py ref      # → ref/ref.mp4、qc/overview.jpg（每秒一格），并报硬切点
python3 $S/prep.py scan     # → qc/scan_*.jpg（每 6 帧一格，带帧号）
```
**自己把总览图看一遍**，写出原片的节拍表：每个节拍的时间、画面里有什么、镜头在干什么、被跟拍的主体是什么（一枚飞镖、一个人、一辆车）。

### 2. 定方向和节拍表
用户通常一句话（"改成古代射箭，射进皇宫到皇帝面前"）。你是导演兼美术：把每个节拍换成新世界观里**形状相近**的东西，给用户一张对照表。
- **形状对得上**是硬要求：圆的换圆的（泡泡 → 吹糖人的糖泡），长箱子换长箱子（公交车 → 大马车），窄巷换窄巷（小巷 → 宫墙夹道）。控制视频是原片的形体，形状差太多画面贴不住。
- **保留原片的趣味**：原片的梗（两指夹住飞镖、叼着棒棒糖看手机）换成新世界观里的对应物（两指夹箭、叼着糖葫芦看奏折），别丢掉。
- 那个时代没有的东西一样都不留（斑马线、路牌、眼镜）。写进 `world.json` 的 `purge`。
- 结尾场景和原片几何差太多（窄巷 → 大殿）时讲清取舍：贴原片动作，还是要大场面。

**▶ 检查点 1**：节拍对照表给用户看，确认了再往下。用户没意见的地方自己定，别一条条问。

### 3. 分段、选关键帧（`plan.json`）
- H3 一段 5–15 秒，帧数必须是 17k+5（124、141、158、175、192…）。**一段 5–7 秒最稳**。
- 一镜到底：相邻两段**共用一帧**（下一段 `start` = 上一段最后一帧），同一张关键帧既是上段尾帧又是下段首帧，接缝看不出来。分段点挑**画面干净**的帧（不在甩镜头的模糊里、主体清楚）。
- 原片有硬切：每个镜头一段，段上写 `"cut": true`。
- 只翻拍原片中间的一截也行：第一段的 `start` 不必是 0，对照和配音会从那一帧算起。
- 每段再挑 1–2 个**段内锚点**（`"anchor": true`）：新东西第一次看清的那一帧（糖泡特写、马车内景、皇帝出场）。白模糊成一团的地方（车内透过玻璃、贴脸特写）一定要放锚点。
- 被跟拍的主体在画面里位置变化大的地方（飞镖刚出手、贴着镜头）也放一个锚点。

然后写 `world.json`：`setting`（世界观）、`style`（画风）、`purge`、`hero`（被跟拍的主体 was → now）、`cast`（要保持一致的角色和道具）。写法和例子见 `references/prompts.md`。
```
python3 $S/prep.py keys     # → keys/src/、qc/keys_src.jpg
```

### 4. 定妆
`world.json` 的 `cast` 里：出现在 2 张以上关键帧里的角色、贯穿全片的道具，各出一张定妆图。只露一次面的路人不用。
```
python3 $S/art.py cast      # → cast/<id>.png、qc/cast.jpg
```
**▶ 检查点 2**：定妆图给用户看。这一步改最便宜，后面每张关键帧都照它画。

### 5. 白模
```
python3 $S/control.py depth     # 整段原片 → 深度（约 1–2 分钟）
python3 $S/control.py people    # 把人抠出来（SAM3，30 秒的片子约 10 分钟），给关键帧换灰模用
python3 $S/control.py split     # 按段切开 + qc/control.jpg
```
看 `qc/control.jpg`：哪些帧的白模是糊的，那里要有锚点。

### 6. 重绘关键帧
```
python3 $S/art.py keys --dry --only 84     # 先看一张的提示词
python3 $S/art.py keys --jobs 4            # → keys/new/、qc/keys.jpg、qc/people.jpg
```
每张关键帧的 `edit` 只写"这一帧里什么变成什么"，机位、构图、人的位置由模板锁死。人已经换成灰模，所以用**位置和姿势**指认（"左边捂着脸的那个人变成穿米色绸袍的夫人，姿势不变"），并**写明朝向**（面向镜头 / 背对镜头）。写法见 `references/prompts.md`。
**自己逐张检查** `qc/keys.jpg`，不合格的改 `edit` 重做（删掉 `keys/new/fNNNN.png` 再跑）：
- 原时代的东西有没有残留（斑马线、路牌、现代衣服）
- 被跟拍的主体在各帧里的画法是否一致（朝向、大小）
- 同一个角色在各帧里是不是同一个人
- 构图有没有被改（人的位置、镜头高度）

**▶ 检查点 3**：`python3 $S/board.py --open`，用户在节点图上逐张看，写意见、点「导出意见」贴回来。用户想自己改某一帧，放进 `keys/user/fNNNN.png`。

### 7. 生成
每段的 `desc`（照原片写这一段发生了什么，换成新世界观的说法）、`cam`、`sound` 写进 `plan.json`，然后：
```
python3 $S/gen.py print A                    # 看提示词和用到的帧
python3 $S/gen.py run --only A               # 先跑一段看效果（约 5–8 分钟）
python3 $S/gen.py run                        # 全部；多张卡自动分
```
开跑前把预计时间告诉用户：1024×768、6 秒一段、Turbo 8 步，4090 上约 5–8 分钟一段，两张卡并行。用后台方式跑。中途断了再跑一次 `run`，会接上队列里的任务。关键帧重做过的段会自动算成新任务；还在排队、已经不想要的任务用 `gen.py cancel D,E` 撤掉。
**先跑有人物大动作的那一段**（接住、转身、伸手），它最容易暴露关键帧姿势和原片不一致的问题，早发现早重做关键帧。

### 8. 拼片
```
python3 $S/finish.py cut          # 默认配原片的声音；--audio gen 用 H3 生成的声音，--audio mix 叠加
python3 $S/finish.py seams        # qc/seams.jpg：接缝前后两帧
python3 $S/finish.py strip        # qc/result_*.jpg：成片和原片逐格对照
python3 $S/finish.py compare      # 原片 | 白模 | 成片 三联对照
python3 $S/board.py --open
```
**自己先看一遍** `qc/result_*.jpg` 再交给用户。
**▶ 检查点 4**：成片 + 对照版 + 节点图。按段收意见，只重跑那几段：`gen.py run --redo C` → `finish.py cut` → `board.py`。
**▶ 检查点 5（汇报）**：哪些段返工过、已知瑕疵、GPU 用了多久、文件在哪。

## 没有 H3：用 Open Design 接口上的视频模型（MAGI-2 等）
`project.json` 写 `"engine": "opendesign"`（可选 `"model": "magi-2"`），第 7 步换成 `gen_od.py`，其余步骤和脚本都不变：
```
python3 $S/gen_od.py models                  # 这个密钥能用哪些视频模型、各自的时长
python3 $S/gen_od.py print 01                # 看提示词、首尾帧、生成几秒、变速多少
python3 $S/gen_od.py run [--only 01,02] [--redo 03]
```
密钥放环境变量 `OPENDESIGN_API_KEY`，或 `configure.py --od-env-file <文件>`；没有就用 `AskUserQuestion` 问用户，**不要写进工程和仓库**。
和 H3 的区别，分段时就要考虑：
- **只有首帧 + 尾帧**，没有白模控制和段内锚点，两张关键帧之间的动作是模型自己编的。所以**每个节拍一张关键帧、一段只讲一件事**（30 秒的片子切 8–10 段）。第 5 步的白模只用来给关键帧换灰模（`control.py depth` + `people`，需要 H3；没有 H3 就在 `world.json` 写 `"people": "source"`）。
- 模型时长是固定的几档（MAGI-2 只有 4、5 秒）。段长不受 17k+5 限制，脚本挑不短于这一段的最短档，生成后变速回原片的长度。变速超过 2.5 倍的段动作会显得急，能合并就合并。
- **按秒计费**：开跑前把"共多少秒、单价多少"告诉用户（`run` 的第一行会打印）。同样的任务不会重复提交，中断了再跑一次 `run` 接着等。
- 工作区有并发上限，超了脚本自己排队。

## 四种做法（同一套脚本，区别只在 world.json 和 plan.json）
| 用户要的 | 怎么配 |
|---|---|
| **换世界观**（古代、中世纪、赛博朋克） | `setting` 写新世界，每张关键帧的 `edit` 写对应物；人换灰模（默认） |
| **只换画风**（动漫、水墨、黏土，内容不变） | `setting` 写"和原片一样的场景和人物"，`style` 写新画风；`edit` 可以很短；`"people": "source"`（要保留原来的人物造型时） |
| **换完整角色**（场景不动，人整个换） | `"keep_scene": true`：只有人物遮罩里面重新生成，外面直接用原片。`setting` 写"场景和原片完全一样"，`cast` 里写新角色，`edit` 只写人怎么换。人手里的东西要一起换时，抠人时带上：`control.py people --what "person:16, phone:2"` |
| **穿越画风**（一路飞进不同的画里） | `world.json` 写 `styles: {ink: "...", manga: "..."}`，每张关键帧和每段各写 `"style": "ink"`。一段的首帧和尾帧画风不同，H3 会在这一段里从一种画风变到另一种，正好是"飞进另一幅画" |

## 按意见返工
| 现象 | 改法 |
|---|---|
| 动作、节奏和原片对不上 | 没带控制，或控制太弱：`--strength 1.2`；看 `qc/control.jpg` 那一段白模是不是糊的，糊就加锚点 |
| 凭空多出人、多出东西 | 控制被放松了（`control_end` < 1）就改回 1.0；`desc` 里写"只有…，没有别人" |
| 被跟拍的主体变形（箭变成长杆、忽大忽小） | `hero.now` 写死视角、大小、长度（"about 80 cm, seen from behind, never a long pole"），段的 `cam` 里重复一遍；它位置变化大的地方加锚点；各关键帧里画法统一后重做 |
| 道具凭空变多（一颗糖葫芦变一串） | `desc` 里别写"拿出来 / 放回去"这种来回动作；写"一直在嘴里，没有别的…出现" |
| 新角色被原片的发型、衣服轮廓框住 | 先看是不是真有问题（多数时候没有）。真有：这一段 `control_strength: 0.7`，不要动 `control_end` |
| 原时代的东西残留 | 改那张关键帧的 `edit`：写"完全去掉，这里是和周围一样的…"，比"变成…"管用 |
| 接缝跳 | 两段共用的关键帧不是同一张：检查 `plan.json` 的 start；或那张关键帧在运动模糊里，换一帧当分段点 |
| 显存不够 | ComfyUI 用动态显存模式起（不要 `--disable-dynamic-vram`）；还不够就降 `size` |
| 人被画成背影、脸朝错方向 | 灰模上的脸只是一团影子，模型偶尔会猜错。那张关键帧的 `edit` 里写明朝向："seen from the front, facing the camera"、"her eyes look straight into the lens"、"seen from behind" |
| 主体被接住 / 拿在手里的那一帧，它还在"往前飞" | 那张关键帧写 `"no_hero": true`，在 `edit` 里写它现在怎么被拿着（"held perfectly horizontal between her raised index and middle fingers"）|
| 某一段快结束时人突然"跳"一下（姿势、朝向、景别变了） | 这一段尾帧里人的姿势和原片那一帧不一样，H3 中间照白模走、最后被钉回关键帧。对着 `qc/people.jpg` 比原帧和重绘：手臂伸向哪、身体往哪边倾、头多大。不一样就在 `edit` 里把姿势写死（"her right arm is stretched straight toward the camera, the hand large in the foreground at the left of her face, exactly as the statue's arm"），重做关键帧再重跑这一段和下一段 |
| 出图被服务方的审核拒绝（日志里有 moderation / safety）| **不改写提示词去绕**，也不换模型硬试。先想这一帧是否真的需要那样东西：锚点只是为了让人脸、姿势对上时，可以如实写成一张不含它的帧（`"no_hero": true`）。还不行就不要这张锚点，靠段的 `desc` 交代，并告诉用户哪一帧被拒了 |
| 路人的脸像原片的人 | 没跑 `control.py people`，或那张帧标了 `keep_people`；跑了再重做那张关键帧 |

每改一处都留在 json 里（字段本身就是记录）。

## 详细资料
- `references/config.md`：三个 json 的字段和例子。
- `references/prompts.md`：世界观、定妆、关键帧 `edit`、段 `desc` 的写法，四种做法各一个例子。
- `references/h3-setup.md`：部署 H3 和这条路线要的模型、节点、显存、协议。
- `references/pitfalls.md`：实测踩过的坑，**开工前读一遍**。
