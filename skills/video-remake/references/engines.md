# 用什么生成视频

skill 不绑定任何视频模型或平台。它交给生成这一步的东西是固定的，拿回来的东西也是固定的，中间用什么由用户定。

**每段交出去**：首帧图、尾帧图（都是重绘好的关键帧）、一段英文提示词、要多长。有的话还有：这一段的深度白模、段内锚点帧、定妆图。
**每段拿回来**：一个视频文件，长度、帧率、分辨率都不限。脚本把它对齐成这一段在原片里的帧数（24fps），首帧、尾帧落在原来的帧号上，再拼起来。

`project.json` 的 `"engine"` 写用哪一种；`gen.py which` 看当前是哪一种、吃不吃控制视频和段内锚点。命令都是 `gen.py print / run`。

| `engine` | 是什么 | 首尾帧 | 控制视频 | 段内锚点 | 要配置什么 |
|---|---|---|---|---|---|
| `manual` | 导出包，用户自己去任何平台生成，把片子放回来 | ✓ | 包里带着，用不用看平台 | 包里带着 | 不用 |
| 自己起的名字 | 一条命令：任何平台的接口、本地模型 | ✓ | 命令里写了 `{control}` 就算 | ✗ | `configure.py --engine` |
| `h3` | 自带的适配：自己部署的 MiniMax H3（ComfyUI）| ✓ | ✓ | ✓ | `configure.py --host`，见 `h3-setup.md` |
| `opendesign` | 自带的适配：Open Design 媒体接口上的视频模型 | ✓ | ✗ | ✗ | 密钥 |

选哪种不由 skill 决定。用户没想好时，把这张表讲给他听：有接口想省事 → 接一条命令；没有接口或只想先试一两段 → `manual`；有显卡、要动作逐帧贴原片 → 能吃控制视频的本地模型。

## manual：什么平台都行
```
python3 $S/gen.py run          # 第一次：给每段写一个包 gen/pack/<段>/
```
包里有 `first.*`、`last.*`、`prompt.txt`、`说明.txt`（这一段几秒、选哪一档时长）；有白模时带 `control.mp4`，有段内锚点时带 `anchor_fNNNN.*`，加 `--refs` 带定妆图 `ref_*.png`。

把包的位置和每段的秒数告诉用户。用户在平台上用「首尾帧」模式生成，**把结果放回同一个包里，文件名随便**，然后再跑一次 `gen.py run`：脚本把它收成 `gen/<段>_raw.mp4`，对齐成 `gen/<段>.mp4`，并列出还差哪几段。

- 关键帧或提示词改过的段：再跑 `run` 时包会重写，旧片子和旧结果挪进 `gen/_old/`，告诉用户这几段要重新生成。
- 平台只有固定几档时长：选不短于这一段的最短一档。多出来的脚本会变速压回去，超过 2.5 倍会显得急。
- 平台只支持首帧、不支持尾帧：接缝对不上（下一段的首帧是关键帧，上一段却不会停在它上面）。这种平台不适合做一镜到底；每段都是硬切的片子可以用。

## 自己接一个平台或本地模型
一条命令生成一段，登记一次，以后和别的方式一样用：
```
python3 $S/configure.py --engine myapi \
  --command 'python3 /path/to/my_platform.py --first {first} --last {last} --prompt-file {prompt_file} --seconds {seconds} --out {out}' \
  --durations 5,10 --jobs 2 --env-file ~/.config/video-remake/myapi.env
```
工程里写 `"engine": "myapi"`（名字自己起）。配置存在用户配置里，不进工程和仓库。

| 占位符 | 换成什么 |
|---|---|
| `{first}` `{last}` | 首帧、尾帧的图片路径 |
| `{prompt}` `{prompt_file}` | 提示词本身（作为一个参数，不经过 shell）/ 存着提示词的文本文件 |
| `{seconds}` | 要生成几秒。配置了 `--durations` 时是挑好的那一档，没配置时是这一段在原片里的秒数 |
| `{frames}` `{fps}` `{width}` `{height}` | 这一段在原片里的帧数、24、工程的生成尺寸 |
| `{control}` | 这一段的深度白模视频。命令里出现它，就当这个模型是照控制视频逐帧生成的：不挑时长、不去尾帧，对照版默认带白模那一屏 |
| `{refs}` | 定妆图路径，逗号隔开（`run --refs` 时才有）|
| `{model}` `{id}` | `project.json` 的 `model`、段名 |
| `{out}` | **必须有**：片子写到这个路径 |

