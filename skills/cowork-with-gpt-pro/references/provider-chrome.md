# Browser-Control Ladder

A fallback changes only the browser-control backend. It must not change the required model, selected session mode, safety policy, prompt packet, or capture policy. Use the lightest authenticated browser provider that can verify the selected session mode and GPT Pro before any task context is sent.

Chrome-first is a hard routing rule for this skill. Start with `chrome:control-chrome` and its Codex Chrome Extension backend. Do not start with Computer Use, Browser/browser-use, standalone Playwright, AppleScript, shell scripting, or any unrelated browser automation surface just because those tools are visible. References to Playwright while using Chrome mean `tab.playwright` from the Chrome skill after browser-client setup, not a standalone Playwright browser.

## Session modes

- `persistent` (default): ongoing cowork lanes that benefit from continuity. Open or reuse a dedicated ordinary ChatGPT chat for the same task/lane. Verify its chat identity and record its conversation URL before sending context.
- `temporary` (exception): explicit isolation/privacy, sensitive minimization, or a true one-off with no expected follow-up. Open `https://chatgpt.com/?temporary-chat=true` and verify Temporary Chat is visibly active.

Never mix unrelated tasks, repositories, or lanes in one persistent cowork chat. If the session or chat identity is ambiguous, stop before sending context rather than silently switching modes.

## Browser-control order

1. Codex Chrome plugin via `chrome:control-chrome`, using the user's signed-in Chrome and visible web UI.
2. Computer Use, only after the Chrome skill's connection workflow fails or is unsuitable. Use it as a visual-control fallback over the user's visible browser session, with the same browser safety confirmations and no credential/CAPTCHA automation.
3. Codex in-app Browser/browser-use, only after Chrome and Computer Use are unavailable or unsuitable, and only if it is already signed in to ChatGPT Pro or the user explicitly completes login as a handoff.
4. Standalone headed Playwright, only as a last-resort manual-login fallback when Chrome, Computer Use, and in-app Browser are unavailable or unsuitable.

## Manual alternate workflows

Oracle browser mode and Agentify Desktop are not automatic fallbacks for this skill. Use them only when the user has explicitly installed, selected, and accepted that workflow.

Do not downgrade the ChatGPT model. A provider fallback is allowed; a silent GPT Pro to non-Pro model fallback is not.

## Provider smoke

Before a live GPT Pro run, use the Chrome skill's bootstrap and connection checks first. In Codex App sessions the Chrome extension may be installed in Chrome but not exposed as an `extension` backend to the current agent. Retry the browser runtime once and follow the Chrome skill's troubleshooting flow before considering another provider.

If `extension` is unavailable:

- Try Computer Use next when available, using the visible browser UI only far enough to verify whether ChatGPT is already signed in and whether GPT Pro plus the selected session mode are visible.
- Try `iab` only after Computer Use is unavailable or unsuitable, and only far enough to verify whether ChatGPT is already signed in and whether GPT Pro plus the selected session mode are visible.
- If `iab` reaches login/account selection/CAPTCHA, record `needs-login` or `needs-captcha` and keep the tab only as a handoff if useful.
- If Chrome, Computer Use, and `iab` fail and Playwright is available, use Playwright headed mode only when the task is worth the heavier manual-login flow. Record the provider as `playwright-headed`.
- Do not send task context before session-mode verification and `gpt-pro-verified` are true.

## Start

- For `temporary`, open a new tab to `https://chatgpt.com/?temporary-chat=true` and verify Temporary Chat is active. If the URL did not enable it, use the visible Temporary control.
- For `persistent`, open or claim the dedicated ordinary ChatGPT chat for this cowork lane. Verify it is the intended lane and not Temporary Chat.
- Inspect the visible picker immediately before sending. Prefer `GPT-5.6 Sol Pro` when visible; otherwise select the visible GPT-5.5 extended Pro option (`GPT-5.5 Pro Extended`, `Extended Pro`, or its current UI-equivalent label).
- Treat those names as UI-observed, drift-prone labels. Record the exact visible model and effort text; do not infer a model from old documentation or a stale chat title.
- If the intended Pro option is unavailable or ambiguous, stop and record `gpt-pro-unavailable` or `model-ambiguous`. Do not silently use Thinking, Instant, default ChatGPT, or another model.

## Submission

- Paste the full prompt packet in one submit when practical.
- Prefer inline snippets for small context.
- If ChatGPT turns a large paste into a pasted-text attachment, wait until the attachment is ready, then put the generated `submit.md` active instruction into the composer before sending.
- Use file upload for source-of-truth artifacts whose original form matters, including official PDFs, diagrams, schemas, organizer baselines, verified evidence tables, and sanitized notebook exports. Do not flatten them into an unverified summary solely to avoid an upload.
- If uploading files, use the Chrome plugin file chooser flow with absolute paths.
- Compare visible upload chips with `attachments.json`, wait for every selected file to finish, and record `uploaded`/`visible`. Missing Tier 0 files are a pre-submit stop condition.
- Keep `submit.md` as the active composer text and identify the attachment-manifest hash. Ask GPT Pro to report `UNREADABLE_OR_MISSING` artifacts rather than guessing.

## Failure handling

- If the Chrome extension backend is unavailable after the Chrome skill's required retry/check workflow, fall forward through the browser-control ladder instead of stopping after packet creation.
- Do not use AppleScript, cookie export/import, profile copying, internal ChatGPT endpoints, or fake OpenAI-compatible gateways as fallbacks.
- If Computer Use is used, prefer visible UI checks and ordinary pointer/keyboard actions. Do not inspect browser internals, automate credentials, solve CAPTCHA, bypass interstitials, or transmit sensitive data without the same action-time confirmations required by browser safety policy.
- If only the in-app Browser is available and it reaches the ChatGPT login page, record `needs-login`. A logged-out browser is not a usable autonomous GPT Pro subagent until the user completes login.
- If Playwright is used, prefer a visible headed session and treat login/CAPTCHA as handoff; do not automate credential entry.
- If login, account selection, CAPTCHA, or an account-side restriction appears, record `needs-login`, `needs-captcha`, or `account-restricted`, keep the tab as a handoff if useful, and stop the consult.
- If the selected session mode cannot be verified, record `temporary-chat-unverified` for temporary mode or `model-ambiguous`/`provider-failed` for persistent mode, then stop before sending private context.

## Playwright fallback

Standalone Playwright increases moving parts and usually lacks the user's Chrome session. Use it only when:

- Chrome extension control is unavailable after the Chrome skill's required retry/check workflow.
- Computer Use is unavailable or unsuitable.
- The in-app Browser is unavailable or cannot reach an authenticated Pro session.
- The task is important enough to justify manual login or a visible browser handoff.
- `command -v npx` succeeds for the local Playwright wrapper.

Playwright fallback must still verify the selected session mode, verify GPT Pro visibly, and save the same run artifacts.

## Tab cleanup

- Keep persistent lane chats available after capture and retain their conversation URLs for follow-ups. The tab itself may be released if the URL/chat identity is safely recorded and the same conversation can be reopened.
- Close/discard only throwaway Temporary Chats, definitively retired lanes, or chats the user asks to remove. Keep login/CAPTCHA/account restrictions as user handoffs.
