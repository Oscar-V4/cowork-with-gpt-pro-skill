# Oracle And Agentify Port Map

This skill borrows mechanisms, not dependencies. Oracle and Agentify solve adjacent problems with heavier surfaces; COWORK WITH GPT PRO should stay Chrome-extension-first and session-mode aware.

## Oracle Decomposition

Port these concepts:

- Prompt assembly before browser work. Build a self-contained packet, redact it, hash it, and store it before opening ChatGPT.
- Inline/upload split. Inline selected text evidence when its semantic unit remains intact; upload original source files when format or completeness matters. Expect large pasted packets to become ChatGPT pasted-text attachments and record that as `captureMethod` or a note.
- Long-run lifecycle. Use 20 minutes as the normal browser wait budget and 40-60 minutes for hard Pro runs.
- Recheck after timeout. A timeout is not automatically failure; inspect the tab once more and capture any late final answer.
- Prompt echo defense. If the latest assistant-like text matches the prompt or pasted attachment preview, keep waiting or use the copy button for the final assistant turn.
- Local artifacts for every web run. Temporary Chat is not durable history, and persistent cowork chats are not enough for Codex-side audit; `prompt.md`, `response.md`, `meta.json`, `events.jsonl`, and `integration.md` are the record.
- Concurrency control. Keep parallel GPT Pro tabs intentional: each lane should be genuinely independent and have separate run artifacts and lane ids. Avoid fixed quotas as the main decision rule; use task shape, independence, account-side limits, and capture quality.

Avoid these Oracle mechanisms here:

- Cookie copy/sync, inline cookie payloads, Keychain/DPAPI cookie handling, or Chrome profile ownership.
- Internal ChatGPT backend probes.
- Standalone Chrome lifecycle management when the Codex Chrome plugin is available.
- Automatic archive/delete workflows. Persistent cowork sessions are kept by default for follow-up; releasing a tab is acceptable only after its conversation URL/chat identity is recorded and reopenable.

## Agentify Decomposition

Port these concepts:

- Query shape: `model`, `tabKey`, `bundleName`, `promptPrefix`, `attachments`, `contextPaths`, context budgets, and `timeoutMs`.
- Stable tab/subagent key. Store a `tabKey` in run metadata so a live run is traceable without relying on stale tab ids.
- Context summary. Record file counts, included/skipped counts, warning counts, packet chars, and budget limits.
- Active query state. Track `packet-built`, `submitted`, `running`, `captured`, `integrated`, and failure states in `meta.json` plus append-only `events.jsonl`.
- Error taxonomy. Preserve distinct statuses for `needs-login`, `needs-captcha`, `tab-busy`, `timeout-waiting-for-prompt`, `timeout-waiting-for-response`, `provider-failed`, `incomplete`, `stopped`, and `error`.

Avoid these Agentify mechanisms here:

- Electron app dependency, local HTTP server, bearer-token service, and separate browser session store.
- CAPTCHA automation or login automation.
- Broad multi-provider orchestration as a daemon or app. Keep only a lightweight browser-control ladder: Chrome extension, authenticated in-app Browser, then headed Playwright/manual-login fallback. Oracle and Agentify remain manual alternate workflows, not automatic fallbacks.
- Default automatic folder crawling. Context paths must stay explicit.

## Ported In This Skill

- `scripts/build-prompt-packet.py --run-dir` creates `prompt.md` and `meta.json`.
- `scripts/build-prompt-packet.py --run-dir` also creates `submit.md`, a short active instruction for cases where `prompt.md` is uploaded or converted to a pasted-text attachment.
- `scripts/build-prompt-packet.py --phase prior|evidence|delta|verification` records the epistemic funnel without changing legacy calls, which default to `single-pass`.
- `scripts/build-prompt-packet.py --attachment-manifest` accepts role/tier/authority/purpose metadata, adds artifact/media/SHA-256 records, declares the source hierarchy, and writes `attachments.json`.
- `scripts/build-prompt-packet.py --official-source` marks binding problem/rule/schema/interface artifacts as Tier 0; `--require-tier0` can block an incomplete evidence packet.
- Opaque PDFs/images/notebooks are marked for manual review, notebooks selected through context paths are uploaded rather than inlined as raw JSON, and attachment count/byte preflight warnings are recorded.
- `scripts/build-prompt-packet.py` accepts explicit `--context-path` and `--attachment` inputs with Agentify-inspired context limits, ignore directories, binary detection, omitted-reason reporting, and attachment metadata.
- `scripts/build-prompt-packet.py` accepts `--guidance-level minimal|balanced|strict`, so GPT Pro can keep more creative freedom when exact schemas are unnecessary.
- `scripts/build-prompt-packet.py` records optional `lane-id`, `lane-title`, `lane-group`, sibling lane summaries, and planned parallel lane count.
- `scripts/build-prompt-packet.py --run-dir` writes `manifest.json` and `session.json` alongside `meta.json`.
- `scripts/build-prompt-packet.py` records provider, model label, session mode, Temporary Chat requirement when applicable, packet hash, context summary, `tabKey`, and `bundleName`.
- `scripts/record-run-result.py` updates run state, writes `response.md` and `integration.md`, and appends `events.jsonl`.
- `scripts/record-run-result.py --phase` preserves phase history, while repeatable `--attachment-status ID_OR_PATH=STATUS` records upload, visibility, readability, rejection, and supersession without changing the immutable content-manifest hash.
- References now use the Oracle/Agentify status taxonomy and long-run capture rules.

## Still Manual By Design

- Browser DOM capture is handled by the Codex Chrome plugin, not a new bundled Playwright/Agentify/Oracle dependency.
- Codex still selects, applies, and verifies local changes. GPT Pro never becomes a privileged executor.
