# 工程配置（3 个 json，都在工程根目录）

机器地址、密钥、自己接的平台不在这里，在用户配置里（`configure.py`，见 `engines.md`）。完整模板见 `examples/minimal/`。下面例子里的 `//` 注释只是说明，实际文件要去掉。

## project.json：片子本身
```json
{
 "title": "箭入皇宫",                        // 成片名：out/<title>.mp4
 "source": "/abs/path/原片.mp4",
 "source_rights": "study-only",             // 必填：own / licensed / public-domain / study-only，问过用户再写
 "size": [1024, 768],                       // 生成尺寸，32 的倍数，约 80 万像素，比例跟原片
 "out_size": [1440, 1080],                  // 可选：成片尺寸，不写就是 size 的 2 倍（不超过 1920 宽）
 "src_crop": "1920:804:0:84",               // 可选：ffmpeg crop w:h:x:y，去黑边；不写时原片比例和 size 不一样就居中裁
 "seed": 20261201,
 "job": "vr_arrow_palace",                  // 可选：ComfyUI 机器上 input/output 的子目录名，只能用字母数字下划线连字符
 "ai_label": "AI 生成",                      // 可选：写进成片的元数据（公开发布时要标）
 "engine": "manual",                        // 用什么生成视频，问过用户再写：manual / 用户自己接的名字 / h3 / opendesign（见 engines.md）。不写就用用户配置的 default_engine
 "model": "..."                             // 可选：这种生成方式下用哪个模型（opendesign 用它；自己接的命令里是 {model}）
}
```
常用 `size`：16:9 → `[1152, 640]`，4:3 → `[1024, 768]`，1:1 → `[896, 896]`，9:16 → `[640, 1152]`。

## world.json：新世界的设定（美术圣经）
```json
{
 "setting": "an imperial Chinese capital in the Ming dynasty on a rainy spring day: wet grey flagstone streets lined with peach trees in full pink blossom, ...",
 "style": "big-budget live-action Chinese historical film, photorealistic, soft overcast daylight, ...; not a painting, not an illustration, not a 3D render",
 "purge": "no cars, buses, asphalt, zebra crossings, traffic signs, street lamps, modern clothing, glasses, phones, plastic, Latin letters or any writing",
 "sound": "Natural ambience that fits the scene.",          // 可选：各段没写 sound 时用它
 "people": "clay",                                           // 可选：clay（默认，原片的人先换成灰模再重绘）/ source（照原帧重绘，只换画风时用）
 "keep_scene": true,                                         // 可选：场景不动、只换人。只有人物遮罩里面重新生成，外面用原片（要先跑 control.py people）
 "mask_grow": 24,                                            // 可选：keep_scene 时遮罩往外放大多少像素（新角色比原来的人胖、衣服宽就调大）
 "hero": {                                                   // 可选：被镜头一路跟拍的主体
  "was": "the flat steel throwing blade flying away from the camera in the centre of the frame",
  "now": "a war arrow flying straight away from the camera, seen from directly behind and slightly above: nearest to the camera is its tail — three white goose-feather fletchings ... It is an ordinary arrow about 80 cm long, small and compact on screen, never lying sideways and never a long pole"
 },
 "styles": {"ink": "Chinese ink-wash painting on rice paper, ...", "manga": "black-and-white manga page, screentone, ..."},   // 可选：穿越画风时用，关键帧和段用 "style": "ink" 引用
 "cast": {
  "arrow":   {"kind": "prop", "label": "箭", "name": "the arrow", "desc": "An ancient Chinese war arrow: slim dark red-brown lacquered shaft, ..."},
  "emperor": {"label": "皇帝", "name": "the young emperor", "desc": "A fictional young Chinese emperor of about 22, calm, sharp and a little bored: ..."}
 }
}
```
| 字段 | 用途 |
|---|---|
| `setting` | 新世界长什么样：时代、地点、天气、建筑、街道。进每张关键帧的提示词 |
| `style` | 画风：实拍 / 动漫 / 水墨…，光线、颜色、质感，最后写上"不是什么"。关键帧和视频模型都用它 |
| `purge` | 原片时代里必须消失的东西，逐样列出来 |
| `hero` | `was`：原片里被跟拍的东西和它的位置；`now`：换成什么。**视角、大小、长度都要写死**，不然每张关键帧画得不一样，视频模型会把它拉变形 |
| `cast.<id>` | `desc`：外貌和服装写具体（年龄、脸型、发型、每件衣服的颜色和材质、手里拿什么）。`kind: "prop"` 是道具，`kind: "set"` 是要在多张关键帧里保持一致的场景（大殿、房间），出的是不带人的场景图。`name` 是提示词里怎么称呼它，`label` 是检验图上的显示名。可以带 `style` 单独指定这张定妆图的画风 |
| `people` | `clay`：重绘前把人换成灰模——灰色雕像，看得出姿势和朝向、认不出是谁（要先跑 `control.py people`）。`source`：不换 |
| `keep_scene` | `true`：关键帧重绘后把人物遮罩以外的部分贴回原帧；生成时遮罩外面直接用原片。段里也可以单独写 |

