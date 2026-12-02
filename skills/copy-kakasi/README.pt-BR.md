# copyKakasi

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Português**

**Refilme um vídeo plano a plano, trocando só o ator — por você.** Uma Skill do [Claude Code](https://claude.com/claude-code): enquadramento, posição de câmera, ação, ritmo e trilha seguem o original, e o ator passa a ser você, um adulto que consentiu de forma explícita ou um personagem fictício de IA. Hoje ela roda de ponta a ponta com MiniMax H3 local + Codex (gpt-image). Com uma API de vídeo remota o princípio é o mesmo — basta trocar a etapa de geração por primeiro e último frame —, mas nenhuma vem embutida no repositório por enquanto.

> As instruções e os documentos de referência da skill (`SKILL.md`, `references/`) estão em chinês. O Claude os segue em qualquer idioma que você usar para falar com ele.

▶ **Demo**: [demo.mp4](examples/demo.mp4) (30 s · 1080p · 9 MB) · **Tweet**: [https://x.com/MinLiBuilds/status/2118188301123514550](https://x.com/MinLiBuilds/status/2118188301123514550)

```
original ─▶ cortar em planos ─▶ escolher planos, cortar a música ─▶ pegar primeiro e último frame ─▶ troca de rosto / mascarar e repintar (modelo de imagem)
                                                │  página de revisão em canvas infinito: aprovar ou comentar plano a plano
                                                ▼
vídeo final + comparativo ◀─ juntar, pôr a música ◀─ correção de cor para tirar o aspecto oleoso ◀─ H3 gera cada plano no modo primeiro/último frame
```

Por que o resultado é estável: o primeiro e o último frame, já com o rosto trocado, ficam **presos** ao frame 0 e ao frame final. Enquadramento, posição em cena e luz ficam iguais aos do original, e o H3 só precisa preencher o movimento entre eles.

## Limites de uso — leia antes
- **Pessoas**: o ator só pode ser trocado por você mesmo, por um adulto que consentiu de forma explícita ou por um personagem fictício de IA. Nada de menores, de figuras públicas nem de pessoas reais sem consentimento. A responsabilidade é de quem usa.

A licença MIT cobre apenas o código deste repositório; veja [NOTICE.md](NOTICE.md). Isto não é aconselhamento jurídico.

## Requisitos
| | Requisito |
|---|---|
| Máquina de controle | macOS (todos os recursos); no Linux os testes de regressão passam, mas não há OCR para ler legendas e ainda não foi testado com material real; Python ≥ 3.10, FFmpeg (libx264) |
| Geração de vídeo | **Sua própria GPU NVIDIA + MiniMax H3 (ComfyUI)**, nesta máquina ou em outra acessível por ssh. [Guia de instalação](references/h3-setup.md) |
| Imagens da troca de rosto | [Codex CLI](https://github.com/openai/codex) (padrão), ou [qualquer serviço de imagem que implemente uma interface simples](references/image-providers.md) |

**Sem GPU**: cortar planos, escolher planos e trocar rostos funcionam, e você vê o resultado na página de revisão. A geração de vídeo fica esperando até você ter um H3 ou conectar por conta própria uma API de vídeo remota.

## Instalação
```bash
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p ~/.claude/skills && cp -R /tmp/min-skill/skills/copy-kakasi ~/.claude/skills/
pip3 install -r ~/.claude/skills/copy-kakasi/requirements.txt
```

## Indique o seu H3
O repositório não contém nenhum endereço de máquina. No primeiro uso o Claude pergunta uma vez e depois lembra; você também pode configurar por conta própria:
```bash
S=~/.claude/skills/copy-kakasi/scripts
python3 $S/configure.py --host my-gpu --comfy-root /path/to/ComfyUI --ports 8188,8190   # um alias de ssh
python3 $S/configure.py --host local  --comfy-root /path/to/ComfyUI --ports 8188        # ou nesta mesma máquina
python3 $S/doctor.py --h3                                                                # verificar
```
A configuração fica em `~/.config/copy-kakasi/config.json` (permissão 600).

## Uso
No Claude Code, diga:
> Use o copyKakasi para refilmar `src/my_video.mp4` plano a plano comigo no papel principal; minhas fotos estão em `cast/`.

O fluxo tem 4 pontos de verificação e para em cada um para mostrar o resultado. Com o vídeo pronto, você pode comentar por plano ("sem fala neste plano", "o movimento está rápido demais") e só esses planos são refeitos.

Também dá para rodar manualmente, sem o Claude Code: os comandos estão em [SKILL.md](SKILL.md) e os modelos de configuração em [examples/minimal/](examples/minimal/).

## Estrutura de diretórios
| Caminho | Conteúdo |
|---|---|
| `SKILL.md` | Fluxo, linhas vermelhas, tabela de retrabalho |
| `references/` | Campos de configuração, instalação do H3, backends de imagem, como escrever prompts, armadilhas comuns |
| `scripts/` | `scan` corte em planos · `build_ref` edição · `keys` captura de frames · `faces` troca de rosto · `qa_paste` / `qa_h3` controle de qualidade · `review` página de revisão · `h3_fl` geração · `finish` vídeo final · `doctor` / `configure` ambiente |
| `tests/` | Testes de regressão com ssh falso, ComfyUI falso e serviço de imagem falso; não precisam de GPU |

## Testes
Rode a partir deste diretório:
```bash
pip3 install -r requirements-dev.txt
python3 scripts/doctor.py --fetch-models   # opcional: sem o download, os casos ligados a joint são pulados
python3 -m pytest tests
```

## Licença
O código e a documentação desta skill estão sob [MIT](LICENSE). Componentes de terceiros estão listados em [NOTICE.md](NOTICE.md).
