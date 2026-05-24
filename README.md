# COWORK WITH GPT PRO

Use ChatGPT GPT Pro through a fresh Temporary Chat as a bounded web subagent for high-stakes Codex work.

This skill is for situations where GPT Pro's slower, higher-intelligence reasoning can materially improve the outcome: architecture, migrations, difficult debugging, security/privacy review, patch synthesis, broad test strategy, or final adversarial verification. Codex remains the orchestrator: it prepares a narrow prompt packet, sends only safe context, captures GPT Pro's artifact, applies judgment locally, and verifies before claiming completion.

## Quick Install

Paste this into Codex, Claude Code, Antigravity, or another agent that can inspect GitHub repos:

```text
Install the COWORK WITH GPT PRO agent skill from this GitHub repo:
https://github.com/Oscar-V4/cowork-with-gpt-pro-skill

Detect the agent environment you are running in.
- For Codex, install skills/cowork-with-gpt-pro into ~/.codex/skills/cowork-with-gpt-pro.
- For Claude Code, install skills/cowork-with-gpt-pro into ~/.claude/skills/cowork-with-gpt-pro.
- For another agent, check whether it supports SKILL.md-style skill folders and install to the closest user skill directory.
- If a dedicated installer is available, use it. Otherwise clone this repo and copy skills/cowork-with-gpt-pro into the user skill directory.

After installation, read skills/cowork-with-gpt-pro/SKILL.md and explain when to invoke $cowork-with-gpt-pro, including the Temporary Chat, safety, and verification rules.
```

Direct Codex install:

```bash
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo Oscar-V4/cowork-with-gpt-pro-skill \
  --path skills/cowork-with-gpt-pro
```

Or clone and install locally:

```bash
git clone https://github.com/Oscar-V4/cowork-with-gpt-pro-skill.git
cd cowork-with-gpt-pro-skill
./install.sh --target codex
```

Restart the agent app after installation so it discovers the skill.

## What It Does

- Opens a fresh ChatGPT Temporary Chat for every consult.
- Prefers the Codex Chrome plugin, then falls back through already-authenticated browser control surfaces.
- Verifies Temporary Chat and GPT Pro before context is sent.
- Builds compact prompt packets with mission, evidence, constraints, deliverable, success criteria, and stop condition.
- Supports advisor, subagent, implementer, verifier, and research modes.
- Allows opt-in parallel GPT Pro lanes for independent work streams.
- Records submitted/running/result artifacts for later integration.

## Safety Boundaries

Do not send secrets, credentials, tokens, cookies, `.env` files, private keys, unrelated personal data, or whole repositories. Do not use internal ChatGPT APIs, cookie scraping, CAPTCHA bypass, fake OpenAI-compatible gateways, rate-limit circumvention, or account sharing.

GPT Pro output is never treated as ground truth. Codex must integrate it with local evidence, apply or reject recommendations explicitly, and verify with tests or source-backed checks.

## Layout

```text
cowork-with-gpt-pro-skill/
├── README.md
├── install.sh
├── LICENSE
└── skills/
    └── cowork-with-gpt-pro/
        ├── SKILL.md
        ├── agents/
        ├── references/
        └── scripts/
```

## Primary Skill File

The skill entrypoint is `skills/cowork-with-gpt-pro/SKILL.md`. The references under `skills/cowork-with-gpt-pro/references/` contain the provider ladder, prompt packet contract, safety guardrails, timeout policy, trigger policy, and Oracle/Agentify lessons.
