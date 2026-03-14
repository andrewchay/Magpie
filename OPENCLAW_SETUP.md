# OpenClaw Setup

## Recommendation

Do not package Her, Him, and Magpie into one giant agent.

Use:

- one OpenClaw Gateway
- three agent IDs
- three separate workspaces
- Magpie as observer/orchestrator

## Why

- Her and Him need separate memories and separate session histories
- Magpie should be able to observe without polluting their identities
- OpenClaw already supports multi-agent routing, isolated workspaces, webhooks, and cron

## Minimal layout

- `her` -> `/Users/chaihao/LLM/Her`
- `him` -> `/Users/chaihao/LLM/Him`
- `magpie` -> `/Users/chaihao/LLM/Magpie`

## Local trigger commands

```bash
python3 cli.py magpie-meetcute
python3 cli.py magpie-exchange
python3 cli.py magpie-next-plan
python3 cli.py magpie-next-scene
python3 cli.py magpie-first-chapter
```

## OpenClaw trigger model

Use webhooks or cron to trigger Magpie, then let Magpie call Her/Him or route JSON signals to them.

Suggested pattern:

1. External event or cron wakes `magpie`
2. `magpie` decides whether to trigger a scene
3. `magpie` emits a JSON signal or local command
4. `her` / `him` receive and update state
5. `magpie` writes timeline/chapter material

## Files in this repo

- `openclaw/three-agents.sample.json5`: sample config
- `scripts/openclaw-bootstrap.example.sh`: CLI bootstrap example
- `scripts/local-meetcute.sh`: one-command local first encounter
- `scripts/local-exchange.sh`: one-command local follow-up exchange
