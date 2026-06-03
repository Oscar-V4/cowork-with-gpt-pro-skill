# Capture And Timeout

GPT Pro can be slow. Treat latency as normal, not failure.

## Timing profile

- Default wait budget: 20 minutes.
- Heavy/high-stakes budget: 40 to 60 minutes.
- Poll or inspect visible completion state periodically, not continuously.
- Send user-facing progress updates roughly every few minutes for long waits.

## Oracle-inspired lifecycle

Borrow these ideas from Oracle browser mode:

- Prompt assembly before opening ChatGPT.
- Inline text up to a practical paste budget, then uploads.
- Long browser timeout with recheck after apparent timeout.
- Reattach/revisit the same tab if the UI still has a running answer.
- Local session artifacts are the durable record for both Temporary and persistent cowork chats.
- Copy the final visible assistant turn as Markdown when the UI provides a copy control.

Do not borrow Oracle's unsafe or heavier mechanisms for this skill:

- No cookie copying or inline cookie payloads.
- No probing internal ChatGPT backend APIs.
- No browser profile lifecycle management unless the user explicitly installs Oracle.
- No unbounded parallel ChatGPT tab farm. Parallel runs are acceptable when the lanes are independent, intentionally scoped, and captured as separate run artifacts.

## Capture policy

Persist a local run directory under the current workspace when possible:

```text
.omx/cowork-with-gpt-pro/runs/YYYYMMDD-HHMMSSZ/
  prompt.md
  submit.md
  manifest.json
  session.json
  response.md
  meta.json
  events.jsonl
  integration.md
```

For parallel GPT Pro lanes, create sibling run directories under a shared group directory or give each run a shared `laneGroup` plus distinct `laneId`/`tabKey`. Capture each lane independently, then write a synthesis in the parent task notes or a separate integration artifact.

`meta.json` should include:

- timestamp
- provider
- URL used
- model label seen or requested
- session mode and verification status
- Temporary Chat verification status when applicable
- wait duration
- capture method
- incomplete/error state if any
- integration status: accepted, partially accepted, rejected, needs follow-up, or provider-failed

Use `scripts/build-prompt-packet.py --run-dir <dir>` to create the run, then `scripts/record-run-result.py` to move it through status changes. `submit.md` is the short active instruction to place in the composer when `prompt.md` is attached/uploaded or converted into a pasted-text attachment.

## Status taxonomy

Use distinct statuses so failures are actionable:

- `packet-built`: prompt exists, not submitted yet.
- `submitted`: prompt was sent to ChatGPT.
- `running`: GPT Pro is visibly thinking or responding.
- `captured`: final visible answer was saved.
- `integrated`: Codex accepted/rejected recommendations and recorded local verification.
- `needs-login`: provider reached sign-in/account selection.
- `needs-captcha`: provider reached verification/CAPTCHA.
- `provider-unavailable`: selected browser-control backend is unavailable.
- `logged-out`: provider is not authenticated to ChatGPT.
- `temporary-chat-unverified`: Temporary Chat could not be visibly verified.
- `gpt-pro-unavailable`: GPT Pro is not selectable or account/model access is missing.
- `model-ambiguous`: the visible model state is unclear, so context was not sent.
- `account-restricted`: account-side restriction or capacity block appeared.
- `packet-not-submitted`: packet was prepared but not safely sent.
- `tab-busy`: another query owns the selected tab/lane.
- `timeout-waiting-for-prompt`: ChatGPT never became ready for input.
- `timeout-waiting-for-response`: GPT Pro did not finish in the wait budget.
- `provider-failed`: browser/model/session provider was unavailable.
- `incomplete`: response appears truncated or interrupted.
- `response-incomplete`: final output appears truncated after capture.
- `response-error`: ChatGPT returned a visible answer-generation error.
- `stopped`: run was intentionally stopped.
- `error`: unexpected failure.

Never capture hidden reasoning text. Capture only the visible final response and visible status/error messages.

## Incomplete answers

If the response appears truncated:

- Mark the transcript incomplete.
- Use one follow-up only if the missing content is necessary.
- Ask GPT Pro to continue from a specific section, not to repeat everything.

## Prompt echo and pasted attachments

Large ChatGPT web pastes may become a pasted-text attachment instead of visible composer text. This is acceptable only if the composer also contains a short active instruction telling GPT Pro to treat the attachment as the prompt. The packet builder writes this instruction to `submit.md`.

When reading the final response:

- Ignore assistant-like text that is only the prompt preview or attachment label.
- Prefer the visible copy-turn action when available because it preserves Markdown better than raw page text.
- If the stop button disappears but text is still changing, wait for a short stable period before capture.
- If timeout fires, re-open or recheck the same tab once before marking `timeout-waiting-for-response`.

If GPT Pro replies with a generic "what should I do with this file?" message, mark the run `incomplete`, use the single allowed follow-up only if valuable, and update the skill/harness so future large packets include `submit.md` before send.

## Subagent integration

For subagent runs, `integration.md` should record:

- delegated mission
- accepted recommendations
- rejected recommendations with reason
- local edits made by Codex
- verification run by Codex
- residual risks
