# FreeToken-Bots v1.1

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Português**

**Radar de modelos gratuitos + controle de cota + roteamento a custo zero**, cobrindo OpenRouter e OpenCode Zen.

As duas plataformas permitem oficialmente usos diferentes dos seus modelos gratuitos, e o FreeToken-Bots se conecta a cada uma seguindo as regras dela:

| Origem | Regra oficial | Como o FreeToken-Bots usa |
|---|---|---|
| Modelos gratuitos do **OpenRouter** (`:free`) | Com a sua própria API key, qualquer cliente pode chamá-los | Um **roteador** local compatível com OpenAI: qualquer agente se conecta e, quando a cota acaba, há rate limit ou o modelo cai, ele troca automaticamente apenas entre modelos gratuitos — **nunca troca para um modelo pago** |
| Modelos gratuitos do **OpenCode Zen** (`*-free`, `big-pickle`) | Documentação oficial: "Free-tier chat models require OpenCode; use paid models or Go from other clients." Só podem ser usados dentro do cliente OpenCode e não precisam de key | Instale o **OpenCode** e use direto; outros agentes entregam a **tarefa inteira** ao OpenCode com `ftb delegate "tarefa"` |

Além disso, ele varre as duas plataformas todos os dias, registra modelos que ficaram gratuitos, deixaram de ser gratuitos, estão gratuitos por tempo limitado ou são anônimos, e gera um relatório diário.

- Só a biblioteca padrão do Python, Python ≥ 3.9, sem `pip install`
- Não depende de nenhum catálogo de modelos nem serviço de monitoramento pago; todos os dados vêm das APIs públicas oficiais das duas plataformas
- Por padrão escuta apenas em `127.0.0.1` e não altera a configuração do seu agente (a menos que você confirme explicitamente)
- Não se passa pelo cliente OpenCode e não empacota os modelos gratuitos do Zen como API para outros agentes

> As instruções da skill (`SKILL.md`) estão em chinês. O Claude as segue em qualquer idioma que você usar para falar com ele.

---

## Índice

