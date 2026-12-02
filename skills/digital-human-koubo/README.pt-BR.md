# digital-human-koubo · Qualquer artigo → vídeo explicativo com humano digital gerado localmente

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Português**

**Entregue um artigo e receba um vídeo explicativo com vários personagens, figuras animadas e legendas bilíngues.** Tudo roda com modelos open source locais, sem nenhum serviço de geração na nuvem; para outro artigo você só escreve dados, não mexe no código.

> As instruções e os documentos de referência da skill (`SKILL.md`, `references/`) estão em chinês. O Claude os segue em qualquer idioma que você usar para falar com ele.

```
artigo ─▶ roteiro de narração script.json (vários personagens · vários idiomas · um visual declarativo por trecho)
texto-para-imagem local (MOSS-Image, com a opção de usar o seu próprio LoRA de personagem) ─▶ primeiro frame dos personagens
MiniMax H3 + Turbo LoRA (8 passos, duas GPUs) ─▶ "imagem + voz nativa" de cada trecho
whisper.cpp ouve cada trecho de novo ─▶ alinhamento caractere a caractere ─▶ template genérico do Remotion + trilha sintetizada por código ─▶ vídeo final
```

https://github.com/user-attachments/assets/b1b299ae-412f-4722-a6cc-b3edc19e1f8f

