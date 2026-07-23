---
name: go-testing
description: Design, implement, run, and diagnose Go unit tests, table tests, subtests, examples, helpers, test mains, benchmarks, fuzz tests, race detection, test caching, integration tests, application coverage, and CI test selection. Use when verifying Go behavior or creating a reliable testing strategy; use go-performance when the main goal is production profiling or optimization.
---

# Go Testing

Test observable behavior and invariants with the cheapest test that provides useful confidence.

## Establish context

1. Read `go.mod`, `go.work`, the package under test, existing `_test.go` files, fixtures, and CI commands.
2. Run `go version` and `go env GOOS GOARCH CGO_ENABLED GOMOD GOWORK`.
3. Identify build tags, external services, clocks, randomness, global state, parallelism, and platform-specific behavior.
4. Confirm the module's language version before using newer `testing` APIs.

## Use the guide

Read [references/testing.md](references/testing.md) for unit and table tests, subtests, examples, helpers, cleanup, parallel execution, benchmarks, fuzzing, race detection, coverage, integration tests, test flags, caching, and CI layers.

## Design tests

1. Put tests in the same package when unexported behavior matters; use an external `_test` package for consumer-facing API tests.
2. Make table cases independently named and include boundary, zero, malformed, cancellation, and failure cases.
3. Use `t.Helper`, `t.Cleanup`, temporary directories, and injectable dependencies to keep failures local and cleanup reliable.
4. Avoid sleeps and real time when synchronization or a controllable clock can express the condition.
5. Use fuzzing for parsers, decoders, validators, and invariant-heavy transformations. Preserve discovered failures as regression tests.
6. Benchmark representative inputs, report allocations when useful, and compare statistically rather than trusting a single run.

## Run in layers

- Start with a focused test: `go test ./path/to/pkg -run 'TestName/subcase' -count=1`.
- Run package and repository suites next.
- Add `-race` for concurrency and realistic exercised paths.
- Add package or application coverage only when it answers a concrete testing question.
- Bound fuzz runs with `-fuzztime` in local or CI workflows.
- Use `-count=1` only when bypassing the test cache is intentional.

## Diagnose failures

Reproduce with the same version, platform, flags, environment, and seed or corpus. Distinguish product defects, test defects, flakes, races, timeouts, resource leaks, and environmental failures before changing code.
