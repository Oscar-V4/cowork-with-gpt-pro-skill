# OpenAI Facts To Re-check

Re-check official OpenAI sources whenever the exact model, plan, tool, or limit matters. The dated facts below were verified on 2026-05-25 and may now be stale. They must not override a freshly verified visible model picker.

Current workflow selection is intentionally UI-observed rather than asserted as an API fact: prefer `GPT-5.6 Sol Pro` when visibly available, otherwise the visible GPT-5.5 extended Pro option. Record the exact label and stop on ambiguity; do not infer availability from this reference.

## GPT Pro in ChatGPT

- GPT-5.5 Pro is described as the research-grade GPT-5.5 option in ChatGPT.
- GPT-5.5 Pro is available only to Pro, Business, Enterprise, and Edu plans.
- Apps, Memory, Canvas, and image generation are not available with Pro.
- Pro tier users get additional Light and Heavy thinking-time choices for GPT-5.5 Thinking. Do not infer undocumented GPT Pro context or thinking-time behavior from the Thinking section.
- Business and Pro plans provide unlimited GPT-5 access subject to abuse guardrails and Terms of Use.
- The official context-window table covers GPT-5.5 Instant and GPT-5.5 Thinking; do not invent a GPT Pro context-window value unless the live official page says one.

Source: https://help.openai.com/en/articles/11909943-gpt

## Temporary Chat

- Temporary Chat does not access or create memories for personalization.
- Temporary Chats do not appear in history and are not used to improve OpenAI models.
- Safety/security retention may keep a copy for up to 30 days.
- Custom instructions may still apply if enabled.

Source: https://help.openai.com/en/articles/8914046-temporary-chat-faq/

## File Uploads

- File uploads are available to ChatGPT Plus, Pro, and Enterprise users on the web.
- Users can upload up to 80 files every 3 hours, subject to peak-hour reductions.
- Account/org storage caps apply. Failed uploads may count toward upload-rate caps.
- Use uploads when original form, source completeness, or binary/visual structure matters, or when inline text exceeds a practical paste budget. Keep the selected bundle curated and verify current account limits.

Source: https://help.openai.com/en/articles/8555545-file-uploads-faq

## Deep Research

- Use Deep Research for multi-step source aggregation and synthesis, not quick facts.
- Default Deep Research sources can include public web and uploaded files.
- Deep Research may ask clarifying questions and propose a research plan before starting.
- Outputs include citations/source links and can be downloaded.
- If time is critical, prefer standard search or chat.

Source: https://help.openai.com/en/articles/10500283-deep-research

## Terms And Accuracy

- Do not share account credentials or make the account available to others.
- Do not automatically or programmatically extract data or Output in prohibited ways; never run bulk or at-scale extraction.
- Do not circumvent rate limits, restrictions, protective measures, or safety mitigations.
- Output may be inaccurate; evaluate and verify before relying on it.

Source: https://openai.com/policies/terms-of-use/
