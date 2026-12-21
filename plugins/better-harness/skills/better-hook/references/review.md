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

### Threat model
Identify who can modify the configuration and handler, which identity executes them, what files and external systems they can access, and which inputs are controlled by the user, model, repository, or external services.

### Input trust
Treat event payloads, paths, tool arguments, environment variables, and repository content as untrusted until validated. Check schema, type, length, path normalization, malformed JSON, shell metacharacters, encoding, and unexpected values. Never interpolate untrusted input into shell code.

### Process and file operations
Review process invocation, argument quoting, executable resolution, working directory, environment inheritance, timeouts, child processes, path traversal, symlinks, sensitive files, temporary-file permissions, races, and recursive deletion. A path beginning with a familiar directory is not automatically safe.

### Credentials and network
Check environment leakage, secrets in logs, credential-file access, unnecessary network calls, endpoint authentication, TLS validation, data exfiltration, and retry behavior. Do not pass the full environment to an external service.

### Authorization and destructive actions
Keep matcher filtering, input validation, business policy, host permission decisions, and OS access control distinct. A matcher is not authorization.

For modification, deletion, publication, deployment, migration, or transmission, define allowed scope, target validation, ambiguity handling, explicit approval where required, recovery options, and audit evidence.

### Untrusted repositories and findings
Inspect repository-provided Hook configuration and executable scripts before running them in an untrusted repository. Non-interactive trust behavior may differ.

Classify findings as confirmed vulnerability, unsafe design, missing protection, unverified security assumption, or informational. Severity reflects exploitability, impact, and exposure.

## 6. Common anti-pattern prompts

- Broad matcher plus expensive handler filtering.
- A conditional used as an authorization boundary.
- Multiple overlapping handlers for one invariant.
- Full-repository scan on a high-frequency event.
- Synchronous maintenance on unrelated events.
- Unnecessary network calls or async execution without a completion/error strategy.
- Assuming stdin is always valid or complete.
- Debug output mixed into structured stdout.
- Treating a successful file write as proof the host consumed it.
- Process memory used as cross-process state.
- Unbounded lock waits or undocumented ordering assumptions.
- Untrusted input interpolated into shell.
- Credentials written to logs.
- Event fields assumed stable across versions.
- Hook performing a Skill's reasoning or a workflow's orchestration.
- Dead Hooks retained indefinitely.
