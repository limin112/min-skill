# digital-human-koubo · 어떤 글이든 → 로컬에서 만드는 디지털 휴먼 설명 영상

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Português](README.pt-BR.md)

**글 한 편을 주면 여러 캐릭터가 나오고 그림 애니메이션과 이중 언어 자막이 들어간 설명 영상이 나옵니다.** 전 과정이 로컬 오픈소스 모델이며 클라우드 생성 서비스에 연결하지 않습니다. 글을 바꿀 때는 데이터만 쓰고 코드는 고치지 않습니다.

> 이 Skill의 지침과 참고 문서(`SKILL.md`, `references/`)는 중국어로 작성되어 있습니다. Claude에게는 어떤 언어로 말해도 그 내용대로 동작합니다.

```
글 ─▶ 내레이션 원고 script.json(여러 캐릭터 · 여러 언어 · 구간마다 선언형 화면 visual 하나)
로컬 텍스트-이미지(MOSS-Image, 직접 학습한 인물 LoRA 연결 가능) ─▶ 캐릭터 첫 프레임
MiniMax H3 + Turbo LoRA(8스텝, GPU 두 장) ─▶ 구간별 "화면 + 네이티브 음성"
whisper.cpp로 구간별 다시 듣기 ─▶ 글자 단위 정렬 ─▶ 범용 Remotion 템플릿 + 코드로 합성한 음악 ─▶ 완성본
```

https://github.com/user-attachments/assets/b1b299ae-412f-4722-a6cc-b3edc19e1f8f

