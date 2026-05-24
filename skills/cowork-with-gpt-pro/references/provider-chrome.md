# Browser-Control Ladder

A fallback changes only the browser-control backend. It must not change the required model, fresh Temporary Chat requirement, safety policy, prompt packet, or capture policy. Use the lightest authenticated browser provider that can verify both Temporary Chat and GPT Pro before any task context is sent.

## Browser-control order

1. Codex Chrome plugin, using the user's signed-in Chrome and visible web UI.
2. Codex in-app Browser/browser-use, only if it is already signed in to ChatGPT Pro or the user explicitly completes login as a handoff.
3. Standalone Playwright, only as a last-resort headed/manual-login fallback when Chrome and in-app Browser are unavailable or unsuitable.

## Manual alternate workflows

Oracle browser mode and Agentify Desktop are not automatic fallbacks for this skill. Use them only when the user has explicitly installed, selected, and accepted that workflow.

Do not downgrade the ChatGPT model. A provider fallback is allowed; a silent GPT Pro to non-Pro model fallback is not.

## Provider smoke

Before a live GPT Pro run, check available browser backends. In Codex App sessions the Chrome extension may be installed in Chrome but not exposed as an `extension` backend to the current agent. Retry the browser runtime once.

If `extension` is unavailable:

- Try `iab` only far enough to verify whether ChatGPT is already signed in and whether GPT Pro plus Temporary Chat are visible.
- If `iab` reaches login/account selection/CAPTCHA, record `needs-login` or `needs-captcha` and keep the tab only as a handoff if useful.
- If both plugin providers fail and Playwright is available, use Playwright headed mode only when the task is worth the heavier manual-login flow. Record the provider as `playwright-headed`.
- Do not send task context before both `temporary-chat-verified` and `gpt-pro-verified` are true.

## Start

- Open a new tab to `https://chatgpt.com/?temporary-chat=true`.
- Verify that the UI says Temporary Chat or shows the Temporary state. If the URL did not enable it, use the visible Temporary control.
- Select GPT Pro explicitly when available.
- If model selection is ambiguous or Pro is not selectable, stop and record `gpt-pro-unavailable` or `model-ambiguous`. Do not silently use Thinking, Instant, default ChatGPT, or another model.

## Submission

- Paste the full prompt packet in one submit when practical.
- Prefer inline snippets for small context.
- If ChatGPT turns a large paste into a pasted-text attachment, wait until the attachment is ready, then put the generated `submit.md` active instruction into the composer before sending.
- Use file upload only when the packet is too large or the file type is important.
- If uploading files, use the Chrome plugin file chooser flow with absolute paths.

## Failure handling

- If the Chrome extension backend is unavailable, fall forward through the browser-control ladder instead of stopping after packet creation.
- Do not use AppleScript, cookie export/import, profile copying, internal ChatGPT endpoints, or fake OpenAI-compatible gateways as fallbacks.
- If only the in-app Browser is available and it reaches the ChatGPT login page, record `needs-login`. A logged-out browser is not a usable autonomous GPT Pro subagent until the user completes login.
- If Playwright is used, prefer a visible headed session and treat login/CAPTCHA as handoff; do not automate credential entry.
- If login, account selection, CAPTCHA, or an account-side restriction appears, record `needs-login`, `needs-captcha`, or `account-restricted`, keep the tab as a handoff if useful, and stop the consult.
- If Temporary Chat cannot be verified, record `temporary-chat-unverified` and stop before sending sensitive or private context.

## Playwright fallback

Standalone Playwright increases moving parts and usually lacks the user's Chrome session. Use it only when:

- Chrome extension control is unavailable after one retry.
- The in-app Browser is unavailable or cannot reach an authenticated Pro session.
- The task is important enough to justify manual login or a visible browser handoff.
- `command -v npx` succeeds for the local Playwright wrapper.

Playwright fallback must still create a fresh Temporary Chat, verify GPT Pro visibly, and save the same run artifacts.

## Tab cleanup

- Close/finalize the consult tab after prompt, response, and transcript metadata are captured.
- Keep the tab only for user handoff: login, CAPTCHA, account restriction, or unfinished user-visible workflow.
