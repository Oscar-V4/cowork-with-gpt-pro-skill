---
name: cowork-with-gpt-pro
description: "Use when Codex should collaborate through the ChatGPT web UI with a Pro reasoning model as an asynchronous theorist, critic, counterexample inventor, verifier, researcher, or long-horizon engineering partner. For complex, contest, research, or schema-sensitive work, build a role-specific evidence attachment packet from official source material, rules and evaluation criteria, schemas and organizer interfaces, representative non-sensitive examples, verified measurements, falsification history, current candidates, and explicit uncertainty; do not rely on a thin summary. Prefer persistent task- or lane-dedicated chats, preserve checkpoints across a two-stage prior-to-evidence funnel, visibly verify the newest suitable Pro option, and keep Codex responsible for filesystem access, execution, testing, and final acceptance."
---

# COWORK WITH GPT PRO

Use GPT Pro as a slow, high-intelligence collaborator. Treat it as an asynchronous theorist, critic, or counterexample inventor—not as a repo-aware executor. Codex owns files, commands, code changes, tests, and acceptance.

## Non-negotiable boundaries

- Use the ChatGPT web UI only. Never use internal endpoints, cookie extraction, credential automation, CAPTCHA bypass, or fake gateways.
- Send no secrets, credentials, private browser data, unrelated personal data, whole-repository dumps, solution keys, or answer-bearing shadow/lockbox/hidden-evaluation artifacts. Follow `references/safety.md` before submission.
- For contests or restricted projects, check the official rules for external-model and data-sharing permission before sending any task material. Stop on a prohibition; surface ambiguity rather than assuming permission.
- Never imply that GPT Pro inspected local files or ran commands it was not given.
- Verify every useful proposal locally. GPT Pro advice is evidence or a hypothesis, not completion proof.

## Context sufficiency principle

Do not make “minimum context” a universal rule. Balance two failure risks:

- **Insufficient-context risk:** GPT Pro invents semantics, misses a rule, optimizes the wrong evaluator, or critiques a candidate without its interface and evidence.
- **Overload risk:** irrelevant files bury the question, duplicate sources create contradictions, or sensitive/holdout material leaks.

For complex work, default to a curated **evidence attachment packet**, not a prose-only summary. Include the source-of-truth artifacts needed to reconstruct the problem faithfully and label their authority, purpose, hash, and delivery status. Keep `--guidance-level minimal` about answer-shape freedom only; it never means “withhold necessary evidence.” Read `references/evidence-attachment-packet.md` before selecting files for a complex consult.

## Session and model gate

- Default to one **persistent ordinary ChatGPT chat per task or research lane**. Reuse its conversation URL and lane identity for follow-ups.
- Use Temporary Chat only when the user explicitly requests isolation/privacy, the context requires it, or the work is a true one-off with no expected follow-up.
- Never mix unrelated repositories, tasks, or lanes in one chat. Retain persistent chats and use checkpointed deltas.
- Immediately before submission, inspect the visible model/effort controls. Prefer `GPT-5.6 Sol Pro`, then the visibly equivalent GPT-5.5 extended Pro option. Record the exact visible labels.
- If neither intended Pro option can be verified, stop with `gpt-pro-unavailable` or `model-ambiguous`; never silently downgrade.

## Chrome-first control

Load and follow `chrome:control-chrome` first, then use its Codex Chrome Extension backend. Only after its required retry/check path fails may a fallback begin. Follow `references/provider-chrome.md`; provider fallback must not change the model gate, session mode, safety rules, packet, or capture policy.

## Two-stage epistemic funnel

Use both stages in the **same persistent chat** unless the official-source-first gate applies.

### Stage 1 — independent prior

1. Give the lane a distinct epistemic role such as `theorist`, `adversarial-critic`, `counterexample-inventor`, or `alternate-formalizer`.
2. Send a compact but sufficient orientation, omit Codex's preferred answer when possible, and ask for independent hypotheses, assumptions, and discriminating tests.
3. Build with `scripts/build-prompt-packet.py --phase prior --run-dir <dir> --session-mode persistent`. Capture and hash the response before adding Codex's incumbent conclusion.