约定：
- 命令退出码是 0 并且写出了 `{out}` 才算成功。别的输出进 `gen/log/<段>.log`。
- `--durations`：平台只出固定几档时长时写上，脚本替你挑。`--jobs`：同时跑几段（平台的并发上限）。`--env-file`：一个 `KEY=VALUE` 文件，跑命令前载入环境变量——密钥放这里，不要写进 `--command`。
- 命令要自己做到"提交 → 等 → 下载"。会扣费的接口，命令最好自己处理断点（同一个 `{id}` 重跑时接着等上次的任务），脚本这一层只知道"这一段有没有片子"。
- 关键帧、提示词、命令改过的段，`run` 时自动重做，旧片子进 `gen/_old/`。

**帮用户接一个平台时**：先查那个平台现在的官方接口文档（不要凭记忆写接口），确认它有没有首尾帧、支持哪几档时长、并发上限、怎么计费；写一个几十行的脚本放在用户自己的目录里（不放进 skill），先用一段试通，再 `configure.py --engine` 登记。密钥问用户要，只放进 `--env-file` 指的文件。

本地模型也是这样接：命令可以是一个调本地 ComfyUI 工作流的脚本，或任何能"两张图 + 一句话 → 一个视频"的程序。

## h3：自己部署的 MiniMax H3
部署和协议见 `h3-setup.md`。它吃控制视频和段内锚点，所以段可以长（5–15 秒，帧数 17k+5），每个节拍和原片的误差在几帧内。
```
python3 $S/gen.py run [--only A,B] [--steps 8] [--tag t1]     # --tag 给试验起名（gen/A_t1.mp4），不覆盖正式结果
    --strength 1.0  --control-end 1.0  --no-control  --no-anchors  --allow-busy  --port 8190
python3 $S/gen.py cancel D,E      # 撤掉还在排队的任务（关键帧要重做时）
python3 $S/gen.py down            # 停掉自己起的 ComfyUI
```
实测（48G 显存的 4090、Turbo 8 步、1024×768）：6 秒一段约 5–8 分钟。多张卡自动分。

## opendesign：Open Design 媒体接口
```
python3 $S/gen.py models          # 这个密钥能用哪些视频模型，各自的时长、比例、参考图数
python3 $S/gen.py run [--model <模型名>] [--jobs 4] [--refs]
```
`project.json` 的 `"model"` 写用哪个模型（不写就用接口列出的第一个）。密钥放环境变量 `OPENDESIGN_API_KEY`，或 `configure.py --od-env-file <文件>`。
- 按秒计费；`run` 第一行打印这次要新生成几段、共多少秒。同样的任务不会重复提交：`gen/od_state.json` 记着任务号，中断了再跑一次 `run` 接着等。
- 工作区有并发上限，超了脚本自己排队。不要同时跑两个 `run`，它们会抢着写状态文件。
- 提交时的幂等键格式不在公开文档里，是照官方客户端的请求来的。哪天提交全部报 `400 invalid_request`，先查 `gen_od.py` 的 `new_idem`。

## 加一个自带的适配
一条命令够用就不要加。确实要（断点续传、扣费保护、能力查询这类）时：在 `scripts/` 里加 `gen_<名字>.py`，提供 `main()`，认 `print` 和 `run`；在 `common.py` 的 `BUILTIN_ENGINES` 和 `gen.py` 的 `MOD` 里登记。只吃首尾帧的，分段任务、提示词、对齐都用 `segs.py` 里现成的（`tasks`、`show`、`notes`、`sig_of`、`retime`），自己只写"提交 → 等 → 下载到 `gen/<段>_raw.mp4`"。机器地址和密钥从用户配置或环境变量读，不写进代码。
