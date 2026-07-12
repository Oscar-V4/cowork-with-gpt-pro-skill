# COWORK WITH GPT PRO

Use a visible Pro reasoning model in the ChatGPT web UI as a slow, asynchronous
theorist, critic, counterexample inventor, verifier, or research partner. Codex
or Claude Code remains responsible for local files, commands, implementation,
tests, and final acceptance.

The skill defaults to a persistent chat per research lane. For complex or
evaluator-sensitive work it uses a two-stage workflow:

1. capture an independent prior without exposing the incumbent conclusion;
2. attach a curated, auditable source pack and request a source-grounded delta
   revision in the same chat.

The source pack should contain the applicable official problem statement,
rules and evaluation criteria, schemas and organizer interfaces, representative
non-sensitive examples, verified measurements, falsification history, current
candidates, and explicit uncertainty. It must not contain secrets, whole-repo
noise, or answer-bearing hidden/holdout artifacts.

## Install for Codex

Use Codex's bundled skill installer:

```bash
python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo Oscar-V4/cowork-with-gpt-pro-skill \
  --path skills/cowork-with-gpt-pro \
  --dest "${CODEX_HOME:-$HOME/.codex}/skills"
```

The installer refuses to overwrite an existing installation. To update safely,
install into a temporary destination, compare it with the current skill, and
replace only after preserving any local changes.

## Install for Claude Code

Run the same installer from a Codex installation, but target Claude Code's user
skill directory:

```bash
python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo Oscar-V4/cowork-with-gpt-pro-skill \
  --path skills/cowork-with-gpt-pro \
  --dest "$HOME/.claude/skills"
```

Alternatively, clone this repository and use the included installer:

```bash
git clone https://github.com/Oscar-V4/cowork-with-gpt-pro-skill.git
cd cowork-with-gpt-pro-skill
./install.sh --target codex   # or: ./install.sh --target claude
```

Restart the relevant agent app after installation so it discovers the skill.

## Operating boundaries

- Use only the normal ChatGPT web UI and visible model controls.
- Prefer a persistent ordinary chat; use Temporary Chat only for explicit
  isolation/privacy or a true one-off.
- Verify the intended Pro model/effort immediately before submission.
- Do not send credentials, cookies, `.env` files, private data, restricted
  contest material, whole repositories, or hidden evaluation answers.
- Treat every GPT Pro response as a hypothesis. Verify it locally before use.
- Preserve chat URLs, packet/attachment hashes, checkpoints, failures, and
  integration evidence for later follow-ups.

The entry point is
[`skills/cowork-with-gpt-pro/SKILL.md`](skills/cowork-with-gpt-pro/SKILL.md).
Its references define evidence-packet selection, browser control, safety,
capture/recheck behavior, and persistent-lane protocols.
