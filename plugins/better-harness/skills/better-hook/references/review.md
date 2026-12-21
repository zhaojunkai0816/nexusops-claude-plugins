# Hook Review Criteria

Use the checklist selectively according to the Hook's risk and contract. Do not treat every prompt as an automatic defect.

## 1. Reconstruct behavior

Trace registration → event → matcher → handler → host interpretation → final effect. Record the actual configuration source, script path, environment, and version.

## 2. Necessity and architecture

- Does removing the Hook lose a required automatic behavior?
- Could a Skill, script, CI job, or existing host feature do the work more simply?
- Does each handler have one coherent responsibility?
- Are multiple handlers coordinated without undocumented ordering?
- Is state necessary and correctly owned?
- Is a project-specific Hook incorrectly shipped in a reusable plugin?

## 3. Lifecycle and trigger

- Is the event supported by the target version?
- Does the event timing match the invariant?
- Is matcher behavior documented?
- Are positive and negative cases covered?
- Are there overlapping matchers or repeated work?
- Is the trigger frequency compatible with handler cost?

## 4. Execution contract

- Is stdin fully read and validated?
- Are event-specific schemas respected?
- Are stdout, stderr, and exit status used correctly?
- Are timeouts and resource limits explicit?
- Are child processes and external dependencies handled?
- Are failure paths observable and correctly fail-open/fail-closed according to the event contract?

## 5. Security review

Treat a Hook as executable code running with host-process privileges.

Threat model:
- who can modify configuration and handler;
- which identity executes it;
- what files and external systems it can access;
- which inputs are controlled by the user, model, repository, or external services.

Treat event payloads, paths, tool arguments, environment variables, and repository content as untrusted until validated. Check schema, type, length, path normalization, malformed JSON, shell metacharacters, encoding, and unexpected values.

Inspect process execution, argument quoting, executable resolution, working directory, environment inheritance, timeouts, child processes, path traversal, symlinks, sensitive files, temporary-file permissions, and races.

Review credentials, environment leakage, logs, network endpoints, authentication, TLS, data exfiltration, and retry behavior. Do not pass the full environment to external services.

Keep matcher, input validation, business policy, host permission decisions, and OS access control distinct. A matcher is not authorization.

For destructive changes (modify, delete, publish, deploy, migrate, transmit), define allowed scope, target validation, ambiguity handling, explicit approval where required, recovery options, and audit evidence.

Inspect repository-provided Hook configuration and executable scripts before running them in an untrusted repository. Non-interactive trust behavior may differ.

Classify findings as confirmed vulnerability, unsafe design, missing protection, unverified security assumption, or informational. Severity reflects exploitability, impact, and exposure.

## 6. Common anti-pattern prompts

- broad matcher plus expensive handler filtering;
- using a conditional as an authorization boundary;
- multiple overlapping handlers for one invariant;
- full repository scan on a high-frequency event;
- synchronous maintenance on unrelated events;
- unnecessary network calls;
- async execution without completion/error strategy;
- assuming stdin is always valid or complete;
- debug output mixed into structured stdout;
- treating successful file write as proof the host consumed it;
- process memory used as cross-process state;
- unbounded lock waits or undocumented ordering assumptions;
- untrusted input interpolated into shell;
- logging credentials;
- assuming event fields are stable across versions;
- Hook performing a Skill's reasoning or a workflow's orchestration;
- retaining dead Hooks indefinitely.
