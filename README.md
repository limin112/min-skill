# min-skill

**中文** · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português](README.pt-BR.md)

我自己在用的 [Claude Code Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) 和命令行工具合集。按需挑，不用全装。

by [@MinLiBuilds](https://x.com/MinLiBuilds)

## 里面有什么

两类东西，装法不一样。

Skill：放在 `skills/` 下，Claude Code 加载后按需求自动触发。

| Skill | 干什么 | 配套文章 |
|---|---|---|
| [**explain-video**](skills/explain-video) | 把一个概念做成**带旁白的讲解视频**：讨论 → 讲解框架 → HTML 幻灯 → 口播稿 → TTS 人声 → 字幕 → BGM → 录屏 → 合成 | 《从 0 手搓一条口播视频流水线》 |
| [**freetoken-bots**](skills/FreeToken-Bots) | **免费模型雷达 + 零费用路由**：每天扫描 OpenRouter 和 OpenCode Zen 的免费模型（新增 / 取消免费 / 限时 / 匿名），记录免费额度和限流。OpenRouter 免费模型走本地 OpenAI 兼容路由（Chat Completions + Responses API），任何 Agent 都能接，只在免费模型之间切换、绝不碰收费模型；OpenCode Zen 免费模型按官方规定只在 OpenCode 里用，其他 Agent 用 `ftb delegate` 把任务交给 OpenCode。Pi、Codex CLI、OpenCode 实测可用 | [白嫖 OpenRouter 免费旗舰模型](https://x.com/MinLiBuilds/status/2108204485478953149?s=20) |
| [**wechat-publish-template**](skills/wechat-publish-template) | 把 Markdown 转成可直接粘贴进公众号编辑器的 HTML（橙黑赛博朋克风） | [创建真正可用的 Skill 完整教程](https://x.com/MinLiBuilds/status/2055980925452968351?s=20) |
| [**handwriting-stand-up**](skills/handwriting-stand-up) | 把**手写字录屏 / 照片**做成单文件 HTML 续集：字从纸上**立起来**成 3D，前面上演一段中世纪小人的故事，最后倒回纸上 | — |
| [**digital-human-koubo**](skills/digital-human-koubo) | **任意文章 → 本地数字人讲解视频**：读文章写多角色口播稿，每段一个声明式画面（配图圈重点、滚动数字、终端、流程、标签、金句…）→ 本地文生图出角色（可挂自己训的人物 LoRA）→ MiniMax H3（Turbo 8 步、双卡）分段生成「画面 + 原生配音」→ whisper 回听 → 通用 Remotion 模板出片。魔幻 / 科技 / 温暖 / 史诗四种配色 + 代码合成配乐；多角色同台、多语言、双语字幕。例子：一篇 LoRA 训练文章 → 3 分半讲解片 | [任意文章 → 本地数字人讲解](https://x.com/MinLiBuilds/status/2114876477267386417?s=20) · [成片](skills/digital-human-koubo/examples/ep01-moss-lora/ep01.mp4) · [MOSS-Image 人物 LoRA 教程](https://x.com/MinLiBuilds/status/2114617833787470247?s=20) |
| [**hdr-video**](skills/hdr-video) | 把普通视频（或其中一段）转成 **HLG HDR**（10-bit HEVC），HDR 屏上云、太阳、水面反光这些高光会“发光”；还能出**左 SDR / 右 HDR 的左右对比**。纯 ffmpeg + 自己生成的 3D LUT（不依赖 zscale），参数按实测亮度分布来选，输出标记自检 | — |
| [**copyKakasi**](skills/copy-kakasi) | **一镜一镜重拍一段视频，只换演员**（本人、明确同意的成年人或 AI 虚构角色）：切镜头 → 换脸 / 打码重画 → 无限画布逐镜头确认 → 自己部署的 MiniMax H3 首尾帧模式生成 → 调色拼片。H3 地址由你自己指定 | [逐帧复刻 MV 的《焚诀》Skill](https://x.com/MinLiBuilds/status/2118188301123514550) |
| [**videoRemake**](skills/video-remake) | **给一段视频，聊几句，出另一个版本**：镜头运动和节奏照原片，内容整个换掉——换世界观（现代街头 → 古代皇宫 / 欧洲中世纪）、换画风（忍者动漫）、换完整角色（场景不动只换人）、或一路穿越水墨、漫画、油画。每个节拍钉一张照原帧重绘的关键帧（重绘前先把原片的人换成灰模），逐段生成后对齐到原片的帧数再拼接；**生成视频不绑定平台**：自己的显卡和本地模型、任何视频平台的接口、或在网页上手工生成后放回来都行；每个工程一页节点图管理页 | — |

工具：放在 `tools/` 下，是独立的命令行程序，Claude Code 不会加载它们，按各自 README 手动安装。

| 工具 | 干什么 | 适用 |
|---|---|---|
| [**uu-term-bridge**](tools/uu-term-bridge) | 让网易UU远程手机端的终端列表看到并接管 Mac 上 iTerm2 的每个标签，手机新开的终端在 Mac 自动弹窗 | [1 分钟，开源模型原生支持移动端](https://x.com/MinLiBuilds/status/2096238709381476424?s=20) |
| [**deep-live-cam-web**](tools/deep-live-cam-web) | **一张照片实时换脸直播**的网页工作台：照片库一键切换、弹窗给 OBS、画面固定延迟对口型。Apple 芯片 Mac 本机跑（CoreML，M5 实测 720p 21 fps），也能连 NVIDIA 显卡服务器 | Mac / Linux + NVIDIA |

## 安装

### 只要一个 skill

把那个文件夹拷到 `~/.claude/skills/` 下就行，不需要整个仓库：

```bash
cd ~
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p .claude/skills
cp -r /tmp/min-skill/skills/explain-video .claude/skills/explain-video
```

换成 `freetoken-bots`、`wechat-publish-template`、`handwriting-stand-up`、`digital-human-koubo`、`hdr-video`、`copy-kakasi`、`video-remake` 同理。重启 Claude Code 生效。

### 全部 skill 一起装

先 `cd` 到用户目录，再用相对路径 clone（避开 `~` 在 Windows 不展开的坑）：

```bash
cd ~
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

重启 Claude Code 即生效，`skills/` 下的 skill 会一起加载，`tools/` 不会被加载。验证一下：

```bash
claude plugin details minli-skill
#   Skills (8)  copy-kakasi, digital-human-koubo, explain-video, freetoken-bots, handwriting-stand-up, hdr-video, video-remake, wechat-publish-template
```

> **Windows cmd.exe 用户**：第 1 步改成 `cd /d %USERPROFILE%`，第 2 步原样跑就行（路径分隔符用 `/` 现代 git 也接受）。
>
> ⚠️ **不要写成 `git clone ... ~/...`**——`~` 在 Windows 的 cmd 和 PowerShell 里不会展开，会在当前目录下创建一个字面的 `~` 文件夹。
>
> 如果 clone 报错 `could not create work tree dir`，说明 `.claude/skills/` 不存在，先建一下：`mkdir -p .claude/skills`（cmd 用 `mkdir .claude\skills`），再 clone。

只想对**当前项目**生效，就 clone 到项目里（不用 cd）：

```bash
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

更新：`cd ~/.claude/skills/minli-skill && git pull`。
不想要了：删掉这个目录就行（`claude plugin disable minli-skill@skills-dir` 可以只停用不删）。

### 只要一个工具

clone 到任意位置，进那个工具的目录，看它的 README 装：

```bash
git clone https://github.com/limin112/min-skill.git
cd min-skill/tools/uu-term-bridge
./install.sh --dry-run   # 先看会做什么
./install.sh
```

每个工具都自带 `uninstall.sh`，不想要了跑一下就干净了。

## 怎么用

Skill 不用记命令，直接说需求，Claude 识别到就会触发：

- “帮我做一条讲解视频，主题是 XXX” → `explain-video`
- “把 `draft.md` 转成公众号” → `wechat-publish-template`
- “把这个视频里的手写字立起来，讲个故事” → `handwriting-stand-up`
- “把这篇文章做成讲解视频” / “用数字人讲一下这个链接” / “做个数字人口播” → `digital-human-koubo`
- “把这段视频做成 HDR” / “SDR 转 HDR，左右对比一下” → `hdr-video`

工具装完按它 README 里说的用，和 Claude Code 无关。

每个目录下的 README 有各自的详细用法、依赖和已知短板。

## 这个仓库长什么样

```
min-skill/
├── .claude-plugin/plugin.json      ← 让整个文件夹作为一个 skill 合集被加载
├── skills/                         ← Claude Code 加载的 skill
│   ├── copy-kakasi/                ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   ├── digital-human-koubo/        ← SKILL.md + scripts/ + references/ + templates/ + assets/ + examples/
│   ├── explain-video/              ← SKILL.md + scripts/ + references/
│   ├── FreeToken-Bots/             ← SKILL.md + bin/ + freetoken_bots/ + scripts/ + examples/ + tests/
│   ├── handwriting-stand-up/       ← SKILL.md + engine/ + scripts/ + references/ + examples/
│   ├── hdr-video/                  ← SKILL.md + scripts/ + references/
│   ├── video-remake/               ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   └── wechat-publish-template/    ← SKILL.md + assets/ + references/ + evals/
└── tools/                          ← 独立工具，不是 skill，手动安装
    ├── deep-live-cam-web/          ← install.sh + start.sh + remote.sh + web_server.py + index.html
    └── uu-term-bridge/             ← install.sh + bin/ + test/
```

`skills/` 下每多一个带 `SKILL.md` 的文件夹，就多一个 skill，不用改任何配置。`tools/` 下的东西不受这个机制影响。

> 这个仓库原来叫 `wechat-publish-template`，后来叫 `minli-skill`。旧地址 GitHub 会自动重定向到这里；
> 按旧方式 clone 到 `~/.claude/skills/minli-skill` 的，`git pull` 就能拿到最新的。

## License

MIT。`tools/deep-live-cam-web` 例外，按 AGPL-3.0（和它调用的上游 Deep-Live-Cam 一致），见该目录下的 LICENSE。
