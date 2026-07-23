# Go performance diagnostics and optimization

Last reviewed: 2026-07-23
Baseline: Go 1.26; profiler UI, runtime, compiler diagnostics, GC, and PGO details are version-sensitive.
Status: Official tool and runtime guidance plus measurement discipline.

## Contents

1. [Performance model](#performance-model)
2. [Diagnostic decision tree](#diagnostic-decision-tree)
3. [Benchmarks](#benchmarks)
4. [Profiles and collection](#profiles-and-collection)
5. [pprof interpretation](#pprof-interpretation)
6. [Execution tracing](#execution-tracing)
7. [Runtime metrics and production signals](#runtime-metrics-and-production-signals)
8. [Garbage collection and memory limits](#garbage-collection-and-memory-limits)
9. [Allocations, escape, and compiler behavior](#allocations-escape-and-compiler-behavior)
10. [Concurrency and contention](#concurrency-and-contention)
11. [Leaks and retained resources](#leaks-and-retained-resources)
12. [Profile-guided optimization](#profile-guided-optimization)
13. [Build and startup performance](#build-and-startup-performance)
14. [Validation](#validation)
15. [Official sources](#official-sources)

## Performance model

- Start from a user or system objective with a workload and constraint.
- Distinguish latency distribution, throughput, CPU, allocation rate, retained heap, RSS, GC cost, blocking, scheduler delay, startup, binary size, and build time.
- Throughput improvements can worsen tail latency; allocation reductions can increase CPU or retention.
- Measure steady-state and transition behavior separately.
- Use production-like inputs, concurrency, data size, dependencies, and target hardware.
- Treat compiler and runtime behavior as version-specific implementation details unless an API guarantees it.
- Preserve correctness, security, fairness, and operability while optimizing.

## Diagnostic decision tree

- High CPU: capture a CPU profile; distinguish application work, runtime, GC, cgo, and kernel time.
- High allocation rate: capture `allocs` and benchmark allocation metrics.
- High live heap or RSS: inspect `inuse_space`, heap growth over time, object lifetimes, scavenging, stacks, mappings, and non-Go memory.
- Long pauses or GC CPU: inspect runtime metrics, GC traces, heap goal, allocation rate, and object graph.
- High latency with low CPU: use execution traces, block and mutex profiles, I/O timing, queue depth, and downstream telemetry.
- Poor scalability: compare profiles and traces across concurrency levels; inspect locks, atomics, shared caches, scheduler, and external limits.
- Goroutine growth: inspect goroutine profiles, dumps, lifecycle ownership, and blocked stacks.
- Regression after Go upgrade: reproduce with identical source and dependencies across toolchains, then inspect release notes and profiles.
- Slow builds: inspect package graph, cache hits, generation, cgo, linker work, and repeated broad package patterns.

## Benchmarks

- Benchmark the smallest stable operation that represents the real bottleneck.
- Keep setup outside timed work and prevent compiler elimination.
- Record Go version, target, CPU, power policy, environment, flags, and input.
- Use multiple samples and compare statistically.
- Report allocations when allocation pressure matters.
- Scale input sizes to identify algorithmic behavior, not only one convenient case.
- Use sub-benchmarks for meaningful dimensions and parallel benchmarks only for true concurrent use.
- Avoid benchmarking logging, random setup, fixture parsing, or assertions unless they are part of the production operation.
- Use end-to-end load tests when queueing, networking, storage, or coordinated omission affects latency.

## Profiles and collection

- CPU profile: sampled on-CPU execution.
- Heap profile: sampled live allocations at the capture point; choose object or byte views deliberately.
- Allocs profile: cumulative allocation samples since process start.
- Goroutine profile: current goroutine stacks.
- Block profile: time blocked on selected synchronization events; enable a suitable sampling rate.
- Mutex profile: contended lock-holder cost; enable an appropriate fraction.
- Thread-creation profile: stacks that led to OS thread creation.
- Collect test profiles with `go test` flags for controlled workloads.
- Collect program profiles with `runtime/pprof` when lifecycle must be explicit.
- Expose `net/http/pprof` only on a protected diagnostic listener.
- Use `go tool pprof` for version-matched analysis and retain the binary or symbol information needed for later review.
- Avoid running conflicting profilers simultaneously when their overhead distorts the target signal.

## pprof interpretation

- `top` flat cost attributes samples directly to a function; cumulative cost includes descendants.
- Inspect callers and callees before changing a function with high cumulative cost.
- Use source and annotated listings to connect samples to lines, while remembering compiler inlining and sampling resolution.
- Compare profiles from the same workload and normalization basis.
- Use flame graphs for ancestry and repeated stacks, not as proof of causality.
- For heap profiles, choose `inuse_space` for retained bytes, `inuse_objects` for live count, `alloc_space` for allocated bytes, or `alloc_objects` for allocation count.
- A sampling profile omits some events and has statistical error.
- Profile labels can separate tenants, routes, or operations when carefully bounded.
- Keep raw profiles as artifacts so conclusions can be revisited.

## Execution tracing

- Use runtime tracing to understand goroutine scheduling, runnable delay, blocking, syscalls, network waits, GC, and user regions or tasks.
- Capture the shortest interval that contains representative bad behavior.
- Use `go test -trace` for controlled tests or `runtime/trace` for application capture.
- Open traces with `go tool trace` from a compatible toolchain.
- Inspect scheduler delay and critical paths rather than only total goroutine time.
- Add user regions and tasks around meaningful operations, not every function.
- Trace files can be large and may contain sensitive labels or timing data.
- Tracing adds overhead; confirm behavior without tracing after a fix.

## Runtime metrics and production signals

- Prefer `runtime/metrics` for documented runtime metric names and units.
- Read metric descriptions from the active toolchain; the set evolves.
- Track allocation bytes and objects, live heap, heap goal, GC CPU, pause distributions, goroutines, and scheduler latency as relevant.
- Correlate runtime metrics with request traffic, queue depth, CPU quota, memory limits, and downstream latency.
- Avoid alerting on implementation details without a user-visible consequence.
- `runtime.ReadMemStats` remains useful but may be heavier and less granular than targeted metrics.
- `GODEBUG=gctrace=1` provides GC event diagnostics for experiments, not a production metrics system.

## Garbage collection and memory limits

- Go's concurrent collector trades CPU for heap using a target controlled primarily by `GOGC`.
- A lower `GOGC` generally reduces heap at greater GC CPU; a higher value generally increases heap and reduces GC frequency.
- `GOMEMLIMIT` is a soft limit over Go-managed runtime memory, not a hard process RSS cap.
- Leave headroom for the binary, stacks, mappings, cgo, kernel buffers, and other non-Go memory.
- Setting an unrealistically low memory limit can create continuous GC work and severe latency.
- Reduce live heap, allocation rate, retained capacity, or object pointer density before relying on tuning.
- Pools can reduce allocation for repeatedly reused temporary objects but may retain memory and add contention.
- Reuse buffers only with explicit ownership and size caps.
- Confirm current collector defaults and experiments in target release notes.

## Allocations, escape, and compiler behavior

- Use profiles and benchmark allocation counts to locate costly allocation paths.
- Stack versus heap placement is a compiler decision. Escape diagnostics explain a build, not a stable contract.
- Returning a pointer does not automatically make a design slow; measure lifetime and frequency.
- Common allocation causes include interface conversion, closures, formatting, reflection, string/byte conversion, growth, and values escaping to longer-lived storage.
- Preallocate slices or maps only when a reliable size estimate exists.
- Avoid retaining a large backing array through a small slice when lifetime matters.
- Reduce pointer-rich object graphs only when GC scanning is material and clarity remains acceptable.
- Inlining and bounds-check behavior changes between releases; never make correctness depend on it.
- Unsafe zero-copy conversions demand a demonstrated need, exact lifetime rules, and version-specific validation.

## Concurrency and contention

- More goroutines can increase queueing, lock contention, cache misses, memory, and downstream pressure.
- Bound work by the scarce resource: CPU, connection count, I/O capacity, or service quota.
- Use mutex and block profiles to locate contention before replacing locks.
- Shorten critical sections, shard truly independent state, or change ownership before adopting atomics.
- `RWMutex` is not automatically faster; measure read/write mix and contention.
- Buffered channels encode queue capacity; monitor saturation and decide overload policy.
- Batch only within latency and memory budgets.
- Apply backpressure at admission rather than allowing unbounded queues.
- Keep retries from multiplying load during degradation.

## Leaks and retained resources

- A goroutine leak retains its stack and reachable data and often indicates missing cancellation or a blocked send.
- Growing heap may be a cache without bounds, retained slice capacity, forgotten timers, queued work, open response bodies, or external memory.
- Compare heap profiles over time and inspect object ownership paths when supported.
- Capture goroutine profiles and group repeated blocked stacks.
- Check file descriptors, sockets, subprocesses, database rows, transactions, tickers, and C allocations outside heap profiles.
- Finalizers are not deterministic cleanup and can delay reclamation.
- Go 1.26 includes an experimental goroutine-leak profile behind a `GOEXPERIMENT`; label and gate it explicitly if used.

## Profile-guided optimization

- PGO uses a representative CPU profile to guide compiler optimization.
- Collect a production-like profile from the same application shape and keep sensitive data handling in mind.
- Place a conventional `default.pgo` where automatic discovery expects it or pass the documented `-pgo` setting.
- Build a comparable binary with and without PGO and run correctness and performance validation.
- PGO profiles can remain useful across modest source changes, but refresh them when workloads or hot paths change materially.
- Do not optimize test coverage or synthetic paths that are unrepresentative of production.
- Keep profile provenance, Go version, workload, capture duration, and refresh policy documented.
- PGO does not replace algorithmic optimization or profiling the resulting binary.

## Build and startup performance

- Use the build cache and avoid touching generated files unnecessarily.
- Reduce avoidable package fan-out and expensive generators; do not create artificial module boundaries solely for build speed.
- Inspect cgo and linker work when cross-language or binary construction dominates.
- Measure cold and warm builds separately.
- Use build trace or JSON facilities available in the active toolchain for action timing.
- Startup cost may come from package initialization, large global data, template parsing, certificate loading, network discovery, or eager caches.
- Move work lazily only when readiness and first-use latency remain well defined.

## Validation

- Re-run the original workload with the original constraints.
- Compare multiple samples and confidence, not best-case numbers.
- Re-profile to verify the intended cost fell.
- Check tail latency, CPU, heap, RSS, GC, throughput, errors, fairness, and downstream load.
- Run tests and the race detector.
- Test supported architectures and deployment limits.
- Record tradeoffs, new complexity, rollback threshold, and whether the result merits the maintenance cost.

## Official sources

- [Diagnostics](https://go.dev/doc/diagnostics)
- [runtime/pprof](https://pkg.go.dev/runtime/pprof)
- [net/http/pprof](https://pkg.go.dev/net/http/pprof)
- [runtime/trace](https://pkg.go.dev/runtime/trace)
- [runtime/metrics](https://pkg.go.dev/runtime/metrics)
- [A Guide to the Go Garbage Collector](https://go.dev/doc/gc-guide)
- [Profile-guided optimization](https://go.dev/doc/pgo)
- [testing benchmarks](https://pkg.go.dev/testing#hdr-Benchmarks)
- [Go 1.26 release notes](https://go.dev/doc/go1.26)
