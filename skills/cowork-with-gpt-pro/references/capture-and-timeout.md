# Asynchronous Capture And Recheck

Treat long GPT Pro latency as normal. Do not block useful local work while a theorist lane is thinking.

## Lifecycle

1. Build, scrub, hash, and store the packet plus attachment manifest before browser submission.
2. Record the dedicated chat URL, lane id, checkpoint id, epistemic phase (`prior`, `evidence`, `delta`, or `verification`), visible model, and visible effort.
3. Record `submitted`, then `running` when the UI visibly starts work.
4. Record `awaiting-recheck`, leave the persistent chat intact, and continue local Codex work.
5. Recheck periodically at natural work boundaries. Do not continuously poll or hold a blocking wait.
6. If the answer is still running, preserve state and recheck later. A browser timeout is not evidence of model failure.
7. Record every planned attachment as `uploaded`, then `visible`, `readable`, `unreadable`, `rejected`, or `omitted` when browser evidence supports that state. Never infer readability merely from upload completion.
8. Capture the final visible assistant turn, record `captured`, integrate or reject claims locally, then record `integrated`.
9. For a follow-up, reuse the same conversation URL and send a delta checkpoint. Record `follow-up-submitted` and `follow-up-running` with the new phase and manifest hash.

Use roughly 20 minutes as an ordinary recheck horizon and 40–60+ minutes for hard extended/Pro work, but prefer visible state over a fixed deadline. Re-open the same persistent conversation after apparent timeouts.

## Durable artifacts

Keep one run directory per lane/checkpoint:

```text
.omx/cowork-with-gpt-pro/runs/<lane>/<checkpoint>/
  prompt.md
  submit.md
  manifest.json
  attachments.json
  session.json
  response.md
  meta.json
  events.jsonl
  integration.md
```

Record at minimum:

- lane and checkpoint ids
- conversation URL or stable chat identity
- exact UI-observed model and effort labels
- session mode and verification state
- packet hash and artifact hashes supplied
- epistemic phase, source hierarchy, attachment-manifest hash, and per-attachment upload/readability state
- timestamps and lifecycle states
- capture method and incomplete/error state
- accepted, rejected, and locally verified claims

Persistent web history helps conversation continuity but does not replace local audit artifacts.

## Status taxonomy

- `packet-built`, `submitted`, `running`, `awaiting-recheck`
- `follow-up-submitted`, `follow-up-running`, `checkpointed`
- `captured`, `integrated`, `stopped`
- `needs-login`, `needs-captcha`, `account-restricted`
- `provider-unavailable`, `provider-failed`, `logged-out`
- `temporary-chat-unverified`, `gpt-pro-unavailable`, `model-ambiguous`
- `packet-not-submitted`, `tab-busy`
- `timeout-waiting-for-prompt`, `timeout-waiting-for-response`
- `incomplete`, `response-incomplete`, `response-error`, `error`

Use `scripts/record-run-result.py` for state changes. Preserve late answers instead of starting a duplicate chat.

## Capture rules

- Capture only visible final output and visible status/error text; never hidden reasoning.
- Prefer the visible copy-turn action when it preserves Markdown.
- If the stop control disappears while text still changes, wait for a short stable period.
- After a timeout, recheck the same conversation once before recording timeout; keep it available for later asynchronous rechecks when work is still visibly running.
- If output is truncated, mark it incomplete and ask a targeted continuation in the same chat. Do not request a full repeat.

Large pasted packets may become attachments. Keep the generated `submit.md` instruction in the composer so GPT Pro treats the attachment as the active brief. If GPT Pro instead asks what to do with the file, record `incomplete` and use a single targeted correction.

For multiple evidence files, compare the visible file chips with `attachments.json` before sending. If a Tier 0 upload is missing or fails, do not submit a degraded packet silently. A response that omits an expected core artifact should be challenged once with its stable artifact id; if the file is unreadable, provide a verified companion extraction and record the state.

## Persistent chat retention

Do not close a persistent lane after capture. Retain its URL/chat identity for evidence-driven follow-ups. Close or discard only when the user requests it, the lane is definitively retired, privacy requires removal, or it was explicitly a throwaway Temporary Chat.

## Integration record

In `integration.md`, record:

- delegated mission and checkpoint
- prior/evidence/delta phase and the manifest hashes used
- accepted proposals and local proof
- rejected proposals and falsification
- edits/tests Codex performed
- remaining uncertainty and next follow-up