## plan.json：怎么分段、哪些帧是关键帧
```json
{
 "segments": [
  {"id": "A", "start": 0,   "len": 141,
   "desc": "An archer releases an arrow and the camera launches after it down a wet flagstone avenue ... pierces the bubble, which bursts into glittering amber shards; the girl flinches, wide-eyed, unharmed.",
   "cam": "The camera flies forward at high speed right behind the arrow, keeping the arrow in the centre of the frame the whole time ...",
   "sound": "A bowstring twang, the whoosh of an arrow in flight, a crisp glassy pop as the sugar bubble shatters, light rain ambience."},
  {"id": "B", "start": 140, "len": 158, "desc": "...", "cam": "...", "sound": "..."}
 ],
 "keys": [
  {"f": 0,   "label": "弓手放箭", "cast": ["arrow"], "edit": "The person at the left edge becomes an archer seen from behind ..."},
  {"f": 84,  "label": "吹糖人", "anchor": true, "cast": ["arrow", "girl"], "edit": "The child in the yellow raincoat becomes the little girl ..."},
  {"f": 140, "label": "两位女子", "cast": ["arrow"], "edit": "..."}
 ]
}
```
### segments
| 字段 | 用途 |
|---|---|
| `id` | 段名（A、B、C… 或 01、02），成片按数组顺序接 |
| `start` | 这一段在 `ref/ref.mp4` 里的起始帧（24fps，从 0 起）|
| `len` | 帧数，至少 12。只吃首尾帧的生成方式：不长于模型一次能生成的最长时长。`h3`：必须是 17k+5 且在 124–362 之间：124（5.2 秒）、141（5.9）、158（6.6）、175（7.3）、192（8.0）、209、226… |
| `cut` | 原片在这一段开头是硬切时写 `true`（不要求和上一段共用一帧，拼片时也不丢首帧）|
| `desc` | 这一段发生了什么，英文，按时间顺序写，用新世界观的说法。有人的写 `Emotion:` |
| `cam` | 镜头怎么动。被跟拍的主体长什么样、多大，在这里重复一遍 |
| `sound` | 让视频模型配什么音效（成片默认用原片的声音，这一栏主要是别让它出人声和配乐）|
| `style` | 穿越画风时：这一段主要的画风（`world.json` 的 `styles` 里的名字，或直接写一句）|
| `control_strength` | 只在 `h3` 里用：控制强度，默认 1.0。贴不住原片动作加到 1.2–1.5；新造型被原片轮廓框死才降到 0.7 |
| `control_end` | 只在 `h3` 里用：控制管到去噪的哪一步，默认 1.0。**调低会凭空多出人和东西**，一般不动 |
| `rest` | 只吃首尾帧的生成方式用：原片在这一段的开头 / 结尾本来就是静止的（主体被接住、镜头停下）时写 `"start"` / `"end"` / `"both"`。不写的话，脚本会告诉模型"开头已经在动、结尾不要停"，这样相邻两段的运动才连得上 |
| `no_control` | 只在 `h3` 里用：`true` = 这一段不用控制视频（原片这一段没什么可参考的时候）|

一镜到底时，下一段的 `start` 必须等于上一段的最后一帧（`start + len - 1`）。脚本会检查。

### keys
每一段的首帧和尾帧都必须在 `keys` 里（脚本会检查）；段内的锚点自己加。
| 字段 | 用途 |
|---|---|
| `f` | 帧号（`ref/ref.mp4` 里的，24fps）|
| `label` | 检验图和节点图上的名字 |
| `anchor` | `true`：段内锚点，生成时钉在它在原片里的那一帧。首尾帧不用写。只有吃段内锚点的生成方式（`h3`）用得上；`manual` 会把它放进包里 |
| `cast` | 这一帧里出现的定妆角色 / 道具（最多 4 个），它们的定妆图会一起给出图模型 |
| `edit` | **这一帧里什么变成什么**，英文。只写变化，机位和构图模板里已经锁死 |
| `style` | 穿越画风时：这一帧的画风 |
| `recompose` | `true`：这一帧不锁原片的构图，只借原帧的视线方向和光线，前景按 `edit` 重新摆（原片是甩飞镖、新版要拉满弓这种）。白模贴不住这种帧：只吃首尾帧的生成方式随便用；吃控制视频的只放在段的首帧 |
| `no_hero` | `true`：这一帧里没有被跟拍的主体（比如它已经被接住收起来了）|
| `keep_people` | `true`：这一帧不换灰模（画面里的人只是远处的小点，或抠得不对时）|

## 用户配置（不在工程里）：`~/.config/video-remake/config.json`
用 `configure.py` 写，权限 600。机器地址、密钥文件的位置、自己接的平台都在这里。
```json
{
 "default_engine": "manual",                          // 工程没写 engine 时用哪一种
 "engines": {                                         // 自己接的平台 / 本地模型：名字自己起
  "myapi": {"command": "python3 /path/to/my_platform.py --first {first} --last {last} --prompt-file {prompt_file} --seconds {seconds} --out {out}",
            "durations": [5, 10], "jobs": 2, "env_file": "~/.config/video-remake/myapi.env"}
 },
 "h3": {"host": "my-gpu", "comfy_root": "/path/to/ComfyUI", "ports": [8188]},      // 自己的 ComfyUI：h3 用它生成，control.py 用它做深度和抠人
 "opendesign": {"env_file": "~/.config/video-remake/opendesign.env"},
 "image": {"model": "..."}                            // 出图用哪个 Codex 模型
}
```
