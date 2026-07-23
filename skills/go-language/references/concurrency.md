# Go concurrency and memory-model guide

Last reviewed: 2026-07-23
Baseline: Go 1.26; use the version-matched `sync`, `sync/atomic`, and runtime documentation.
Status: Memory-model rules are guarantees; scheduler and performance observations are implementation details.

## Contents

1. [Design from ownership](#design-from-ownership)
2. [Goroutine lifetime](#goroutine-lifetime)
3. [Channels and select](#channels-and-select)
4. [Context and cancellation](#context-and-cancellation)
5. [Mutexes, once, pools, and wait groups](#mutexes-once-pools-and-wait-groups)
6. [Atomics](#atomics)
7. [Memory-model reasoning](#memory-model-reasoning)
8. [Common patterns](#common-patterns)
9. [Failure modes](#failure-modes)
10. [Verification](#verification)
11. [Official sources](#official-sources)

## Design from ownership

- Start by naming the data owner, permitted readers and writers, transfer points, and shutdown authority.
- Prefer sequential code unless concurrency improves latency, throughput, responsiveness, or isolation for a measured need.
- Bound concurrency when work or input is unbounded.
- Do not confuse concurrency with parallelism; scheduler execution is an implementation choice.
- Document whether exported values and functions are safe for concurrent use.
- Keep mutation behind one owner, a lock, channel transfer, or an atomic protocol.

## Goroutine lifetime

- Every goroutine needs a completion condition known at creation time.
- Decide who waits for it, cancels it, and observes its error.
- Never launch a goroutine merely to avoid blocking without providing backpressure and termination.
- A goroutine blocked on a send, receive, lock, syscall, or timer can retain its entire reachable object graph.
- Prefer structured groups where the parent waits for children and cancels siblings after failure.
- Capture loop values deliberately and verify behavior against the module's language version.
- Recovering a panic in one goroutine cannot recover a panic in another.

## Channels and select

- Let the sending side close a channel when no more values can arrive. Receivers should not close a channel they do not own.
- Closing broadcasts completion to current and future receivers; it is not a general-purpose value.
- Do not close a channel merely to free it. Unreachable channels are garbage collected.
- Use unbuffered channels for synchronization or handoff; use buffering to encode a known capacity or decouple a measured burst.
- Buffer size is part of the concurrency protocol, not a universal performance knob.
- A receive from a closed channel returns immediately. Use the comma-ok result when a zero value is ambiguous.
- Set a channel variable to nil to disable its case in a dynamic `select`; ensure at least one case can eventually proceed.
- Use a timer or context for deadlines. Avoid repeatedly allocating `time.After` in long-lived loops when a reusable timer is clearer.
- Treat `select` fairness as unspecified. Do not build correctness on a preferred ready case.

## Context and cancellation

- Pass `context.Context` as the first parameter; do not store it in a struct or pass nil.
- Derive child contexts for scope, always call the returned cancel function, and keep cancellation ownership clear.
- Use values only for request-scoped data crossing API boundaries, not optional parameters or mutable state.
- Propagate cancellation to blocking I/O and child work.
- Return promptly after `Done` closes and preserve a meaningful cause when the supported version provides one.
- A context deadline does not force arbitrary code to stop; the code must observe it.
- Do not start background work from a request context when it must outlive the request; create an explicit application lifetime instead.

## Mutexes, once, pools, and wait groups

- Protect an invariant, not merely individual fields, with one clearly identified mutex.
- Keep critical sections short but complete; do not expose protected mutable references after unlocking.
- Avoid copying values containing mutexes, once values, condition variables, atomics, or wait groups after first use.
- Use `defer mu.Unlock()` when it improves cleanup correctness; measure only if lock scope is proven hot.
- Use `RWMutex` only after measuring a read-heavy workload and accounting for contention and writer behavior.
- Use `sync.Once` or its version-appropriate helpers for one-time initialization whose failure semantics are understood.
- Use `sync.Cond` for condition waiting under a lock; always wait in a loop that rechecks the predicate.
- Use wait groups to wait for a known set of tasks. Arrange adds and starts so waiting cannot race with task registration.
- Treat `sync.Pool` as an optional, GC-sensitive cache. It may discard entries at any time and must not carry required state.

## Atomics

- Prefer locks or channels unless an atomic state machine is demonstrably simpler and measured as necessary.
- Use typed atomics when supported instead of manipulating raw words.
- Keep all accesses to an atomic-governed value within the same synchronization protocol.
- Document states, transitions, invariants, and ordering edges.
- Do not use `volatile` reasoning from other languages; Go synchronization is defined by the memory model and library contracts.
- Atomics do not make a compound invariant atomic unless the entire invariant is encoded in one atomic operation or protocol.

## Memory-model reasoning

- A data race is a concurrent conflicting access where at least one access is a write and the accesses are not ordered by synchronization.
- Race-free Go programs have sequentially consistent outcomes for ordinary data.
- Goroutine creation happens before the new goroutine begins, but goroutine completion has no automatic synchronization edge with another goroutine.
- Channel send and corresponding receive, channel close and a receive observing closure, mutex unlock and later lock, and documented atomic operations establish ordering.
- Package initialization completes before dependent package initialization and `main`.
- Do not use sleeps, observed timing, or "it ran first" as evidence of synchronization.
- Publishing a pointer requires synchronization that also publishes the pointed-to data.
- Double-checked locking with ordinary reads is invalid; use `sync.Once`, a lock, or a correct atomic design.

## Common patterns

- Pipelines: define ownership of each output channel, close it exactly once, and cancel upstream work when downstream stops early.
- Worker pools: bound workers and queue size, propagate errors, and define whether queued work is drained or discarded on cancellation.
- Fan-out/fan-in: preserve result identity and avoid a collector returning while senders can still block.
- Request coalescing: define whether callers share cancellation, errors, and result lifetime.
- Actor-style ownership: one goroutine owns state; requests carry response channels or callbacks with bounded waiting.
- Background loops: tie lifecycle to an application context and expose readiness, health, and shutdown behavior.

## Failure modes

- Sending on or closing a closed channel.
- Closing a channel from multiple producers.
- Leaking senders after a receiver returns early.
- Holding locks across slow I/O, callbacks, or unknown code.
- Lock-order inversion and recursive locking.
- Copying synchronization values.
- Loop-variable and closure capture mistakes under the selected language version.
- Concurrent map read/write.
- Cancellation that stops the parent but not child I/O.
- Unbounded goroutines, queues, timers, or retry loops.

## Verification

- Run `go test -race` on realistic exercised paths; the detector reports only races that execute.
- Add deterministic tests for cancellation, early error, full buffers, repeated shutdown, and zero work.
- Use timeouts to prevent a test suite from hanging, not as proof that scheduling is correct.
- Inspect goroutine dumps or profiles when leaks are suspected.
- Use traces for scheduling and blocking; use mutex or block profiles for contention.
- Re-run tests across supported architectures when word size, atomics, cgo, or platform syscalls matter.

## Official sources

- [The Go Memory Model](https://go.dev/ref/mem)
- [sync package](https://pkg.go.dev/sync)
- [sync/atomic package](https://pkg.go.dev/sync/atomic)
- [context package](https://pkg.go.dev/context)
- [Data Race Detector](https://go.dev/doc/articles/race_detector)
- [Diagnostics](https://go.dev/doc/diagnostics)
