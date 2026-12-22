# Pattern watch lists and examples

Load this file when a pattern is hard to recognize. Each entry gives the watch list and a before/after pair. Keep every supported claim when rewriting.

## 1. Not X but Y

Watch for: not X but Y; not just, not only, or not merely X, but Y; it is not X, it is Y; X rather than Y; the contrast split across sentences; a clipped negative tail.

Before: The redesign is not a new coat of paint, it is a rethink of checkout.
After: The redesign moves payment, address, and review onto one page.

Before: This does not mean the old API is wrong. It means the new one is easier to cache.
After: The new API is easier to cache.

## 2. One-line closers and dramatic fragments

Watch for: a one-sentence paragraph that restates the paragraph before it; "That is the real win."; "Read that again."; the same closer after several sections; a sentence that explains what an example just showed; a row of fragments; one word in caps; a closing "Overall" that restates a verdict.

Before: The cache cut p95 latency. That is the real win.
After: The cache cut p95 latency.

Before: The change needs no config. No migration. No downtime.
After: The change needs no config or migration, and it ships without downtime.

## 3. Sayings that sound deep

Watch for: the real question is, at its core, in reality, what really matters, fundamentally, the deeper issue, the heart of the matter, X is the Y of Z, X becomes a trap, X is not a tool but a mirror, the language of, the currency of, the architecture of.

Before: At its core, what really matters is trust.
After: Users stay when they can predict what the system will do.

## 4. Staged run-up before the point

Watch for: Let us dive in, let us explore, here is what you need to know, now let us look at, without further ado, quick note, Honestly, Look, Here is the thing, The thing is, Real talk, the hard part is, the new part is, the part that matters.

Before: Let us dive into how the queue works.
After: The queue retries a failed job three times, then moves it to a dead-letter topic.

## 5. Arguing with no one

Watch for: This is not mainly about, I am not saying, To be clear, Do not get me wrong, This is not to say, Some might say, A tempting approach would be, One might be tempted to, An obvious approach would be, You might think, It would be easy to just.

Before: I am not saying the old client is bad, but the new one is easier to test.
After: The new client is easier to test.

## 6. Forced triads

Watch for: three items that sound complete but do not carry three distinct ideas; three parallel examples; three short facts followed by a lesson.

Before: The release brings speed, stability, and scalability.
After: The release cuts startup time and fixes the reconnect bug.

## 7. Repeated sentence openings

Watch for: several sentences in a row that start with the same subject, often she or he.

Before: The worker reads the file. The worker parses the rows. The worker writes the result.
After: The worker reads the file, parses the rows, and writes the result.

## 8. Dashes as the universal connector

Watch for: em dashes, en dashes, spaced dashes, and double hyphens used as dashes. This signal is weak alone because many editors use dashes.

Before: The service, rewritten in Go, handles twice the load.
After: The service was rewritten in Go and handles twice the load.

## 9. Stacked qualifiers

Watch for: to be fair, it is also possible, could potentially, might arguably, in some cases it may, this is an inference. This signal is weak alone.

Before: It could potentially be argued that the change might improve latency.
After: The change may improve latency.

## 10. Hyphenated pairs everywhere

Watch for: high-quality, well-known, well-documented, long-term, real-time, client-facing after the noun they describe. This signal is weak alone.

Before: The API is well-documented and the plan is long-term.
After: The API is well documented and the plan is long term.

## 11. Passive voice and missing subjects

Watch for: actions with no actor, and sentences that drop the subject. This signal is weak alone.

Before: No config file is needed. Results are kept automatically.
After: You do not need a config file. The system keeps results automatically.

## 12. Overused AI words

Watch for: actually, additionally, align with, bolstered, crucial, deep dive, delve, enduring, enhance, garner, gate, highlight, interplay, intricate, key, landscape, meticulous, pivotal, quietly, robust, showcase, tapestry, testament, underscore, valuable, vibrant.

Before: The platform showcases a robust and seamless import workflow.
After: The platform imports a CSV and retries failed rows.

