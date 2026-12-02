# min-skill

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Português](README.pt-BR.md)

제가 직접 쓰는 [Claude Code Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)과 명령줄 도구 모음입니다. 필요한 것만 고르면 되고, 전부 설치할 필요는 없습니다.

by [@MinLiBuilds](https://x.com/MinLiBuilds)

> 각 Skill의 지침(`SKILL.md`와 참고 문서)은 중국어로 작성되어 있습니다. Claude에게는 어떤 언어로 말해도 그 내용대로 동작합니다. `tools/` 아래 도구의 README는 중국어로만 제공됩니다.

## 무엇이 들어 있나

두 종류가 있고 설치 방법이 다릅니다.

Skill: `skills/` 아래에 있습니다. Claude Code가 불러온 뒤에는 요청에 맞춰 자동으로 실행됩니다.

| Skill | 하는 일 | 함께 보는 글 |
|---|---|---|
| [**explain-video**](skills/explain-video/README.ko.md) | 개념 하나를 **내레이션이 들어간 설명 영상**으로 만듭니다: 논의 → 설명 구성 → HTML 슬라이드 → 내레이션 원고 → TTS 음성 → 자막 → BGM → 화면 녹화 → 합성 | "내레이션 영상 파이프라인을 0부터 직접 만들기" |
| [**freetoken-bots**](skills/FreeToken-Bots/README.ko.md) | **무료 모델 레이더 + 비용 0원 라우팅**: OpenRouter와 OpenCode Zen의 무료 모델을 매일 스캔하고(신규 / 무료 종료 / 기간 한정 / 익명) 무료 한도와 속도 제한을 기록합니다. OpenRouter 무료 모델은 로컬 OpenAI 호환 라우터(Chat Completions + Responses API)를 거치므로 어떤 Agent든 연결할 수 있고, 무료 모델 사이에서만 전환하며 유료 모델은 절대 건드리지 않습니다. OpenCode Zen 무료 모델은 공식 규정대로 OpenCode 안에서만 쓰고, 다른 Agent는 `ftb delegate`로 작업을 OpenCode에 맡깁니다. Pi, Codex CLI, OpenCode에서 실측 확인 | [OpenRouter 무료 플래그십 모델 공짜로 쓰기](https://x.com/MinLiBuilds/status/2108204485478953149?s=20) |
| [**wechat-publish-template**](skills/wechat-publish-template/README.ko.md) | Markdown을 위챗 공식계정 편집기에 바로 붙여 넣을 수 있는 HTML로 바꿉니다(주황·검정 사이버펑크 스타일) | [진짜 쓸 수 있는 Skill 만들기 완전 가이드](https://x.com/MinLiBuilds/status/2055980925452968351?s=20) |
| [**handwriting-stand-up**](skills/handwriting-stand-up/README.ko.md) | **손글씨 화면 녹화 / 사진**을 단일 HTML 파일 속편으로 만듭니다. 글자가 종이에서 **일어서서** 3D가 되고, 그 앞에서 중세 꼬마들의 이야기가 펼쳐진 뒤 마지막에 다시 종이 위로 눕습니다 | — |
| [**digital-human-koubo**](skills/digital-human-koubo/README.ko.md) | **어떤 글이든 → 로컬에서 만드는 디지털 휴먼 설명 영상**: 글을 읽고 여러 캐릭터의 내레이션 원고를 쓰며, 구간마다 선언형 화면 하나를 둡니다(그림 강조, 올라가는 숫자, 터미널, 흐름도, 태그, 명언…) → 로컬 텍스트-이미지로 캐릭터 생성(직접 학습한 인물 LoRA 연결 가능) → MiniMax H3(Turbo 8스텝, GPU 두 장)로 구간별 "화면 + 네이티브 음성" 생성 → whisper로 다시 듣기 → 범용 Remotion 템플릿으로 영상 출력. 마법 / 테크 / 따뜻함 / 서사 네 가지 색 구성 + 코드로 합성한 음악. 여러 캐릭터 동시 출연, 다국어, 이중 언어 자막. 예: LoRA 학습 글 한 편 → 3분 30초짜리 설명 영상 | [어떤 글이든 → 로컬 디지털 휴먼 설명](https://x.com/MinLiBuilds/status/2114876477267386417?s=20) · [완성본](skills/digital-human-koubo/examples/ep01-moss-lora/ep01.mp4) · [MOSS-Image 인물 LoRA 튜토리얼](https://x.com/MinLiBuilds/status/2114617833787470247?s=20) |
| [**hdr-video**](skills/hdr-video/README.ko.md) | 일반 영상(또는 그 일부)을 **HLG HDR**(10-bit HEVC)로 바꿉니다. HDR 화면에서는 구름, 태양, 수면 반사 같은 하이라이트가 "빛납니다". **왼쪽 SDR / 오른쪽 HDR 좌우 비교**도 만들 수 있습니다. ffmpeg와 직접 생성하는 3D LUT만 쓰고(zscale에 의존하지 않음), 파라미터는 실측한 밝기 분포로 고르며, 출력 플래그를 스스로 검사합니다 | — |
| [**copyKakasi**](skills/copy-kakasi/README.ko.md) | **영상을 샷 하나하나 다시 찍되 배우만 바꿉니다**(본인, 명확히 동의한 성인, 또는 AI 가상 캐릭터): 샷 나누기 → 얼굴 교체 / 가리고 다시 그리기 → 무한 캔버스에서 샷별 확인 → 직접 배포한 MiniMax H3의 첫·마지막 프레임 모드로 생성 → 색 보정 후 이어 붙이기. H3 주소는 직접 지정합니다 | [뮤직비디오를 프레임 단위로 재현하는 "분결(焚诀)" Skill](https://x.com/MinLiBuilds/status/2118188301123514550) |
| [**videoRemake**](skills/video-remake/README.ko.md) | **영상 하나를 주고 몇 마디 나누면 다른 버전이 나옵니다**: 카메라 움직임과 리듬은 원본 그대로 두고 내용만 통째로 바꿉니다. 세계관 바꾸기(현대 거리 → 고대 궁궐 / 유럽 중세), 화풍 바꾸기(닌자 애니메이션), 인물 통째로 바꾸기(장면은 그대로, 사람만 교체), 또는 수묵화·만화·유화를 쭉 통과하기. 비트마다 원본 프레임을 바탕으로 다시 그린 키프레임을 한 장씩 고정하고(다시 그리기 전에 원본의 사람을 회색 마네킹으로 바꿉니다), 구간별로 생성한 뒤 원본의 프레임 수에 맞춰 이어 붙입니다. **영상 생성은 플랫폼에 묶여 있지 않습니다**: 내 GPU와 로컬 모델, 아무 영상 플랫폼의 API, 또는 웹에서 손으로 생성해 다시 넣는 방식 모두 됩니다. 프로젝트마다 노드 그래프 관리 페이지가 하나씩 있습니다 | — |

도구: `tools/` 아래에 있습니다. 독립된 명령줄 프로그램이며 Claude Code가 불러오지 않습니다. 각 README에 따라 직접 설치합니다.

| 도구 | 하는 일 | 대상 |
|---|---|---|
| [**uu-term-bridge**](tools/uu-term-bridge) | NetEase UU 원격 모바일 앱의 터미널 목록에서 Mac의 iTerm2 탭을 모두 보고 넘겨받을 수 있게 합니다. 휴대폰에서 새로 연 터미널은 Mac에 자동으로 창이 뜹니다 | [1분 만에: 오픈소스 모델의 모바일 네이티브 지원](https://x.com/MinLiBuilds/status/2096238709381476424?s=20) |
| [**deep-live-cam-web**](tools/deep-live-cam-web) | **사진 한 장으로 실시간 얼굴 교체 방송**을 하는 웹 워크벤치: 사진 라이브러리 원클릭 전환, OBS용 팝업 창, 입 모양을 맞추기 위한 고정 화면 지연. Apple 실리콘 Mac에서 로컬 실행(CoreML, M5에서 720p 21 fps 실측)하며 NVIDIA GPU 서버에도 연결할 수 있습니다 | Mac / Linux + NVIDIA |

## 설치

### skill 하나만

그 폴더를 `~/.claude/skills/` 아래에 복사하면 됩니다. 저장소 전체는 필요 없습니다:

```bash
cd ~
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p .claude/skills
cp -r /tmp/min-skill/skills/explain-video .claude/skills/explain-video
```

`freetoken-bots`, `wechat-publish-template`, `handwriting-stand-up`, `digital-human-koubo`, `hdr-video`, `copy-kakasi`, `video-remake`도 같은 방법입니다. Claude Code를 다시 시작하면 적용됩니다.

### 모든 skill 한꺼번에

먼저 홈 디렉터리로 `cd`한 뒤 상대 경로로 clone합니다(Windows에서 `~`가 펼쳐지지 않는 문제를 피하기 위해서입니다):

```bash
cd ~
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

Claude Code를 다시 시작하면 적용됩니다. `skills/` 아래의 skill이 함께 로드되고 `tools/`는 로드되지 않습니다. 확인해 봅니다:

```bash
claude plugin details minli-skill
#   Skills (8)  copy-kakasi, digital-human-koubo, explain-video, freetoken-bots, handwriting-stand-up, hdr-video, video-remake, wechat-publish-template
```

> **Windows cmd.exe 사용자**: 1단계를 `cd /d %USERPROFILE%`로 바꾸고 2단계는 그대로 실행하면 됩니다(요즘 git은 경로 구분자 `/`도 받습니다).
>
> ⚠️ **`git clone ... ~/...`처럼 쓰지 마세요** — Windows의 cmd와 PowerShell에서는 `~`가 펼쳐지지 않아 현재 디렉터리에 이름이 그대로 `~`인 폴더가 만들어집니다.
>
> clone이 `could not create work tree dir` 오류를 내면 `.claude/skills/`가 없는 것입니다. 먼저 `mkdir -p .claude/skills`(cmd에서는 `mkdir .claude\skills`)로 만든 뒤 clone하세요.

**현재 프로젝트**에만 적용하려면 프로젝트 안에 clone합니다(cd 불필요):

```bash
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

업데이트: `cd ~/.claude/skills/minli-skill && git pull`.
더 이상 필요 없다면: 이 디렉터리를 지우면 됩니다(`claude plugin disable minli-skill@skills-dir`로 지우지 않고 비활성화만 할 수도 있습니다).

### 도구 하나만

아무 위치에나 clone하고 그 도구의 디렉터리로 들어가 README를 보고 설치합니다:

```bash
git clone https://github.com/limin112/min-skill.git
cd min-skill/tools/uu-term-bridge
./install.sh --dry-run   # 무엇을 할지 먼저 확인
./install.sh
```

도구마다 `uninstall.sh`가 들어 있어서, 필요 없어지면 실행하기만 하면 깨끗이 정리됩니다.

## 사용법

Skill은 명령을 외울 필요가 없습니다. 원하는 것을 그대로 말하면 Claude가 알아채고 실행합니다:

- "XXX를 주제로 설명 영상 하나 만들어 줘" → `explain-video`
- "`draft.md`를 위챗 공식계정용으로 바꿔 줘" → `wechat-publish-template`
- "이 영상 속 손글씨를 일으켜 세우고 이야기를 들려줘" → `handwriting-stand-up`
- "이 글을 설명 영상으로 만들어 줘" / "이 링크를 디지털 휴먼으로 설명해 줘" / "디지털 휴먼 내레이션 영상 만들어 줘" → `digital-human-koubo`
- "이 영상을 HDR로 만들어 줘" / "SDR을 HDR로 바꾸고 좌우로 비교해 줘" → `hdr-video`

도구는 설치한 뒤 각 README에 적힌 대로 쓰며, Claude Code와는 관계가 없습니다.

자세한 사용법, 의존성, 알려진 한계는 각 디렉터리의 README에 있습니다.

## 저장소 구조

```
min-skill/
├── .claude-plugin/plugin.json      ← 폴더 전체를 하나의 skill 모음으로 로드되게 함
├── skills/                         ← Claude Code가 로드하는 skill
│   ├── copy-kakasi/                ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   ├── digital-human-koubo/        ← SKILL.md + scripts/ + references/ + templates/ + assets/ + examples/
│   ├── explain-video/              ← SKILL.md + scripts/ + references/
│   ├── FreeToken-Bots/             ← SKILL.md + bin/ + freetoken_bots/ + scripts/ + examples/ + tests/
│   ├── handwriting-stand-up/       ← SKILL.md + engine/ + scripts/ + references/ + examples/
│   ├── hdr-video/                  ← SKILL.md + scripts/ + references/
│   ├── video-remake/               ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   └── wechat-publish-template/    ← SKILL.md + assets/ + references/ + evals/
└── tools/                          ← 독립 도구. skill이 아니며 직접 설치
    ├── deep-live-cam-web/          ← install.sh + start.sh + remote.sh + web_server.py + index.html
    └── uu-term-bridge/             ← install.sh + bin/ + test/
```

`skills/` 아래에 `SKILL.md`가 든 폴더가 하나 늘 때마다 skill이 하나 늘어나며, 설정은 전혀 고칠 필요가 없습니다. `tools/` 아래의 것은 이 방식의 영향을 받지 않습니다.

> 이 저장소는 원래 `wechat-publish-template`, 그 뒤에는 `minli-skill`이라는 이름이었습니다. 예전 주소는 GitHub가 자동으로 여기로 리디렉션합니다.
> 예전 방식으로 `~/.claude/skills/minli-skill`에 clone했다면 `git pull`로 최신 버전을 받을 수 있습니다.

## License

MIT. `tools/deep-live-cam-web`는 예외로 AGPL-3.0을 따릅니다(호출하는 업스트림 Deep-Live-Cam과 동일). 해당 디렉터리의 LICENSE를 보세요.
