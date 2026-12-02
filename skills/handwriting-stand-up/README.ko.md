# handwriting-stand-up

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Português](README.pt-BR.md)

**손글씨를 쓰는 화면 녹화**(또는 손글씨 사진)를 주면 **단일 HTML 파일로 된 "속편"**을 만듭니다:

1. 먼저 iPhone 목업 안에서 원본 영상을 재생합니다.
2. 영상의 마지막 프레임이 벡터 윤곽선으로 매끄럽게 바뀌고, 메모 앱 화면이 사라지면서 종이가 끝없는 무대가 됩니다.
3. 손으로 쓴 글자가 하나씩 **일어서서** 두께가 있는 3D 검은 잉크가 됩니다.
4. 글자 앞에서 약 90초짜리 짧은 이야기가 펼쳐집니다. 중세 필사본 여백 그림풍의 작은 사람들, 달팽이 심판, 자막, 합성 효과음과 류트 음악.
5. 마지막에 모든 것이 종이 위로 다시 눕고 휴대폰 안으로 돌아가며, 메모에는 여백 그림 몇 점이 늘어나 있습니다.

> 이 Skill의 지침과 참고 문서(`SKILL.md`, `references/`)는 중국어로 작성되어 있습니다. Claude에게는 어떤 언어로 말해도 그 내용대로 동작합니다.

![preview](examples/opus5/preview.jpg)

완성본은 [`examples/opus5/opus5.html`](examples/opus5/opus5.html)에 있습니다(내려받아 브라우저로 바로 열면 됩니다). 손으로 쓴 "Opus5"가 일어서고, 다리오와 올트먼이라는 두 중세 꼬마가 이 종이 한 장을 두고 세 라운드를 싸웁니다.

## 사용법

설치한 뒤([저장소 루트 README](../../README.ko.md#설치) 참고) 영상이나 사진을 Claude Code에 넘기고 바로 말합니다:

> 이 영상 속 손글씨를 일으켜 세우고 XX 이야기를 들려줘

그러면 윤곽을 따서 조각으로 나누기 → 조각과 받침점을 확인받기 → 이야기를 함께 정하기 → `story.js` 작성 → 스크린샷으로 자체 점검(가로 + 세로) → HTML 하나로 묶기 순서로 진행합니다.

수동으로도 실행할 수 있습니다:

```bash
H=~/.claude/skills/minli-skill/skills/handwriting-stand-up

python3 $H/scripts/prepare.py recording.mp4 --out ~/stand-up/demo   # 윤곽 따기, 조각 나누기, 프로젝트 생성
open ~/stand-up/demo/trace_check.png                                # 조각과 받침점(점선) 확인
# ~/stand-up/demo/assets/story.js 편집 — CAST / LINES만 바꾸면 새 이야기가 됩니다
(cd $H/scripts && npm i playwright-core)                            # 스크린샷 도구의 의존성, 한 번만 설치
node $H/scripts/shot.js ~/stand-up/demo --times 6,24,37.4,62.5,66,90
python3 $H/scripts/build.py ~/stand-up/demo                         # → dist/demo.html
node $H/scripts/record.js ~/stand-up/demo --out demo_16x9.mp4       # 선택: 1920×1080 영상 내보내기(오디오 포함)
node $H/scripts/record.js ~/stand-up/demo --size 540x960 --dpr 2 --out demo_9x16.mp4   # 세로 1080×1920
```

영상 내보내기는 **프레임 단위로 렌더링**하므로(타임라인이 원하는 프레임으로 정확히 이동할 수 있습니다) 프레임이 빠지지 않습니다. 합성 효과음과 음악은 오프라인으로 오디오 트랙으로 렌더링해 함께 합칩니다.

## 조각이 잘못 나뉘었을 때

`trace_check.png`에서는 조각마다 색과 번호가 붙고, 점선은 일어설 때 종이에 "경첩"처럼 붙어 있는 선입니다.

| 증상 | 파라미터 |
|---|---|
| 두 글자가 한 조각이 됨 / 한 글자가 쪼개짐 | `--cuts x1,x2`(원본 이미지 픽셀 기준, 이 x 위치에서 자릅니다) |
| 조각이 너무 잘게 나뉨 | `--max-pieces 5` 또는 `--merge-gap 20` |
| 점선이 글자의 밑선에 있지 않음 | `--pivots y1,y2,...`(조각마다 하나) |
| 버튼이나 상태 표시줄이 글자로 인식됨 | `--roi x,y,w,h` |
| 글자가 다 인식되지 않음 / 배경까지 인식됨 | `--thresh 150` |

세로 화면 녹화는 기본적으로 위아래 11%의 시스템 UI를 건너뛰고, 첫 프레임에 이미 있는 어두운 내용(정적인 UI)을 제거합니다.

## 이야기 쓰는 법

`story.js`는 기본 상태로 바로 실행되는 완성된 이야기입니다(두 기사가 이 종이 한 장을 두고 다투는 세 라운드). 모든 위치를 "손글씨 + 링" 기준으로 계산하므로 어떤 글자로 바꿔도 돌아갑니다.

- 가장 간단한 방법: 맨 위의 `CAST`(이름, 색, 머리 모양, 모자, 수염, 안경, 손에 든 책)와 `LINES`(자막 한 줄 한 줄)만 바꾸면 다른 이야기가 됩니다.
- 줄거리 바꾸기: `S.knight / S.writeIn / S.shot / S.caption / S.card / S.lights / S.rock / S.finale` 도구 모음으로 다시 구성합니다. 전체 API는 [`references/story-api.md`](references/story-api.md)에 있습니다.

인물 외형 옵션: 머리 모양 `curly / short / long / bald`, 모자 `crown / helmet / beret`, 수염, 안경, 권투 글러브 또는 맨손, 가슴의 문장, 손에 든 작은 책(제목 1~3자).

## 의존성

```bash
pip install opencv-python numpy
brew install ffmpeg
(cd scripts && npm i playwright-core)    # 스크린샷 자체 점검에만 필요. 이 컴퓨터에 Chrome/Chromium이 있어야 함
```

묶을 때 Google Fonts에서 본명조(Source Han Serif) 등의 글꼴을 이야기에 쓰인 글자만 **서브셋**으로 내려받아 내장합니다(수십 KB). 오프라인이면 `--no-fonts`를 붙여 시스템 글꼴을 씁니다.

## 알려진 한계

- **어두운 잉크, 밝은 종이**를 가정합니다. 색 있는 필기나 어두운 배경은 `--thresh`를 직접 조정해야 합니다.
- 인물은 "여백의 꼬마" 골격 한 벌뿐입니다(옷은 갈아입힐 수 있지만 동물이나 다른 체형으로는 바꿀 수 없습니다). 그 밖에는 달팽이 한 마리가 전부입니다.
- 조각마다 SVG 18겹을 쌓아 두께를 냅니다. 조각 수는 8개 이하를 권하며, 너무 긴 문장은 성능 부담이 큽니다.
- [GSAP](https://gsap.com)을 사용합니다(`engine/gsap.min.js`, 무료 라이선스를 따릅니다).
