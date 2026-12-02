# hdr-video

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Português](README.pt-BR.md)

일반(SDR) 영상 또는 그 일부를 **10-bit HEVC / HLG / BT.2020** HDR 파일로 바꿉니다. HDR 화면에서는 구름, 태양, 수면 반사,
금속 하이라이트가 "빛납니다". **좌우 비교**도 만들 수 있습니다. 한 파일 안에서 왼쪽은 SDR, 오른쪽은 HDR입니다.

ffmpeg와 직접 생성하는 3D LUT만 쓰며, **zscale / libplacebo / drawtext에 의존하지 않습니다**(Homebrew의 ffmpeg에는 빠져 있는 경우가 많습니다).

> 이 Skill의 지침과 참고 문서(`SKILL.md`, `references/`)는 중국어로 작성되어 있습니다. Claude에게는 어떤 언어로 말해도 그 내용대로 동작합니다.

## 무엇을 하는가

```
SDR mp4 ──hdr_tune.py──▶ 소재에 맞춰 설정별 밝기 분포를 예측하고 파라미터를 고름
        │
        ├─hdr_clip.sh──▶ out_hdr.mp4      (HEVC 10-bit, HLG, 원본 해상도와 프레임 레이트)
        └─hdr_sbs.sh───▶ out_compare.mp4  (1920×1080, 왼쪽 SDR / 오른쪽 HDR, 각각 전체 화면)
                            │
                    hdr_stats.py: 실제 파일의 밝기를 재고 예측과 비교
```

스크립트는 끝날 때 출력의 HLG / BT.2020 / 10-bit 플래그를 스스로 검사하고, 맞지 않으면 0이 아닌 값으로 종료합니다.

## 필요한 것

- ffmpeg(libx265 포함)와 ffprobe
- python3 + numpy
- Pillow(선택. 분할 화면의 라벨에만 씁니다. 없으면 라벨 없이 만듭니다)

## 사용법

```bash
S=skills/hdr-video/scripts      # ~/.claude/skills/에 설치한 뒤에는 ~/.claude/skills/hdr-video/scripts

python3 -I $S/hdr_tune.py in.mp4 --ss 0 --t 10                 # 먼저 예측하고 파라미터를 고름
$S/hdr_clip.sh in.mp4 0 10 out_hdr.mp4 --white 650 --knee 0.35 --power 1.8
$S/hdr_sbs.sh  in.mp4 0 10 out_compare.mp4 --white 650 --knee 0.35 --power 1.8
python3 -I $S/hdr_stats.py out_hdr.mp4 --scale 480:270         # 실제 파일을 측정
```

더 자세한 내용은 [SKILL.md](SKILL.md)에 있습니다: 파라미터의 의미, 고르는 법, 겪었던 함정.
[references/hdr-scenes.md](references/hdr-scenes.md): 어떤 장면이 HDR에 어울리는지, 그리고 바로 쓸 수 있는 장면 프롬프트.

## 주의

- **효과는 소재에 달려 있습니다.** 베이지색 카드, 글자, 슬라이드 같은 화면은 HDR로 바꿔도 "종이"만 밝아질 뿐이라 어울리지 않습니다.
- 결과물은 **HDR 화면**(Mac XDR, iPhone)에서 QuickTime / 사진 앱으로 열어야 효과가 납니다. 일반 플레이어에서는 뿌옇고 빨강이 주황 쪽으로 치우쳐 보이는데, 정상입니다.
- 원본이 이미 HDR이면 스크립트가 거부합니다(종료 코드 2).
- 실제 HDR 화면에서 보이는 느낌은 검증하지 않았고, 각 플랫폼에 올린 뒤에도 HDR이 유지되는지도 확인하지 않았습니다. 자세한 내용은 SKILL.md 끝의 "已验证 / 没验证"(검증함 / 검증 안 함)을 보세요.
