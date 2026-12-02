# FreeToken-Bots v1.1

[中文](README.md) · **English** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português](README.pt-BR.md)

**Free-model radar + quota tracking + zero-cost routing**, covering OpenRouter and OpenCode Zen.

The two platforms officially allow different uses of their free models, and FreeToken-Bots plugs into each one by its own rules:

| Source | Official rule | How FreeToken-Bots uses it |
|---|---|---|
| **OpenRouter** free models (`:free`) | Use your own API key; any client may call them | A local OpenAI-compatible **router**: any agent can connect, and when quota runs out, a rate limit hits or a model goes down, it switches automatically among free models only — **it never switches to a paid model** |
| **OpenCode Zen** free models (`*-free`, `big-pickle`) | Official docs: "Free-tier chat models require OpenCode; use paid models or Go from other clients." They can only be used inside the OpenCode client, and need no key | Install **OpenCode** and use them directly; other agents hand the **whole task** to OpenCode with `ftb delegate "task"` |

It also scans both platforms every day, records models that became free, stopped being free, are free for a limited time or are anonymous, and writes a daily report.

- Python standard library only, Python ≥ 3.9, no `pip install`
- No dependency on any paid model directory or monitoring service; all data comes from the two platforms' official public APIs
- Listens on `127.0.0.1` only by default and does not touch your agent configuration (unless you explicitly confirm)
- Does not impersonate the OpenCode client and does not wrap Zen free models as an API for other agents

> The skill's own instructions (`SKILL.md`) are written in Chinese. Claude follows them whatever language you talk to it in.

---

## Contents

