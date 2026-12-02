# 提示词怎么写

模板已经写在脚本里（`art.py` 的 `cast_prompt` / `key_prompt`，`segs.py` / `gen_h3.py` 的 `prompt_for`）。要填的是 `world.json` 的 `setting` / `style` / `purge` / `hero` / `cast`，和 `plan.json` 每张关键帧的 `edit`、每段的 `desc` / `cam` / `sound`。都用英文写。

## 先做节拍对照表（给用户看的，中文）
把原片按时间列出来，右边写新世界观里的对应物。原则：**形状对得上、趣味不丢、那个时代真有**。

| 时间 | 原片 | 古代版 | 中世纪版 |
|---|---|---|---|
| 0–1 秒 | 甩出飞镖 | 弓手满弓放箭 | 长弓手放箭 |
| 2–5 秒 | 小女孩吹泡泡糖，被打破 | 吹糖人的糖泡（琥珀色）| 吹猪尿泡气球（中世纪玩具）|
| 8–11 秒 | 穿过公交车，玻璃碎 | 穿过大马车的纸窗 | 穿过长篷车的铅条玻璃窗 |
| 12–13 秒 | 红兜帽男子举火圈 | 红头巾杂耍艺人举火圈 | 红兜帽小丑举火圈 |
| 18–19 秒 | 小巷里橙色气球炸成花瓣 | 宫墙夹道里橙色油纸伞 | 城堡夹道里万寿菊花球 |
| 19–30 秒 | 女孩看手机、叼棒棒糖，两指夹住飞镖，别在领口 | 皇帝看奏折、叼糖葫芦，两指夹箭，别进衣襟 | 女王看祈祷书、叼蜜棒，两指夹箭，别在披风扣上 |

圆的换圆的，长的换长的，手里拿的换成同样大小的东西，嘴里叼的换成同样细的东西。这样白模贴得住，原片的梗也还在。

## setting：新世界长什么样
一段话：时代、地点、天气、街道和建筑的材料、标志性的东西；场景中途会变（街上 → 宫里）就都写上。
> an imperial Chinese capital in the Ming dynasty on a rainy spring day: wet grey flagstone streets lined with peach trees in full pink blossom, timber-and-brick shops with grey tiled roofs and upturned eaves, red paper lanterns; and later the imperial palace with tall vermilion walls capped by golden glazed roof tiles.

原片里有辨识度高的颜色和天气（粉色的树、雨后的地面），在新世界里找个理由留下来（樱花 → 桃花、苹果花）。成片和原片放在一起看时，这些是"同一个镜头"的证据。

## style：画风
媒介 + 光 + 颜色 + 质感 + 不是什么。
> big-budget live-action Chinese historical film, photorealistic, shot on a cinema camera, soft overcast daylight, wet reflective stone ground, natural slightly muted colours with rich vermilion and gold accents, real fabric, wood and skin texture, cinematic motion blur; not a painting, not an illustration, not a 3D render

> high-budget Japanese anime feature film, hand-drawn cel animation look: clean confident line art, flat cel shading with two-tone shadows, richly painted backgrounds, vivid but harmonious colours, speed lines and smear frames on fast motion; not photorealistic, not 3D, not Western cartoon

实拍类的最后一句（not a painting…）不能省，不然关键帧会带插画味，视频模型跟着跑偏。

## hero：被镜头跟拍的主体
`was` 写原片里它是什么、在画面哪里；`now` 写新的。**视角、朝向、大小、长度全部写死**：
> a war arrow flying straight away from the camera into the scene, seen from directly behind and slightly above: nearest to the camera is its tail — three white goose-feather fletchings bound with red silk thread around a bronze nock — and the slim dark-red lacquered shaft is strongly foreshortened, pointing toward the vanishing point, with a small bronze arrowhead at its far end. It is an ordinary arrow about 80 cm long, small and compact on screen, never lying sideways across the frame and never a long pole (match the arrow design sheet)

不写死的后果（实测）：有的关键帧画成从后面看，有的画成横在画面中间；视频模型在两张之间让它转圈，再加上控制视频里原物的形状，最后拉成一根伸向远处的长杆。
这句话在每段的 `cam` 里再说一遍（视频模型看不到 `world.json`）。

## cast：定妆
出现在两张以上关键帧里的人、贯穿全片的道具才需要。`desc` 写到能画出来为止：
- 人：年龄、气质、脸型、发型发色、头上戴的、每一件衣服（颜色 + 材质 + 款式）、手里拿的、嘴里叼的。开头写 `A fictional …`。
- 道具：材质、颜色、每个部件。
> A fictional young Chinese emperor of about 22, calm, sharp and a little bored: slim face, long straight black hair worn loose down his back with a straight fringe, a small gold hair-crown with a jade pin on top of his head. He wears a bright imperial-yellow silk dragon robe with a white inner collar and a red silk sash, and a dark charcoal fur-trimmed cloak slipping off his shoulders. In one hand he holds a folded accordion-style memorial booklet with a dark blue silk cover; a thin wooden stick of a single candied hawthorn (tanghulu) rests in the corner of his mouth.

