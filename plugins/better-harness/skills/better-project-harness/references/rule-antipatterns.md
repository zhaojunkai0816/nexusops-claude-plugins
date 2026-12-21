# Rule Anti-Patterns

Treat these as review prompts. Confirm scope, consumers, host behavior, and actual enforcement before classifying a finding.

1. **Put every standard in rules.** Rules become a permanent knowledge base. Keep only durable constraints; move reusable methods to Skills and project maps to context.
2. **Put project conventions in global rules.** Global rules affect unrelated repositories. Keep project-specific constraints project-scoped.
3. **One file owns unrelated topics.** Split only when scope, consumer, loading, or ownership materially differs.
4. **Over-splitting.** Many tiny files increase discovery and maintenance cost. Consolidate when they share a consumer and lifecycle.
5. **Define one rule in several places.** Choose a canonical owner; retain pointers or necessary projections only.
6. **Turn recommendations into mandates.** Distinguish MUST, SHOULD, and MAY; state exceptions and applicability.
7. **Omit applicability.** A rule without a clear target path, component, or scenario forces the model to guess.
8. **Use static checks as semantic review.** A regex can detect syntax or literal duplication, not whether a rule is correct or useful.
9. **Check file existence but not loading.** Confirm host discovery, path scope, and precedence for the target version.
10. **Judge quality by word count.** Length alone says nothing about necessity, precision, or context cost.
11. **Create dependency cycles.** Rules that recursively require each other create ambiguous precedence and hard-to-follow obligations.
12. **Infer host behavior from prose.** Verify path matching, inheritance, precedence, and supported frontmatter against current documentation and host tests.
13. **Copy script instructions into multiple rules.** Give the script one owner; explain its invocation and guarantee where needed.
14. **Keep rules with no consumer.** Every rule needs a real scope and task path. Remove stale or unreachable constraints after checking dependencies.
