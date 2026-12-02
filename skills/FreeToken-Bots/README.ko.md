# FreeToken-Bots v1.1

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Português](README.pt-BR.md)

**무료 모델 레이더 + 한도 관리 + 비용 0원 라우팅**. OpenRouter와 OpenCode Zen을 다룹니다.

두 플랫폼의 무료 모델은 공식적으로 허용하는 사용 방식이 다르며, FreeToken-Bots는 각자의 규칙에 맞춰 연결합니다:

| 출처 | 공식 규칙 | FreeToken-Bots의 사용 방식 |
|---|---|---|
| **OpenRouter** 무료 모델(`:free`) | 자신의 API key를 쓰면 어떤 클라이언트에서든 호출 가능 | 로컬 OpenAI 호환 **라우터**: 어떤 Agent든 연결할 수 있고, 한도 소진·속도 제한·장애 때는 무료 모델 사이에서만 자동 전환합니다. **유료 모델로는 절대 넘어가지 않습니다** |
| **OpenCode Zen** 무료 모델(`*-free`, `big-pickle`) | 공식 문서: "Free-tier chat models require OpenCode; use paid models or Go from other clients." OpenCode 클라이언트 안에서만 쓸 수 있고 key가 필요 없음 | **OpenCode**를 설치해 바로 씁니다. 다른 Agent는 `ftb delegate "작업"`으로 **작업 전체**를 OpenCode에 맡깁니다 |

또한 매일 두 플랫폼을 스캔해 새로 무료가 된 모델, 무료가 끝난 모델, 기간 한정 무료, 익명 모델을 기록하고 일일 리포트를 만듭니다.

- Python 표준 라이브러리만 사용, Python ≥ 3.9, `pip install` 불필요
- 유료 모델 카탈로그나 모니터링 서비스에 의존하지 않으며, 데이터는 모두 두 플랫폼의 공식 공개 API에서 가져옵니다
- 기본으로 `127.0.0.1`에서만 수신하고 Agent 설정을 바꾸지 않습니다(명시적으로 확인한 경우 제외)
- OpenCode 클라이언트를 사칭하지 않으며, Zen 무료 모델을 API로 감싸 다른 Agent에 제공하지 않습니다

> 이 Skill의 지침(`SKILL.md`)은 중국어로 작성되어 있습니다. Claude에게는 어떤 언어로 말해도 그 내용대로 동작합니다.

---

## 목차

