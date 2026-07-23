---
name: go-performance
description: Measure, diagnose, and optimize Go CPU, memory, allocation, garbage collection, latency, contention, scheduling, concurrency, binary, and build performance using benchmarks, runtime metrics, pprof, execution traces, compiler diagnostics, and profile-guided optimization. Use for evidence-based performance investigations, regressions, leaks, or capacity work.
---

# Go Performance

Measure a representative workload before optimizing, change one important cause at a time, and compare with the same environment.

## Establish the baseline

1. Record `go version`, `go env GOOS GOARCH CGO_ENABLED GOMOD GOWORK`, hardware, workload, input size, concurrency, and build flags.
2. Read `go.mod`, hot-path code, benchmarks, deployment limits, and recent changes.
3. Define the user-visible metric and target: latency percentile, throughput, CPU, allocations, heap, GC time, startup, binary size, or build time.
4. Reproduce the regression before interpreting a profile.

## Use the guide

Read [references/performance.md](references/performance.md) for the diagnostic decision tree, benchmarks, CPU and heap profiles, block and mutex profiles, traces, runtime metrics, GC tuning, escape analysis, contention, leaks, PGO, and comparison discipline.

## Investigate

1. Choose one primary signal that matches the symptom.
2. Capture profiles under a representative workload and for long enough to contain the behavior.
3. Separate cumulative cost from flat cost and allocation count from retained heap.
4. Use traces for scheduling, blocking, goroutine, syscall, and latency questions.
5. Use compiler diagnostics only to confirm a hypothesis about escape, inlining, bounds checks, or generated code.
6. Treat profilers as intrusive instruments; avoid combining measurements whose overhead invalidates the result.

## Optimize

- Prefer algorithm, I/O, batching, data-shape, and concurrency changes over micro-optimizations.
- Reduce allocation only when profiles show allocation or GC pressure matters.
- Tune `GOGC`, `GOMEMLIMIT`, pools, and worker counts only with load tests and operational limits.
- Use PGO with a representative, current production profile; keep correctness tests independent from the profile.
- Document the before/after metric, variance, tradeoffs, and rollback condition.

## Validate

Run correctness tests and race detection as applicable. Compare benchmarks with multiple samples and a statistical comparison tool. Re-profile the optimized workload and check that cost did not merely move to another resource or tail percentile.