Stage 1 is not always source-light. Attach the official problem pack immediately when exact wording, formulas, diagrams, constraints, evaluation semantics, organizer interfaces, or safety/compliance rules are necessary to form a valid prior; when the task cannot be described without lossy paraphrase; or when a wrong initial frame would contaminate the lane. Preserve independence by withholding incumbent hypotheses, not by withholding the problem definition.

### Stage 2 — source-grounded revision

1. Build a role-specific packet from source-of-truth files. Normally include the official problem statement, rules/evaluation criteria, schema, organizer baseline/interface, representative non-sensitive examples, verified measurements, falsification ledger, current candidate, and explicit uncertainty when each is relevant.
2. Create an attachment sidecar and build with `--phase evidence --attachment-manifest <json>`. Add `--require-tier0` for contest, specification, protocol, or evaluator-sensitive work. Record a source hierarchy and SHA-256 for every delivered artifact. Inspect the generated `attachments.json` and omissions before browser work.
3. Add the packet and files to the **same chat**. Verify visible filenames/upload completion, keep `submit.md` as the active instruction, and ask GPT Pro for a **delta revision**: what changed, survived, was rejected, and remains uncertain after reading the sources.
4. If an attachment is unreadable, do not let GPT Pro guess. Record it, provide a verified companion extraction or smaller source slice, and repeat the evidence phase.

After Stage 2, send only checkpointed deltas: new measurements, changed hashes, falsified claims, candidate changes, and the next exact question. Do not repeat unchanged files merely to create volume. Follow the templates in `references/prompt-packet.md`.

## Auditable run workflow

1. Create a separate run directory for each lane/checkpoint. Build and scrub the packet before opening ChatGPT.
2. Review `manifest.json`, `attachments.json`, warnings, redactions, omitted sources, and the packet hash. Resolve missing Tier 0 sources before submission.
3. Open or reuse the dedicated chat, verify chat identity plus visible Pro model/effort, then record `submitted` and `running` with `scripts/record-run-result.py --phase <phase>`.
4. For slow work, record `awaiting-recheck`, leave the chat intact, and continue useful local work. Recheck without continuous polling.
5. Capture only the final visible answer. Record the conversation URL, observed model/effort, checkpoint, phase, attachment readability, state, and response. Never capture hidden reasoning.
6. Translate proposals into local hypotheses, tests, or patches. Record accepted and rejected claims with evidence in `integration.md`; Codex performs all local verification.
7. Follow up in the same chat with new evidence and advance the checkpoint id while the lane remains useful.

For lifecycle details, read `references/capture-and-timeout.md`. For delegated roles and independent parallel lanes, read `references/subagent-protocol.md`.

## Context checkpoint

```text
Lane / chat identity / checkpoint / phase:
Observed model and effort:
Goal and exact deliverable:
Source hierarchy and attachment-manifest hash:
Immutable facts and artifact hashes:
Current hypothesis or candidate:
New evidence and falsifications:
Open uncertainty:
What GPT Pro must revise or falsify:
What Codex will verify locally:
```

Preserve failed hypotheses so GPT Pro does not rediscover them. Distinguish official facts, locally measured facts, interpretations, and guesses. Prefer original source files plus targeted verified companions over unverifiable summaries.

## Parallel use

Use several persistent lanes only when their epistemic jobs differ. Keep separate chat URLs, run directories, checkpoints, manifests, and capture records. Freeze independent priors before exposing sibling conclusions. Avoid tab farms, duplicate prompts, majority voting, and artificial consensus.

## References

- `references/evidence-attachment-packet.md` — required source tiers, role-tailored selection, manifest schema, bundle budgets, and PDF/image/notebook handling.
- `references/prompt-packet.md` — two-stage prompt and delta-revision templates.
- `references/provider-chrome.md` — browser-control ladder, uploads, persistent chat reuse, and model verification.
- `references/capture-and-timeout.md` — asynchronous lifecycle, attachment states, rechecks, artifacts, and statuses.
- `references/subagent-protocol.md` — role design, independent lanes, and integration.
- `references/web-ui-behavior.md` — drift-prone UI assumptions and output failure modes.
- `references/openai-facts.md` — official facts to re-check when exact product behavior matters.
- `references/safety.md` — mandatory context scrubbing and prohibited actions.
- `references/oracle-lessons.md` and `references/oracle-agentify-port-map.md` — optional maintenance references; do not load by default.
