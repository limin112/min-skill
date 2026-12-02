# hdr-video

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Português**

Converte um vídeo comum (SDR), ou um trecho dele, em um arquivo HDR **HEVC 10-bit / HLG / BT.2020**: em uma tela HDR, nuvens, sol, reflexos na água
e brilhos metálicos "acendem". Também gera um **comparativo lado a lado**: SDR à esquerda e HDR à direita, no mesmo arquivo.

Só ffmpeg e uma 3D LUT gerada pela própria skill, **sem depender de zscale / libplacebo / drawtext** (o ffmpeg do Homebrew muitas vezes vem sem eles).

> As instruções e os documentos de referência da skill (`SKILL.md`, `references/`) estão em chinês. O Claude os segue em qualquer idioma que você usar para falar com ele.

## O que ela faz

```
SDR mp4 ──hdr_tune.py──▶ prevê a distribuição de brilho de cada ajuste para o material e escolhe os parâmetros
        │
        ├─hdr_clip.sh──▶ out_hdr.mp4      (HEVC 10-bit, HLG, resolução e taxa de quadros originais)
        └─hdr_sbs.sh───▶ out_compare.mp4  (1920×1080, SDR à esquerda / HDR à direita, cada lado com a imagem inteira)
                            │
                    hdr_stats.py: mede o brilho do arquivo real e compara com a previsão
```

Ao terminar, o script confere as marcações HLG / BT.2020 / 10-bit da própria saída e sai com código diferente de 0 se estiverem erradas.

## Requisitos

- ffmpeg (com libx265) e ffprobe
- python3 + numpy
- Pillow (opcional, usado só nos rótulos da tela dividida; sem ele, o vídeo sai sem rótulos)

## Uso

```bash
S=skills/hdr-video/scripts      # depois de instalar em ~/.claude/skills/, passa a ser ~/.claude/skills/hdr-video/scripts

python3 -I $S/hdr_tune.py in.mp4 --ss 0 --t 10                 # primeiro prever e escolher os parâmetros
$S/hdr_clip.sh in.mp4 0 10 out_hdr.mp4 --white 650 --knee 0.35 --power 1.8
$S/hdr_sbs.sh  in.mp4 0 10 out_compare.mp4 --white 650 --knee 0.35 --power 1.8
python3 -I $S/hdr_stats.py out_hdr.mp4 --scale 480:270         # medir o arquivo real
```

Mais detalhes em [SKILL.md](SKILL.md): o que cada parâmetro significa, como escolher, armadilhas já encontradas.
[references/hdr-scenes.md](references/hdr-scenes.md): que cenas combinam com HDR, além de um prompt de cena pronto para usar.

## Atenção

- **O resultado depende do material.** Em cartões bege, texto ou slides, converter para HDR só deixa o "papel" mais claro; não vale a pena.
- O arquivo só mostra o efeito em uma **tela HDR** (Mac XDR, iPhone), aberto no QuickTime / Fotos. Em um player comum ele fica acinzentado e o vermelho puxa para o laranja; isso é normal.
- Se o original já for HDR, os scripts recusam (código de saída 2).
- A aparência não foi validada em uma tela HDR de verdade, nem se o HDR se mantém depois do upload para cada plataforma; veja "已验证 / 没验证" (verificado / não verificado) no fim do SKILL.md.
