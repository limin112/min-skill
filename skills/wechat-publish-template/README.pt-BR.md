# wechat-publish-template

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Português**

[![Uma Skill que poupa 30 minutos de diagramação — tutorial completo para criar uma Skill que funciona de verdade](assets/post-cover.jpg)](https://x.com/MinLiBuilds/status/2055980925452968351?s=20)

**Tutorial que acompanha**: [Tutorial completo para criar uma Skill que funciona de verdade — desmontando a diagramação de artigos do WeChat](https://x.com/MinLiBuilds/status/2055980925452968351?s=20) · [@MinLiBuilds](https://x.com/MinLiBuilds)

Converte de uma vez um rascunho em Markdown em HTML pronto para colar no editor da Conta Oficial do WeChat, com um sistema visual único de "tech pessoal" (cyberpunk laranja e preto: laranja principal `#FF5722` + preto profundo `#0A0A0A` + cinza claro `#F5F5F5`).

Esta é uma [Claude Code Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview), acionada automaticamente pelo Claude quando ele reconhece a intenção certa.

> As instruções e os documentos de referência da skill (`SKILL.md`, `references/`) estão em chinês. O Claude os segue em qualquer idioma que você usar para falar com ele.

> **Observação**: esta skill traz um único estilo (cyberpunk laranja e preto) e serve principalmente como **exemplo didático** de "como empacotar um padrão visual de artigos do WeChat em uma Claude Code Skill". Fique à vontade para fazer um fork e mudar a paleta, os templates de block e as frases de gatilho para criar o seu próprio estilo — `SKILL.md` + `assets/template.html` + `references/wechat-html-constraints.md` são o ponto de partida.

## Instalação

Esta skill faz parte da coleção [**minli-skill**](../../README.pt-BR.md) e é instalada junto com ela:

```bash
cd ~
git clone https://github.com/limin112/minli-skill.git .claude/skills/minli-skill
```

Se você só quer esta skill, copie apenas esta pasta para `~/.claude/skills/wechat-publish-template/`.

Os detalhes de instalação (incluindo observações sobre Windows) estão no [README da coleção](../../README.pt-BR.md#instalação). Passa a valer na próxima vez que o Claude Code for iniciado.

## Uso

No Claude Code, diga:

- "Converta `/path/to/draft.md` em artigo do WeChat"
- "Aplique o template do WeChat / faça a diagramação para o WeChat"
- Cole um trecho de Markdown e diga "transforme isto em um artigo do WeChat"

Saída: um arquivo HTML independente (por padrão `<nome original>.wechat.html`), todo com inline style, sem `<style>` / `<script>` / `class`.

Como publicar:

1. Abra o HTML gerado no navegador
2. `Cmd+A` para selecionar tudo → `Cmd+C` para copiar
3. Cole no editor da Conta Oficial do WeChat
4. As imagens precisam ser enviadas de novo no editor (no HTML há apenas marcadores de posição)

## Estilo visual

- **Cor principal**: `#FF5722` (laranja)
- **Fundo**: `#0A0A0A` (preto profundo) / `#F5F5F5` (cinza claro)
- **Texto do corpo**: `#1A1A1A`
- **Largura do corpo**: `max-width: 677px` (o melhor valor para artigos do WeChat)

A skill só gera este estilo — uma restrição proposital, para o Claude não gastar tokens "improvisando estilos". Para outro estilo, basta **fazer um fork e mudar a paleta e os templates de block** (veja a "Observação" acima).

## Mapeamento Markdown → block

| Padrão no Markdown | Block correspondente |
| --- | --- |
| Primeiro título `#` do documento | `cover` (capa) |
| 1-3 frases de abertura depois do título | `intro` (lide) |
| Título de segundo nível `##` | `numbered-heading` (numeração automática 01/02/03) |
| Parágrafo comum | `paragraph` |
| Citação `>` | `quote` |
| Parágrafo com as palavras-chave "结论 / 重点" (conclusão / ponto-chave) | `callout-key` (cartão de destaque) |
| Bloco de código ` ``` ` | `code` (números de linha + tema escuro) |
| Lista numerada de 1-3 passos | `steps` (cartões em três colunas) |
| `![alt](url)` | `figure` (marcador de posição; reenvie à mão) |
| Lista de tarefas `- [x]` | `checklist` (marcações em duas colunas) |
| "## 总结" (Resumo) no fim do texto | `summary` |
| Convite para seguir no fim do texto | `cta-follow` (CTA em fundo preto) |

A forma padrão de escrever cada block está em `assets/template.html`.

## Estrutura de arquivos

```
.
├── SKILL.md                              # metadados da skill + fluxo de trabalho (é isto que o Claude lê)
├── assets/
│   └── template.html                     # implementação de referência de todos os blocks
├── references/
│   └── wechat-html-constraints.md        # guia rápido das restrições de HTML do editor do WeChat
└── evals/
    └── evals.json                        # casos de avaliação do skill-creator
```

## Restrições de HTML do WeChat

O editor da Conta Oficial do WeChat restringe bastante o HTML; esta skill já contorna isso:

- Sem blocos `<style>`, sem CSS externo, sem `class` (tudo inline)
- Sem JS, sem pseudoelementos (`::before` / `::after`), sem `transform`
- As imagens precisam ser enviadas pelo editor; links externos de imagem são removidos
- Links viram texto puro (exceto os da lista de permissões do WeChat)

Veja os detalhes em `references/wechat-html-constraints.md`.

## License

MIT
