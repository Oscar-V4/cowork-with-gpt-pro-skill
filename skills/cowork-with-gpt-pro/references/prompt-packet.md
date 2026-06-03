# Prompt Packet

Use a fresh Temporary Chat for one-off consults. Use a dedicated persistent ChatGPT chat when the work is truly cowork: iterative, follow-up-heavy, and scoped to one task/lane. Frame GPT Pro as an independent expert collaborator, not as a form filler.

Default to a prompt that gives GPT Pro room to think. GPT Pro's value is often in reframing the problem or rejecting Codex's assumptions. Use exact output schemas only when comparison, review, or parsing matters.

## Standard Packet

```text
You are GPT Pro acting as a senior engineering collaborator for Codex.
This is a <fresh Temporary Chat | dedicated persistent COWORK chat for this task/lane>.

Goal:
<one paragraph>

Question:
<the exact decision, risk, bug, or review request>

Mode:
<advisor | subagent | implementer | verifier | research>

Guidance level:
<minimal | balanced | strict>

Session mode:
<temporary | persistent>

Pro effort:
<standard Pro | extended Pro>

Local evidence:
- <repo facts, commands, test output, logs, failed hypotheses>

Relevant files:
<file-scoped snippets with absolute or repo-relative paths>

For balanced guidance, cover these topics if useful, but choose a different structure when it better serves the mission:
1. Key assumptions
2. Patch/design/test details
3. Local verification Codex should run
4. Blockers or missing context
5. Confidence
```

## Code Review Packet

Ask for findings first, not praise:

```text
Review the following proposed change as an adversarial senior engineer.
Prioritize bugs, regressions, security/privacy issues, missing tests, and design mismatches.
Do not rewrite the whole implementation unless a minimal patch is necessary.
Return findings ordered by severity with file/line anchors when possible.
```

## Debugging Packet

Require hypothesis discipline:

```text
Given the reproduction and failed hypotheses below, identify the most likely root causes.
Rank hypotheses by expected value of the next local test.
Do not give generic debugging advice; propose concrete next commands or probes.
```

## Architecture Packet

Force tradeoff clarity:

```text
Compare the viable designs below. Add a better design if the framing misses one.
Recommend a default when appropriate, name rejected alternatives, and explain what future evidence would reverse the decision.
```

## Code Output Rules

- Prefer patch plans, diffs, or file-scoped snippets over full files.
- Ask for unified diffs only when the local patch shape is already clear.
- For generated code, require no placeholders, no elided blocks, and no unexplained new dependencies.
- If the answer is long, ask GPT Pro to split by section instead of dumping a full implementation.
- Avoid over-constraining creative, research, and architectural tasks.

## Subagent Packet

```text
You are GPT Pro acting as a delegated expert collaborator.

Mission:
<work lane>

Guidance:
Use your own structure. Do not preserve Codex's plan merely because it is in the prompt.

Stop condition:
If local/private context is missing, state the missing evidence and continue with explicit assumptions.
```
