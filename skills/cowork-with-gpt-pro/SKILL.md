---
name: cowork-with-gpt-pro
description: "Use when Codex should delegate bounded high-stakes work to ChatGPT GPT Pro through the web as a slow high-intelligence subagent, advisor, verifier, or critic for engineering, architecture, debugging, migration, security, implementation planning, or review work. Always use a fresh Temporary Chat, prefer the Codex Chrome plugin, and never use internal ChatGPT APIs, cookie scraping, CAPTCHA bypass, fake gateways, or secret-bearing context."
---

# COWORK WITH GPT PRO

Use GPT Pro through the ChatGPT web UI as a bounded subagent. GPT Pro may own a delegated reasoning, design, review, or patch-synthesis lane, but Codex remains the orchestrator that prepares context, applies changes locally, verifies results, and decides what to accept.

## Decision Gate

Use this skill only when GPT Pro's extra reasoning or independent work product is worth the latency and account-side limits:

- Architecture, migrations, large refactors, or cross-module design tradeoffs.
- Debugging after local reproduction and at least two failed hypotheses.
- Security, privacy, data-loss, auth, billing, or irreversible-risk review.
- Final adversarial review before risky implementation or commit.
- Test strategy for broad or subtle behavior changes.
- Ambiguous product/requirements decisions where a second expert view changes the plan.
- Bounded subagent work where GPT Pro can produce a valuable independent artifact: patch plan, unified diff, design critique, root-cause ranking, migration sequence, risk register, or verification matrix.

Do not use it for routine edits, formatting, simple bug fixes, grep-able facts, ordinary docs lookup, local test execution, or broad web research that should use normal research tools instead. Read `references/trigger-policy.md` when unsure.

## Hard Rules

- Open a new Temporary Chat for every consult. Do not reuse ChatGPT conversations, Projects, or memory.
- Default provider is the Codex Chrome plugin because it can use the user's authenticated Chrome session with the least harness. If it is unavailable, use the browser-control ladder in `references/provider-chrome.md`: Codex in-app Browser only when already signed in to ChatGPT Pro, then standalone Playwright only as a last-resort headed/manual-login fallback. Every provider must verify Temporary Chat and GPT Pro before sending context.
- Do not send secrets, credentials, tokens, cookies, private browsing history, unrelated personal data, or entire repositories.
- Max one automatic consult per task phase. One follow-up is allowed only for an incomplete answer or a specific blocking clarification.
- Parallel GPT Pro tabs are opt-in. Use them only for independent lanes, normally 2 and at most 3 with explicit user direction or unusually strong decomposition; assign lane ids and capture each run separately.
- Do not over-script GPT Pro. Default to balanced guidance that gives a mission, evidence, constraints, and deliverable while leaving GPT Pro freedom to reframe, reject assumptions, and choose a stronger structure.
- Treat GPT Pro output as a delegated artifact, not ground truth. Verify locally before applying any code or claim.

## Modes

- `advisor`: asks GPT Pro for decision support, tradeoffs, or critique.
- `subagent`: assigns GPT Pro a bounded work lane with a concrete deliverable.
- `implementer`: asks GPT Pro to synthesize a patch plan or unified diff from supplied files. Codex still applies and tests the patch locally.
- `verifier`: asks GPT Pro to challenge a proposed solution, test plan, or completion claim.
- `research`: uses GPT Pro or Deep Research only when source-heavy public research is part of the task.

For `subagent`, `implementer`, and `verifier`, read `references/subagent-protocol.md`.

## Workflow

1. Define the delegated lane: what artifact should GPT Pro produce, and what Codex will do after receiving it.
2. Run a zoom-out checkpoint: check whether Oracle, Agentify, official docs, or a direct local workflow already solves this more cleanly. See `references/oracle-lessons.md`.
3. Build a compact packet with `scripts/build-prompt-packet.py --run-dir <run-dir>` or the template in `references/prompt-packet.md`. Use `--guidance-level balanced` by default, `minimal` for strategy/creative synthesis, and `strict` only for verifier, review, or machine-ingestible output.
4. Scrub the packet using `references/safety.md`.
5. Use the browser-control ladder to open `https://chatgpt.com/?temporary-chat=true`; verify the UI is actually in Temporary Chat. If not, use the visible Temporary control.
6. Select GPT Pro if available. If Pro is unavailable or ambiguous, record `gpt-pro-unavailable` or `model-ambiguous` and do not substitute another model unless the user explicitly accepts a different mission.
7. Record `submitted`/`running` with `scripts/record-run-result.py`, paste the packet, submit, and wait with long-run discipline from `references/capture-and-timeout.md`. If the packet is uploaded or becomes a pasted-text attachment, put the generated `submit.md` text in the composer before sending so GPT Pro treats the attachment as instructions.
8. Capture the final assistant answer, local transcript metadata, and any visible incomplete/error state into `response.md`. Do not capture hidden reasoning text.
9. Integrate the artifact into Codex's work: accept, reject, or modify recommendations with local evidence, then write `integration.md`.
10. Close/finalize the ChatGPT tab unless login, CAPTCHA, or user handoff is required.

## Parallel Lanes

Use parallel GPT Pro lanes only when the work naturally decomposes, for example architecture vs verifier, two competing designs, or independent root-cause hypotheses. Each lane needs its own Temporary Chat, run directory, `tabKey`/`lane-id`, mission, and integration decision. Do not split one linear conversation across tabs.

## References

- `references/openai-facts.md` - current official OpenAI facts to re-check when model/tool behavior matters.
- `references/web-ui-behavior.md` - web UI traits, tool limits, code-output risks, and local smoke observations.
- `references/provider-chrome.md` - Chrome provider and Temporary Chat operation.
- `references/capture-and-timeout.md` - long response, recheck, capture, and transcript policy.
- `references/prompt-packet.md` - advisor prompt contracts and output format.
- `references/subagent-protocol.md` - delegated worker protocol and integration rules.
- `references/trigger-policy.md` - automatic invocation thresholds.
- `references/oracle-lessons.md` - mechanisms worth borrowing from Oracle/Agentify and what to avoid.
- `references/oracle-agentify-port-map.md` - decomposed port matrix and current implementation map.
- `references/safety.md` - data, terms, and failure-mode guardrails.
- `references/agents-md-block.md` - global AGENTS.md block for autonomous use.
