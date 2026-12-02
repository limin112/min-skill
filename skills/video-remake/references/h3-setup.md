# 自己的 ComfyUI：H3、深度、抠人要装什么

这一篇只和两件事有关：`engine` 选了 `h3`（用自己部署的 MiniMax H3 生成），或者要做深度白模和抠人（`control.py`，只需要下表里加粗的 Depth Anything 3 和 SAM 3.1，不需要 H3）。用别的方式生成、也不做白模的，不用看。

videoRemake 不带模型，也不写任何机器地址。机器由用户自己部署，地址由用户自己指定。

## 协议，先看
[MiniMax H3 Community License](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE)，原文为准：
- **授权地区不含欧盟、英国、韩国、美国**。
- 禁止侵犯第三方权利（包括未经授权创作衍生作品）、未经同意冒充他人、损害未成年人。
- 公开发布机器生成的内容要清楚标明。本地生成内容商用需另行取得授权。
- 权重自己下载，本仓库不分发。Fun ControlNet（alibaba-pai）、Turbo LoRA、Depth Anything 3、SAM3 各有各的协议，下载时自己确认。

## 要什么
NVIDIA 显卡。实测环境：48G 显存、ComfyUI 0.47、动态显存模式，1024×768×141 帧占 34G 左右。24G 的卡要降 `size`（如 768×576），没有实测过。

| 东西 | 文件 | 放哪（ComfyUI/models/ 下）|
|---|---|---|
| ComfyUI | ≥ 0.38（带 `MiniMaxH3FunControlNetApply`、`DA3Inference`、`SAM3_Detect` 节点）| |
| H3 首尾帧底模 | `minimax_h3_fl2va_pruned_int8_convrot.safetensors`（21G）| `diffusion_models/` |
| 文本编码器 | `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors`（16G）| `text_encoders/` |
| VAE | `minimax_h3_video_vae_fp16.safetensors`、`minimax_h3_audio_vae_fp32.safetensors` | `vae/` |
| **Fun ControlNet Union 2.0** | `minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot.safetensors`（4.5G）| `model_patches/` |
| Turbo 加速 | 节点 `ComfyUI-MiniMax-H3-Turbo` + `minimax_h3_turbo_v4_step600_ema.safetensors` | `custom_nodes/`、`loras/` |
| **Depth Anything 3** | `depth_anything_3_mono_large.safetensors`（1.3G）| `geometry_estimation/` |
| **SAM 3.1** | `sam3.1_multiplex_fp16.safetensors`（1.7G）| `checkpoints/` |

来源：H3 和 ControlNet 在 HuggingFace `Comfy-Org/MiniMax-H3`（ModelScope 同名仓库也有）；Depth Anything 3 在 `Comfy-Org/Depth-Anything-3`；SAM3 在 `Comfy-Org/sam3.1`。国内机器连不上 HuggingFace 时用 ModelScope 或 hf-mirror.com，`curl -L -C -` 断点续传，下完核对字节数。Turbo 的装法和 copy-kakasi 一样（`scripts/h3_setup_accel.sh`）。

文件名不一样时，在用户配置的 `h3.models` 里改（键名：`fl2va`、`text_encoder`、`video_vae`、`audio_vae`、`control`、`depth`、`sam3`）。

## 升级已有的 ComfyUI
```bash
cd /path/to/ComfyUI
git rev-parse HEAD > ~/comfy_head_before.txt; /path/to/python -m pip freeze > ~/pip_freeze_before.txt   # 先留底
git fetch --tags && git checkout v0.47.0
/path/to/python -m pip install -r requirements.txt
```
机器是共享的就先问清楚别人在不在用。退回去：`git checkout <留底的 commit>` 再按留底的包列表装回。

## 指定地址
```bash
python3 scripts/configure.py --host my-gpu --comfy-root /path/to/ComfyUI --ports 8188,8190    # ssh 别名；多张卡配多个端口
python3 scripts/configure.py --host local  --comfy-root /path/to/ComfyUI --ports 8188         # 就在本机
python3 scripts/configure.py --comfy-host 10.0.0.5                                            # ComfyUI 监听的不是 127.0.0.1 时
python3 scripts/doctor.py --h3
```
写到 `~/.config/video-remake/config.json`（权限 600）。换位置：`export VIDEO_REMAKE_CONFIG=<路径>`。临时换机器：`export VIDEO_REMAKE_H3_HOST=<别名>`。
和 ComfyUI 的通信都通过 ssh 在 H3 机器上用 curl 发，本机不需要能直连它的端口。别把 ComfyUI 暴露到公网。

## 服务怎么起
- **默认**：你自己保持 ComfyUI 在跑，脚本只投任务。**用动态显存模式起**（不要加 `--disable-dynamic-vram`），否则带 ControlNet 的任务会爆显存。
- **让脚本来起**：拷一份 `templates/start_comfy.sh` 到 H3 机器，然后
  ```bash
  python3 scripts/configure.py --start-command 'GPU={gpu} PORT={port} DYNVRAM=1 COMFY=/path/to/ComfyUI PY=/path/to/python bash /path/to/start_comfy.sh'
  ```
  每张卡起一个实例；`gen.py down` 只停脚本自己起的、队列空了的。

## 速度参考（两张 4090 48G）
| 步骤 | 用时 |
|---|---|
| 30 秒原片转深度（720 帧）| 约 70 秒 |
| 30 秒原片抠人（SAM3）| 几分钟到十几分钟，看人数 |
| 一段 141 帧 · 1024×768 · Turbo 8 步 + ControlNet | 约 30 秒一步，含加载和解码 5–8 分钟 |
| 30 秒成片（5 段，两张卡）| 约 20 分钟 |
| 一张关键帧（Codex 出图）| 1–3 分钟，可以并发 4–6 张 |
