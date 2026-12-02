# handwriting-stand-up

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Português**

Entregue uma **gravação de tela de algo escrito à mão** (ou uma foto de texto manuscrito) e ela monta uma **"continuação" em um único arquivo HTML**:

1. Primeiro, o seu vídeo original toca dentro de um mockup de iPhone;
2. O último frame do vídeo vira traços vetoriais sem emenda, a interface do Notas some e o papel se torna um palco sem fim;
3. As letras manuscritas **ficam de pé** uma a uma, viram tinta preta em 3D com espessura;
4. Diante delas se desenrola uma historinha de uns 90 segundos: bonequinhos no estilo das iluminuras de margem dos manuscritos medievais, um caracol juiz, legendas, efeitos sonoros sintetizados e trilha de alaúde;
5. No fim, tudo tomba de volta no papel e retorna para dentro do celular, e a nota ganhou alguns desenhos de margem.

> As instruções e os documentos de referência da skill (`SKILL.md`, `references/`) estão em chinês. O Claude os segue em qualquer idioma que você usar para falar com ele.

![preview](examples/opus5/preview.jpg)

Veja o resultado em [`examples/opus5/opus5.html`](examples/opus5/opus5.html) (baixe e abra direto no navegador): o "Opus5" manuscrito fica de pé, e dois bonequinhos medievais, Dario e Altman, disputam esta folha de papel em três rounds.

## Uso

Depois de instalar (veja o [README da raiz do repositório](../../README.pt-BR.md#instalação)), entregue o vídeo ou a foto ao Claude Code e diga:

> Faça a letra manuscrita deste vídeo ficar de pé e conte uma história sobre XX

Ela vai: traçar e dividir em peças → pedir que você confirme as peças e os pivôs → definir a história com você → escrever o `story.js` → conferir as próprias capturas de tela (paisagem + retrato) → empacotar tudo em um HTML.

Também dá para rodar manualmente:

```bash
H=~/.claude/skills/minli-skill/skills/handwriting-stand-up

python3 $H/scripts/prepare.py gravacao.mp4 --out ~/stand-up/demo    # traça, divide em peças e gera o projeto
open ~/stand-up/demo/trace_check.png                                # conferir as peças e os pivôs (linhas tracejadas)
# Edite ~/stand-up/demo/assets/story.js — mudar CAST / LINES já dá uma história nova
(cd $H/scripts && npm i playwright-core)                            # dependência da ferramenta de captura, instale uma vez
node $H/scripts/shot.js ~/stand-up/demo --times 6,24,37.4,62.5,66,90
python3 $H/scripts/build.py ~/stand-up/demo                         # → dist/demo.html
node $H/scripts/record.js ~/stand-up/demo --out demo_16x9.mp4       # opcional: exportar um vídeo 1920×1080 (com áudio)
node $H/scripts/record.js ~/stand-up/demo --size 540x960 --dpr 2 --out demo_9x16.mp4   # retrato 1080×1920
```

A exportação de vídeo é renderizada **frame a frame** (a linha do tempo consegue pular exatamente para qualquer frame), então não perde quadros; os efeitos sonoros e a trilha sintetizados são renderizados offline em uma faixa de áudio e juntados ao vídeo.

## Quando a divisão em peças sai errada

No `trace_check.png`, cada peça tem uma cor e um número, e a linha tracejada é onde ela fica "articulada" ao papel quando se levanta.

| Sintoma | Parâmetro |
|---|---|
| Duas letras viraram uma peça / uma letra foi partida | `--cuts x1,x2` (em pixels da imagem original; corta nessas posições x) |
| Peças pequenas demais | `--max-pieces 5` ou `--merge-gap 20` |
| A linha tracejada não está na linha de base da letra | `--pivots y1,y2,...` (um por peça) |
| Botões ou a barra de status foram tratados como letra | `--roi x,y,w,h` |
| A letra não foi reconhecida inteira / o fundo entrou junto | `--thresh 150` |

Em gravações em retrato, por padrão são ignorados os 11% de cima e de baixo (interface do sistema) e é removido o conteúdo escuro que já aparece no primeiro frame (interface estática).

## Como escrever a história

Por padrão, o `story.js` já é uma história completa que roda como está (dois cavaleiros disputam esta folha de papel, em três rounds). Todas as posições são calculadas em relação a "letra manuscrita + ringue", então funciona com qualquer texto.

- O mais simples: mude só o `CAST` no início (nomes, cores, cabelo, chapéu, barba, óculos, o livro na mão) e o `LINES` (cada legenda), e você tem outra história.
- Outro enredo: reorganize com o conjunto de ferramentas `S.knight / S.writeIn / S.shot / S.caption / S.card / S.lights / S.rock / S.finale`; a API completa está em [`references/story-api.md`](references/story-api.md).

Opções de aparência dos personagens: cabelo `curly / short / long / bald`, chapéu `crown / helmet / beret`, barba, óculos, luvas de boxe ou mãos livres, brasão no peito, um livrinho na mão (título de 1 a 3 caracteres).

## Dependências

```bash
pip install opencv-python numpy
brew install ffmpeg
(cd scripts && npm i playwright-core)    # só para a conferência por captura de tela; exige Chrome/Chromium nesta máquina
```

Ao empacotar, fontes como a Source Han Serif são baixadas do Google Fonts em **subconjunto**, só com os caracteres usados na história, e embutidas (algumas dezenas de KB); offline, use `--no-fonts` para ficar com as fontes do sistema.

## Limitações conhecidas

- Pressupõe **tinta escura em papel claro**; traços coloridos ou fundo escuro exigem ajustar `--thresh` à mão.
- Só existe um esqueleto de personagem, o "bonequinho de margem" (dá para trocar a roupa, mas não virar um animal ou outro tipo de corpo), além de um único caracol.
- Cada peça empilha 18 camadas de SVG para ganhar espessura; o recomendado é ≤ 8 peças, e uma frase longa demais pesa no desempenho.
- Usa o [GSAP](https://gsap.com) (`engine/gsap.min.js`, sob a licença gratuita dele).
