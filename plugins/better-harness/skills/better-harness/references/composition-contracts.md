# Workflow Composition and Stage Contracts

Handoffs and stage contracts are useful only when multiple executors or components must share state, artifacts, or acceptance decisions. Do not impose a large contract on every simple sequential task.

## 1. Contract purpose

A contract defines the information that must remain consistent across execution boundaries. It is not a status-report template and should not duplicate the method each Skill owns.

## 2. Stage input

Record what the upstream stage provides, which fields are required or optional, the source of each input, what must be revalidated, and which assumptions remain unconfirmed. Never promote a model guess to a confirmed input.

## 3. Stage output

Define the result, artifact location, producer, acceptance owner, downstream consumer, and failure output. "Analysis complete" or "design complete" is not verifiable unless the expected artifact or evidence is stated.

## 4. Responsibility

For each important stage distinguish:
- executor: who performs the work;
- method owner: which Skill provides the method;
- result owner: who is accountable for the artifact;
- validator: who decides whether acceptance criteria are met.

One actor may fill several roles. Do not create extra components merely to fill role labels. Every important artifact still needs one final owner.

## 5. Handoff fields

When a handoff is necessary, select only the fields needed:
- task identifier or goal;
- current stage;
- confirmed inputs;
- completed work;
- artifact path;
- unresolved issues;
- next-stage requirement;
- blockers.

A simple task handled continuously in one session may not need a handoff file or explicit state object.

## 6. State semantics

States should be mutually understandable and exclusive. A useful vocabulary is:
- PENDING: not started;
- IN_PROGRESS: executing;
- PASS: required validation passed;
- FAIL: executed but failed validation;
- BLOCKED: prerequisite missing;
- SKIPPED: skipped under an explicit condition.

Do not merge not-started, unverified, not-applicable, and blocked. Maintain the state definition in one canonical place. Reuse a project's existing state model when it is mature.

## 7. Advancement gate

Before advancing, verify required inputs exist, prior stages reached an accepted state, artifacts are readable, required issues are resolved, and any human approval has been obtained. An Agent returning a message is not proof that its stage passed.

## 8. Failure and retry

Define whether retry is allowed, whether inputs must be refreshed, whether execution can return to a prior stage, whether human decision is needed, whether the workflow stops, and which completed artifacts remain valid. Distinguish recoverable and unrecoverable failures; do not impose arbitrary retry ceilings without a reason.

## 9. Idempotency

For repeatable stages ask whether artifacts will be duplicated, manual edits overwritten, external actions repeated, existing results detected, and re-entry conditions defined. Publishing, migration, deletion, and external writes need stronger deterministic safeguards.

## 10. Separate artifacts from state

Artifacts contain business results; state records execution progress. Do not place large business content inside a state file or infer completion solely from artifact existence.

## 11. Minimal contract

One shared workflow contract has one owner. Consumers use only fields they need. Do not create separate protocols for every Skill and Agent, and do not add state files for steps that are just continuous reasoning in one session.