- [Comece em 5 minutos](#comece-em-5-minutos)
- [Três formas de usar](#três-formas-de-usar)
- [Comandos](#comandos)
- [Conectando cada agente](#conectando-cada-agente)
- [ftb delegate: modelos gratuitos do Zen para qualquer agente](#ftb-delegate-modelos-gratuitos-do-zen-para-qualquer-agente)
- [Cota gratuita: o que foi medido, o que está na documentação, o que é desconhecido](#cota-gratuita-o-que-foi-medido-o-que-está-na-documentação-o-que-é-desconhecido)
- [Segurança: por que não gasta dinheiro](#segurança-por-que-não-gasta-dinheiro)
- [Relatório diário e varredura agendada](#relatório-diário-e-varredura-agendada)
- [Configuração](#configuração)
- [Limitações conhecidas](#limitações-conhecidas)
- [Testes](#testes)

---

## Comece em 5 minutos

```bash
# 1. Baixe o código (só esta pasta é necessária)
git clone https://github.com/limin112/min-skill.git
cd min-skill/skills/FreeToken-Bots
ln -s "$PWD/bin/ftb" ~/.local/bin/ftb      # opcional: colocar o ftb no PATH; senão, use python3 scripts/ftb.py

# 2. Primeira instalação: configurar a key do OpenRouter + instalar o OpenCode (ele pergunta antes de cada um)
ftb setup

# 3. Varrer e conferir
ftb scan
ftb models                                 # quais passam pelo roteador e quais só funcionam dentro do OpenCode
ftb doctor

# 4a. Modelos gratuitos do OpenRouter: suba o roteador e qualquer agente se conecta
ftb serve                                  # http://127.0.0.1:8787/v1, com o modelo auto
ftb run codex -- exec "Explique este repositório"     # ou, sem subir o servidor, use direto o ftb run

# 4b. Modelos gratuitos do Zen: use dentro do OpenCode, ou deixe outro agente delegar ao OpenCode
opencode                                   # em /models, escolha opencode/*-free
ftb delegate "Adicione uma seção de instalação ao README" --dir ~/my-repo
```

### Primeira instalação: `ftb setup`

1. **API key do OpenRouter**: ele pergunta se deve abrir https://openrouter.ai/settings/keys no navegador e depois você cola a key (sem eco na tela). Ela é salva em `~/.freetoken-bots/keys.env` (permissão 600) e validada uma vez, de graça, com `GET /api/v1/key`.
2. **OpenCode**: se não estiver instalado, ele pergunta se você quer instalar (`npm install -g opencode-ai` quando há npm; caso contrário, o script oficial `curl -fsSL https://opencode.ai/install | bash`). **Dentro do OpenCode, os modelos gratuitos do Zen não precisam de nenhuma key.**

- Na primeira vez que você roda qualquer comando `ftb`, ele sugere rodar `ftb setup`; quando usado como skill, o agente também pergunta na primeira instalação.
- A variável de ambiente `OPENROUTER_API_KEY` tem prioridade sobre o `keys.env`; se você já a exportou, `ftb setup --from-env` a salva. A vantagem de guardar no `keys.env` é que cron / launchd também conseguem ler.
- Sem a key do OpenRouter, os modelos gratuitos dele continuam sendo varridos e entram no relatório; só não participam do roteamento.

> Sobre a API key do OpenCode (https://opencode.ai/console/account → Personal API Keys): ela serve para os modelos **pagos** do Console e para o OpenCode Go. A documentação oficial deixa claro que os modelos gratuitos não podem ser chamados de outros clientes, então o FreeToken-Bots não precisa dessa key nem a usa.

## Três formas de usar

```
                ┌──────────────── modelos gratuitos do OpenRouter (precisa de key)
 qualquer agente ┤ roteador ftb (auto, troca automática entre modelos gratuitos)
                │
 OpenCode ──────┼──────────────── modelos gratuitos do OpenCode Zen (embutidos no OpenCode, sem key)
                └── também pode usar os modelos gratuitos do OpenRouter pelo roteador ftb (ftb opencode setup)

 Pi / Codex / Hermes / Grokbot / Claude Code ...
   └─ shell: ftb delegate "tarefa" ──> o OpenCode conclui a tarefa inteira com um modelo gratuito do Zen e devolve o resultado
```

1. **Qualquer agente → roteador → modelos gratuitos do OpenRouter**: o próprio loop de conversa do agente roda com modelos gratuitos.
2. **OpenCode direto**: os modelos gratuitos do Zen funcionam nativamente; depois de `ftb opencode setup`, dá para escolher também `freetoken/auto` (modelos gratuitos do OpenRouter) dentro do OpenCode.
3. **Outros agentes delegam ao OpenCode**: `ftb delegate` entrega uma tarefa completa ao OpenCode, que trabalha no diretório indicado com as próprias ferramentas e imprime o resultado. O agente principal cuida de dividir as tarefas e conferir os resultados.

## Comandos

| Comando | O que faz |
|---|---|
| `ftb setup [--from-env] [--no-browser]` | Primeira instalação: key do OpenRouter + instalação do OpenCode |
| `ftb scan [--provider openrouter\|opencode]` | Baixa os catálogos, registra as mudanças e gera o relatório do dia |
| `ftb models [--tools] [--provider p] [--all] [--json]` | Lista de modelos gratuitos: chamada de ferramentas, contexto, data de término, se passa pelo roteador / só dentro do OpenCode |
| `ftb report [--hours 24] [--json]` | Relatório de mudanças |
| `ftb quota [--no-live] [--json]` | Situação da cota em cada plataforma, com a origem de cada dado indicada |
| `ftb probe --model <key> [--tools]` / `ftb probe --all [--limit N]` | Faz chamadas reais de teste aos modelos gratuitos do OpenRouter |
| `ftb route [--tools] [--model m]` | Só mostra a ordem de troca, sem enviar requisição |
| `ftb serve [--host h] [--port p]` | Sobe o roteador |
| `ftb status` | Estado do roteador, disponibilidade de cada plataforma, modelos em cooldown |
| `ftb opencode status\|install\|setup [--yes]` | Situação da instalação do OpenCode e modelos gratuitos do Zen disponíveis no cliente; `setup` = instalar + adicionar os modelos gratuitos do OpenRouter ao OpenCode |
| `ftb delegate "tarefa" [--dir d] [--model m] [--json]` | Entrega a tarefa inteira ao OpenCode para ser concluída com um modelo gratuito |
| `ftb agents` | Matriz de suporte a agentes |
| `ftb agent <id> [--apply [--dry-run] [--target f] [--force]]` | Imprime a configuração de conexão de um agente; `--apply` faz o merge na configuração JSON dele |
| `ftb run <agent\|comando> -- <argumentos>` | Roda o agente pelo roteador, sem mexer em arquivos de configuração |
| `ftb schedule [--time 08:00] [--install cron\|launchd]` | Tarefa agendada para a varredura diária |
| `ftb init` | Gera `~/.freetoken-bots/config.json` |

### Endpoints do roteador

| Endpoint | Descrição |
|---|---|
| `GET /v1/models` | `auto` + todos os modelos gratuitos do OpenRouter que podem ser chamados no momento (IDs no formato `openrouter/xxx:free`) |
| `POST /v1/chat/completions` | OpenAI Chat Completions, com streaming, chamada de ferramentas e entrada de imagem |
| `POST /v1/responses` | OpenAI Responses API (usada pelo Codex CLI), convertida internamente para Chat Completions |
| `GET /ftb/status` | Disponibilidade de cada plataforma, modelos em cooldown, uso de hoje |
| `GET /health` | Verificação de saúde |
| `POST /v1/messages` | Retorna 501; Anthropic Messages ainda não foi implementado |

O nome do modelo pode ser:
- `auto`: escolhe automaticamente o modelo gratuito mais adequado
- Uma key específica, como `openrouter/google/gemma-4-31b-it:free`: ela é usada primeiro e, por padrão, se estiver indisponível o roteador troca para outros modelos gratuitos (desligue com `routing.pinned_fallback: false`)
- O nome padrão que o agente envia (o Codex, por exemplo, envia `gpt-5`): nomes desconhecidos são tratados como `auto`, e todos os candidatos são modelos gratuitos
- Um modelo **pago** conhecido: retorna 400. Um modelo gratuito do Zen (`opencode/...`): retorna 400 explicando que ele só funciona dentro do OpenCode

Toda resposta traz os cabeçalhos `x-ftb-model` (o modelo realmente usado) e `x-ftb-attempts` (quantas tentativas foram feitas).

## Conectando cada agente

| Agente | Roteador (OpenRouter gratuito) | Protocolo | Modelos gratuitos do Zen |
|---|---|---|---|
| **OpenCode** | ✅ Testado (1.19.6) | Chat Completions | ✅ Nativo, testado |
| **Pi** | ✅ Testado (1.6.0) | Chat Completions | Via `ftb delegate` |
| **Codex CLI** | ✅ Testado (0.163.0) | Responses API | Via `ftb delegate` |
| Qualquer cliente / SDK compatível com OpenAI | ✅ Testado (curl, Python) | Chat Completions | — |
| Qualquer agente que execute shell (Grokbot, Muse, Dot, Hermes, Claude Code…) | Depende de ele aceitar um endpoint OpenAI personalizado | — | ✅ `ftb delegate`, testado (OpenCode 1.19.6 + o `beam-free` real do Zen) |
| Aider | 📄 Configurado conforme a documentação oficial, não executado nesta máquina | Chat Completions | Via `ftb delegate` |
| Cline / Roo Code | 📄 Configurado conforme a documentação oficial, não executado nesta máquina | Chat Completions | Via `ftb delegate` |
| Hermes Agent | 📄 Configurado conforme a documentação oficial, não executado nesta máquina | Chat Completions | Via `ftb delegate` |
| Gemini CLI | ❌ Só aceita a API do Gemini, não implementado | — | Via `ftb delegate` |
| Claude Code | ❌ Precisa de um adaptador para Anthropic Messages, fora dos planos por enquanto | — | Via `ftb delegate` |

"Testado", no caso do roteador, significa que `tests/integration_agents.py` executa o binário real do agente: um modelo falso faz o agente rodar `echo FTB_TOOL_OK` com a própria ferramenta de shell, o agente executa e devolve o resultado, e o teste só passa quando todo o ciclo de chamada de ferramentas se completa. Cada agente roda em um HOME isolado e não lê nem grava a sua configuração real.

Rode `ftb serve` antes (ou use `ftb run`). Por padrão o roteador não exige key, então do lado do agente qualquer valor serve (por exemplo `ftb-local`); quando `FTB_ROUTER_KEY` está definida, o roteador a valida.

### OpenCode

```bash
ftb opencode setup                 # instala se faltar; com a key do OpenRouter, adiciona o provider "freetoken" ao opencode.json (pergunta antes, faz backup antes)
opencode                           # /models: opencode/*-free (Zen gratuito) ou freetoken/auto (OpenRouter gratuito, precisa do ftb serve)
ftb run opencode -- run "Explique este repositório"   # o jeito que não altera nenhum arquivo (injeção por OPENCODE_CONFIG_CONTENT)
```

Exemplo: [examples/opencode.json](examples/opencode.json).

### Pi

```bash
ftb agent pi --apply --dry-run     # veja antes o que seria gravado
ftb agent pi --apply               # faz o merge em ~/.pi/agent/models.json (backup automático, adiciona só a entrada freetoken)
pi --provider freetoken --model auto
```

O provider gerado usa `api: "openai-completions"`, e todos os modelos têm `cost` 0. Exemplo: [examples/pi-models.json](examples/pi-models.json).

### Codex CLI

A partir da versão 0.16x, o Codex só aceita `wire_api = "responses"` (`chat` dá erro direto), por isso o roteador traz embutida a conversão Responses ↔ Chat Completions: texto, imagens, ferramentas de função, ferramentas custom (formato livre), resultados de chamadas de ferramentas, saída em streaming e uso são todos convertidos; ferramentas hospedadas como `web_search` e namespaces de ferramentas são descartados.

```bash
ftb run codex -- exec "Liste os arquivos deste diretório"   # sem alterar arquivos de configuração
```

Para gravar nos arquivos de configuração (no Codex 0.16x o profile precisa ficar em um `<nome>.config.toml` separado; colocá-lo em `[profiles.x]` no `config.toml` é rejeitado):

```toml
# acrescente a ~/.codex/config.toml
[model_providers.freetoken]
name = "FreeToken-Bots"
base_url = "http://127.0.0.1:8787/v1"
wire_api = "responses"
env_key = "FTB_ROUTER_KEY"
```

```toml
# ~/.codex/free.config.toml
model_provider = "freetoken"
model = "auto"
model_context_window = 128000
```

```bash
export FTB_ROUTER_KEY=ftb-local
codex --profile free
```

### Aider / Cline / Roo Code / Hermes Agent / outros

```bash
ftb run aider      # = aider --model openai/auto --openai-api-base http://127.0.0.1:8787/v1 --openai-api-key ftb-local
```

- Cline / Roo Code: Configurações → API Provider, escolha **OpenAI Compatible**, Base URL `http://127.0.0.1:8787/v1`, API Key `ftb-local`, Model ID `auto`.
- Hermes Agent: em `hermes model`, escolha um endpoint personalizado compatível com OpenAI e informe o mesmo endereço e o modelo `auto` (o formato da configuração não foi verificado nesta máquina).
- Outros: `export OPENAI_BASE_URL=http://127.0.0.1:8787/v1 OPENAI_API_KEY=ftb-local` e use o modelo `auto`; ou `ftb run <comando>`. Exemplos: [examples/curl.sh](examples/curl.sh), [examples/openai_sdk.py](examples/openai_sdk.py).

**Adicionar um agente**: acrescente uma entrada em `AGENTS` no arquivo [freetoken_bots/agents.py](freetoken_bots/agents.py); não é preciso mexer no roteador nem na lógica central.

## ftb delegate: modelos gratuitos do Zen para qualquer agente

```bash
ftb delegate "Corrija os testes que falham em tests/test_api.py" --dir ~/my-repo
ftb delegate "Resuma o diretório docs/" --dir ~/my-repo --json      # imprime {ok, model, output, attempts}, fácil de o agente interpretar
ftb delegate "..." --model opencode/big-pickle            # escolher o modelo (precisa ser um modelo gratuito do catálogo mais recente)
```

- O OpenCode conclui a tarefa inteira dentro de `--dir` com as próprias ferramentas (ler e gravar arquivos, rodar comandos) e depois imprime a resposta final no stdout.
- Escolha padrão do modelo: modelos gratuitos do catálogo mais recente do Zen ∩ modelos oferecidos pelo cliente OpenCode local, com preferência pelos que aceitam chamada de ferramentas. Se falhar (cota esgotada, rate limit, erro do servidor), passa para o próximo modelo gratuito; com a key do OpenRouter configurada, tenta `freetoken/auto` por último.
- **Se falhar depois de o trabalho já ter começado, ele não roda de novo com outro modelo** (arquivos podem já ter sido alterados); devolve a falha e deixa a decisão com o agente principal.
- Só aceita modelos gratuitos; um modelo pago passado em `--model` é recusado.
- Serve para entregar um bloco inteiro de trabalho ("implemente esta funcionalidade", "corrija este bug"), não para chamar o modelo frase a frase.
- Para usar com Grokbot / Hermes / Claude Code e afins: escreva nas regras ou no prompt dele "para subtarefas em que é preciso economizar tokens, rode no shell `ftb delegate "<tarefa>" --dir <repositório> --json`".

Por que os modelos gratuitos do Zen não viram uma API para outros agentes chamarem diretamente: a regra oficial é que os modelos gratuitos só podem ser usados dentro do OpenCode. No `ftb delegate`, quem trabalha é o próprio OpenCode, o que respeita a regra; usar o OpenCode como proxy de modelo, ou se passar pelo cliente OpenCode, seria contornar a restrição da plataforma, e isso este projeto não faz.

## Cota gratuita: o que foi medido, o que está na documentação, o que é desconhecido

Cada item do `ftb quota` vem com a origem indicada:

| Dado | OpenRouter | OpenCode Zen |
|---|---|---|
| Cota em tempo real (API) | `GET /api/v1/key`: limit, usage, limit_remaining, is_free_tier etc. | **Não há** API de cota |
| Rate limit / esgotamento (aprendido pelas respostas) | 429 `free-models-per-day` → a plataforma inteira fica pausada até `X-RateLimit-Reset`; `free-models-per-min` → a plataforma inteira fica pausada por cerca de 60 segundos; outros 429 → só aquele modelo entra em cooldown | Quando o `ftb delegate` bate em um limite, passa para o próximo modelo gratuito |
| Contagem local (medida pelo roteador) | Requisições do dia, sucessos / falhas, tokens | — |
| Política documentada (apenas referência) | Modelos gratuitos: 20 requisições por minuto; 50 por dia (1000 para contas que já compraram ≥ $10 em créditos) | Só dentro do cliente OpenCode; cota não divulgada |

Medido em 2026-11-23: chamar um modelo gratuito do Zen diretamente, fora do OpenCode, retorna `429 FreeUsageLimitError` com a mensagem "Free models work in OpenCode"; na mesma máquina, dentro do cliente OpenCode, sem login e sem key, tanto `big-pickle` quanto `beam-free` funcionam normalmente.

**Uso de dados**: a seção Privacy da documentação do Zen informa que alguns modelos gratuitos retêm dados ou os usam para melhorar o modelo durante o período gratuito (por exemplo Big Pickle, Tidepool Alpha Free, Iceman Free, Flint 40B Free). Leia os termos antes de usar com código sensível.

## Segurança: por que não gasta dinheiro

1. **Só o catálogo oficial define o que é gratuito**: todos os campos de preço (incluindo cache, por requisição, imagem, busca na web, preço por faixas e regras de preço por data) precisam ser exatamente 0; qualquer campo que ele não entenda é tratado como pago. O `jev-1.13` do Zen, com preço de saída 0 e preço de entrada de $0.042, é corretamente classificado como pago.
2. **Reverificação antes de cada chamada**: antes de cada requisição e antes de cada troca para o próximo modelo, a gratuidade é conferida de novo no catálogo mais recente. Se o catálogo estiver há mais de 24 horas sem atualização, o roteamento é recusado (fail-closed).
3. **Campos que podem gerar cobrança são filtrados**: `models`, `provider`, `plugins` (o plugin de web é pago), `web_search_options`, `service_tier` e outros do OpenRouter são removidos; as requisições ao OpenRouter levam ainda `provider.max_price = 0`.
4. **Nome de modelo pago leva 400 na hora**; um ID do OpenRouter sem `:free` é corrigido automaticamente para a versão gratuita, com um aviso (a versão sem `:free` é a paga).
5. **Um 402 nunca é repetido pagando**: um 402 pausa a plataforma inteira por 1 hora.
6. **O roteador nunca chama o Zen** e não guarda key do OpenCode; o `ftb delegate` só escolhe modelos do Zen com preço 0 no catálogo mais recente.
7. **Sua configuração não é alterada**: `ftb run` não grava arquivos; `--apply` / `ftb opencode setup` perguntam antes, fazem backup antes, adicionam só a entrada `freetoken` e mantêm as permissões do arquivo original.
8. **Por padrão, só escuta na máquina local**: para fazer bind em algo diferente de 127.0.0.1 é obrigatório definir `FTB_ROUTER_KEY`; sem isso, ele se recusa a iniciar.

## Relatório diário e varredura agendada

A lista de gratuitos muda rápido, então **a varredura diária é indispensável**. A skill não roda sozinha de forma agendada:

```bash
ftb schedule                        # imprime como escrever em cron / launchd / systemd
ftb schedule --install cron         # adiciona uma linha ao crontab (todo dia às 08:00, mantendo as suas outras entradas)
ftb schedule --install launchd      # macOS
```

Enquanto o `ftb serve` está rodando, ele também refaz a varredura automaticamente a cada 6 horas. Os relatórios ficam em `~/.freetoken-bots/reports/YYYY-MM-DD.md` (data local), e os eventos de mudança são acrescentados a `~/.freetoken-bots/changes.jsonl`. Conteúdo:

- Modelos que ficaram gratuitos (com indicação de anônimo ou de uso só dentro do OpenCode)
- Fim da gratuidade / retirada do catálogo
- Gratuidades por tempo limitado que terminam em até 7 dias, além de todas as datas de término divulgadas
- Mudanças nas condições de gratuidade
- Lista de modelos gratuitos do OpenCode Zen (só dentro do OpenCode)
- Modelos anônimos / com modelo base não divulgado (heurística)
- Modelos gratuitos que não são de conversa (saída de áudio, modelos de decisão etc.)

Quando a varredura de uma plataforma falha, os modelos dela não são reportados por engano como "retirados".

## Configuração

`ftb init` gera `~/.freetoken-bots/config.json`; também dá para escrever só os itens que você quer mudar (eles são combinados com os valores padrão). Os valores padrão completos estão em [examples/config.example.json](examples/config.example.json).

| Chave | Padrão | Descrição |
|---|---|---|
| `routing.prefer` | `[]` | Modelos preferidos (key completa ou trecho dela), em ordem |
| `routing.exclude` | `[]` | Modelos que nunca devem ser usados (trecho do nome) |
| `routing.min_context` | `32000` | Modelos com contexto menor que isso ficam fora da escolha automática |
| `routing.pinned_fallback` | `true` | Quando um modelo específico foi pedido e está indisponível, se deve trocar para outros modelos gratuitos |
| `routing.allow_meta_router` | `true` | Se `openrouter/free` (o roteador gratuito do próprio OpenRouter) entra como último recurso |
| `router.port` | `8787` | Porta |
| `router.catalog_max_age_hours` | `24` | Com o catálogo mais velho que isso, o roteamento é recusado |
| `router.max_attempts` | `6` | Número máximo de modelos tentados em uma requisição |
| `router.unknown_model` | `auto` | Nomes de modelo desconhecidos: `auto` ou `reject` |
| `providers.openrouter.enforce_max_price` | `true` | Se as requisições ao OpenRouter levam `max_price = 0` |
| `providers.*.enabled` | `true` | Desliga a varredura de uma plataforma |

Variáveis de ambiente: `OPENROUTER_API_KEY` (também pode ser salva no `keys.env` pelo `ftb setup`; a variável de ambiente tem prioridade), `FTB_ROUTER_KEY`, `FTB_HOME` (diretório de dados, padrão `~/.freetoken-bots`), `FTB_CONFIG` (caminho do arquivo de configuração).

Ordem da escolha automática: `prefer` → roteadores não meta primeiro → menos falhas recentes primeiro → número de parâmetros (≥100B verificados primeiro; o número no nome serve apenas para ordenar) → contexto maior primeiro. Requisições com ferramentas só escolhem modelos que aceitam chamada de ferramentas, e as que têm imagens só escolhem modelos que aceitam entrada de imagem.

## Limitações conhecidas

- **O roteador ainda não foi executado com uma key real do OpenRouter**: o ambiente de desenvolvimento não tem key. A descoberta do catálogo e a classificação de preços foram testadas contra as APIs reais; roteamento, troca, streaming, conversão de Responses e os três agentes foram testados contra um upstream simulado (implementado conforme o catálogo e os formatos de erro do OpenRouter). Quando tiver uma key, o recomendado é rodar antes `ftb probe --all --tools --limit 5`.
- `provider.max_price = 0` vem da documentação do OpenRouter e não foi verificado com uma key real; se isso causar "no endpoints found", defina `providers.openrouter.enforce_max_price: false` (a verificação de gratuidade em si continua valendo).
- Os modelos gratuitos do Zen só podem ser usados pelo OpenCode (regra oficial). O `ftb delegate` é uma delegação por tarefa e não serve como API de modelo chamada a cada mensagem; os limites dentro do cliente OpenCode não são divulgados.
- O `ftb delegate` decide se deu certo pelo código de saída do OpenCode; depois de uma falha, a decisão de rodar de novo com outro modelo depende de "já existe alguma saída?" — se existe, ele não roda de novo.
- Claude Code (precisa de uma entrada Anthropic Messages) e Gemini CLI (precisa de uma entrada no protocolo Gemini) ainda não podem se conectar ao roteador, mas ambos podem usar `ftb delegate`.
- A conversão da Responses API não suporta ferramentas hospedadas (web_search, file_search etc.), namespaces de ferramentas nem a reprodução de conteúdo de raciocínio criptografado entre modelos.
- Se o upstream falhar depois de a saída em streaming ter começado, não há como trocar sem emenda; o erro só pode ser repassado ao cliente.
- "Modelo anônimo" é uma avaliação heurística.

## Testes

```bash
python3 -m unittest discover -s tests           # 75 testes unitários + de integração, cerca de 20 segundos, sem rede e sem key
python3 tests/integration_agents.py             # agentes reais de ponta a ponta (testa os que estiverem no PATH)
```

`tests/mock_upstream.py` simula os endpoints de catálogo e de conversa do OpenRouter e do Zen. Ele consegue fazer cada modelo devolver cota esgotada, 402, rate limit, 5xx, erro no primeiro pacote do streaming e outros casos, e registra todos os IDs de modelo enviados ao upstream. Os testes garantem que **nenhum ID de modelo pago é enviado e que o roteador nunca chama o Zen**. `tests/test_opencode.py` usa um executável `opencode` falso para testar, no `ftb delegate`, a escolha de modelo, a troca de modelo, a não reexecução e o repasse de `--dir`.

Resultado desta rodada (2026-11-23):

```
testes unitários/integração   75 passed
pi             PASS  1.6.0             ciclo completo de chamada de ferramentas (roteador)
codex          PASS  codex-cli 0.163.0 ftb run (sobrescrita com -c)
codex-profile  PASS  codex-cli 0.163.0 config.toml + free.config.toml
opencode       PASS  1.19.6            ftb run (OPENCODE_CONFIG_CONTENT)
opencode-file  PASS  1.19.6            ftb agent opencode --apply
IDs de modelos pagos enviados ao upstream: none
ftb delegate   PASS  OpenCode 1.19.6 real + beam-free real do Zen, criou um arquivo em --dir
```

## Atualizando a partir da v0.2

- `scripts/radar.py` (scan / status / probe / sync) foi mantido, então o cron antigo não precisa mudar; a classificação de preços foi trocada pela versão nova, mais rigorosa.
- As funcionalidades novas estão todas no `ftb`, e o diretório de dados passou de `~/.pi/agent/freetoken-bots.json` para `~/.freetoken-bots/`.
- Não é mais preciso instalar o Pi antes; o recomendado é instalar o OpenCode (os modelos gratuitos do Zen só funcionam dentro dele).

## Estrutura de arquivos

```
freetoken_bots/
  providers.py      adaptadores de catálogo das duas plataformas: verificação de gratuidade, protocolo, capacidades, datas de término, detecção de anônimos
  catalog.py        varredura, armazenamento, detecção de mudanças, relatórios, resolução de IDs de modelo
  quota.py          estado de uso / cooldown / pausa de plataforma, classificação de erros, informações de cota
  routing.py        escolha de modelo, reverificação de gratuidade, limpeza da requisição, chamada ao upstream, troca automática (só roteia o OpenRouter)
  responses_api.py  Responses API <-> Chat Completions
  server.py         servidor HTTP
  opencode.py       instalação / estado do OpenCode, escolha de modelo gratuito do Zen, ftb delegate
  agents.py         configuração de conexão de cada agente (orientada a dados)
  cli.py            comando ftb
scripts/ftb.py      ponto de entrada       scripts/radar.py  ponto de entrada compatível com a v0.2
bin/ftb             wrapper de shell
examples/           exemplos de configuração
tests/              testes unitários, upstream simulado, testes de ponta a ponta com agentes
```
