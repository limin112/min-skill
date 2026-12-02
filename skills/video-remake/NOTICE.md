# Notice / 第三方说明

MIT 协议（LICENSE）只覆盖本仓库的代码和文档。**模型、权重、你用的视频平台和你处理的视频不在其中**，它们有各自的权利和协议，使用前自己确认。

本仓库不绑定任何视频模型或平台：用什么生成由你决定（`references/engines.md`）。用外部平台时，重绘好的关键帧和提示词会上传到那个平台，按它的服务条款保存、审核和计费；能不能商用、要不要标注、哪些地区可用，以那个平台和模型的协议为准。下表是仓库里自带适配、或流程里用到的第三方组件，都是可选的。

MiniMax H3 is licensed under the MiniMax H3 Community License Agreement, Copyright © 2026 MiniMax. All Rights Reserved.

| 组件 | 用在哪 | 协议 | 说明 |
|---|---|---|---|
| [MiniMax H3](https://github.com/MiniMax-AI/MiniMax-H3) | 视频生成（`engine: h3`，可选）| [MiniMax H3 Community License](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE) | 用户自行下载部署，不在本仓库。授权地区不含欧盟、英国、韩国、美国；有使用限制 |
| [MiniMax-H3-Fun-Controlnet-Union](https://huggingface.co/alibaba-pai/MiniMax-H3-Fun-Controlnet-Union) | 用深度白模控制动作 | 见其仓库的 LICENSE / NOTICE | 用户自行下载，不在本仓库 |
| [Larryvrh/ComfyUI-MiniMax-H3-Turbo](https://github.com/Larryvrh/ComfyUI-MiniMax-H3-Turbo) + Turbo LoRA | H3 8 步加速 | Apache-2.0（节点）/ 见 LoRA 仓库 | 用户自行安装，不在本仓库 |
| Depth Anything 3 | 原片转深度 | 见其仓库 | 用户自行下载（`Comfy-Org/Depth-Anything-3`），不在本仓库 |
| SAM 3.1 | 抠出原片里的人 | 见其仓库 | 用户自行下载（`Comfy-Org/sam3.1`），不在本仓库 |
| [ComfyUI](https://github.com/comfyanonymous/ComfyUI) | 跑上面这些模型 | GPL-3.0 | 用户自行安装，本仓库通过 HTTP API 调用 |
| Pillow、NumPy、FFmpeg | 图像视频处理 | 各自协议 | 用户自行安装 |
| [Codex CLI](https://github.com/openai/codex) | 出图 | 见其仓库和你的账号条款 | 用户自行安装 |
| Open Design 媒体接口 | 视频生成（`engine: opendesign`，可选）| 见其服务条款和你的账号条款 | 按量计费的在线服务；本仓库只有调用它的代码（`scripts/gen_od.py`），与其没有关联 |

连接 H3 的代码（`scripts/h3_client.py`、`configure.py`、`templates/start_comfy.sh`）来自本仓库的 copy-kakasi，后者演化自 [limin112/moss-koubo](https://github.com/limin112/moss-koubo)（MIT），再往上 fork 自 [andyhuo520/digital-human-koubo](https://github.com/andyhuo520/digital-human-koubo)（MIT）。