▶ **Vídeo final**: toca direto acima (540p) · versão nítida [ep01.mp4](examples/ep01-moss-lora/ep01.mp4) (3 min 38 s · 720p · 23 MB) · **Tweet**: [https://x.com/MinLiBuilds/status/2114876477267386417](https://x.com/MinLiBuilds/status/2114876477267386417?s=20) · **Repositório**: [github.com/limin112/min-skill/tree/main/skills/digital-human-koubo](https://github.com/limin112/min-skill/tree/main/skills/digital-human-koubo)

## Como é o projeto de um episódio

```
my-episode/
  article/        o artigo e as figuras
  script.json     [{"id":"s04","host":"host","ch":"① 原理","t":"……texto a ser lido……",
                    "visual":{"type":"image","src":"article/fig1.jpg","marks":[{"rect":[120,80,600,300],"at":"esta parte"}]}}, …]
  cast.json       {"host":{"use":"moss"},"buddy":{"use":"oliver"}}      ← pegar da biblioteca de personagens, ou criar um novo
  episode.json    {"series":"…","title":"…","theme":"tech","music":{"mood":"tech"}, …}
```

**Tipos de visual** (`references/visuals.md`): `big` texto grande · `image` figura (recorte / destaque circulado / carimbo / chamada) · `images` comparação de várias figuras · `stats` números rolando · `bars` comparação em barras · `terminal` terminal · `flow` fluxo · `tags` etiquetas · `list` lista · `card` cartão · `quote` frase de efeito · `shout` chamada em texto grande · `end` elenco no encerramento; um array = vários empilhados no mesmo trecho. Cada elemento é sincronizado com a narração por `"at": "a palavra que está sendo dita"`.

**Presets de clima** (cores e trilha mudam juntas; uma palavra no `episode.json`):

| | Cores | Trilha (`scripts/make_score.py`, sintetizada só por código, sem direitos autorais) |
|---|---|---|
| `magic` mágico | roxo-escuro + dourado · céu estrelado · lua crescente | Ré menor, 72 BPM: base de cordas + arpejo de celesta + tímpano leve |
| `tech` tecnologia | azul-escuro + ciano · grade | Lá menor, 112 BPM: base de sintetizador + arpejo de onda quadrada + baixo pulsante + bateria eletrônica |
| `warm` acolhedor | marrom-escuro + laranja · cor sólida | Dó maior, 84 BPM: base suave + acordes arpejados de piano + baixo dedilhado |
| `epic` épico | vermelho-escuro + dourado · céu estrelado | Dó menor, 90 BPM: base densa + notas longas de metais + tambores de guerra + reverb amplo |

**Personagens prontos** (`assets/cast/library.json`; use direto com `{"use": "<id>"}`):

| | id | |
|---|---|---|
| <img src="assets/cast/moss_916.jpg" width="80"> | `moss` | apresentador principal de aparência realista (MOSS-Image + LoRA moss01 treinado pelo autor) |
| <img src="assets/cast/oliver_916.jpg" width="80"> | `oliver` | parceiro britânico de óculos de armação preta |
| <img src="assets/cast/hoot_169.jpg" width="140"> | `hoot` | coruja assistente no estilo Pixar |
| <img src="assets/cast/chibi_916.jpg" width="80"> | `chibi` | chibi em estilo anime |

Personagem novo: gere o primeiro frame com `scripts/gen_image.py` e registre no cast.json (`references/new-avatar.md`).

## Uso

Depois de instalar, diga ao Claude "transforme este artigo em um vídeo explicativo" ou "explique este link com um humano digital"; o fluxo está em [SKILL.md](SKILL.md). Para rodar manualmente:

```bash
python3 scripts/h3.py build script.json tasks.json      # divide em trechos + monta os prompts do H3 + estima o tempo
python3 scripts/h3.py run tasks.json --gpus 2           # gera em duas GPUs, retomando de onde parou
python3 scripts/assemble.py script.json                 # o whisper ouve de novo e corta o fim dos trechos → cut/
bash scripts/new_edit.sh explainer-169 edit             # cria o projeto de edição
python3 scripts/build_tl.py --edit edit                 # linha do tempo + legendas + material
python3 scripts/make_score.py --out edit/public/music/score.mp3
cd edit && npx remotion render src/index.ts Explainer out/video.mp4
```

Exemplo completo em [`examples/ep01-moss-lora`](examples/ep01-moss-lora): um artigo sobre treino de LoRA de personagem → 3 min 38 s, 25 trechos, 4 personagens, abertura em inglês britânico que passa para o mandarim.

## Dependências

| | Onde | Observações |
|---|---|---|
| MiniMax H3 (ComfyUI) | Uma máquina com GPU de 24 GB ou mais | Pesos baixados do ModelScope `Comfy-Org/MiniMax-H3`; aceleração: `scripts/h3_setup_accel.sh` (nós Turbo + LoRA, via ModelScope) |
| Texto-para-imagem (padrão MOSS-Image + KohakuMoss) | Uma máquina com GPU de 24 GB ou mais | Ambiente em [limin112/Lora](https://github.com/limin112/Lora); para outro modelo, altere o comando remoto em `gen_image.py` |
| ffmpeg · Python 3 + numpy · Node 18+ · whisper-cli | Máquina local | `bash scripts/doctor.sh` verifica tudo de uma vez |

Os endereços das máquinas e os caminhos dos modelos ficam nas seções `h3` / `image` do `persona.json`; é lá que você muda ao trocar de máquina. Detalhes de instalação, velocidades medidas e armadilhas estão em [references/h3.md](references/h3.md).

| Medido (RTX 4090 48G) | Um trecho de narração |
|---|---|
| H3 original, 20 passos · 1024×576 · 15 s | ~23 minutos |
| **H3 + Turbo, 8 passos · 480×864 · 7–9 s** | **~2–4,5 minutos** (duas GPUs em paralelo; 25 trechos em cerca de 45 minutos) |

## Origem e licença
- Fork de [andyhuo520/digital-human-koubo](https://github.com/andyhuo520/digital-human-koubo) (MIT, veja [LICENSE-upstream](LICENSE-upstream)): os templates de texto animado, os 48 componentes de embalagem e os scripts de reescuta / alinhamento / unificação de voz vêm do upstream. Este fork trocou o backend de geração por texto-para-imagem local + MiniMax H3 e acrescentou o template genérico de explicação de artigos, os visuais declarativos, a biblioteca de personagens, vários personagens, vários idiomas, o agendamento em duas GPUs e os presets de clima da trilha.
- As imagens do apresentador, as prévias de estilo e o catálogo de embalagem do upstream são o humano digital do autor original e, conforme o NOTICE do upstream, não são distribuídos aqui (veja [assets/README.md](assets/README.md)).
- Componentes de terceiros estão listados em [NOTICE.md](NOTICE.md). Todos os personagens são figuras fictícias geradas por IA, não correspondem a pessoas reais nem a IPs existentes, e os vídeos finais levam a marcação "gerado por IA".
