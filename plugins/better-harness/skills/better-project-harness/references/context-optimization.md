# Context Optimization Method

Do not rewrite a context system before establishing its current shape.

## 1. Build the current-state model

Collect context files, file sizes and line counts, links, duplicate-content candidates, directory structure, build/test entry points, key configuration, and actual host loading scope. Separate facts from assumptions.

## 2. Create an ownership table

| Field | Meaning |
| --- | --- |
| Path | File location |
| Purpose | What it is for |
| Consumer | Who or what reads it |
| Loading | When and how it is loaded |
| Owner | Who maintains the content |
| Unique facts | Information not owned elsewhere |
| Dependencies | Related files and references |
| Decision | Keep, split, merge, remove, or migrate |

## 3. Identify duplication

**Literal duplication** can be detected by scripts: identical paragraphs, repeated lines, near-identical text, repeated commands, and repeated configuration snippets.

**Semantic duplication** needs contextual review: the same fact restated differently, the same responsibility in multiple files, multiple procedures for one workflow, or contradictory conclusions.

Text similarity is a lead, not proof that content should be removed.

## 4. Confirm one owner

For each suspected duplicate:
- identify the authoritative source of the fact;
- choose the most appropriate maintenance location;
- verify that consumers can still access it;
- retain a short pointer or a justified projection where needed;
- check that migration does not create a dependency cycle.

Do not delete duplicate text without fixing information reachability.

## 5. Design target structure

Choose a structure based on project loading and maintenance boundaries. A possible shape is root context for project map and global essentials, directory context for local facts, and path-scoped rules for cross-directory constraints. This is an example, not a mandatory template.

## 6. Migrate in batches

Recommended order:
1. Correct false or stale facts.
2. Remove generic knowledge.
3. Consolidate independently maintained duplicates.
4. Clarify root context responsibilities.
5. Optimize directory-scoped context.
6. Adjust the boundary between rules and context.
7. Add missing project map and entry points.
8. Update links and indexes.

After each batch check information loss, broken references, new duplication, changed loading scope, and discoverability.

## 7. Re-verify

Check file structure, Markdown/frontmatter parsing, relative links, duplicate-content changes, key project facts, build/test commands, actual loading scope, and writing quality. Structural success does not prove semantic quality.

## 8. Deliver

Report before/after structure, keep/remove/merge/migrate decisions, ownership changes, important fact changes, checks performed, and unverified behavior. Do not use lines deleted as the success metric.