- [Get started in 5 minutes](#get-started-in-5-minutes)
- [Three ways to use it](#three-ways-to-use-it)
- [Commands](#commands)
- [Connecting agents](#connecting-agents)
- [ftb delegate: Zen free models for any agent](#ftb-delegate-zen-free-models-for-any-agent)
- [Free quota: what is measured, what is documented, what is unknown](#free-quota-what-is-measured-what-is-documented-what-is-unknown)
- [Safety design: why it never costs money](#safety-design-why-it-never-costs-money)
- [Daily report and scheduled scans](#daily-report-and-scheduled-scans)
- [Configuration](#configuration)
- [Known limitations](#known-limitations)
- [Tests](#tests)

---

## Get started in 5 minutes

```bash
# 1. Get the code (this folder is all you need)
git clone https://github.com/limin112/min-skill.git
cd min-skill/skills/FreeToken-Bots
ln -s "$PWD/bin/ftb" ~/.local/bin/ftb      # optional: put ftb on PATH; otherwise use python3 scripts/ftb.py

# 2. First-time setup: configure the OpenRouter key + install OpenCode (it asks before doing either)
ftb setup

# 3. Scan and look
ftb scan
ftb models                                 # which ones can go through the router, which only work inside OpenCode
ftb doctor

# 4a. OpenRouter free models: start the router, any agent can connect
ftb serve                                  # http://127.0.0.1:8787/v1, set the model to auto
ftb run codex -- exec "Explain this repository"     # or skip the server and just use ftb run

# 4b. Zen free models: use them inside OpenCode, or let another agent delegate to OpenCode
opencode                                   # pick opencode/*-free under /models
ftb delegate "Add an installation section to the README" --dir ~/my-repo
```

### First-time setup: `ftb setup`

1. **OpenRouter API key**: it asks whether to open https://openrouter.ai/settings/keys in the browser, then you paste the key (not echoed). The key is saved to `~/.freetoken-bots/keys.env` (mode 600) and verified once, for free, with `GET /api/v1/key`.
2. **OpenCode**: if it is not installed, it asks whether to install it (`npm install -g opencode-ai` when npm is available, otherwise the official script `curl -fsSL https://opencode.ai/install | bash`). **Zen free models need no key at all inside OpenCode.**

- The first time you run any `ftb` command you are prompted to run `ftb setup`; when used as a skill, the agent also asks you on first install.
- The `OPENROUTER_API_KEY` environment variable takes precedence over `keys.env`; if you have already exported it, `ftb setup --from-env` stores it. The benefit of storing it in `keys.env` is that cron / launchd can read it too.
- Without an OpenRouter key, its free models are still scanned and reported; they just don't take part in routing.

> About the OpenCode API key (https://opencode.ai/console/account → Personal API Keys): it is for **paid** Console models and OpenCode Go. The official docs state that free models cannot be called from other clients, so FreeToken-Bots neither needs nor uses this key.

## Three ways to use it

```
             ┌──────────────── OpenRouter free models (key required)
 any agent ───┤ ftb router (auto, switches automatically among free models)
             │
 OpenCode ───┼──────────────── OpenCode Zen free models (built into OpenCode, no key)
             └── can also use OpenRouter free models through the ftb router (ftb opencode setup)

 Pi / Codex / Hermes / Grokbot / Claude Code ...
   └─ shell: ftb delegate "task" ──> OpenCode does the whole task with a Zen free model and returns the result
```

1. **Any agent → router → OpenRouter free models**: the agent's own conversation loop runs on free models.
2. **OpenCode directly**: Zen free models work natively; after `ftb opencode setup` you can also pick `freetoken/auto` (OpenRouter free models) inside OpenCode.
3. **Other agents delegate to OpenCode**: `ftb delegate` hands one complete task to OpenCode, which works in the given directory with its own tools and prints the result. The main agent splits the work and reviews the results.

## Commands

| Command | What it does |
|---|---|
| `ftb setup [--from-env] [--no-browser]` | First-time setup: OpenRouter key + install OpenCode |
| `ftb scan [--provider openrouter\|opencode]` | Fetch the catalogs, record changes, write today's report |
| `ftb models [--tools] [--provider p] [--all] [--json]` | List of free models: tool calling, context, end date, routable / OpenCode-only |
| `ftb report [--hours 24] [--json]` | Change report |
| `ftb quota [--no-live] [--json]` | Quota status per platform, each item labeled with its data source |
| `ftb probe --model <key> [--tools]` / `ftb probe --all [--limit N]` | Make real test calls to OpenRouter free models |
| `ftb route [--tools] [--model m]` | Show the fallback order only, without sending a request |
| `ftb serve [--host h] [--port p]` | Start the router |
| `ftb status` | Router state, whether each platform is available, models in cooldown |
| `ftb opencode status\|install\|setup [--yes]` | OpenCode installation state and the Zen free models available in the client; `setup` = install + add the OpenRouter free models to OpenCode |
| `ftb delegate "task" [--dir d] [--model m] [--json]` | Hand a whole task to OpenCode to finish with a free model |
| `ftb agents` | Agent support matrix |
| `ftb agent <id> [--apply [--dry-run] [--target f] [--force]]` | Print the connection config for an agent; `--apply` merges it into the agent's JSON config |
| `ftb run <agent\|command> -- <args>` | Run an agent through the router without changing config files |
| `ftb schedule [--time 08:00] [--install cron\|launchd]` | Scheduled job for the daily scan |
| `ftb init` | Generate `~/.freetoken-bots/config.json` |

### Router endpoints

| Endpoint | Description |
|---|---|
| `GET /v1/models` | `auto` + every OpenRouter free model that is currently callable (IDs look like `openrouter/xxx:free`) |
| `POST /v1/chat/completions` | OpenAI Chat Completions, with streaming, tool calling and image input |
| `POST /v1/responses` | OpenAI Responses API (used by Codex CLI), converted internally to Chat Completions |
| `GET /ftb/status` | Availability per platform, models in cooldown, today's usage |
| `GET /health` | Health check |
| `POST /v1/messages` | Returns 501; Anthropic Messages is not implemented yet |

The model name can be:
- `auto`: pick the most suitable free model automatically
- A specific key such as `openrouter/google/gemma-4-31b-it:free`: use it first and, by default, fall back to other free models when it is unavailable (turn this off with `routing.pinned_fallback: false`)
- An agent's built-in default name (Codex sends `gpt-5` by default, for example): unknown names are treated as `auto`, and every candidate is a free model
- A known **paid** model: returns 400. A Zen free model (`opencode/...`): returns 400 with the explanation that it only works inside OpenCode

Every response carries the headers `x-ftb-model` (the model actually used) and `x-ftb-attempts` (how many attempts it took).

## Connecting agents

| Agent | Router (OpenRouter free) | Protocol | Zen free models |
|---|---|---|---|
| **OpenCode** | ✅ Tested (1.19.6) | Chat Completions | ✅ Native, tested |
| **Pi** | ✅ Tested (1.6.0) | Chat Completions | Via `ftb delegate` |
| **Codex CLI** | ✅ Tested (0.163.0) | Responses API | Via `ftb delegate` |
| Any OpenAI-compatible client / SDK | ✅ Tested (curl, Python) | Chat Completions | — |
| Any agent that can run a shell (Grokbot, Muse, Dot, Hermes, Claude Code…) | Depends on whether it supports a custom OpenAI endpoint | — | ✅ `ftb delegate`, tested (OpenCode 1.19.6 + the real Zen `beam-free`) |
| Aider | 📄 Configured from the official docs, not run on this machine | Chat Completions | Via `ftb delegate` |
| Cline / Roo Code | 📄 Configured from the official docs, not run on this machine | Chat Completions | Via `ftb delegate` |
| Hermes Agent | 📄 Configured from the official docs, not run on this machine | Chat Completions | Via `ftb delegate` |
| Gemini CLI | ❌ Only speaks the Gemini API, not implemented | — | Via `ftb delegate` |
| Claude Code | ❌ Needs an Anthropic Messages adapter, not planned for now | — | Via `ftb delegate` |

"Tested" for the router means that `tests/integration_agents.py` runs the agent's real binary: a fake model makes the agent execute `echo FTB_TOOL_OK` with its own shell tool, the agent runs it and sends the result back, and the test passes only when the whole tool-calling loop completes. Each agent runs in an isolated HOME and never reads or writes your real configuration.

Run `ftb serve` first (or use `ftb run`). By default the router requires no key, so any value will do on the agent side (for example `ftb-local`); when `FTB_ROUTER_KEY` is set, the router checks it.

### OpenCode

```bash
ftb opencode setup                 # installs it if missing; with an OpenRouter key, adds provider "freetoken" to opencode.json (asks first, backs up first)
opencode                           # /models: opencode/*-free (Zen free) or freetoken/auto (OpenRouter free, needs ftb serve)
ftb run opencode -- run "Explain this repository"   # the way that changes no files (injected through OPENCODE_CONFIG_CONTENT)
```

Example: [examples/opencode.json](examples/opencode.json).

### Pi

```bash
ftb agent pi --apply --dry-run     # see what would be written first
ftb agent pi --apply               # merge into ~/.pi/agent/models.json (automatic backup, adds only the freetoken entry)
pi --provider freetoken --model auto
```

The generated provider uses `api: "openai-completions"`, and every model has `cost` 0. Example: [examples/pi-models.json](examples/pi-models.json).

### Codex CLI

Since 0.16x Codex only supports `wire_api = "responses"` (`chat` fails outright), so the router has a built-in Responses ↔ Chat Completions conversion: text, images, function tools, custom (free-form) tools, tool results, streaming output and usage are all converted; hosted tools such as `web_search` and tool namespaces are dropped.

```bash
ftb run codex -- exec "List the files in this directory"   # no config file changes
```

To write it into the config files (in Codex 0.16x a profile has to live in its own `<name>.config.toml`; putting it under `[profiles.x]` in `config.toml` is rejected):

```toml
# append to ~/.codex/config.toml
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

### Aider / Cline / Roo Code / Hermes Agent / others

```bash
ftb run aider      # = aider --model openai/auto --openai-api-base http://127.0.0.1:8787/v1 --openai-api-key ftb-local
```

- Cline / Roo Code: Settings → API Provider, choose **OpenAI Compatible**, Base URL `http://127.0.0.1:8787/v1`, API Key `ftb-local`, Model ID `auto`.
- Hermes Agent: in `hermes model`, choose a custom OpenAI-compatible endpoint and enter the same address and the model `auto` (the config format has not been verified on this machine).
- Others: `export OPENAI_BASE_URL=http://127.0.0.1:8787/v1 OPENAI_API_KEY=ftb-local` and set the model to `auto`; or `ftb run <command>`. Examples: [examples/curl.sh](examples/curl.sh), [examples/openai_sdk.py](examples/openai_sdk.py).

**Adding an agent**: add one entry to `AGENTS` in [freetoken_bots/agents.py](freetoken_bots/agents.py); neither the router nor the core logic needs to change.

## ftb delegate: Zen free models for any agent

```bash
ftb delegate "Fix the failing tests in tests/test_api.py" --dir ~/my-repo
ftb delegate "Summarize the docs/ directory" --dir ~/my-repo --json      # prints {ok, model, output, attempts}, easy for an agent to parse
ftb delegate "..." --model opencode/big-pickle            # pick a model (it must be a free model in the latest catalog)
```

- OpenCode completes the whole task inside `--dir` with its own tools (reading and writing files, running commands), then prints the final answer to stdout.
- Default model choice: free models in the latest Zen catalog ∩ models offered by the local OpenCode client, preferring ones that support tool calling. On failure (quota exhausted, rate limit, server error) it moves to the next free model; with an OpenRouter key configured, it tries `freetoken/auto` last.
- **If it fails after work has already started, it does not rerun with another model** (files may already have been changed); it returns the failure and lets the main agent decide.
- Only free models are accepted; a paid model passed with `--model` is rejected.
- Good for handing off a whole piece of work ("implement this feature", "fix this bug"), not for calling a model sentence by sentence.
- For Grokbot / Hermes / Claude Code and the like: in its rules or prompt, write "for subtasks where tokens should be saved, run `ftb delegate "<task>" --dir <repo> --json` in the shell".

Why Zen free models are not turned into an API that other agents call directly: the official rule is that free models can only be used inside OpenCode. With `ftb delegate`, OpenCode itself does the work, which follows the rule; using OpenCode as a model proxy, or impersonating the OpenCode client, would be getting around the platform's restriction, and this project does not do that.

## Free quota: what is measured, what is documented, what is unknown

Every item in `ftb quota` is labeled with its source:

| Data | OpenRouter | OpenCode Zen |
|---|---|---|
| Live quota (API) | `GET /api/v1/key`: limit, usage, limit_remaining, is_free_tier and so on | **No** quota API |
| Rate limits / exhaustion (learned from responses) | 429 `free-models-per-day` → the whole platform is paused until `X-RateLimit-Reset`; `free-models-per-min` → the whole platform is paused for about 60 seconds; other 429s → only that model cools down | When `ftb delegate` hits a limit, it moves to the next free model |
| Local counters (measured by the router) | Requests today, successes / failures, tokens | — |
| Documented policy (for reference only) | Free models: 20 requests per minute; 50 per day (1000 for accounts that have bought ≥ $10 of credit) | Only usable inside the OpenCode client; quota not published |

Measured on 2026-11-23: calling a Zen free model directly from outside OpenCode returns `429 FreeUsageLimitError` with the message "Free models work in OpenCode"; on the same machine, inside the OpenCode client, with no login and no key, both `big-pickle` and `beam-free` work normally.

**Data use**: the Privacy section of the Zen docs states that some free models retain data or use it to improve the model during the free period (for example Big Pickle, Tidepool Alpha Free, Iceman Free, Flint 40B Free). Read the terms before using them on sensitive code.

## Safety design: why it never costs money

1. **Only the official catalog decides what is free**: every price field (including caching, per-request, image, web search, tiered prices and date-based pricing rules) must be exactly 0; any field it does not understand is treated as paid. Zen's `jev-1.13`, with an output price of 0 and an input price of $0.042, is correctly classified as paid.
2. **Rechecked before every call**: before each request and before each switch to the next model, the free status is checked again against the latest catalog. If the catalog has not been refreshed for more than 24 hours, routing is refused (fail-closed).
3. **Fields that could trigger charges are filtered out**: OpenRouter's `models`, `provider`, `plugins` (the web plugin is paid), `web_search_options`, `service_tier` and others are removed; OpenRouter requests additionally carry `provider.max_price = 0`.
4. **A paid model name gets a 400 straight away**; an OpenRouter ID that is missing `:free` is corrected automatically to the free variant, with a warning (the one without `:free` is the paid variant).
5. **A 402 is never retried with payment**: a 402 pauses the whole platform for 1 hour.
6. **The router never calls Zen** and does not store an OpenCode key; `ftb delegate` only picks Zen models priced at 0 in the latest catalog.
7. **Your configuration is left alone**: `ftb run` writes no files; `--apply` / `ftb opencode setup` ask first, back up first, add only the `freetoken` entry and keep the original file permissions.
8. **Local-only by default**: binding to anything other than 127.0.0.1 requires `FTB_ROUTER_KEY`, otherwise it refuses to start.

## Daily report and scheduled scans

The free list changes quickly, so **a daily scan is necessary**. The skill does not run on a schedule by itself:

```bash
ftb schedule                        # print the cron / launchd / systemd snippets
ftb schedule --install cron         # add a crontab entry (every day at 08:00, your other entries are kept)
ftb schedule --install launchd      # macOS
```

While `ftb serve` is running it also rescans automatically every 6 hours. Reports are written to `~/.freetoken-bots/reports/YYYY-MM-DD.md` (local date), and change events are appended to `~/.freetoken-bots/changes.jsonl`. Contents:

- Newly free models (marked when anonymous or OpenCode-only)
- No longer free / removed
- Limited-time free offers ending within 7 days, plus every published end date
- Changes in the free conditions
- The list of OpenCode Zen free models (OpenCode-only)
- Anonymous models / models with an undisclosed base model (heuristic)
- Free models that are not chat models (audio output, decision models and so on)

When scanning a platform fails, its models are not misreported as "removed".

## Configuration

`ftb init` generates `~/.freetoken-bots/config.json`; you can also write only the keys you want to change (they are merged with the defaults). The full defaults are in [examples/config.example.json](examples/config.example.json).

| Key | Default | Description |
|---|---|---|
| `routing.prefer` | `[]` | Models to prefer (full key or substring), in order |
| `routing.exclude` | `[]` | Models never to use (substring) |
| `routing.min_context` | `32000` | Models with a smaller context are left out of automatic selection |
| `routing.pinned_fallback` | `true` | When a specific model is requested and unavailable, whether to fall back to other free models |
| `routing.allow_meta_router` | `true` | Whether to use `openrouter/free` (OpenRouter's own free router) as the last resort |
| `router.port` | `8787` | Port |
| `router.catalog_max_age_hours` | `24` | Routing is refused when the catalog is older than this |
| `router.max_attempts` | `6` | Maximum number of models tried for one request |
| `router.unknown_model` | `auto` | Unknown model names: `auto` or `reject` |
| `providers.openrouter.enforce_max_price` | `true` | Whether to add `max_price = 0` to OpenRouter requests |
| `providers.*.enabled` | `true` | Turn off scanning of a platform |

Environment variables: `OPENROUTER_API_KEY` (can also be stored in `keys.env` by `ftb setup`; the environment variable wins), `FTB_ROUTER_KEY`, `FTB_HOME` (data directory, default `~/.freetoken-bots`), `FTB_CONFIG` (path of the config file).

Ordering for automatic selection: `prefer` → non-meta routers first → fewer recent failures first → parameter count (verified ≥100B first; a number in the name is used for ordering only) → longer context first. Requests with tools only pick models that support tool calling, and requests with images only pick models that accept image input.

## Known limitations

- **The router has not been run with a real OpenRouter key yet**: the development environment has no key. Catalog discovery and price classification were tested against the real APIs; routing, fallback, streaming, the Responses conversion and the three agents were tested against a mock upstream (implemented from OpenRouter's catalog and error formats). Once you have a key, running `ftb probe --all --tools --limit 5` first is recommended.
- `provider.max_price = 0` comes from the OpenRouter docs and has not been verified with a real key; if it causes "no endpoints found", set `providers.openrouter.enforce_max_price: false` (the free check itself still applies).
- Zen free models can only be used through OpenCode (official rule). `ftb delegate` is task-level delegation and cannot serve as a per-call model API; the limits inside the OpenCode client are not published.
- `ftb delegate` decides success or failure from OpenCode's exit code; whether to rerun with another model after a failure depends on "is there any output yet" — if there is, it does not rerun.
- Claude Code (needs an Anthropic Messages endpoint) and Gemini CLI (needs a Gemini protocol endpoint) cannot connect to the router for now, but both can use `ftb delegate`.
- The Responses API conversion does not support hosted tools (web_search, file_search and so on), tool namespaces, or replaying encrypted reasoning content across models.
- If the upstream fails after streaming output has started, there is no seamless switch; the error can only be passed on to the client.
- "Anonymous model" is a heuristic judgment.

## Tests

```bash
python3 -m unittest discover -s tests           # 75 unit + integration tests, about 20 seconds, no network or key needed
python3 tests/integration_agents.py             # real agents end to end (tests whichever ones are on PATH)
```

`tests/mock_upstream.py` simulates the catalog and chat endpoints of OpenRouter and Zen. It can make each model return quota exhaustion, 402, rate limiting, 5xx, an error on the first streaming chunk and so on, and it records every model ID sent upstream. The tests assert that **no paid model ID is ever sent and that the router never calls Zen**. `tests/test_opencode.py` uses a fake `opencode` executable to test model selection, model switching, no-rerun behavior and `--dir` passing in `ftb delegate`.

Results of this run (2026-11-23):

```
unit/integration tests   75 passed
pi             PASS  1.6.0             full tool-calling loop (router)
codex          PASS  codex-cli 0.163.0 ftb run (-c overrides)
codex-profile  PASS  codex-cli 0.163.0 config.toml + free.config.toml
opencode       PASS  1.19.6            ftb run (OPENCODE_CONFIG_CONTENT)
opencode-file  PASS  1.19.6            ftb agent opencode --apply
paid model IDs sent upstream: none
ftb delegate   PASS  real OpenCode 1.19.6 + real Zen beam-free, created a file in --dir
```

## Upgrading from v0.2

- `scripts/radar.py` (scan / status / probe / sync) is kept, so old cron jobs need no change; its price classification was replaced with the new, stricter version.
- All new features live in `ftb`, and the data directory moved from `~/.pi/agent/freetoken-bots.json` to `~/.freetoken-bots/`.
- Installing Pi first is no longer required; installing OpenCode is recommended (Zen free models only work inside it).

## File layout

```
freetoken_bots/
  providers.py      catalog adapters for the two platforms: free check, protocol, capabilities, end dates, anonymous detection
  catalog.py        scanning, storage, change detection, reports, model ID resolution
  quota.py          usage / cooldown / platform pause state, error classification, quota info
  routing.py        model selection, free recheck, request sanitizing, upstream calls, automatic fallback (routes OpenRouter only)
  responses_api.py  Responses API <-> Chat Completions
  server.py         HTTP server
  opencode.py       OpenCode install / status, Zen free model selection, ftb delegate
  agents.py         connection config for each agent (data-driven)
  cli.py            the ftb command
scripts/ftb.py      entry point       scripts/radar.py  v0.2 compatibility entry point
bin/ftb             shell wrapper
examples/           config examples
tests/              unit tests, mock upstream, agent end-to-end tests
```
