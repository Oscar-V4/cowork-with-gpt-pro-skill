# ChatGPT Web UI Behavior

Use these as operational assumptions, not API contracts. Re-check official OpenAI help when model/tool availability matters.

## GPT Pro traits relevant to subagents

- Slow responses are expected. Long-running delegated work needs a local run record and timeout/recheck discipline.
- Prefer the newest visible Pro reasoning option. In the current user-observed UI, select `GPT-5.6 Sol Pro` when visible; otherwise use the visible GPT-5.5 extended Pro option (`GPT-5.5 Pro Extended`, `Extended Pro`, or its UI-equivalent label).
- Web UI model labels, effort labels, and picker structure can change. Treat every label as UI-observed and drift-prone; verify it visibly and record the exact text instead of depending on hidden endpoints or old documentation.
- Never silently downgrade to a faster/default/non-Pro model when the intended Pro option is missing or ambiguous.
- GPT-5.5 Thinking/Pro can show a short preamble before reasoning. Capture final visible output, not hidden reasoning details.
- Persistent lane chats are the default for iterative cowork and should be retained by URL/chat identity. Temporary Chat does not provide durable history and is reserved for explicit isolation/privacy or true one-off work. Local artifacts remain necessary for audit.

## Tool behavior

- Do not assume every ChatGPT tool is available in GPT Pro. Official docs currently state Apps, Memory, Canvas, and image generation are not available with Pro.
- Deep Research can help with source-heavy research; it can take longer and may produce a report flow instead of a normal chat answer.
- File uploads preserve source-of-truth PDFs, diagrams, notebooks, and interface files that a prose summary can distort. Upload caps, file caps, and account storage caps still apply; select a curated evidence packet and verify current official limits when they matter.
- Connected apps or private sources should not be used unless the user explicitly scoped them.

## Code output failure modes

- Long code can be truncated or split awkwardly.
- Full-file rewrites invite hallucinated unchanged sections.
- Diffs may not apply if GPT Pro lacks exact local context.
- GPT Pro may propose commands or tests it cannot run.

Mitigations:

- Ask for patch plans first unless a diff is truly needed.
- For code, require unified diff or file-scoped snippets.
- Require no placeholders, no ellipses, and no "rest unchanged".
- Require `INCOMPLETE` at the top if the answer may be truncated.
- Require `UNREADABLE_OR_MISSING` artifact ids when GPT Pro cannot access an expected attachment.
- Codex must apply and verify locally.

## Browser smoke observations

Local smoke on 2026-05-25 in this Codex App session:

- Chrome itself was running, the Codex Chrome Extension was installed/enabled in the selected profile, and the native host manifest looked correct.
- `agent.browsers.list()` exposed only `Codex In-app Browser` (`iab`), not the Chrome extension backend.
- `agent.browsers.get("extension")` returned `Browser is not available: extension`.
- The in-app Browser could reach `https://chatgpt.com/?temporary-chat=true`, but it landed on the ChatGPT login page.

Conclusion: in this session the live GPT Pro subagent cannot run until the Chrome extension backend is exposed or the browser provider has an authenticated ChatGPT session. The skill should still build prompt packets and record provider failure rather than silently downgrading.

Later smoke on 2026-05-25 in the same workspace:

- `agent.browsers.list()` exposed both `Chrome` (`extension`) and `Codex In-app Browser` (`iab`).
- Chrome opened `https://chatgpt.com/?temporary-chat=true` in the user's signed-in profile.
- The page showed `임시 채팅`, the account label showed `Pro`, and the composer model button showed `Pro`.
- A 65k character subagent packet was accepted by ChatGPT as a pasted-text attachment and submitted; the UI showed `Pro 생각 중`.
- The first response treated the pasted-text attachment as a document and asked for a task instead of executing the packet. Mitigation: for large packets, attach/upload `prompt.md` but keep a short active instruction (`submit.md`) in the composer.

Conclusion: the extension provider can be transiently unavailable. The harness should retry once, then either run live through Chrome or record a precise provider failure.

Additional live smoke on 2026-05-25:

- A 21.9k character `minimal` guidance packet again became a pasted-text attachment.
- Sending only the attachment left the composer unsent; adding `submit.md` produced a valid user message and GPT Pro started work.
- GPT Pro successfully treated the attachment as the active brief and returned a design review instead of asking what to do with the file.
- The run spent multiple minutes in `답변 마무리 중` before the final copy button appeared, reinforcing the need for long-run recheck rather than short web timeouts.

Conclusion: `submit.md` is not optional for large pasted packets, and `minimal` guidance works for preserving GPT Pro's independent review style while still yielding actionable recommendations.
