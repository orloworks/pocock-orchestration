---
name: kickoff
description: Turn a one-line ask into a kickoff prompt with a done check, or audit and rewrite a prompt. Use for /kickoff, "write a prompt", "audit this prompt" or "unreasonable".
disable-model-invocation: true
---

# Kickoff

A kickoff prompt is the first message of a new piece of work. This skill writes one from a one-line ask, or rewrites one the user pastes. It writes the prompt and waits: the work starts on the user's "go".

Read [GUIDE.md](GUIDE.md) first. Its terms and its five parts are the standard for everything below.

## Write

1. **Draft.** Write the prompt at once, in a fenced block ready to copy, from the ask and what this conversation already holds. Leave lookups to the run: a fact nobody has checked goes in as something to measure. When the ask gives no reason, write your best reading of it. The reader is Claude unless the user names another model, so apply the guide's notes for that model.
2. **Assumptions.** Under the block, list each thing you assumed that the ask did not say, one line each.
3. **Questions.** Ask at most three, only where the answer would change the prompt, each with a recommended answer so that "yes" accepts all of them.
4. **Harder target.** When the result can be measured, end with one line that offers a harder done check built from one lever in the guide's Ambition section, and name the lever. An ask judged by taste, such as copy or a logo, gets no offer.

The reply is complete when it holds the prompt, the assumptions, the questions, and the offer where one applies. Then wait for the user.

## The user's reply

- **"go"**: carry out the prompt in this conversation, as if the user had sent it.
- **"harder"**: rewrite the prompt with the offered target and show it again.
- **"yes", or answers**: fold them in and show the prompt again with the assumptions that remain.
- **"grill me"**, before or after a draft: interview in rounds, each question with a recommended answer, until none of the five parts rests on an assumption. Then draft.

An ask that says "unreasonable" skips the offer: draft the harder version straight away and name the lever in one line, so the user can swap it.

## Audit

When the user pastes a prompt to audit, rewrite it to the guide and return the rewrite in a fenced block, followed by at most five lines on what changed and why. Carry over every fact and limit of the original, and mark each fact you cannot tell was checked. The rewrite and those lines are the whole audit.

## Unattended work

- **A build in a repo that uses Autopilot:** the charter is the prompt. On "go", run `/autopilot charter` with the draft as the user's goals.
- **Any other long run:** write the prompt yourself, following the guide's Unattended runs section.
