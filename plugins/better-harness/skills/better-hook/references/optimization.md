# Hook Optimization Criteria

Load this reference when a measured Hook cost, concurrency issue, or state problem needs improvement.

## 1. Performance model

Analyze the full path: event → matcher → process start → input parsing → operation → external dependency → output handling. Optimize the measured bottleneck, not a presumed one.

### Trigger frequency
Measure event count, match rate, handler calls, repeated calls, and per-call cost. A broad trigger can multiply small costs.

### Process and I/O
Measure shell/runtime startup, child-process count, repeated discovery, full-repository scans, repeated reads, large JSON parsing, unnecessary writes, and temporary-file churn. Prefer bounded/incremental work when correctness is preserved.

### Network and blocking
Measure request count, connection setup, timeouts, retries, response size, and dependency availability. Avoid synchronous network calls on frequent blocking events unless the decision truly requires them.

Move optional observation or maintenance out of a blocking path only when the host's async behavior preserves the required result and error reporting. Async introduces lifecycle and completion tradeoffs.

### Context cost
Execution cost and model-context cost differ. A Hook may be expensive without returning context, or cheap but inject excessive output. Measure output size, frequency, whether it enters context, and duplicate injection.

### Baseline
Record host version, OS, workload, sample count, method, median and tail latency, and failure rate. Do not infer a performance trend from one run.

## 2. State management

Default to stateless. First check whether host lifecycle context already provides what is needed.

Choose state lifetime explicitly: invocation, session, project, cross-session, cross-process, or external service. Select the simplest storage that satisfies lifetime, isolation, atomicity, concurrency, recovery, and cleanup. Do not persist values that can be derived reliably.

For concurrency, verify simultaneous handlers, shared files, atomic read-modify-write, repeat safety, and ordering. Do not assume serialized execution without a documented guarantee.

Use locks only when necessary. Define owner, bounded wait, stale-lock handling, reliable release, deadlock avoidance, and process-interruption tests. A lock without recovery can cause permanent unavailability.

Before deduplication, establish that repeats occur, are harmful, are not naturally idempotent, are not already handled by the host, and have a stable key/lifetime. Do not create state files for harmless duplicate work.

### Cache admission and invalidation
Cache only when measurement shows repeated computation or I/O is material. Define the source of truth, cache key, scope, lifetime, freshness requirement, invalidation conditions, maximum size, concurrency behavior, corruption recovery, and observability. If invalidation cannot be made reliable, prefer recomputation. Do not cache secrets or mutable authorization decisions without a security review.

For worktrees and multiple sessions, verify project-root resolution, shared user settings, temporary storage isolation, and concurrent writes.

## 3. Optimization acceptance

An optimization succeeds only when the target metric improves under comparable conditions and the Hook's behavior contract remains intact. Re-check event coverage, matcher, exit semantics, permissions, side effects, failure handling, and output contract after each change. Performance gains do not justify silently weakening correctness or safety.
