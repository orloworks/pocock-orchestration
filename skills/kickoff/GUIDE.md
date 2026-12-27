# Prompt guide

The standard for any text that starts an agent's work: a person's prompt, an agent's brief to another agent, and the charter for an unattended run. `kickoff` applies it to a one-line ask.

## Terms

- **Prompt**: what a person writes to an agent. A **kickoff prompt** is the first message of a new piece of work.
- **Brief**: what an agent writes when it hands work to another agent.
- **Reason**: what the result is for: the decision, next step or person it serves. The answer the sender expects stays out, so the reader reports what it finds.
- **Done check**: a condition for being finished that passes or fails without opinion: a number, a command and its result, a named file with stated contents.
- **Good**: quality, stated as a further done check or a reference example to match. An adjective such as "thorough" checks nothing.
- **Evidence**: what the reader sends back so the sender can **re-check** the result in about a minute (sources, command output, paths), together with a list of what was not verified.

## The five parts

Every prompt, brief and charter carries up to five parts, in this order. A part with nothing in it is left out.

1. **End state and reason.** Open with the result that should exist when the work is finished, then the reason.
2. **Done check.**
3. **Evidence.**
4. **Known facts.** Only what the sender has checked. A fact the sender is unsure of becomes something for the reader to measure and report.
5. **Limits**, stated as what is allowed, with the one or two mistakes that would cost most to undo.

State the result and leave the method to the reader. An instruction verb marks an action that is required or an order that matters.

## Kickoff prompts

A kickoff prompt is a few plain sentences in the sender's voice. It is prose: headings, bullets and a role line belong to a spec, and tags hold pasted material only. Its words specify; a word that praises or inflates adds no check. Preferences the reader already holds in its standing instructions stay there. Most kickoff prompts fit in under 150 words.

## Ambition

Ambition is a harder done check, chosen by the person. It is a target, so it goes in the done check and stays out of the tone. Build it from one lever, the first whose test fits:

| Lever | Fits when | Harder done check |
|---|---|---|
| **Floor** | the number improves by shrinking: cost, errors, size, steps | `<metric>` goes from `<current>` to zero or 1%; deleting the thing counts |
| **Conditions** | the result is pass or fail | the same pass on the first try, with no human review, or against checks the reader has not seen |
| **Arena** | the ask is silent on scale, time or people | the same result at 100 times the scale, in one day, or by one person |
| **Handicap** | the obvious route leans on a resource | the same result without that resource |
| **Multiplier** | a number should go up | `<metric>` goes from `<current>` to 10 or 100 times it |

- One lever per ask. Stacked levers turn the prompt into a puzzle.
- A current value nobody has measured is written as unmeasured, and measuring it becomes the first step.
- Every limit of the original ask stays.
- Falling short is a result when the reader reports what it reached and what blocks the rest, and the prompt says so.
- The harder version is offered and the person decides. An agent writing a brief passes the person's bar down as it received it.

## Briefs

A brief carries the five parts, and its sender does two things before it goes out.

- **Limits rule.** Set each acceptance criterion beside the brief's limits: the files the reader may change, what is out of scope, the tests that stay as they are. Write one line per criterion on how it can be met inside them. A criterion with no such line goes back to whoever set it before the work starts. The brief also tells the reader: if you can show that a criterion cannot be met inside the limits, finish the others and return the question with the proof.
- **Fact rule.** A revision, path, count, expected value or field name goes in the brief only when the sender copied it from its source in the same turn. Anything else is named as something for the reader to measure and report.

## Unattended runs

A prompt for work that runs for hours with the sender away is the same five parts at full size.

- **A build in a repo that uses Autopilot:** the charter is that prompt. Destination is the end state, Users and jobs the reason, each Success measure a done check, the acceptance verdict the evidence, and Constraints, Out of scope and Autonomy the limits.
- **Any other long run:** write the five parts with two additions. The evidence names the command and its output for each done check. The limits name the actions that wait for the sender (irreversible, public, or spending money), so that everything else proceeds.

## Model notes

Everything above holds for any model. A note is added here only for a failure seen in use or a line on the vendor's current prompting page, and each note is re-checked when the model changes.

### Claude

Checked on 2026-12-27 against Anthropic's [prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) and [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2).

- Tags separate kinds of content. Wrap pasted documents, examples and inputs each in their own tag, so they are read as material and the instructions around them as instructions.
- Fable 5.2 reads an instruction that contains "never" as absolute. Write the rule you mean with its scope ("ask before deleting files"), and name the steps that need no approval.
- Fable 5.2 follows style limits closely, and a hard one, such as a word cap for every sentence, makes its prose choppy. Name the reader and the purpose.
- Ask for decisions, evidence and assumptions. Fable 5.2 can decline a prompt that asks it to write out its reasoning.
- For an unattended run on Fable 5.2:
  - where runs end early, add the "Finishing work" text from the Fable 5.2 page as written;
  - leave token budgets out of the prompt;
  - leave out "You are the owner and long-term maintainer of this codebase" where the user owns the code and wants it changed as little as possible;
  - where the work has tests, add "Tests are there to verify correctness, not to define the solution.";
  - ask for the final report "for an intelligent but low-context reader".