▶ **완성본**: 위에서 바로 재생(540p) · 고화질 [ep01.mp4](examples/ep01-moss-lora/ep01.mp4)(3분 38초 · 720p · 23 MB) · **트윗**: [https://x.com/MinLiBuilds/status/2114876477267386417](https://x.com/MinLiBuilds/status/2114876477267386417?s=20) · **저장소**: [github.com/limin112/min-skill/tree/main/skills/digital-human-koubo](https://github.com/limin112/min-skill/tree/main/skills/digital-human-koubo)

## 에피소드 하나의 프로젝트 구성

```
my-episode/
  article/        글과 그림
  script.json     [{"id":"s04","host":"host","ch":"① 原理","t":"……읽을 원문……",
                    "visual":{"type":"image","src":"article/fig1.jpg","marks":[{"rect":[120,80,600,300],"at":"이 부분"}]}}, …]
  cast.json       {"host":{"use":"moss"},"buddy":{"use":"oliver"}}      ← 캐릭터 라이브러리에서 빌리거나 새로 만들기
  episode.json    {"series":"…","title":"…","theme":"tech","music":{"mood":"tech"}, …}
```

**화면 유형**(`references/visuals.md`): `big` 큰 글자 · `image` 그림(자르기 / 강조 표시 / 도장 / 외침) · `images` 여러 그림 비교 · `stats` 올라가는 숫자 · `bars` 막대 비교 · `terminal` 터미널 · `flow` 흐름도 · `tags` 태그 · `list` 목록 · `card` 카드 · `quote` 명언 · `shout` 큰 글자 외침 · `end` 엔딩 출연진. 배열이면 한 구간에 여러 개를 겹칩니다. 각 요소는 `"at": "읽다가 나오는 그 단어"`로 내레이션에 맞춰 등장합니다.

**분위기 프리셋**(색과 음악이 함께 바뀝니다. `episode.json`에 단어 하나):

| | 색 | 음악(`scripts/make_score.py`, 순수 코드 합성, 저작권 없음) |
|---|---|---|
| `magic` 마법 | 짙은 보라 + 금색 · 별하늘 · 초승달 | D단조 72 BPM: 현악 패드 + 첼레스타 아르페지오 + 가벼운 팀파니 |
| `tech` 테크 | 짙은 파랑 + 청록 · 격자 | A단조 112 BPM: 신시사이저 패드 + 사각파 아르페지오 + 펄스 베이스 + 전자 드럼 |
| `warm` 따뜻함 | 짙은 갈색 + 주황 · 단색 | C장조 84 BPM: 부드러운 패드 + 피아노 분산화음 + 핑거스타일 베이스 |
| `epic` 서사 | 어두운 빨강 + 금색 · 별하늘 | C단조 90 BPM: 두꺼운 패드 + 금관 롱톤 + 전투 북 + 큰 리버브 |

**준비된 캐릭터**(`assets/cast/library.json`, `{"use": "<id>"}`로 바로 빌립니다):

| | id | |
|---|---|---|
| <img src="assets/cast/moss_916.jpg" width="80"> | `moss` | 실사 느낌의 메인 진행자(MOSS-Image + 직접 학습한 moss01 LoRA) |
| <img src="assets/cast/oliver_916.jpg" width="80"> | `oliver` | 검은 뿔테 안경의 영국풍 파트너 |
| <img src="assets/cast/hoot_169.jpg" width="140"> | `hoot` | Pixar 풍 부엉이 조교 |
| <img src="assets/cast/chibi_916.jpg" width="80"> | `chibi` | 애니메이션풍 SD 캐릭터 |

새 캐릭터: `scripts/gen_image.py`로 첫 프레임을 만들고 cast.json에 적습니다(`references/new-avatar.md`).

## 사용법

설치한 뒤 Claude에게 "이 글을 설명 영상으로 만들어 줘", "이 링크를 디지털 휴먼으로 설명해 줘"라고 말합니다. 절차는 [SKILL.md](SKILL.md)에 있습니다. 수동 실행:

```bash
python3 scripts/h3.py build script.json tasks.json      # 구간 나누기 + H3 프롬프트 조립 + 시간 추정
python3 scripts/h3.py run tasks.json --gpus 2           # GPU 두 장으로 생성, 중단 지점부터 이어서 실행
python3 scripts/assemble.py script.json                 # whisper로 다시 듣고 구간 끝 자르기 → cut/
bash scripts/new_edit.sh explainer-169 edit             # 편집 프로젝트 만들기
python3 scripts/build_tl.py --edit edit                 # 타임라인 + 자막 + 소재
python3 scripts/make_score.py --out edit/public/music/score.mp3
cd edit && npx remotion render src/index.ts Explainer out/video.mp4
```

전체 예제 [`examples/ep01-moss-lora`](examples/ep01-moss-lora): 인물 LoRA 학습 글 한 편 → 3분 38초, 25구간, 캐릭터 4명, 영국식 영어 오프닝에서 표준 중국어로 전환.

## 의존성

| | 어디에 | 설명 |
|---|---|---|
| MiniMax H3(ComfyUI) | 24G 이상 GPU가 있는 기기 한 대 | 가중치는 ModelScope `Comfy-Org/MiniMax-H3`에서 받습니다. 가속: `scripts/h3_setup_accel.sh`(Turbo 노드 + LoRA, ModelScope 경유) |
| 텍스트-이미지(기본 MOSS-Image + KohakuMoss) | 24G 이상 GPU가 있는 기기 한 대 | 환경은 [limin112/Lora](https://github.com/limin112/Lora) 참고. 다른 모델을 쓰려면 `gen_image.py`의 원격 명령을 고칩니다 |
| ffmpeg · Python 3 + numpy · Node 18+ · whisper-cli | 로컬 | `bash scripts/doctor.sh`로 한 번에 점검 |

기기 주소와 모델 경로는 `persona.json`의 `h3` / `image` 두 절에 있으며, 기기를 바꿀 때 거기를 고칩니다. 배포 세부 사항, 실측 속도, 함정은 [references/h3.md](references/h3.md)에 있습니다.

| 실측(RTX 4090 48G) | 내레이션 한 구간 |
|---|---|
| H3 원본 20스텝 · 1024×576 · 15초 | 약 23분 |
| **H3 + Turbo 8스텝 · 480×864 · 7–9초** | **약 2–4.5분**(GPU 두 장 병렬, 25구간에 약 45분) |

## 출처와 라이선스
- [andyhuo520/digital-human-koubo](https://github.com/andyhuo520/digital-human-koubo)(MIT, [LICENSE-upstream](LICENSE-upstream) 참고)의 fork입니다. 자막 효과 템플릿, 패키징 컴포넌트 48개, 다시 듣기 / 정렬 / 음성 통일 스크립트는 업스트림에서 왔습니다. 이 fork는 생성 백엔드를 로컬 텍스트-이미지 + MiniMax H3로 바꾸고, 범용 글 설명 템플릿, 선언형 화면, 캐릭터 라이브러리, 다중 캐릭터, 다국어, GPU 두 장 스케줄링, 음악 분위기 프리셋을 더했습니다.
- 업스트림의 진행자 이미지, 스타일 미리보기, 패키징 도감은 원작자의 디지털 휴먼이므로 업스트림 NOTICE에 따라 여기서는 배포하지 않습니다([assets/README.md](assets/README.md) 참고).
- 서드파티 구성 요소는 [NOTICE.md](NOTICE.md)를 보세요. 모든 캐릭터는 AI가 생성한 가상 인물로, 실제 인물이나 기존 IP에 대응하지 않으며 완성본에는 "AI 생성"이라고 표시합니다.
