---
name: neon-review
description: Get an on-demand second opinion from Gemini 4 Neon in the browser. Use when the user asks Neon to review a plan, spec, or code diff, or brings back a Neon review to verify.
---

# Neon review

## Prepare the review

Use the plan, spec, or diff the user names, including a draft in the current conversation. If exactly one draft is in scope, use it. Ask which target to review when several are plausible. For a diff, identify its base and candidate or say that it includes working-tree changes.

Make a paste-ready prompt with the target, the user's review question, the goal and constraints, and the material Neon needs to assess it. Include relevant excerpts from decisions, requirements, or tests with their sources. Use the requested scope and omit credentials, personal data, and unrelated files. Describe any omissions that limit the review.

- **Plan or spec.** Ask for missing requirements, contradictions with settled decisions, risky assumptions, failure cases, and acceptance criteria that cannot be verified. For a sliced plan, check whether dependencies and the first end-to-end slice hold up.
- **Diff.** Ask for concrete regressions against the intent, the input or sequence that triggers each one, and gaps in tests that could let it ship. Anchor claims to the changed code and relevant caller behavior supplied in the prompt.

Ask for the most consequential findings first. Each finding should cite a section, file, or quoted passage, describe the consequence, and propose the smallest change or check. Ask Neon to flag questions that need more evidence. A review with no findings should say so and name any material review limits.

## Hand off to Gemini

Give the user the prompt in chat, or in a local temporary Markdown file linked from chat if it is too long. Ask them to open a fresh chat in [Gemini](https://gemini.google.com/app) or [Google AI Studio](https://aistudio.google.com/prompts/new_chat), select **Gemini 4 Neon**, paste the prompt, and bring the response back. If Neon is unavailable on their account or the app falls back to another model, report the review as pending or attribute it to the model actually used.

## Verify the findings

If the user brings back a review, start here. Check each finding against the original target and, when it applies, the current repository. Report the supported findings in severity order with citations and the proposed fix or acceptance check. Call out material findings that are unsupported, duplicates, or need more evidence. If the target has changed since the review, say which version the evidence supports. Leave edits to a separate request.
