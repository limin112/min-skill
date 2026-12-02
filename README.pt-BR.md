# min-skill

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Português**

Uma coleção das [Claude Code Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) e das ferramentas de linha de comando que eu mesmo uso. Escolha o que precisar; não é preciso instalar tudo.

by [@MinLiBuilds](https://x.com/MinLiBuilds)

> As instruções das skills (`SKILL.md` e os documentos de referência) estão em chinês. O Claude as segue em qualquer idioma que você usar para falar com ele. Os READMEs das ferramentas em `tools/` existem só em chinês.

## O que tem aqui

Dois tipos de coisa, com formas de instalação diferentes.

Skills: ficam em `skills/`. Depois de carregadas pelo Claude Code, são acionadas automaticamente conforme o pedido.

| Skill | O que faz | Artigo relacionado |
|---|---|---|
| [**explain-video**](skills/explain-video/README.pt-BR.md) | Transforma um conceito em um **vídeo explicativo narrado**: conversa → roteiro da explicação → slides em HTML → texto da narração → voz por TTS → legendas → BGM → gravação de tela → composição | "Montando do zero, à mão, um pipeline de vídeo narrado" |
| [**freetoken-bots**](skills/FreeToken-Bots/README.pt-BR.md) | **Radar de modelos gratuitos + roteamento a custo zero**: varre todos os dias os modelos gratuitos do OpenRouter e do OpenCode Zen (novos / deixaram de ser gratuitos / por tempo limitado / anônimos) e registra cotas gratuitas e rate limits. Os modelos gratuitos do OpenRouter passam por um roteador local compatível com OpenAI (Chat Completions + Responses API) ao qual qualquer agente se conecta; ele só troca entre modelos gratuitos e nunca encosta em um modelo pago. Os modelos gratuitos do OpenCode Zen, conforme a regra oficial, só são usados dentro do OpenCode, e os outros agentes entregam tarefas a ele com `ftb delegate`. Testado com Pi, Codex CLI e OpenCode | [Usando de graça os modelos de ponta gratuitos do OpenRouter](https://x.com/MinLiBuilds/status/2108204485478953149?s=20) |
| [**wechat-publish-template**](skills/wechat-publish-template/README.pt-BR.md) | Converte Markdown em HTML pronto para colar no editor da Conta Oficial do WeChat (estilo cyberpunk laranja e preto) | [Tutorial completo para criar uma Skill que funciona de verdade](https://x.com/MinLiBuilds/status/2055980925452968351?s=20) |
| [**handwriting-stand-up**](skills/handwriting-stand-up/README.pt-BR.md) | Transforma uma **gravação de tela / foto de texto manuscrito** em uma continuação em um único arquivo HTML: as letras **ficam de pé** no papel em 3D, uma história com bonequinhos medievais se desenrola diante delas e, no fim, tudo tomba de volta no papel | — |
| [**digital-human-koubo**](skills/digital-human-koubo/README.pt-BR.md) | **Qualquer artigo → vídeo explicativo com humano digital gerado localmente**: lê o artigo e escreve um roteiro de narração com vários personagens, com um visual declarativo por trecho (figuras com destaques, números rolando, terminal, fluxo, etiquetas, frases de efeito…) → texto-para-imagem local para os personagens (com a opção de usar o seu próprio LoRA de personagem) → MiniMax H3 (Turbo de 8 passos, duas GPUs) gera "imagem + voz nativa" trecho a trecho → o whisper ouve de novo → um template genérico do Remotion renderiza o vídeo. Quatro paletas (mágico / tecnologia / acolhedor / épico) + trilha sintetizada por código; vários personagens em cena, vários idiomas, legendas bilíngues. Exemplo: um artigo sobre treino de LoRA → vídeo explicativo de 3 minutos e meio | [Qualquer artigo → explicação com humano digital local](https://x.com/MinLiBuilds/status/2114876477267386417?s=20) · [vídeo final](skills/digital-human-koubo/examples/ep01-moss-lora/ep01.mp4) · [tutorial de LoRA de personagem com MOSS-Image](https://x.com/MinLiBuilds/status/2114617833787470247?s=20) |
| [**hdr-video**](skills/hdr-video/README.pt-BR.md) | Converte um vídeo comum (ou um trecho dele) em **HLG HDR** (HEVC 10-bit); em uma tela HDR, realces como nuvens, sol e reflexos na água "acendem". Também gera um **comparativo lado a lado, SDR à esquerda e HDR à direita**. Só ffmpeg e uma 3D LUT gerada pela própria skill (sem depender de zscale), com parâmetros escolhidos pela distribuição de brilho medida e conferência automática das marcações da saída | — |
| [**copyKakasi**](skills/copy-kakasi/README.pt-BR.md) | **Refilma um vídeo plano a plano, trocando só o ator** (você mesmo, um adulto que consentiu de forma explícita ou um personagem fictício de IA): corte em planos → troca de rosto / mascarar e repintar → aprovação plano a plano em um canvas infinito → geração no modo primeiro/último frame em um MiniMax H3 hospedado por você → correção de cor e junção. O endereço do H3 é você quem informa | [A Skill "Fen Jue": recriando um clipe musical frame a frame](https://x.com/MinLiBuilds/status/2118188301123514550) |
| [**videoRemake**](skills/video-remake/README.pt-BR.md) | **Entregue um vídeo, converse um pouco e receba outra versão**: movimento de câmera e ritmo seguem o original, enquanto o conteúdo é trocado por inteiro — outro universo (rua moderna → palácio antigo / Europa medieval), outro estilo de arte (anime de ninja), outro elenco (a cena fica, só a pessoa muda) ou uma viagem por aquarela chinesa, quadrinhos e pintura a óleo. Cada beat é fixado por um keyframe repintado a partir do frame original (antes da repintura, as pessoas do original viram manequins cinza); cada trecho é gerado, alinhado ao número de frames que ocupa no original e depois juntado. **A geração de vídeo não é presa a nenhuma plataforma**: sua própria GPU com um modelo local, a API de qualquer plataforma de vídeo, ou gerar manualmente pela web e devolver os clipes. Cada projeto tem uma página de gerenciamento em grafo de nós | — |

Ferramentas: ficam em `tools/`. São programas de linha de comando independentes que o Claude Code não carrega; instale manualmente seguindo o README de cada uma.

| Ferramenta | O que faz | Para |
|---|---|---|
| [**uu-term-bridge**](tools/uu-term-bridge) | Faz a lista de terminais do app móvel NetEase UU Remote enxergar e assumir cada aba do iTerm2 no Mac; um terminal aberto pelo celular aparece automaticamente em uma janela no Mac | [1 minuto: suporte nativo a dispositivos móveis para modelos open source](https://x.com/MinLiBuilds/status/2096238709381476424?s=20) |
| [**deep-live-cam-web**](tools/deep-live-cam-web) | Uma bancada web para **troca de rosto ao vivo a partir de uma única foto**: troca com um clique entre as fotos da biblioteca, janela destacada para o OBS, atraso fixo da imagem para sincronia labial. Roda localmente em Macs com Apple Silicon (CoreML, 720p a 21 fps medidos em um M5) e também se conecta a um servidor com GPU NVIDIA | Mac / Linux + NVIDIA |

## Instalação

### Só uma skill

Copie a pasta dela para `~/.claude/skills/`; não é preciso o repositório inteiro:

```bash
cd ~
git clone https://github.com/limin112/min-skill.git /tmp/min-skill
mkdir -p .claude/skills
cp -r /tmp/min-skill/skills/explain-video .claude/skills/explain-video
```

O mesmo vale para `freetoken-bots`, `wechat-publish-template`, `handwriting-stand-up`, `digital-human-koubo`, `hdr-video`, `copy-kakasi` e `video-remake`. Reinicie o Claude Code para valer.

### Todas as skills de uma vez

Primeiro dê `cd` para o seu diretório home e depois faça o clone com caminho relativo (isso evita o problema de o `~` não ser expandido no Windows):

```bash
cd ~
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

Passa a valer depois de reiniciar o Claude Code: as skills em `skills/` são carregadas juntas, e `tools/` não é carregado. Para conferir:

```bash
claude plugin details minli-skill
#   Skills (8)  copy-kakasi, digital-human-koubo, explain-video, freetoken-bots, handwriting-stand-up, hdr-video, video-remake, wechat-publish-template
```

> **Usuários do cmd.exe no Windows**: troque o passo 1 por `cd /d %USERPROFILE%` e rode o passo 2 como está (o git atual aceita `/` como separador de caminho).
>
> ⚠️ **Não escreva `git clone ... ~/...`** — no cmd e no PowerShell do Windows o `~` não é expandido, e uma pasta chamada literalmente `~` é criada no diretório atual.
>
> Se o clone falhar com `could not create work tree dir`, é porque `.claude/skills/` não existe. Crie antes com `mkdir -p .claude/skills` (no cmd, `mkdir .claude\skills`) e então faça o clone.

Para valer só no **projeto atual**, faça o clone dentro do projeto (sem cd):

```bash
git clone https://github.com/limin112/min-skill.git .claude/skills/minli-skill
```

Para atualizar: `cd ~/.claude/skills/minli-skill && git pull`.
Para remover: basta apagar esse diretório (`claude plugin disable minli-skill@skills-dir` só desativa, sem apagar).

### Só uma ferramenta

Faça o clone em qualquer lugar, entre no diretório da ferramenta e siga o README dela:

```bash
git clone https://github.com/limin112/min-skill.git
cd min-skill/tools/uu-term-bridge
./install.sh --dry-run   # veja antes o que ele vai fazer
./install.sh
```

Toda ferramenta traz um `uninstall.sh`; quando não quiser mais, rode-o e fica tudo limpo.

## Como usar

Com as skills não há comandos para decorar. Diga o que você precisa, e o Claude reconhece e aciona a skill certa:

- "Faça um vídeo explicativo sobre XXX" → `explain-video`
- "Converta `draft.md` em artigo do WeChat" → `wechat-publish-template`
- "Faça a letra manuscrita deste vídeo ficar de pé e conte uma história" → `handwriting-stand-up`
- "Transforme este artigo em um vídeo explicativo" / "Explique este link com um humano digital" / "Faça uma narração com humano digital" → `digital-human-koubo`
- "Transforme este vídeo em HDR" / "Converta de SDR para HDR e compare lado a lado" → `hdr-video`

As ferramentas, depois de instaladas, são usadas como o README de cada uma descreve, e não têm relação com o Claude Code.

O README de cada diretório traz o uso detalhado, as dependências e as limitações conhecidas.

## Como é este repositório

```
min-skill/
├── .claude-plugin/plugin.json      ← faz a pasta inteira ser carregada como uma coleção de skills
├── skills/                         ← skills carregadas pelo Claude Code
│   ├── copy-kakasi/                ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   ├── digital-human-koubo/        ← SKILL.md + scripts/ + references/ + templates/ + assets/ + examples/
│   ├── explain-video/              ← SKILL.md + scripts/ + references/
│   ├── FreeToken-Bots/             ← SKILL.md + bin/ + freetoken_bots/ + scripts/ + examples/ + tests/
│   ├── handwriting-stand-up/       ← SKILL.md + engine/ + scripts/ + references/ + examples/
│   ├── hdr-video/                  ← SKILL.md + scripts/ + references/
│   ├── video-remake/               ← SKILL.md + scripts/ + references/ + templates/ + examples/ + tests/
│   └── wechat-publish-template/    ← SKILL.md + assets/ + references/ + evals/
└── tools/                          ← ferramentas independentes, não são skills, instalação manual
    ├── deep-live-cam-web/          ← install.sh + start.sh + remote.sh + web_server.py + index.html
    └── uu-term-bridge/             ← install.sh + bin/ + test/
```

Cada pasta nova com um `SKILL.md` dentro de `skills/` é mais uma skill, sem mudar nenhuma configuração. O que está em `tools/` não é afetado por esse mecanismo.

> Este repositório se chamava `wechat-publish-template` e depois `minli-skill`. O GitHub redireciona automaticamente os endereços antigos para cá;
> quem fez o clone do jeito antigo em `~/.claude/skills/minli-skill` recebe a versão mais recente com `git pull`.

## License

MIT. `tools/deep-live-cam-web` é a exceção: está sob AGPL-3.0 (igual ao Deep-Live-Cam upstream que ela chama); veja o LICENSE nesse diretório.