- [5분 만에 시작하기](#5분-만에-시작하기)
- [세 가지 사용법](#세-가지-사용법)
- [명령 한눈에 보기](#명령-한눈에-보기)
- [각 Agent 연결하기](#각-agent-연결하기)
- [ftb delegate: 어떤 Agent든 Zen 무료 모델 쓰기](#ftb-delegate-어떤-agent든-zen-무료-모델-쓰기)
- [무료 한도: 실측한 것, 문서에 있는 것, 알 수 없는 것](#무료-한도-실측한-것-문서에-있는-것-알-수-없는-것)
- [안전 설계: 왜 돈이 나가지 않는가](#안전-설계-왜-돈이-나가지-않는가)
- [일일 리포트와 정기 스캔](#일일-리포트와-정기-스캔)
- [설정](#설정)
- [알려진 제한](#알려진-제한)
- [테스트](#테스트)

---

## 5분 만에 시작하기

```bash
# 1. 코드 받기(이 폴더만 있으면 됩니다)
git clone https://github.com/limin112/min-skill.git
cd min-skill/skills/FreeToken-Bots
ln -s "$PWD/bin/ftb" ~/.local/bin/ftb      # 선택: ftb를 PATH에 넣기. 아니면 python3 scripts/ftb.py 사용

# 2. 최초 설치: OpenRouter key 설정 + OpenCode 설치(둘 다 먼저 물어봅니다)
ftb setup

# 3. 스캔하고 확인
ftb scan
ftb models                                 # 어떤 모델이 라우터로 되고, 어떤 모델이 OpenCode 안에서만 되는지
ftb doctor

# 4a. OpenRouter 무료 모델: 라우터를 띄우면 어떤 Agent든 연결 가능
ftb serve                                  # http://127.0.0.1:8787/v1, 모델은 auto로 지정
ftb run codex -- exec "이 저장소를 설명해 줘"     # 서버를 띄우지 않고 바로 ftb run을 써도 됩니다

# 4b. Zen 무료 모델: OpenCode 안에서 쓰거나, 다른 Agent가 OpenCode에 위임
opencode                                   # /models에서 opencode/*-free 선택
ftb delegate "README에 설치 안내 절을 추가해 줘" --dir ~/my-repo
```

### 최초 설치: `ftb setup`

1. **OpenRouter API key**: 브라우저에서 https://openrouter.ai/settings/keys 를 열지 물어본 뒤 key를 붙여 넣게 합니다(화면에 표시되지 않음). `~/.freetoken-bots/keys.env`(권한 600)에 저장하고 `GET /api/v1/key`로 한 번 무료로 검증합니다.
2. **OpenCode**: 설치되어 있지 않으면 설치할지 묻습니다(npm이 있으면 `npm install -g opencode-ai`, 없으면 공식 스크립트 `curl -fsSL https://opencode.ai/install | bash`). **Zen 무료 모델은 OpenCode 안에서 key가 전혀 필요 없습니다.**

- 아무 `ftb` 명령이나 처음 실행하면 `ftb setup`을 실행하라고 안내합니다. skill로 쓸 때도 최초 설치 시 Agent가 물어봅니다.
- 환경 변수 `OPENROUTER_API_KEY`가 `keys.env`보다 우선합니다. 이미 export해 두었다면 `ftb setup --from-env`로 저장할 수 있습니다. `keys.env`에 저장하면 cron / launchd에서도 읽을 수 있다는 장점이 있습니다.
- OpenRouter key를 설정하지 않아도 그 무료 모델은 그대로 스캔되고 리포트에 들어가며, 라우팅에만 참여하지 않습니다.

> OpenCode의 API key(https://opencode.ai/console/account → Personal API Keys)에 대해: 이 key는 **유료** Console 모델과 OpenCode Go용입니다. 무료 모델은 다른 클라이언트에서 호출할 수 없다고 공식적으로 명시되어 있으므로, FreeToken-Bots는 이 key가 필요하지 않고 사용하지도 않습니다.

## 세 가지 사용법

```
             ┌──────────────── OpenRouter 무료 모델(key 필요)
 아무 Agent ──┤ ftb 라우터(auto, 무료 모델 사이에서 자동 전환)
             │
 OpenCode ───┼──────────────── OpenCode Zen 무료 모델(OpenCode 내장, key 불필요)
             └── ftb 라우터를 거쳐 OpenRouter 무료 모델도 사용 가능(ftb opencode setup)

 Pi / Codex / Hermes / Grokbot / Claude Code ...
   └─ shell: ftb delegate "작업" ──> OpenCode가 Zen 무료 모델로 작업 전체를 끝내고 결과를 반환
```

1. **아무 Agent → 라우터 → OpenRouter 무료 모델**: Agent 자체의 대화 루프가 무료 모델로 돌아갑니다.
2. **OpenCode를 직접 사용**: Zen 무료 모델을 기본으로 쓸 수 있습니다. `ftb opencode setup` 뒤에는 OpenCode 안에서 `freetoken/auto`(OpenRouter 무료 모델)도 고를 수 있습니다.
3. **다른 Agent가 OpenCode에 위임**: `ftb delegate`는 완결된 작업 하나를 OpenCode에 넘깁니다. OpenCode는 지정한 디렉터리에서 자기 도구로 일하고 결과를 출력합니다. 메인 Agent는 작업을 나누고 결과를 확인합니다.

## 명령 한눈에 보기

| 명령 | 역할 |
|---|---|
| `ftb setup [--from-env] [--no-browser]` | 최초 설치: OpenRouter key + OpenCode 설치 |
| `ftb scan [--provider openrouter\|opencode]` | 카탈로그를 가져오고 변화를 기록하고 당일 리포트 생성 |
| `ftb models [--tools] [--provider p] [--all] [--json]` | 무료 모델 목록: 도구 호출, 컨텍스트, 종료일, 라우터 사용 가능 / OpenCode 전용 여부 |
| `ftb report [--hours 24] [--json]` | 변화 리포트 |
| `ftb quota [--no-live] [--json]` | 플랫폼별 한도 상태. 항목마다 데이터 출처를 표시 |
| `ftb probe --model <key> [--tools]` / `ftb probe --all [--limit N]` | OpenRouter 무료 모델을 실제로 시험 호출 |
| `ftb route [--tools] [--model m]` | 전환 순서만 표시하고 요청은 보내지 않음 |
| `ftb serve [--host h] [--port p]` | 라우터 시작 |
| `ftb status` | 라우터 실행 상태, 플랫폼별 사용 가능 여부, 쿨다운 중인 모델 |
| `ftb opencode status\|install\|setup [--yes]` | OpenCode 설치 상태와 클라이언트에서 쓸 수 있는 Zen 무료 모델. `setup` = 설치 + OpenRouter 무료 모델을 OpenCode에 추가 |
| `ftb delegate "작업" [--dir d] [--model m] [--json]` | 작업 전체를 OpenCode에 넘겨 무료 모델로 끝내게 함 |
| `ftb agents` | Agent 지원 표 |
| `ftb agent <id> [--apply [--dry-run] [--target f] [--force]]` | 특정 Agent의 연결 설정 출력. `--apply`는 그 JSON 설정에 병합 |
| `ftb run <agent\|명령> -- <인자>` | 설정 파일을 바꾸지 않고 Agent를 라우터로 실행 |
| `ftb schedule [--time 08:00] [--install cron\|launchd]` | 일일 스캔 예약 작업 |
| `ftb init` | `~/.freetoken-bots/config.json` 생성 |

### 라우터 서비스의 엔드포인트

| 엔드포인트 | 설명 |
|---|---|
| `GET /v1/models` | `auto` + 지금 호출할 수 있는 모든 OpenRouter 무료 모델(ID는 `openrouter/xxx:free` 형태) |
| `POST /v1/chat/completions` | OpenAI Chat Completions. 스트리밍, 도구 호출, 이미지 입력 지원 |
| `POST /v1/responses` | OpenAI Responses API(Codex CLI가 사용). 내부에서 Chat Completions로 변환 |
| `GET /ftb/status` | 플랫폼별 가용성, 쿨다운 중인 모델, 오늘의 사용량 |
| `GET /health` | 헬스 체크 |
| `POST /v1/messages` | 501 반환. Anthropic Messages는 아직 구현되지 않았습니다 |

모델 이름으로 쓸 수 있는 값:
- `auto`: 가장 알맞은 무료 모델을 자동 선택
- 구체적인 key(예: `openrouter/google/gemma-4-31b-it:free`): 그것을 우선 쓰고, 쓸 수 없으면 기본적으로 다른 무료 모델로 전환합니다(`routing.pinned_fallback: false`로 끌 수 있음)
- Agent가 기본으로 보내는 이름(예: Codex는 기본으로 `gpt-5`를 보냄): 모르는 이름은 `auto`로 처리하며 후보는 모두 무료 모델입니다
- 알려진 **유료** 모델: 400 반환. Zen 무료 모델(`opencode/...`): 400을 반환하고 "OpenCode 안에서만 쓸 수 있다"고 설명합니다

모든 응답에는 `x-ftb-model`(실제로 쓴 모델)과 `x-ftb-attempts`(시도 횟수) 응답 헤더가 붙습니다.

## 각 Agent 연결하기

| Agent | 라우터(OpenRouter 무료) | 프로토콜 | Zen 무료 모델 |
|---|---|---|---|
| **OpenCode** | ✅ 실측(1.19.6) | Chat Completions | ✅ 네이티브, 실측 |
| **Pi** | ✅ 실측(1.6.0) | Chat Completions | `ftb delegate`로 |
| **Codex CLI** | ✅ 실측(0.163.0) | Responses API | `ftb delegate`로 |
| 임의의 OpenAI 호환 클라이언트 / SDK | ✅ 실측(curl, Python) | Chat Completions | — |
| shell을 실행할 수 있는 모든 Agent(Grokbot, Muse, Dot, Hermes, Claude Code…) | 사용자 지정 OpenAI 엔드포인트 지원 여부에 따라 다름 | — | ✅ `ftb delegate`, 실측(OpenCode 1.19.6 + 실제 Zen `beam-free`) |
| Aider | 📄 공식 문서대로 설정, 이 컴퓨터에서는 실행해 보지 않음 | Chat Completions | `ftb delegate`로 |
| Cline / Roo Code | 📄 공식 문서대로 설정, 이 컴퓨터에서는 실행해 보지 않음 | Chat Completions | `ftb delegate`로 |
| Hermes Agent | 📄 공식 문서대로 설정, 이 컴퓨터에서는 실행해 보지 않음 | Chat Completions | `ftb delegate`로 |
| Gemini CLI | ❌ Gemini API만 인식, 미구현 | — | `ftb delegate`로 |
| Claude Code | ❌ Anthropic Messages 어댑터가 필요, 당분간 하지 않음 | — | `ftb delegate`로 |

라우터의 "실측"은 `tests/integration_agents.py`에서 해당 Agent의 실제 바이너리를 실행했다는 뜻입니다. 가짜 모델이 Agent에게 자기 shell 도구로 `echo FTB_TOOL_OK`를 실행하게 하고, Agent가 실행한 뒤 결과를 돌려보내 도구 호출 루프 전체가 통과해야 합격입니다. Agent마다 격리된 HOME에서 실행하므로 실제 설정을 읽거나 쓰지 않습니다.

먼저 `ftb serve`를 실행합니다(또는 `ftb run` 사용). 라우터는 기본적으로 key를 요구하지 않으므로 Agent 쪽에는 아무 값이나 넣으면 됩니다(예: `ftb-local`). `FTB_ROUTER_KEY`를 설정하면 라우터가 그 값을 검증합니다.

### OpenCode

```bash
ftb opencode setup                 # 없으면 설치. OpenRouter key가 있으면 provider "freetoken"을 opencode.json에 추가(먼저 확인, 먼저 백업)
opencode                           # /models: opencode/*-free(Zen 무료) 또는 freetoken/auto(OpenRouter 무료, ftb serve 필요)
ftb run opencode -- run "이 저장소를 설명해 줘"   # 어떤 파일도 바꾸지 않는 방식(OPENCODE_CONFIG_CONTENT 주입)
```

예시: [examples/opencode.json](examples/opencode.json).

### Pi

```bash
ftb agent pi --apply --dry-run     # 무엇을 쓸지 먼저 확인
ftb agent pi --apply               # ~/.pi/agent/models.json에 병합(자동 백업, freetoken 항목 하나만 추가)
pi --provider freetoken --model auto
```

생성되는 provider는 `api: "openai-completions"`를 쓰고 모든 모델의 `cost`가 0입니다. 예시: [examples/pi-models.json](examples/pi-models.json).

### Codex CLI

Codex는 0.16x부터 `wire_api = "responses"`만 지원합니다(`chat`은 바로 오류가 납니다). 그래서 라우터에 Responses ↔ Chat Completions 변환이 내장되어 있습니다. 텍스트, 이미지, 함수 도구, custom(자유 형식) 도구, 도구 호출 결과, 스트리밍 출력, 사용량이 모두 변환되며, `web_search` 같은 호스팅 도구와 도구 네임스페이스는 버려집니다.

```bash
ftb run codex -- exec "이 디렉터리의 파일을 나열해 줘"   # 설정 파일을 바꾸지 않음
```

설정 파일에 적는 경우(Codex 0.16x의 profile은 별도의 `<이름>.config.toml`에 두어야 하며, `config.toml`의 `[profiles.x]`에 적으면 거부됩니다):

```toml
# ~/.codex/config.toml에 추가
[model_providers.freetoken]
name = "FreeToken-Bots"
base_url = "http://127.0.0.1:8787/v1"
wire_api = "responses"
env_key = "FTB_ROUTER_KEY"
```

```toml
# ~/.codex/free.config.toml
model_provider = "freetoken"
model = "auto"
model_context_window = 128000
```

```bash
export FTB_ROUTER_KEY=ftb-local
codex --profile free
```

### Aider / Cline / Roo Code / Hermes Agent / 그 밖

```bash
ftb run aider      # = aider --model openai/auto --openai-api-base http://127.0.0.1:8787/v1 --openai-api-key ftb-local
```

- Cline / Roo Code: 설정 → API Provider에서 **OpenAI Compatible**을 고르고 Base URL `http://127.0.0.1:8787/v1`, API Key `ftb-local`, Model ID `auto`.
- Hermes Agent: `hermes model`에서 사용자 지정 OpenAI 호환 엔드포인트를 고르고 같은 주소와 모델 `auto`를 넣습니다(설정 형식은 이 컴퓨터에서 검증하지 않았습니다).
- 그 밖: `export OPENAI_BASE_URL=http://127.0.0.1:8787/v1 OPENAI_API_KEY=ftb-local`로 두고 모델을 `auto`로 지정하거나, `ftb run <명령>`을 씁니다. 예시: [examples/curl.sh](examples/curl.sh), [examples/openai_sdk.py](examples/openai_sdk.py).

**Agent 추가하기**: [freetoken_bots/agents.py](freetoken_bots/agents.py)의 `AGENTS`에 항목 하나를 추가하면 됩니다. 라우터와 핵심 로직은 건드릴 필요가 없습니다.

## ftb delegate: 어떤 Agent든 Zen 무료 모델 쓰기

```bash
ftb delegate "tests/test_api.py의 실패하는 테스트를 고쳐 줘" --dir ~/my-repo
ftb delegate "docs/ 디렉터리를 요약해 줘" --dir ~/my-repo --json      # {ok, model, output, attempts}를 출력해 Agent가 파싱하기 쉬움
ftb delegate "..." --model opencode/big-pickle            # 모델 지정(최신 카탈로그의 무료 모델이어야 함)
```

- OpenCode가 `--dir` 안에서 자기 도구(파일 읽기·쓰기, 명령 실행)로 작업 전체를 끝낸 뒤 최종 답변을 stdout에 출력합니다.
- 기본 모델 선택: 최신 Zen 카탈로그의 무료 모델 ∩ 이 컴퓨터의 OpenCode 클라이언트가 제공하는 모델. 도구 호출을 지원하는 모델이 우선입니다. 실패(한도 소진, 속도 제한, 서버 오류)하면 다음 무료 모델로 바꿉니다. OpenRouter key를 설정했다면 마지막에 `freetoken/auto`도 시도합니다.
- **이미 작업을 시작한 뒤에 실패하면 모델을 바꿔 다시 실행하지 않습니다**(이미 파일을 고쳤을 수 있으므로). 실패를 그대로 반환하고 메인 Agent가 결정하게 합니다.
- 무료 모델만 받습니다. `--model`로 유료 모델을 지정하면 거부됩니다.
- 일을 덩어리째 넘기는 데 알맞고("이 기능을 구현해 줘", "이 버그를 고쳐 줘"), 문장 단위로 모델을 호출하는 용도에는 맞지 않습니다.
- Grokbot / Hermes / Claude Code 등에서 쓰려면: 그 규칙이나 프롬프트에 "토큰을 아껴야 하는 하위 작업은 shell에서 `ftb delegate "<작업>" --dir <저장소> --json`을 실행한다"고 적습니다.

왜 Zen 무료 모델을 API로 만들어 다른 Agent가 직접 호출하게 하지 않는가: 무료 모델은 OpenCode 안에서만 쓸 수 있다고 공식적으로 명시되어 있기 때문입니다. `ftb delegate`는 OpenCode가 직접 일하는 것이므로 규칙에 맞습니다. OpenCode를 모델 프록시로 쓰거나 OpenCode 클라이언트를 사칭하는 것은 플랫폼 제한을 우회하는 일이므로 여기서는 하지 않습니다.

## 무료 한도: 실측한 것, 문서에 있는 것, 알 수 없는 것

`ftb quota`는 항목마다 출처를 표시합니다:

| 데이터 | OpenRouter | OpenCode Zen |
|---|---|---|
| 실시간 한도(API) | `GET /api/v1/key`: limit, usage, limit_remaining, is_free_tier 등 | 한도 API가 **없음** |
| 속도 제한 / 소진(응답에서 학습) | 429 `free-models-per-day` → 플랫폼 전체를 `X-RateLimit-Reset`까지 중지. `free-models-per-min` → 플랫폼 전체를 약 60초 중지. 그 밖의 429 → 해당 모델만 쿨다운 | `ftb delegate`는 한도에 걸리면 다음 무료 모델로 바꿉니다 |
| 로컬 집계(라우터 실측) | 당일 요청 수, 성공 / 실패, token | — |
| 문서상의 정책(참고용) | 무료 모델은 분당 20회, 하루 50회($10 이상 크레딧을 구매한 적 있는 계정은 1000회) | OpenCode 클라이언트 안에서만 사용 가능. 한도는 공개되지 않음 |

2026-11-23 실측: OpenCode 밖에서 Zen 무료 모델을 직접 호출하면 `429 FreeUsageLimitError`가 반환되고 "Free models work in OpenCode"라는 안내가 나옵니다. 같은 컴퓨터의 OpenCode 클라이언트 안에서는 로그인도 key 설정도 없이 `big-pickle`, `beam-free` 모두 정상적으로 쓸 수 있습니다.

**데이터 사용**: Zen 문서의 Privacy 부분에는 일부 무료 모델이 무료 기간 동안 데이터를 보관하거나 모델 개선에 쓴다고 명시되어 있습니다(예: Big Pickle, Tidepool Alpha Free, Iceman Free, Flint 40B Free). 민감한 코드는 먼저 약관을 확인하세요.

## 안전 설계: 왜 돈이 나가지 않는가

1. **무료 여부는 공식 카탈로그로만 판단**: 모든 가격 필드(캐시, 요청당, 이미지, 웹 검색, 구간별 가격, 날짜별로 적용되는 가격 규칙 포함)가 정확히 0이어야 합니다. 이해하지 못하는 필드는 모두 유료로 취급합니다. Zen의 `jev-1.13`은 출력 가격 0, 입력 가격 $0.042로, 올바르게 유료로 판정됩니다.
2. **호출할 때마다 재확인**: 요청을 보낼 때마다, 다음 모델로 전환할 때마다 최신 카탈로그로 무료 상태를 다시 확인합니다. 카탈로그가 24시간 넘게 갱신되지 않았으면 라우팅을 거부합니다(fail-closed).
3. **과금을 일으킬 수 있는 필드 제거**: OpenRouter의 `models`, `provider`, `plugins`(웹 플러그인은 유료), `web_search_options`, `service_tier` 등을 제거합니다. OpenRouter 요청에는 추가로 `provider.max_price = 0`을 붙입니다.
4. **유료 모델 이름은 바로 400**. OpenRouter ID에서 `:free`가 빠지면 경고와 함께 무료 버전으로 자동 교정합니다(`:free`가 없는 것은 유료 버전입니다).
5. **402가 와도 결제를 수반하는 재시도는 절대 하지 않습니다**: 402를 받으면 플랫폼 전체를 1시간 중지합니다.
6. **라우터는 Zen을 절대 호출하지 않으며** OpenCode key도 저장하지 않습니다. `ftb delegate`는 최신 카탈로그에서 가격이 0인 Zen 모델만 고릅니다.
7. **여러분의 설정을 바꾸지 않습니다**: `ftb run`은 파일을 쓰지 않습니다. `--apply` / `ftb opencode setup`은 먼저 확인하고, 먼저 백업하고, `freetoken` 항목 하나만 추가하며, 원래 파일 권한을 유지합니다.
8. **기본으로 로컬에서만 수신**: 127.0.0.1이 아닌 주소에 바인딩하려면 `FTB_ROUTER_KEY`를 반드시 설정해야 하며, 없으면 시작을 거부합니다.

## 일일 리포트와 정기 스캔

무료 목록은 빠르게 바뀌므로 **매일 스캔이 꼭 필요합니다**. skill이 스스로 정기 실행하지는 않습니다:

```bash
ftb schedule                        # cron / launchd / systemd 작성법 출력
ftb schedule --install cron         # crontab 항목 추가(매일 08:00, 기존의 다른 항목은 유지)
ftb schedule --install launchd      # macOS
```

`ftb serve`가 실행되는 동안에는 6시간마다 자동으로 다시 스캔합니다. 리포트는 `~/.freetoken-bots/reports/YYYY-MM-DD.md`(로컬 날짜)에, 변화 이벤트는 `~/.freetoken-bots/changes.jsonl`에 추가됩니다. 내용:

- 새로 무료가 된 모델(익명, OpenCode 전용 여부 표시)
- 무료 종료 / 내려감
- 7일 안에 끝나는 기간 한정 무료와 공개된 모든 종료일
- 무료 조건의 변화
- OpenCode Zen 무료 모델 목록(OpenCode 전용)
- 익명 모델 / 기반 모델이 공개되지 않은 모델(휴리스틱)
- 무료이지만 대화 모델이 아닌 것(오디오 출력, 판정 모델 등)

어느 플랫폼의 스캔이 실패해도 그 모델을 "내려감"으로 잘못 보고하지 않습니다.

## 설정

`ftb init`은 `~/.freetoken-bots/config.json`을 생성합니다. 바꾸고 싶은 항목만 적어도 됩니다(기본값과 병합됩니다). 전체 기본값은 [examples/config.example.json](examples/config.example.json)에 있습니다.

| 키 | 기본값 | 설명 |
|---|---|---|
| `routing.prefer` | `[]` | 우선 사용할 모델(전체 key 또는 부분 문자열), 순서대로 |
| `routing.exclude` | `[]` | 절대 쓰지 않을 모델(부분 문자열) |
| `routing.min_context` | `32000` | 컨텍스트가 이 값보다 작은 모델은 자동 선택에서 제외 |
| `routing.pinned_fallback` | `true` | 특정 모델을 지정했는데 쓸 수 없을 때 다른 무료 모델로 전환할지 여부 |
| `routing.allow_meta_router` | `true` | `openrouter/free`(OpenRouter 자체 무료 라우터)를 마지막 보루로 쓸지 여부 |
| `router.port` | `8787` | 포트 |
| `router.catalog_max_age_hours` | `24` | 카탈로그가 이 시간보다 오래되면 라우팅 거부 |
| `router.max_attempts` | `6` | 요청 하나에 시도하는 모델의 최대 수 |
| `router.unknown_model` | `auto` | 모르는 모델 이름: `auto` 또는 `reject` |
| `providers.openrouter.enforce_max_price` | `true` | OpenRouter 요청에 `max_price = 0`을 붙일지 여부 |
| `providers.*.enabled` | `true` | 특정 플랫폼의 스캔 끄기 |

환경 변수: `OPENROUTER_API_KEY`(`ftb setup`으로 `keys.env`에 저장할 수도 있으며 환경 변수가 우선), `FTB_ROUTER_KEY`, `FTB_HOME`(데이터 디렉터리, 기본 `~/.freetoken-bots`), `FTB_CONFIG`(설정 파일 경로).

자동 선택의 정렬 순서: `prefer` → meta 라우터가 아닌 것 우선 → 최근 실패가 적은 것 우선 → 파라미터 수(확인된 ≥100B 우선. 이름 속 숫자는 정렬에만 사용) → 컨텍스트가 긴 것 우선. 도구가 포함된 요청은 도구 호출을 지원하는 모델만, 이미지가 포함된 요청은 이미지 입력을 지원하는 모델만 고릅니다.

## 알려진 제한

- **실제 OpenRouter key로 라우터를 돌려 본 적이 아직 없습니다**: 개발 환경에 key가 없기 때문입니다. 카탈로그 탐색과 가격 판정은 실제 API를 대상으로 실측했습니다. 라우팅, 전환, 스트리밍, Responses 변환, Agent 세 개는 모의 업스트림(OpenRouter의 카탈로그와 오류 형식에 맞춰 구현)을 대상으로 실측했습니다. key를 얻으면 먼저 `ftb probe --all --tools --limit 5`를 실행해 보기를 권합니다.
- `provider.max_price = 0`은 OpenRouter 문서에서 가져온 것으로, 실제 key로 검증하지 않았습니다. 이 때문에 "no endpoints found"가 반환되면 `providers.openrouter.enforce_max_price: false`로 설정하세요(무료 판정 자체는 계속 적용됩니다).
- Zen 무료 모델은 OpenCode를 통해서만 쓸 수 있습니다(공식 규정). `ftb delegate`는 작업 단위의 위임이며, 건별로 호출하는 모델 API로는 쓸 수 없습니다. OpenCode 클라이언트 안의 한도는 공개되지 않았습니다.
- `ftb delegate`는 OpenCode의 종료 코드로 성공 여부를 판단합니다. 실패 후 모델을 바꿔 다시 실행할지는 "이미 출력이 있는가"로 판단하며, 출력이 있으면 다시 실행하지 않습니다.
- Claude Code(Anthropic Messages 진입점 필요)와 Gemini CLI(Gemini 프로토콜 진입점 필요)는 당분간 라우터에 연결할 수 없지만, 둘 다 `ftb delegate`는 쓸 수 있습니다.
- Responses API 변환은 호스팅 도구(web_search, file_search 등), 도구 네임스페이스, 모델 간 암호화된 추론 내용 재생을 지원하지 않습니다.
- 스트리밍 출력이 시작된 뒤 업스트림에서 오류가 나면 매끄럽게 전환할 수 없고, 오류를 클라이언트에 전달할 수밖에 없습니다.
- "익명 모델"은 휴리스틱 판단입니다.

## 테스트

```bash
python3 -m unittest discover -s tests           # 단위 + 통합 테스트 75개, 약 20초, 네트워크와 key 불필요
python3 tests/integration_agents.py             # 실제 Agent 엔드투엔드(PATH에 있는 것만 테스트)
```

`tests/mock_upstream.py`는 OpenRouter와 Zen의 카탈로그와 대화 엔드포인트를 모의합니다. 모델마다 한도 소진, 402, 속도 제한, 5xx, 스트리밍 첫 청크 오류 등을 반환하게 할 수 있고, 업스트림으로 보낸 모델 ID를 모두 기록합니다. 테스트는 **유료 모델 ID가 하나도 전송되지 않았고 라우터가 Zen을 절대 호출하지 않는다**는 것을 단언합니다. `tests/test_opencode.py`는 가짜 `opencode` 실행 파일로 `ftb delegate`의 모델 선택, 모델 교체, 재실행하지 않음, `--dir` 전달을 테스트합니다.

이번 결과(2026-11-23):

```
단위/통합 테스트   75 passed
pi             PASS  1.6.0             도구 호출 루프 전체(라우터)
codex          PASS  codex-cli 0.163.0 ftb run(-c 덮어쓰기)
codex-profile  PASS  codex-cli 0.163.0 config.toml + free.config.toml
opencode       PASS  1.19.6            ftb run(OPENCODE_CONFIG_CONTENT)
opencode-file  PASS  1.19.6            ftb agent opencode --apply
업스트림으로 보낸 유료 모델 ID: none
ftb delegate   PASS  실제 OpenCode 1.19.6 + 실제 Zen beam-free, --dir 안에 파일 생성
```

## v0.2에서 업그레이드

- `scripts/radar.py`(scan / status / probe / sync)는 그대로 남아 있어 예전 cron은 고칠 필요가 없습니다. 가격 판정은 더 엄격한 새 버전으로 바뀌었습니다.
- 새 기능은 모두 `ftb`에 있고, 데이터 위치는 `~/.pi/agent/freetoken-bots.json`에서 `~/.freetoken-bots/`로 바뀌었습니다.
- 더 이상 Pi를 먼저 설치할 필요가 없습니다. OpenCode 설치를 권합니다(Zen 무료 모델은 그 안에서만 쓸 수 있습니다).

## 파일 구조

```
freetoken_bots/
  providers.py      두 플랫폼의 카탈로그 어댑터: 무료 판정, 프로토콜, 기능, 종료일, 익명 식별
  catalog.py        스캔, 저장, 변화 감지, 리포트, 모델 ID 해석
  quota.py          사용량 / 쿨다운 / 플랫폼 중지 상태, 오류 분류, 한도 정보
  routing.py        모델 선택, 무료 재확인, 요청 정리, 업스트림 호출, 자동 전환(OpenRouter만 라우팅)
  responses_api.py  Responses API <-> Chat Completions
  server.py         HTTP 서버
  opencode.py       OpenCode 설치 / 상태, Zen 무료 모델 선택, ftb delegate
  agents.py         Agent별 연결 설정(데이터 기반)
  cli.py            ftb 명령
scripts/ftb.py      진입점       scripts/radar.py  v0.2 호환 진입점
bin/ftb             shell 래퍼
examples/           설정 예시
tests/              단위 테스트, 모의 업스트림, Agent 엔드투엔드 테스트
```
