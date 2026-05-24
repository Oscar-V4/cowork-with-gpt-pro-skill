# Prompt Packet

Every consult is a fresh Temporary Chat. The packet must be self-contained. For delegated work, frame GPT Pro as a bounded subagent with a deliverable, not a casual chat partner.

Default to a prompt that gives GPT Pro room to think. GPT Pro's value is often in reframing the problem, rejecting Codex's assumptions, or inventing a cleaner artifact shape. Use exact output schemas only when comparison, review, or parsing matters.

## Standard Packet

```text
You are GPT Pro acting as a bounded senior engineering subagent for Codex.
This is a fresh Temporary Chat. You have no useful memory from prior chats.
Use only the context below unless I explicitly ask for web research.

Goal:
<one paragraph>

Question:
<the exact decision, risk, bug, or review request>

Mode:
<advisor | subagent | implementer | verifier | research>

Guidance level:
<minimal | balanced | strict>

Deliverable:
<the artifact GPT Pro should produce>

Success criteria:
<what makes the artifact useful to Codex>

Local evidence:
- <repo facts, commands, test output, logs, failed hypotheses>

Relevant files:
<file-scoped snippets with absolute or repo-relative paths>

Constraints:
- Codex will implement and verify locally.
- Do not ask me to paste the full repo.
- Do not include placeholders, ellipses, or "rest unchanged" in code.
- If your answer may be truncated, write INCOMPLETE at the top.
- Do not rubber-stamp Codex's framing; reframe or reject assumptions if that is the stronger answer.

For balanced guidance, cover these topics but adjust structure if a stronger answer needs it:
1. Mission restatement
2. Deliverable
3. Key assumptions
4. Patch/design/test details
5. Local verification Codex must run
6. Blockers or missing context
7. Confidence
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
Compare the viable designs below under these constraints.
Recommend one default, name the rejected alternatives, and explain what future evidence would reverse the decision.
```

## Code Output Rules

- Prefer patch plans, diffs, or file-scoped snippets over full files.
- Ask for unified diffs only when the local patch shape is already clear.
- For generated code, require no placeholders, no elided blocks, and no unexplained new dependencies.
- If the answer is long, ask GPT Pro to split by section instead of dumping a full implementation.
- Avoid over-constraining creative or architectural tasks. Provide the mission, evidence, constraints, and success criteria, then let GPT Pro choose the reasoning path.

## Subagent Packet

```text
You are GPT Pro acting as a delegated subagent. Your job is to produce the requested artifact, not to manage Codex's whole task.

Authority:
- You may reason, design, rank hypotheses, and propose patches/tests.
- You may not claim to have run local commands or inspected files outside this packet.
- Codex will apply and verify locally.

Mission:
<bounded work lane>

Deliverable:
<exact artifact>

Guidance:
Use your own structure if it improves the artifact. Do not preserve Codex's plan merely because it is in the prompt.

Stop condition:
If the packet lacks a required fact, state the smallest missing fact and provide the best partial artifact.
```
