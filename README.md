---
title: Office Assistant
emoji: 🏢
colorFrom: blue
colorTo: indigo
sdk: docker
pinned: false
---
# AI Office Assistant Env

A fully-featured RL environment natively integrating the `openenv` standard, purpose-built for the Meta OpenEnv Hackathon.

## Tasks Nested in the Environment
1. **Email Triage**: Efficiently categories workplace and personal emails.
2. **Calendar Scheduling**: Scans open time-slots finding precise 30-minute blocks resolving constraints.
3. **Data Cleanup**: Parsers messy JSON blobs outputting neatly structured formats.

## 🚀 Agentic Workflow & Observability
This environment is built on Antigravity principles, treating the office as a transparent state machine.
- **Traceability**: Every action (e.g., book_calendar) is logged in the info dictionary.
- **Granular Rewards**: Uses a dense reward structure (+0.1 progress) to solve the "sparse reward" problem common in complex office simulations.

## Quick-Start Evaluator

```bash
pip install -r requirements.txt
pip install git+https://github.com/meta-internal/openenv.git

# Set huggingface token if needed, fallback openai api key will be used otherwise
export HF_TOKEN="your-token"
python baseline.py
```

## Grading / Validation Checks

```bash
openenv validate env.py
```
