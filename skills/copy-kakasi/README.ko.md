# copyKakasi

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Português](README.pt-BR.md)

**영상을 샷 하나하나 다시 찍되, 배우만 나로 바꿉니다.** [Claude Code](https://claude.com/claude-code) Skill입니다. 구도, 카메라 위치, 동작, 리듬, 음악은 모두 원본 그대로 두고 배우만 본인, 명확히 동의한 성인, 또는 AI 가상 캐릭터로 바꿉니다. 현재 로컬 MiniMax H3 + Codex(gpt-image)에서 끝까지 동작을 확인했습니다. 원격 영상 API도 원리는 같아서 첫·마지막 프레임 생성 단계만 바꾸면 되지만, 저장소에는 아직 내장되어 있지 않습니다.

> 이 Skill의 지침과 참고 문서(`SKILL.md`, `references/`)는 중국어로 작성되어 있습니다. Claude에게는 어떤 언어로 말해도 그 내용대로 동작합니다.

▶ **데모**: [demo.mp4](examples/demo.mp4)(30초 · 1080p · 9 MB) · **트윗**: [https://x.com/MinLiBuilds/status/2118188301123514550](https://x.com/MinLiBuilds/status/2118188301123514550)

```
원본 ─▶ 샷 나누기 ─▶ 샷 고르기, 노래 자르기 ─▶ 첫·마지막 프레임 추출 ─▶ 얼굴 교체 / 가리고 다시 그리기(이미지 모델)
                                                │  무한 캔버스 확인 페이지: 샷마다 승인하거나 의견 작성
                                                ▼
완성본 + 비교 영상 ◀─ 이어 붙이기, 노래 입히기 ◀─ 번들거림을 줄이는 색 보정 ◀─ H3 첫·마지막 프레임 모드로 샷별 생성
```

왜 결과가 안정적인가: 얼굴을 바꾼 첫 프레임과 마지막 프레임을 0번 프레임과 마지막 프레임에 **고정**합니다. 구도, 위치, 조명이 원본과 같아지고, H3는 그 사이의 동작만 채웁니다.

## 사용 범위, 먼저 읽어 주세요
- **사람**: 본인, 본인이 명확히 동의한 성인, AI 가상 캐릭터로만 바꿀 수 있습니다. 미성년자, 공인, 동의하지 않은 실제 인물은 만들지 않습니다. 책임은 사용자에게 있습니다.

MIT 라이선스는 이 저장소의 코드에만 적용됩니다. 자세한 내용은 [NOTICE.md](NOTICE.md)를 보세요. 법률 자문이 아닙니다.

## 필요한 것
| | 요구 사항 |
|---|---|
| 제어 쪽 | macOS(전체 기능). Linux는 회귀 테스트는 통과하지만 자막을 읽는 OCR이 없고 실제 소재로는 아직 돌려 보지 않았습니다. Python ≥ 3.10, FFmpeg(libx264) |
| 영상 생성 | **내 NVIDIA GPU + MiniMax H3(ComfyUI)**. 이 컴퓨터 또는 ssh로 접속할 수 있는 기기. [배포 안내](references/h3-setup.md) |
| 얼굴 교체 이미지 | [Codex CLI](https://github.com/openai/codex)(기본), 또는 [간단한 인터페이스를 구현한 아무 이미지 서비스](references/image-providers.md) |

**GPU가 없다면**: 샷 나누기, 샷 고르기, 얼굴 교체는 모두 할 수 있고 확인 페이지에서 결과도 볼 수 있습니다. 영상 생성 단계는 H3를 갖추거나 원격 영상 API를 직접 연결할 때까지 기다려야 합니다.

## 설치
```bash
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p ~/.claude/skills && cp -R /tmp/min-skill/skills/copy-kakasi ~/.claude/skills/
pip3 install -r ~/.claude/skills/copy-kakasi/requirements.txt
```

## 내 H3 지정하기
저장소에는 기기 주소가 전혀 없습니다. 처음 쓸 때 Claude가 한 번 묻고 이후에는 기억합니다. 직접 설정해도 됩니다:
```bash
S=~/.claude/skills/copy-kakasi/scripts
python3 $S/configure.py --host my-gpu --comfy-root /path/to/ComfyUI --ports 8188,8190   # ssh 별칭
python3 $S/configure.py --host local  --comfy-root /path/to/ComfyUI --ports 8188        # 또는 이 컴퓨터에서 바로
python3 $S/doctor.py --h3                                                                # 점검
```
설정은 `~/.config/copy-kakasi/config.json`(권한 600)에 저장됩니다.

## 사용법
Claude Code에서 이렇게 말합니다:
> copyKakasi로 `src/my_video.mp4`를 샷별로 다시 찍어 줘. 주인공은 나로 바꾸고, 사진은 `cast/`에 있어.

전체 과정에 체크포인트가 4개 있고, 그때마다 멈춰서 결과를 보여 줍니다. 완성 후에는 샷별로 의견을 낼 수 있고("이 샷에서는 말하지 않게", "동작이 너무 빨라"), 그 샷들만 다시 만듭니다.

Claude Code 없이 수동으로도 실행할 수 있습니다. 명령은 [SKILL.md](SKILL.md)에, 설정 템플릿은 [examples/minimal/](examples/minimal/)에 있습니다.

## 디렉터리 구조
| 경로 | 내용 |
|---|---|
| `SKILL.md` | 절차, 넘지 말아야 할 선, 재작업 대응표 |
| `references/` | 설정 필드, H3 배포, 이미지 생성 경로, 프롬프트 쓰는 법, 흔한 함정 |
| `scripts/` | `scan` 샷 나누기 · `build_ref` 편집 · `keys` 프레임 추출 · `faces` 얼굴 교체 · `qa_paste` / `qa_h3` 품질 검사 · `review` 확인 페이지 · `h3_fl` 생성 · `finish` 완성본 · `doctor` / `configure` 환경 |
| `tests/` | 회귀 테스트. 가짜 ssh, 가짜 ComfyUI, 가짜 이미지 서비스를 쓰므로 GPU가 필요 없습니다 |

## 테스트
이 디렉터리에서 실행합니다:
```bash
pip3 install -r requirements-dev.txt
python3 scripts/doctor.py --fetch-models   # 선택: 내려받지 않으면 joint 관련 케이스는 건너뜀
python3 -m pytest tests
```

## 라이선스
이 Skill의 코드와 문서는 [MIT](LICENSE)입니다. 서드파티 구성 요소는 [NOTICE.md](NOTICE.md)를 보세요.
