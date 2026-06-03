---
name: cowork-with-gpt-pro
description: "Use when Codex should collaborate with ChatGPT GPT Pro through the web as a high-intelligence subagent, advisor, verifier, critic, researcher, or creative engineering partner for architecture, debugging, migration, security, implementation planning, review, strategy, and hard synthesis work. Emphasize procedural care: choose an appropriate ChatGPT session mode, verify GPT Pro visibly, and send only scoped context. Prefer the Codex Chrome plugin and never use internal ChatGPT APIs, cookie scraping, CAPTCHA bypass, fake gateways, or secret-bearing context."
---

# COWORK WITH GPT PRO

Use GPT Pro through the ChatGPT web UI as a high-intelligence collaborator. GPT Pro can be an advisor, critic, verifier, researcher, creative engineering partner, or one of several parallel subagent voices. Codex remains responsible for local execution, verification, and final acceptance.

## Decision Gate

Use this skill when GPT Pro's extra reasoning, independent judgment, or creative reframing is worth the latency and account-side limits.

## Operating Notes

- Choose the session mode deliberately. Use a fresh Temporary Chat for one-off answers, isolated review, and privacy-sensitive consults. Use a dedicated persistent ChatGPT chat when the task benefits from ongoing cowork memory, iterative critique, or multiple follow-ups in one lane.
- Do not mix unrelated tasks in a persistent cowork chat. Start a new dedicated chat when the task, repo, or lane changes materially.
- Default provider is the Codex Chrome plugin because it can use the user's authenticated Chrome session with the least harness. If it is unavailable, use the browser-control ladder in `references/provider-chrome.md`: Codex in-app Browser only when already signed in to ChatGPT Pro, then standalone Playwright only as a last-resort headed/manual-login fallback. Every provider must verify the selected session mode and GPT Pro before sending context.
- Do not send secrets, credentials, tokens, cookies, private browsing history, unrelated personal data, or entire repositories.

## Session And Effort

- `temporary`: fresh Temporary Chat. Best for one-off advisor answers, isolated verifier/review lanes, sensitive context minimization, or parallel throwaway lanes.
- `persistent`: ordinary ChatGPT chat dedicated to this task/lane. Best for real cowork: iterative architecture, evolving design critique, long debugging conversations, and follow-up-heavy work.
- `standard Pro`: use for normal cowork turns, faster critique, patch planning, and iterative discussion.
- `extended Pro`: use for hard architecture, deep debugging, broad synthesis, adversarial review, or when the extra latency is worth it. Expect slower responses and long finalizing periods.

Select the visible Pro effort in the web UI when available and record the observed label, for example `GPT Pro` or `Pro extended mode`. Do not silently downgrade to a non-Pro model.

## Modes

- `advisor`: asks GPT Pro for decision support, tradeoffs, or critique.
- `subagent`: gives GPT Pro an independent work lane; can be combined with Codex native subagents when the work benefits from multiple independent expert perspectives.
- `implementer`: asks GPT Pro to synthesize a patch plan or unified diff from supplied files. Codex still applies and tests the patch locally.
- `verifier`: asks GPT Pro to challenge a proposed solution, test plan, or completion claim.
- `research`: uses GPT Pro or Deep Research for source-heavy synthesis.

For `subagent`, `implementer`, and `verifier`, read `references/subagent-protocol.md`.

## Workflow

1. Pick `temporary` or `persistent`, then pick standard Pro or extended Pro.
2. Build a compact packet with `scripts/build-prompt-packet.py --run-dir <run-dir>` or the template in `references/prompt-packet.md`. Use `minimal` for open-ended advisor, architecture, strategy, research, and creative synthesis; `balanced` for concrete implementation/debug/test planning; and `strict` only for verifier, review, or machine-ingestible output.
3. Scrub the packet using `references/safety.md`.
4. Use the browser-control ladder. For `temporary`, open `https://chatgpt.com/?temporary-chat=true`; for `persistent`, open or reuse the dedicated ordinary ChatGPT cowork chat for this lane.
5. Select GPT Pro and the intended effort if available. If Pro or the effort label is unavailable or ambiguous, record `gpt-pro-unavailable` or `model-ambiguous`.
6. Record `submitted`/`running` with `scripts/record-run-result.py`, paste the packet, submit, and wait with long-run discipline from `references/capture-and-timeout.md`. If the packet is uploaded or becomes a pasted-text attachment, put the generated `submit.md` text in the composer before sending so GPT Pro treats the attachment as instructions.
7. Capture the final assistant answer, local transcript metadata, and any visible incomplete/error state into `response.md`. Do not capture hidden reasoning text.
8. Close/finalize the ChatGPT tab unless login, CAPTCHA, or user handoff is required.

If the fit is doubtful or the workflow starts getting heavy, consult `references/oracle-lessons.md` or `references/oracle-agentify-port-map.md`. Do not load those references as a default step.

## Creative Parallel Use

GPT Pro can participate creatively in parallel subagent work. It does not need to be limited to the single "hardest" lane when the task benefits from independent expert voices: one GPT Pro tab might attack the architecture, another might act as a verifier, while local Codex subagents inspect files, draft tests, or map implementation surfaces.

Use parallel GPT Pro lanes when the work is genuinely independent: competing designs, architecture vs adversarial review, separate root-cause hypotheses, or distinct product/technical perspectives. Keep each lane procedurally clean with its own session, run directory, and `tabKey`/`lane-id`. Avoid splitting one linear conversation across tabs; use a persistent cowork chat for continuity instead.

Parallel prompts should not force consensus. Ask each lane to think independently, including disagreement with Codex or sibling lanes when warranted.

## References

- `references/openai-facts.md` - current official OpenAI facts to re-check when model/tool behavior matters.
- `references/web-ui-behavior.md` - web UI traits, tool limits, code-output risks, and local smoke observations.
- `references/provider-chrome.md` - Chrome provider, session modes, and Pro effort selection.
- `references/capture-and-timeout.md` - long response, recheck, capture, and transcript policy.
- `references/prompt-packet.md` - advisor prompt contracts and output format.
- `references/subagent-protocol.md` - delegated worker protocol and integration rules.
- `references/oracle-lessons.md` - optional fallback/zoom-out reference when this workflow feels mismatched or too heavy.
- `references/oracle-agentify-port-map.md` - optional Oracle/Agentify mechanism map for deeper maintenance work.
- `references/safety.md` - data, terms, and failure-mode guardrails.
