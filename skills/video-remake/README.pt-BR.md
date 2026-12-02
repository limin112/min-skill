# videoRemake

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Português**

**Entregue um vídeo, converse um pouco e receba outra versão.** Uma Skill do [Claude Code](https://claude.com/claude-code): o movimento de câmera, o ritmo e o instante de cada beat seguem o original, enquanto o conteúdo é trocado por inteiro — outro universo, outro estilo de arte, outro elenco, ou uma viagem por vários estilos em um único plano.

Ela cuida de **como fazer**, sem amarrar você a nenhum modelo ou plataforma de vídeo: quem gera o vídeo é escolha sua — sua própria GPU com um modelo local, a API de qualquer plataforma de vídeo, ou gerar manualmente pela interface web e devolver os clipes.

> As instruções e os documentos de referência da skill (`SKILL.md`, `references/`) estão em chinês. O Claude os segue em qualquer idioma que você usar para falar com ele.

```
original ─▶ decompor e achar os beats ─▶ fechar com você a tabela de beats ─▶ fichas de personagem ─▶ repintar os keyframes um a um (as pessoas do original viram manequins cinza antes)
  │                                                        │  página do grafo de nós: revisar cada um e anotar
  └─▶ vídeo de mapa de profundidade (opcional: para modelos que aceitam vídeo de controle) ──▼
vídeo final + comparativo ◀─ alinhar, juntar, pôr o áudio original ◀─ gerar trecho a trecho: cada um preso a keyframes nas duas pontas (com o modelo ou a plataforma que você escolheu)
```

Por que tudo encaixa: cada beat é fixado por um **keyframe repintado a partir do frame original**, e dois trechos vizinhos compartilham o mesmo keyframe, então a emenda é a mesma imagem. Depois de gerado, cada trecho é alinhado ao número de frames que ocupa no original, de modo que cada beat cai no mesmo frame do original. Quando o modelo de vídeo aceita vídeo de controle, o original também é convertido em um **vídeo de mapa de profundidade** (que guarda só "quem está onde, de que tamanho, indo para onde" — sem cor, sem material, sem rostos) e enviado junto, para que o movimento dentro de cada trecho também siga o original.

## O que ela faz
| Você diz | Ela faz |
|---|---|
| "Transforme em arco e flecha na antiguidade: a flecha entra no palácio e para diante do imperador" | **Troca de universo**: cada beat vira algo de formato parecido daquela época (chiclete → boneco de açúcar soprado, ônibus → carruagem, beco → corredor entre os muros do palácio) |
| "Faça no estilo anime de ninja japonês" | **Troca de universo + de estilo de arte** |
| "Mantenha a cena e troque esta pessoa por um senhor idoso" | **Troca de elenco**: só a região da pessoa é gerada de novo; o fundo é o original, intacto |
| "Faça ela atravessar aquarela chinesa, quadrinhos e pintura a óleo" | **Viagem por estilos**: um estilo por keyframe, com transição automática dentro de cada trecho |

O mesmo original de 30 segundos (um plano-sequência que acompanha um dardo em voo) já foi refeito como: versão palácio da China antiga, versão Europa medieval, versão anime de ninja japonês, versão viagem por estilos e um teste só com troca de pessoa.

## Limites de uso — leia antes
- **Vídeo original**: só processe vídeos que você tem direito de usar. Sem autorização, a obra de outra pessoa serve apenas para estudo pessoal; não publique o resultado nem o use comercialmente. Nada de remover marca d'água nem de burlar restrições de download das plataformas.
- **Pessoas**: um personagem novo só pode ser um personagem fictício de IA, você mesmo ou um adulto que consentiu de forma explícita. Nada de figuras públicas nem de menores reais. Por padrão, as pessoas do original são trocadas por manequins cinza (estátuas cinza que guardam apenas a pose) antes da repintura, então o rosto delas não chega ao vídeo novo.
- **Modelos e plataformas**: qual modelo de vídeo e qual plataforma usar é escolha sua. Cada um tem seus termos (regiões atendidas, uso comercial, exigência de rotulagem) e sua moderação de conteúdo. Ao usar uma plataforma externa, os keyframes repintados e os prompts são enviados para ela. Ao publicar, indique que o conteúdo foi gerado por máquina.

A licença MIT cobre apenas o código deste repositório; veja [NOTICE.md](NOTICE.md). Isto não é aconselhamento jurídico.

## Requisitos
| | Requisito |
|---|---|
| Máquina de controle | macOS / Linux, Python ≥ 3.10, FFmpeg (libx264), `pip3 install -r requirements.txt` |
| Imagens | [Codex CLI](https://github.com/openai/codex) (fichas de personagem e keyframes; você também pode colocar suas próprias imagens em `keys/user/`) |
| Geração de vídeo | **Você escolhe**, veja a tabela abaixo. O único requisito: conseguir gerar um clipe a partir de "primeiro frame + último frame + prompt" |
| Mapa de profundidade, recorte de pessoas (opcional) | Um ComfyUI com Depth Anything 3 e SAM3 instalados. Sem ele também funciona; as pessoas do original só não viram manequins, e a geração depende apenas do primeiro e do último frame |

| O que gera o vídeo | No projeto | Observações |
|---|---|---|
| Interface web / app de qualquer plataforma | `"engine": "manual"` | A skill exporta um pacote por trecho (primeiro frame, último frame, prompt, instruções). Você gera, devolve o clipe ao pacote, e ela o recolhe e alinha. Sem configuração |
| API de qualquer plataforma, modelo local | `"engine": "<um nome que você escolhe>"` | Registre um comando que "gera um trecho"; daí em diante é tudo automático. O Claude pode escrever esse comando para você seguindo a documentação da plataforma |
| MiniMax H3 hospedado por você | `"engine": "h3"` | Adaptador embutido. Recebe o vídeo de mapa de profundidade e âncoras dentro do trecho, então o movimento acompanha o original frame a frame. [O que instalar](references/h3-setup.md) |
| API de mídia do Open Design | `"engine": "opendesign"` | Adaptador embutido, cobrado por segundo |

Como escolher e como conectar uma plataforma nova: [references/engines.md](references/engines.md).

## Instalação
```bash
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p ~/.claude/skills && cp -R /tmp/min-skill/skills/video-remake ~/.claude/skills/
pip3 install -r ~/.claude/skills/video-remake/requirements.txt
S=~/.claude/skills/video-remake/scripts
python3 $S/doctor.py                      # verifica esta máquina e lista as formas disponíveis de gerar vídeo
```
Configure a forma de geração conforme a necessidade (tudo fica em `~/.config/video-remake/config.json`, permissão 600; o repositório não contém nenhum endereço de máquina nem chave):
```bash
# Conectar uma plataforma ou um modelo local: um comando gera um trecho; {out} é onde o clipe é gravado
python3 $S/configure.py --engine myapi --durations 5,10 --jobs 2 \
  --command 'python3 /path/to/my_platform.py --first {first} --last {last} --prompt-file {prompt_file} --seconds {seconds} --out {out}'
# Seu próprio ComfyUI (geração com H3, ou só mapa de profundidade e recorte): um alias de ssh, ou --host local
python3 $S/configure.py --host my-gpu --comfy-root /path/to/ComfyUI --ports 8188,8190
python3 $S/doctor.py --engine h3
# Qual forma usar quando o projeto não define engine
python3 $S/configure.py --default-engine manual
```

Referência medida em um original de 30 segundos em plano-sequência: as imagens dos keyframes levam cerca de 10 minutos. Com um modelo local que aceita vídeo de controle (duas 4090 de 48 GB), são 5 trechos gerados em cerca de 20 minutos; com um modelo online que só aceita primeiro e último frame e gera no máximo 5 segundos por vez, são 10 trechos de 3 a 6 minutos cada, na fila, um após o outro.

## Uso
No Claude Code, diga:
> Use o videoRemake para transformar `src/clip.mp4` em arco e flecha na antiguidade: uma flecha é disparada, entra no palácio e para diante do imperador.

Primeiro ela pergunta com o que você quer gerar o vídeo e apresenta uma tabela de beats; depois para em três pontos para mostrar o resultado: fichas de personagem, keyframes e vídeo final. Cada projeto tem uma página `board.html` (um grafo de nós: frames originais → keyframes → mapa de profundidade → trechos de vídeo → vídeo final), onde você anota em cada nó e exporta as anotações para o Claude, que refaz só esses pontos.

Também dá para rodar manualmente, sem o Claude Code: os comandos estão em [SKILL.md](SKILL.md) e os modelos de configuração em [examples/minimal/](examples/minimal/).

## Estrutura de diretórios
| Caminho | Conteúdo |
|---|---|
| `SKILL.md` | Fluxo, linhas vermelhas, as quatro formas de refazer, tabela de retrabalho |
| `references/` | Campos de configuração, como escrever prompts, as formas de geração e como conectar uma plataforma nova, como hospedar seu próprio ComfyUI, armadilhas encontradas na prática |
| `scripts/` | `prep` decomposição · `art` fichas de personagem e keyframes · `control` mapa de profundidade e recorte · `gen` geração (encaminhada conforme `engine` para `gen_any` / `gen_h3` / `gen_od`, todos usando `segs`) · `finish` vídeo final e folhas de conferência · `board` grafo de nós · `doctor` / `configure` ambiente |
| `examples/minimal/` | Modelos dos três json |
| `tests/` | Testes de regressão: validação de configuração, decomposição, as formas de geração (pacotes exportados, comandos registrados por você, alinhamento), junção, grafo de nós |

## Testes
Rode a partir deste diretório (sem GPU, sem conexão com nenhuma máquina ou plataforma, sem gerar imagens; precisa de ffmpeg):
```bash
pip3 install -r requirements-dev.txt
python3 -m pytest tests
```

## Licença
Código e documentação sob [MIT](LICENSE). Componentes de terceiros estão listados em [NOTICE.md](NOTICE.md).
