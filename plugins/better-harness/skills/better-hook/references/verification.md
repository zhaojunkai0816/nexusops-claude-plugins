# Hook Verification Criteria

## 1. Four test levels

| Level | What it tests | Evidence | Limitation |
| --- | --- | --- | --- |
| 1. Static | JSON, config structure, script syntax, required files, dependencies | Parser and check output | Structure only |
| 2. Handler unit | Representative payload without starting host | Fixture based on docs or real host logs | Synthetic fixture is not proof of real payload |
| 3. Integration | Registration, script resolution, process, environment, working directory, dependencies, output interpretation | Isolated project | Does not prove host event delivery |
| 4. Host runtime | Real event: registration → delivery → matcher → handler → host interpretation → effect | Host debug facilities and observed result | Must test contract, not only process exit |

Record evidence for each level separately. Static checks cannot prove registration or runtime behavior.

## 2. Test matrix

Select cases according to the actual Hook contract and risk:

| Category | Example |
| --- | --- |
| Positive / negative | Intended event matches; unrelated event does not |
| Boundary / invalid | Missing or unusual field; malformed input |
| Failure / resources | Process or service unavailable; timeout; oversized input |
| Repeat / concurrency | Event occurs repeatedly or simultaneously |
| Recovery / security | Interrupted retry; unexpected path or untrusted value |

Not every Hook requires every category.

Use temporary directories and controlled fixtures. Protect real project files, Git history, user settings, credentials, and production services. Clean up after testing.

Assert observable behavior: matching event invokes handler; unrelated event does not; invalid input produces documented failure; blocking decision blocks only intended operation; non-blocking observation does not interfere; repeated invocation has no unexpected side effects.

Regression discipline: reproduce defect, add a test, fix, run regression and related tests, then re-test host integration. Preserve regression tests.

Retain command, environment, fixture, expected/actual output, exit status, and host logs without secrets or sensitive payloads.

## 3. Failure paths

Test process failure, invalid output, unavailable external service, timeout, interruption, concurrent calls, and missing dependency. Confirm whether the original operation continues or is blocked as designed.

## 4. Compatibility

Check host version, OS, shell, runtime availability, configuration scope, and execution surface (interactive CLI, IDE, desktop, cloud, non-interactive CLI, worktree).

OS differences include path separators, executable discovery, shell behavior, environment variables, permissions, encoding, line endings, signals, and process termination.

Test worktree behavior separately: project root, script paths, temporary storage, shared user config, concurrency, and modification boundaries.

Record minimum supported version, tested versions, feature introduction points, and known differences. Do not claim untested combinations as compatible.

## 5. Verdicts

VERIFIED means direct evidence matches expectation; FAILED means direct evidence contradicts it; PARTIAL means mixed results; UNKNOWN means evidence is missing; NOT_APPLICABLE means the behavior does not apply.

UNKNOWN is never VERIFIED. Running a test is not the same as production readiness.