## 13. Inflated significance

Watch for: stands as a testament, a pivotal moment, plays a key role, marking or shaping the, underscores its importance, reflects a broader, enduring legacy, setting the stage for, evolving landscape, indelible mark; stock sections such as Challenges and Legacy or Future Outlook; the future looks bright, exciting times ahead.

Before: The 2019 release marked a pivotal moment in the product's evolution.
After: The 2019 release added offline mode.

## 14. Vague connection or association

Watch for: associated with, in association with, connected to, in connection with, linked to, tied to.

Before: She is associated with the open-source project.
After: She maintains the open-source project.

## 15. Shallow -ing phrases

Watch for: highlighting, underscoring, emphasizing, ensuring, reflecting, symbolizing, contributing to, cultivating, fostering, encompassing, showcasing.

Before: The new theme uses warmer colors, reflecting the brand's focus on calm.
After: The new theme uses warmer colors.

## 16. Sales language

Watch for: rich, profound, exemplifies, commitment to, natural beauty, nestled, in the heart of, groundbreaking, renowned, featuring, diverse array, breathtaking, must-visit, stunning.

Before: Nestled in the heart of the city, the hotel boasts breathtaking views.
After: The hotel is downtown and has rooms facing the river.

## 17. Borrowed authority

Watch for: experts argue, observers have cited, industry reports, some critics, several publications; cited or featured in a list of outlets; active social media presence, over N followers.

Before: Experts agree the library is crucial for performance.
After: The library caches parsed templates.

## 18. Avoiding is, are, and has

Watch for: serves as, stands as, functions as, operates as, marks, represents, boasts, features, offers, maintains.

Before: The tool serves as a linter and features autofix.
After: The tool is a linter and has autofix.

## 19. Bold as decoration

Watch for: bold applied to every item; vertical lists where every item has a bold label and a colon.

Before: The update adds **new fields**, **faster queries**, and **better logs**.
After: The update adds new fields, faster queries, and better logs.

## 20. Decorative headings

Watch for: every main word capitalized in a heading; emojis or arrows in headings and list items; a horizontal rule between every section; a top-level heading that repeats the title; a heading written for effect.

Before: ## Strategic Negotiations And Global Partnerships
After: ## Strategic negotiations and global partnerships

## 21. Curly quotation marks

Watch for: curly quotes where the writer or target format uses straight quotes. This signal is weak alone.

Before: He said “the build is green” but the tests had not run.
After: He said "the build is green" but the tests had not run.

## 22. Chatbot residue

Watch for: I hope this helps, Of course, Certainly, Great question, You are absolutely right, Would you like, Want me to, Should I continue, let me know, here is a.

Before: Great question. Here is how the scheduler works. It runs one job at a time.
After: The scheduler runs one job at a time.

## 23. Knowledge-limit disclaimers and guesses

Watch for: as of a date, up to my last training update, while specific details are limited, based on available information, not publicly available, in the available sources, maintains a low profile, likely grew up, it is believed that.

Before: While details are limited, the project likely started in 2020.
After: The sources do not give the project's start date.

## 24. A heading repeated in the first sentence

Watch for: a heading followed by a one-line paragraph that restates it before the real content begins.

Before:

```text
## Performance
Speed matters.
When users hit a slow page, they leave.
```

After:

```text
## Performance
When users hit a slow page, they leave.
```

## 25. Writing about the document

Watch for: what the text replaced, how it was assembled or sourced, a legend or layout the reader can already see. This signal is weak alone.

Before: This section was added to replace the old table.
After: The table lists each endpoint and its rate limit.

## 26. Re-explaining what the reader knows

Watch for: a short reply that restates the problem, walks through the diagnosis, and lays out the evidence before it reaches the decision; background the other person wrote or already agreed to; the answer sitting in the last line.

Before: You are right, this is a workaround. The fix is in the shared service. I checked QA: 123 merges, 6 wrong.
After: Agreed, this is a workaround. I would keep this change scoped and open a separate ticket for the shared service fix.
