# hdr-video

[中文](README.md) · [English](README.en.md) · **日本語** · [한국어](README.ko.md) · [Português](README.pt-BR.md)

普通の（SDR）動画、またはその一部を **10-bit HEVC / HLG / BT.2020** の HDR ファイルに変換します。HDR ディスプレイでは、雲、太陽、水面の反射、
金属のハイライトが「光って」見えます。**左右比較**も作れます。1 つのファイルの中で左が SDR、右が HDR です。

ffmpeg と自前で生成する 3D LUT だけで動き、**zscale / libplacebo / drawtext には依存しません**（Homebrew の ffmpeg には入っていないことがよくあります）。

> この Skill 自体の指示書とリファレンス（`SKILL.md`、`references/`）は中国語で書かれています。Claude にはどの言語で話しかけても、その内容に沿って動きます。

## 何をするか

```
SDR mp4 ──hdr_tune.py──▶ 素材に合わせて各設定の輝度分布を予測し、パラメーターを選ぶ
        │
        ├─hdr_clip.sh──▶ out_hdr.mp4      （HEVC 10-bit、HLG、元の解像度とフレームレート）
        └─hdr_sbs.sh───▶ out_compare.mp4  （1920×1080、左 SDR / 右 HDR、それぞれ画面全体）
                            │
                    hdr_stats.py：実際のファイルの輝度を測り、予測と照らし合わせる
```

スクリプトは終了時に出力の HLG / BT.2020 / 10-bit のフラグを自己チェックし、合っていなければ 0 以外で終了します。

## 必要なもの

- ffmpeg（libx265 付き）と ffprobe
- python3 + numpy
- Pillow（任意。分割画面のラベルにだけ使います。なければラベルなしになります）

## 使い方

```bash
S=skills/hdr-video/scripts      # ~/.claude/skills/ に入れたあとは ~/.claude/skills/hdr-video/scripts

python3 -I $S/hdr_tune.py in.mp4 --ss 0 --t 10                 # まず予測して、パラメーターを選ぶ
$S/hdr_clip.sh in.mp4 0 10 out_hdr.mp4 --white 650 --knee 0.35 --power 1.8
$S/hdr_sbs.sh  in.mp4 0 10 out_compare.mp4 --white 650 --knee 0.35 --power 1.8
python3 -I $S/hdr_stats.py out_hdr.mp4 --scale 480:270         # 実際のファイルを測る
```

詳しくは [SKILL.md](SKILL.md) に：パラメーターの意味、選び方、踏んだ落とし穴。
[references/hdr-scenes.md](references/hdr-scenes.md)：どんな場面が HDR に向くか、そのまま使える場面プロンプト。

## 注意

- **効果は素材次第です。** ベージュのカード、文字、スライドのような画面は、HDR にしても「紙」が明るくなるだけなので向きません。
- 生成物は **HDR ディスプレイ**（Mac XDR、iPhone）で QuickTime / 写真アプリを使って開いたときだけ効果が出ます。普通のプレーヤーでは灰色がかり、赤がオレンジ寄りになりますが、これは正常です。
- 元がすでに HDR の場合、スクリプトは拒否します（終了コード 2）。
- 本物の HDR ディスプレイでの見え方は検証しておらず、各プラットフォームにアップロードしたあとも HDR が保たれるかも確認していません。詳しくは SKILL.md 末尾の「已验证 / 没验证」（検証済み / 未検証）を参照してください。
