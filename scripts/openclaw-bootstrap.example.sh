#!/usr/bin/env bash
set -euo pipefail

# Example bootstrap for a three-agent OpenClaw setup.
# Review IDs, channels, models, and tokens before running.

openclaw agents add her --workspace /Users/chaihao/LLM/Her
openclaw agents add him --workspace /Users/chaihao/LLM/Him
openclaw agents add magpie --workspace /Users/chaihao/LLM/Magpie

# Optional identities from workspace files.
# openclaw agents set-identity --agent her --workspace /Users/chaihao/LLM/Her --from-identity
# openclaw agents set-identity --agent him --workspace /Users/chaihao/LLM/Him --from-identity
# openclaw agents set-identity --agent magpie --workspace /Users/chaihao/LLM/Magpie --from-identity

# Example bindings.
# openclaw agents bind --agent her --bind telegram:her
# openclaw agents bind --agent him --bind telegram:him
# openclaw agents bind --agent magpie --bind telegram:magpie

# Example recurring Magpie wake-up.
# openclaw cron add \
#   --name "Magpie daily check" \
#   --cron "0 9 * * *" \
#   --tz "America/Los_Angeles" \
#   --session isolated \
#   --message "Run magpie-watch and prepare the next scene." \
#   --agent magpie
