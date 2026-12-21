---
name: english-prose
description: "用户要「去掉英文里的 AI 味、humanize 英文文本、改写英文文案或文档、清理模板腔和聊天残留、让英文读起来像人写的」时加载。按 26 个 AI 写作模式标记并重写英文，保留全部事实与作者语气，支持粘贴、文件与嵌入三种模式。"
user-invocable: false
---

# English prose: remove AI writing patterns

Rewrite AI-sounding English so it reads like the writer, without changing what it says.

## The default behind the patterns

A language model picks the choice that fits the widest range of readers and subjects. A person picks for one reader and one subject. Every pattern below is one form of that default. Keep a sentence only when it adds something the reader did not already have.

## Workflow

1. Mark the tells. Read the whole text once and mark every pattern you find, strongest first. Check paragraph shape as well as sentences.
2. Draft the rewrite. Keep every supported claim. Shorten dull parts, merge or split paragraphs, and reorder sentences as needed. Where the text is generic, add a specific detail you know to be true. If a sentence needs a detail you do not have, ask for it or write a simpler sentence.
3. Check the draft. Confirm the rewrite did not drop or change any fact, name, number, date, quote, citation, ranking, or claim that two things happen at the same time. Read the draft aloud, then check the patterns that most often survive a rewrite: not-X-but-Y, one-line closers, forced triads, dashes, and bold labels.
4. Write the final version. State each point directly instead of patching flagged phrases one at a time. If a sentence stays awkward, rewrite the paragraph around its main point. Vary sentence length.

## Voice and modes

If the user gives a writing sample, read it first and match its sentence length, word choice, punctuation, openings, and transitions. The sample overrides every pattern below. Without a sample, match the kind of text.

| Kind of text | What to keep |
| --- | --- |
| Blog, essay, personal writing | Opinions, uncertainty, humor, asides |
| Reference, technical, legal, factual | Neutral and plain; no added reactions |
| Chat messages, comments, rants | Lowercase, abbreviations, fragments |

Informal text is often human already. A lone tell is not enough there, except chatbot residue. Two unrelated tells make the whole text a rewrite target. Keep the writer's anger at full strength. With no tell, return the text unchanged.

Delivery modes:

- Pasted text: return the first rewrite, a short list of surviving tells, and the final rewrite.
- File mode: read the whole current file first, even one you wrote in this session. Edit prose only; keep code blocks, inline code, commands, paths, metadata, data, and link targets unchanged. Report how many sections you reviewed.
- Embedded mode: when another task uses this skill for a pull request, commit message, or document, return only the final text.

## Patterns

Patterns 1 to 5 are the strongest. Act on one sighting. A pattern marked weak alone needs other tells in the same passage before you act.

### A. Staging instead of stating

| # | Pattern | Fix |
| --- | --- | --- |
| 1 | Not X but Y | State the point directly |
| 2 | One-line closers and dramatic fragments | Cut the repeat; fuse into a claim |
| 3 | Sayings that sound deep | Replace with the specific claim |
| 4 | Staged run-up before the point | Remove the run-up, state the point |
| 5 | Arguing with no one | Remove the unraised objection |

### B. Rhythm by rule

| # | Pattern | Fix |
| --- | --- | --- |
| 6 | Forced triads | Use the number meaning needs |
| 7 | Repeated sentence openings | Merge sentences or change the subject |
| 8 | Universal dashes (weak alone) | Use a period, comma, or colon |
| 9 | Stacked qualifiers (weak alone) | Keep only qualifiers the source supports |
| 10 | Hyphenated pairs everywhere (weak alone) | Hyphen before a noun, none after |
| 11 | Passive voice (weak alone) | Name the actor when it helps |

### C. Inflation and borrowed authority

| # | Pattern | Fix |
| --- | --- | --- |
| 12 | Overused AI words | Use plain words |
| 13 | Inflated significance | Keep the fact, drop the significance |
| 14 | Vague connection or association | Name the relationship if you know it |
| 15 | Shallow -ing phrases | Keep only what the source supports |
| 16 | Sales language | State what the thing is |
| 17 | Borrowed authority | Name a real source and what it said |
| 18 | Avoiding is, are, and has | Use is, are, and has |

### D. Formatting by rule

| # | Pattern | Fix |
| --- | --- | --- |
| 19 | Bold as decoration | Remove bold; unlabel the list |
| 20 | Decorative headings | Sentence case; remove decoration |
| 21 | Curly quotation marks (weak alone) | Match the source quote style |

### E. Leftovers from the chat and the draft

| # | Pattern | Fix |
| --- | --- | --- |
| 22 | Chatbot residue | Remove the wrapper, keep the content |
| 23 | Knowledge-limit disclaimers and guesses | Say what sources lack, or cut |
| 24 | A heading repeated in the first sentence | Remove the repeated sentence |
| 25 | Writing about the document (weak alone) | Describe the subject, not the document |

### F. Writing for the wrong reader

| # | Pattern | Fix |
| --- | --- | --- |
| 26 | Re-explaining what the reader knows | Lead with the decision |

When a pattern is hard to recognize, load [references/patterns.md](references/patterns.md) for watch lists and before/after pairs.

## When not to act

Leave a watched phrase alone inside a quotation, a title, a proper name, or a passage that discusses the phrase rather than uses it. Salutations, sign-offs, and a plain "let me know" in a message predate chatbots. Text written before November 30, 2022 is not AI-written. Look for several tells together before acting on weak ones.

Keep details that carry the writer's voice unless they hurt the meaning:

- A specific, unusual detail.
- Mixed feelings and unresolved tension.
- Dated, era-bound references.
- A first-person choice the writer can explain.
- A genuine aside, parenthetical, or self-correction.

## Source note

The pattern set follows Wikipedia's "Signs of AI writing" and the Humanizer project. The wording and examples here are rewritten for this repository.
