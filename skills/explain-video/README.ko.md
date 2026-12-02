# explain-video

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Português](README.pt-BR.md)

개념 하나를 **내레이션이 들어간 설명 영상**으로 만듭니다: 논의 → 설명 구성 → HTML 슬라이드 → 내레이션 원고 →
TTS 음성 → 자막 → 배경 음악 → Playwright 화면 녹화 → ffmpeg 합성.

디지털 휴먼도 아바타도 없습니다. **HTML 파일 하나가 영상 전체의 소스**이고, 화면과 내레이션 모두 거기서 나옵니다.

> 이 Skill의 지침과 참고 문서(`SKILL.md`, `references/`)는 중국어로 작성되어 있습니다. Claude에게는 어떤 언어로 말해도 그 내용대로 동작합니다.

## 왜 PPT나 영상 편집 앱이 아니라 HTML인가

|  | 드래그 방식 도구 | 이 파이프라인 |
|---|---|---|
| 글자 하나 고치기 | 프로그램을 열어 손으로 고치고 다시 내보내기 | 텍스트 파일을 고치고 스크립트 다시 실행 |
| 두 번째 영상 만들기 | 처음부터 다시 드래그 | 내용 파일만 교체, 템플릿은 그대로 |
| diff / 롤백 | 불가능 | 가능. 그냥 텍스트 파일 묶음이니까요 |

대가는 처음 한 번 CSS를 직접 써야 한다는 점이고, PPT를 드래그하는 것보다 느립니다. 다만 한 번만 치르는 비용입니다.

## 사용법

설치한 뒤([저장소 루트 README](../../README.ko.md#설치) 참고) Claude Code에 바로 말합니다:

> XXX를 주제로 설명 영상 하나 만들어 줘

먼저 **설명 구성**(8쪽 안팎, 쪽마다 `role` 하나)을 함께 확정하고, 확인을 받은 뒤
HTML과 내레이션 원고를 만듭니다. 나머지 다섯 단계는 명령 하나로 끝까지 실행됩니다.

일부 단계만 다시 돌릴 수도 있습니다:

```bash
S=~/.claude/skills/minli-skill/skills/explain-video/scripts

bash $S/build_video.sh presentations/<slug>                       # 전체 과정
bash $S/build_video.sh presentations/<slug> --tts say             # 아무것도 설치하지 않고 일단 돌려 보기
bash $S/build_video.sh presentations/<slug> --only mix,compose --bgm-volume 0.12   # 믹싱만 다시
bash $S/build_video.sh presentations/<slug> --from record         # 화면을 고쳤을 때: 화면 녹화부터 뒤쪽 실행
```

## 음성: 셋 중 하나, 언제든 교체 가능

파이프라인 전체에서 **음성은 가장 바꾸기 쉬운 부분**입니다. 뒤 단계는 최종 wav의 **실측 길이**만 볼 뿐,
누가 읽었는지는 상관하지 않습니다. 그러니 일단 돌아가는 것으로 시작하고 나중에 올리면 됩니다:

| 엔진 | 설치할 것 | 결과 |
|---|---|---|
| `--tts say` | 없음(macOS 기본 제공) | 기계음. 흐름이 통하는지 확인하는 용도 |
| `--tts edge` | `pip install edge-tts` | 무료 신경망 음성, 쓸 만합니다 |
| `--tts voicebox` | 로컬에서 Voicebox 앱 실행 | 음성 복제, 본인과 가장 비슷합니다 |

기본값은 `--tts auto`입니다: Voicebox에 연결되면 그것을, 안 되면 edge-tts, 그것도 안 되면 `say`를 씁니다.

## 의존성

```bash
pip install playwright pillow && python -m playwright install chromium
brew install ffmpeg
```

macOS(Apple Silicon)에서 개발하고 동작을 확인했습니다. Python / ffmpeg 부분은 크로스 플랫폼이고,
`--tts say`만 macOS 전용입니다.

## 알려진 한계(V0)

솔직히 말해 첫 버전입니다:

1. **HTML 품질이 들쭉날쭉합니다** — 같은 템플릿인데 이번에는 레이아웃이 보기 좋고 다음에는 조금 헐겁습니다. 애니메이션은 범용 페이드와 이동이라 디자인 감각이 없습니다.
2. **내레이션이 밋밋합니다** — TTS는 억양이 부족합니다. 음성 복제를 중국어 샘플로만 학습시키면
   HTML / TTS / Whisper 같은 영어 단어에서 티가 납니다.
3. **디지털 휴먼도 립싱크도 없습니다** — 화면은 슬라이드 넘김에 화면 밖 목소리가 전부입니다.

셋 다 엔지니어링 문제이지 방향의 문제가 아닙니다. 3번에 필요한 입력(깨끗한 음성 트랙 +
문장별 타임라인)은 이 파이프라인이 이미 만들어 내므로, 디지털 휴먼은 **뒤에 이어 붙이는 새 단계**이지 갈아엎는 일이 아닙니다.

## 설계 요점

- **오디오 길이가 기준 시계입니다.** 원고에 적은 `data-duration`은 추정치일 뿐이고, TTS가 실제로 읽은 길이가 기준입니다.
  슬라이드 넘김 타임라인, 자막, 녹화 길이는 모두 실측한 `voice.wav`에 맞춰 늘리거나 줄이며, 절대 반대로 하지 않습니다.
- **자막 타임스탬프는 원고에서 앞으로 계산하지 않고 최종 오디오에서 거꾸로 계산합니다.** 글자 수로 추정한 길이는 처음 몇 문장은 맞아도
  뒤로 갈수록 점점 어긋납니다.
- **자기 원고를 ASR로 받아쓰지 마세요.** 텍스트는 이미 알고 있고, 없는 것은 **시간**뿐입니다.
  알고 있는 텍스트를 글자 가중치에 따라 실측 길이 위에 펼치면 문장별 위치 오차가 약 0.3초로, ASR보다 정확하고 오자도 생기지 않습니다.

더 많은 함정은 `SKILL.md`의 "Things that will bite you"에 적어 두었습니다.