新角色的轮廓尽量和原片那个人接近（长发 → 长发、外套滑到肩下 → 披风滑到肩下），白模和他才不打架。

## 关键帧的 edit：这一帧里什么变成什么
模板已经锁死了机位、透视、每样东西的位置和轮廓。`edit` 只逐样写变化，从大到小：场景 → 人 → 道具。
- 用**位置和姿势**指认人（"the figure on the left recoiling with hands in front of the face"），别用原片的长相和衣服——人已经换成灰模，模型看不到。
- 每个人写：变成谁、穿什么、**姿势不变**（"in the same pose"）。
- 道具写：变成什么、**大小位置不变**（"of the same size and position"）。
- 要去掉的东西写"完全去掉 + 这里应该是什么"：
  > The white zebra-crossing stripes in the foreground are removed completely: the whole foreground is the same uniform wet grey flagstone paving as the rest of the street, with no stripes or painted markings of any kind
- 定妆角色出现时，把原片那个人身上的每样东西对到定妆上（"the phone in his other hand becomes the folded memorial booklet he is reading, the lollipop becomes the thin tanghulu stick in his mouth"）。
- 主体已经不在飞（被接住了、收起来了）的帧写 `"no_hero": true`，在 `edit` 里交代它现在在哪。

好例子：
> The inside of the bus becomes the inside of a large, long horse-drawn carriage: dark carved wooden window frames with lattice, pale silk curtains, the yellow poles become yellow-lacquered wooden posts. The figure on the left shielding the face becomes a lady in a cream silk robe with her hair in a bun, in the same recoiling pose; the bearded figure on the right becomes a bearded gentleman in a dark scholar's robe and black gauze hat; the other passengers wear Ming dress. Outside the windows: the ancient street with blossom trees and tiled-roof buildings.

## 段的 desc / cam / sound（给视频模型）
视频模型看得到首帧、尾帧（有的还看得到锚点和白模），看不到剧情。`desc` 按时间顺序讲这一段发生了什么：
- 每个节拍一句：谁、做什么、结果怎样。动词要具体（pierces / bursts into / recoil to either side / catches it between index and middle fingers）。
- 炸开、碎掉的东西写**碎成什么**（"bursts into glittering amber shards"），不写会糊成一团。
- 转场处写"只有…充满画面，没有别人出现"，不然模型会往空档里塞人。
- 有人的段写情绪：`Emotion: unbothered, slightly bored, quietly amused.`
- 写**状态**不写来回动作：
  > The single candied hawthorn on its thin stick stays in the corner of his mouth the whole time; he never takes it out, and no other skewer, candy or stick ever appears.
- 上一段造成的状态，下一段开头重述（箭已经在他指间、伞已经炸开）。

`cam`：镜头怎么动 + 主体长什么样。
> The camera flies forward at high speed right behind the arrow, keeping the arrow in the centre of the frame the whole time, like a first-person chase shot; fast, smooth, with strong motion blur at the edges. The arrow is an ordinary arrow about 80 cm long, seen from behind: we mostly see its white-feathered tail … never stretches into a long pole or beam.

`sound`：这一段的音效，按出现顺序列。模板固定带 `Nobody speaks` 和 `non_diegetic_music: N/A`。

## 四种做法各怎么写
**换世界观**：上面全部。

**只换画风**（内容不变）：
```json
{"setting": "exactly the same place, people, clothes and objects as in the first image — nothing is replaced, only the rendering style changes",
 "style": "stop-motion claymation: everything is sculpted from matte plasticine with visible fingerprints and tool marks, miniature set lighting, shallow depth of field; not live action, not 2D",
 "purge": "no photographic textures", "people": "source"}
```
每张关键帧的 `edit` 写一句就够："Render the whole frame in the new style; every person keeps their own face shape, hair and clothing, re-sculpted in clay."

**换完整角色**（场景不动）：
```json
{"setting": "exactly the same place as in the first image: the same street, buildings, weather and light — the location is not changed",
 "style": "photorealistic, matching the look, lens and colour of the first image exactly",
 "purge": "nothing from the scene is removed",
 "cast": {"hero_a": {"label": "新主角", "name": "the woman", "desc": "A fictional woman of about 30 …"}}}
```
`edit`："Only the people change. The figure seated in the middle becomes the woman (design sheet), in the same pose … Everything else in the frame stays exactly as it is."

**穿越画风**：
```json
{"styles": {"real": "big-budget live-action …", "ink": "Chinese ink-wash painting on rice paper: black ink with soft grey washes, a few touches of colour, visible brush strokes and paper grain",
            "manga": "black-and-white manga page: crisp ink line art, screentone shading, speed lines, no colour", "oil": "thick impasto oil painting, bold visible brush strokes, saturated colour"}}
```
每张关键帧写 `"style": "ink"`，每段写它**主要**的画风，并在 `desc` 开头交代变化：
> The whole picture starts as an ink-wash painting and, as the arrow flies on, turns stroke by stroke into a black-and-white manga drawing.

一段的首帧和尾帧画风不同，视频模型在这一段里自己过渡。画风跨度大的地方，把分段点正好放在想换画风的节拍上。
