# Go testing guide

Last reviewed: 2026-07-23
Baseline: Go 1.26; confirm newer `testing` APIs and flags with the active toolchain.
Status: Official testing contracts plus test-design guidance.

## Contents

1. [Test model](#test-model)
2. [Unit tests and tables](#unit-tests-and-tables)
3. [Subtests, helpers, cleanup, and parallelism](#subtests-helpers-cleanup-and-parallelism)
4. [Examples and TestMain](#examples-and-testmain)
5. [Benchmarks](#benchmarks)
6. [Fuzzing](#fuzzing)
7. [Race detection](#race-detection)
8. [Coverage](#coverage)
9. [Integration and end-to-end tests](#integration-and-end-to-end-tests)
10. [Flags, caching, and CI](#flags-caching-and-ci)
11. [Failure diagnosis](#failure-diagnosis)
12. [Official sources](#official-sources)

## Test model

- The `go test` command builds a test binary from package code, internal tests, optional external tests, and generated test harness code.
- Test functions receive `*testing.T`; benchmarks receive `*testing.B`; fuzz tests receive `*testing.F`; examples are ordinary functions with naming and output conventions.
- Tests in `package p` can access unexported identifiers. Tests in `package p_test` exercise only the exported consumer surface.
- Test files can have build constraints and platform suffixes like production files.
- Test binaries run per package; package-level process state is shared by that package's tests.
- A passing test suite proves only the exercised properties in its active build context.

## Unit tests and tables

- Test behavior, invariants, boundaries, and regressions rather than restating implementation steps.
- Use table tests when setup and assertion structure are genuinely shared.
- Give every case a stable descriptive name so `-run` can select it.
- Include zero, empty, nil, minimum, maximum, malformed, duplicate, cancellation, and partial-result cases as applicable.
- Keep expected values reviewable; compute them independently from the code under test.
- Compare errors by `errors.Is`, `errors.As`, or structured properties instead of exact text unless text is the contract.
- Prefer focused equality or comparison logic over unreadable whole-object dumps.
- When order is not a contract, normalize or compare as sets instead of imposing accidental order.
- Use golden files for large stable outputs only when diffs are meaningful and updates are explicit.

## Subtests, helpers, cleanup, and parallelism

- Use `t.Run` to group cases, scope setup, and select failures.
- Call `t.Helper` in helper functions so failure locations point to callers.
- Use `t.Cleanup` immediately after acquiring resources; cleanup runs even after fatal failures.
- Use `t.TempDir` for isolated files and `t.Setenv` for scoped environment changes.
- Avoid `os.Chdir` or process-global state in parallel tests unless the supported testing API provides safe scoping.
- `t.Fatal`, `FailNow`, and `SkipNow` terminate only the current test goroutine and must be called from it.
- Use `t.Parallel` only when the code and all process-level fixtures are independent.
- Understand parent/subtest scheduling before combining parallel subtests and shared cleanup.
- Capture table values safely according to the module's range-variable semantics.

## Examples and TestMain

- Examples document real API use and are rendered by Go documentation.
- An example with an output comment becomes a test; unordered output has a separate supported form.
- Keep examples small, deterministic, and focused on one behavior.
- Use whole-package examples for package-level workflows and named examples for symbols or variants.
- Use `TestMain` only for package-wide setup that cannot be expressed with per-test helpers and cleanup.
- `TestMain` receives `*testing.M`; return or exit with the test result and ensure cleanup runs.
- Avoid hiding expensive global setup from individual test ownership.

## Benchmarks

- Benchmark a representative operation with setup outside the timed region.
- Use the current `testing.B` iteration API supported by the module; older code commonly uses `b.N`, while newer toolchains may provide higher-level loop support.
- Reset or stop timers only when setup cannot be placed outside the measurement.
- Report allocations with `b.ReportAllocs` when memory matters.
- Use `b.SetBytes` or custom metrics when throughput units clarify results.
- Use sub-benchmarks for meaningful dimensions and avoid combinatorial noise.
- Prevent dead-code elimination by making results observable without adding dominant overhead.
- Run multiple samples under stable CPU, power, and load conditions.
- Compare distributions with a statistical tool such as `benchstat`; do not rely on one number.
- Separate benchmark regressions from production profile evidence.

## Fuzzing

- Fuzz functions follow the supported `FuzzXxx(*testing.F)` shape and register a target with supported argument types.
- Add a small, diverse seed corpus that includes valid and invalid boundary cases.
- Assert invariants: no panic, round trip, idempotence, parser/encoder agreement, size bounds, or semantic equivalence.
- Do not assert that arbitrary generated input is valid.
- Keep targets deterministic and fast; avoid network calls and uncontrolled global state.
- Run seeds during ordinary `go test`; enable mutation with `go test -fuzz=Name`.
- Bound local and CI fuzzing with `-fuzztime`; store useful corpus and preserve minimized failures.
- Treat generated corpus files as untrusted data.
- Run fuzzing on supported instrumented architectures and verify current platform limitations.

## Race detection

- Build and test with `-race` on supported platforms.
- The detector observes executed accesses; increase realistic workload coverage to find more races.
- A reported race is a correctness defect even if tests otherwise pass.
- Start from the first pair of conflicting stacks and identify the missing ownership or happens-before edge.
- Do not silence a race with sleeps, logging, or test exclusion unless documenting an external unsupported condition.
- Race builds have significant time and memory overhead; size CI timeouts accordingly.
- Use the documented `GORACE` options only when needed for reporting or environment constraints.

## Coverage

- Package coverage from `go test -cover` measures statements in selected packages, not product quality.
- Use `-coverprofile` and `go tool cover` for profile inspection.
- Choose `set`, `count`, or `atomic` coverage mode according to execution and concurrency needs; the race detector influences appropriate mode.
- `-coverpkg` expands instrumentation beyond the tested package and can increase build cost substantially.
- Application/integration coverage uses coverage-instrumented binaries and `GOCOVERDIR`, followed by `go tool covdata` operations.
- Merge coverage only from compatible builds and interpret missing platform-specific paths carefully.
- Use coverage to find untested risk, not as a target that rewards low-value assertions.

## Integration and end-to-end tests

- Separate fast hermetic tests from tests requiring networks, databases, containers, privileges, or external services.
- Make integration dependencies explicit through flags, environment, build tags, or separate commands documented by the repository.
- Use disposable isolated resources and unique names.
- Set deadlines on external operations and capture service logs on failure.
- Avoid silently skipping required CI coverage because a dependency is absent.
- Test migrations, transactions, retries, idempotency, and shutdown under failure.
- Run command tests against built binaries when process behavior is the contract.

## Flags, caching, and CI

- Use `go test -run`, `-bench`, `-fuzz`, and package patterns to select work.
- Test flags after the package list are passed to generated test binaries according to command rules.
- `-count=1` requests a fresh run and disables result reuse; do not add it everywhere without reason.
- `-shuffle` can expose order dependence; record the seed from failures.
- `-timeout` prevents indefinite hangs and should exceed legitimate worst-case runtime.
- `-json` produces machine-readable test events for CI.
- `-failfast` shortens feedback but can hide independent failures.
- Build a CI ladder: format/check, unit tests, vet, race, integration, fuzz budget, cross-platform, and slower system tests according to project risk.

## Failure diagnosis

- Re-run the exact package, test path, count, shuffle seed, fuzz corpus, environment, and Go version.
- Distinguish deterministic assertion failure, panic, race, deadlock, timeout, resource exhaustion, leak, flake, and external dependency failure.
- Use `-v`, `-json`, narrower `-run`, and temporary instrumentation before broad code changes.
- Inspect goroutine dumps on timeout.
- Avoid "fixing" a flaky test by increasing sleep duration without identifying the missing event or synchronization.
- Preserve minimized fuzz input and race stacks as regression evidence.

## Official sources

- [testing package](https://pkg.go.dev/testing)
- [go test command](https://pkg.go.dev/cmd/go#hdr-Test_packages)
- [Test flags](https://pkg.go.dev/cmd/go#hdr-Testing_flags)
- [Go fuzzing](https://go.dev/doc/security/fuzz/)
- [Fuzzing tutorial](https://go.dev/doc/tutorial/fuzz)
- [Data Race Detector](https://go.dev/doc/articles/race_detector)
- [Application coverage](https://go.dev/doc/build-cover)
- [cover tool](https://pkg.go.dev/cmd/cover)
