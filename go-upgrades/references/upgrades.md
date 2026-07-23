# Go upgrade and compatibility guide

Last reviewed: 2026-07-23
Baseline: Go 1.26.5 is the current stable patch recorded by the official release history on this review date. Verify before acting.
Status: Version-aware workflow; all current-release facts require live confirmation.

## Contents

1. [Version layers](#version-layers)
2. [Compatibility promise and support](#compatibility-promise-and-support)
3. [Release-note audit](#release-note-audit)
4. [go and toolchain directives](#go-and-toolchain-directives)
5. [Staged upgrade workflow](#staged-upgrade-workflow)
6. [Modernization and go fix](#modernization-and-go-fix)
7. [GODEBUG compatibility controls](#godebug-compatibility-controls)
8. [Experiments and implementation changes](#experiments-and-implementation-changes)
9. [Dependencies, generators, and analyzers](#dependencies-generators-and-analyzers)
10. [Platforms, cgo, and assembly](#platforms-cgo-and-assembly)
11. [Go 1.26 baseline notes](#go-126-baseline-notes)
12. [Rollout and rollback](#rollout-and-rollback)
13. [Official sources](#official-sources)

## Version layers

- Toolchain version: the `go` command, compiler, linker, standard library, and runtime used to build.
- Language version: selected per module/package primarily by the `go` directive.
- Suggested toolchain: selected by the `toolchain` directive and `GOTOOLCHAIN` behavior.
- Module versions: independently selected dependency versions.
- Generator and analyzer versions: commands that may have their own Go requirements and output changes.
- Deployment runtime: Go is normally statically linked, so deployed binaries retain the toolchain and library version they were built with.
- Bootstrap version: relevant when building the Go toolchain from source.
- FIPS cryptographic-module version: selected separately under supported version-specific controls.

## Compatibility promise and support

- The Go 1 compatibility promise aims for programs written to documented Go 1 APIs to continue compiling and running.
- It has documented limits: security fixes, unspecified behavior, bugs, unsafe, cgo, syscall and operating-system changes, tool interfaces, and implementation details can change.
- Release notes call out known compatibility risks and migration controls.
- Go major releases arrive on a regular cadence and minor releases deliver security and bug fixes.
- The project generally supports the two most recent major Go releases; confirm current policy and patch versions.
- A module's own public API compatibility is the module author's responsibility.
- A new toolchain can build an older language version, but its compiler, runtime, and standard library implementation are still the new release.

## Release-note audit

Read every skipped release and record relevant changes in:

- language syntax and type rules;
- `go` command, modules, workspaces, testing, vet, fix, and telemetry;
- compiler, linker, assembler, cgo, and bootstrap;
- runtime, scheduler, garbage collector, memory, and GODEBUG;
- standard-library new APIs, deprecations, changed defaults, and security behavior;
- supported ports, minimum operating systems, architecture features, and removed platforms;
- experimental `GOEXPERIMENT` features;
- security fixes in minor releases.

Map each item to actual imports, symbols, build flags, deployment targets, or behavior in the repository. Do not copy an entire release checklist when most items are irrelevant.

## go and toolchain directives

- `go` states the module's minimum Go version and controls language and selected command semantics.
- `toolchain` suggests a toolchain for work in the module while retaining the minimum `go` version.
- Dependencies can impose minimum Go requirements that affect selection and upgrades.
- `GOTOOLCHAIN` controls local versus automatic toolchain selection and may make the executing version differ from the initially invoked binary.
- Record the version actually selected by `go version`.
- Change the toolchain first while leaving `go` unchanged to isolate compiler/runtime/library effects.
- Raise `go` later to opt into newer language and command behavior.
- Test downstream consumers before raising a published library's minimum Go version.

## Staged upgrade workflow

1. Start from a clean tree and record all version declarations and CI/deployment images.
2. Run format checks, vet, tests, race tests, integration suites, representative builds, and performance baselines.
3. Introduce the target toolchain in a separate CI job with the existing `go` directive.
4. Fix true incompatibilities and tool failures without opportunistic refactoring.
5. Update pinned generators, analyzers, and build images; regenerate and review outputs.
6. Promote the target toolchain across CI and developer setup.
7. Raise the `go` directive only when the project is ready to require it.
8. Adopt new syntax, APIs, and modernizers in reviewable changes.
9. Upgrade dependencies separately.
10. Roll out binaries gradually and compare operational signals.

For a multi-module repository, repeat directive and consumer checks per module and test without a `go.work` file masking missing published versions.

## Modernization and go fix

- Inspect `go help fix` and available analyzers for the target toolchain.
- Go 1.26 rebuilt `go fix` around analysis-based modernizers and source-level API migrations.
- Establish a clean baseline before running it.
- Scope the command to intended packages and keep mechanical output separate from behavior changes.
- Review every diff for changed comments, build constraints, generated code, exported APIs, error behavior, and version requirements.
- Format, vet, test, and run relevant benchmarks afterward.
- Do not run modernizers on generated files unless the generator or repository owns that workflow.
- A modernization can preserve behavior yet still raise the required language or library version.

## GODEBUG compatibility controls

- GODEBUG settings may restore an older library or runtime behavior during a migration.
- Defaults can depend on the toolchain, module `go` version, build configuration, and `godebug` directives.
- Consult the target release notes and GODEBUG history for exact availability and removal schedule.
- Use a compatibility setting only after reproducing the changed behavior and deciding the old behavior is temporarily required.
- Document owner, reason, scope, tests, removal release, and operational visibility.
- Test with both old and new behavior before removing the control.
- Do not treat GODEBUG as a permanent API or global cure for unrelated failures.

## Experiments and implementation changes

- `GOEXPERIMENT` features are not stable contracts and may change or disappear.
- Record build-time experiment settings in build metadata and deployment documentation.
- Never require an experiment in a portable library without explicit version and platform policy.
- Compiler optimization, escape, inlining, stack allocation, binary layout, scheduler, and GC changes can expose races, unsafe assumptions, or performance shifts.
- Bisect version-dependent regressions with identical source, dependencies, target, and workload.
- Report likely toolchain defects with minimal reproduction and exact environment after ruling out unsupported assumptions.

## Dependencies, generators, and analyzers

- Run `go list -m -u -json all` only when current version discovery is intended and network policy permits it.
- Read dependency release notes and minimum Go requirements.
- Upgrade high-impact dependencies separately, especially networking, database, protobuf, observability, and cgo libraries.
- Update gopls, vet-compatible analyzers, linters, code generators, and mocking tools for the target version.
- Generated diffs may reflect parser, formatter, type-checker, or library changes; review them as source.
- Re-run `go mod tidy`, verify sums, and scan vulnerabilities after dependency changes.
- Keep tool dependencies isolated through the version-appropriate module tool mechanism.

## Platforms, cgo, and assembly

- Check target release notes for added, deprecated, or removed ports and minimum OS versions.
- Build every supported `GOOS/GOARCH` tuple and run on actual targets when behavior matters.
- Review architecture feature defaults and container/VM CPU exposure.
- Rebuild C dependencies and verify external compiler/linker compatibility.
- Recheck cgo pointer, callback, thread, signal, and sanitizer behavior.
- Rebuild and test assembly against the target ABI and assembler.
- Inspect binary-format and linker changes when packaging, signing, symbolization, plugins, or custom linker scripts depend on them.

## Go 1.26 baseline notes

These facts are included to anchor the initial suite and must not be generalized to older module language versions:

- Go 1.26 added expression initialization to the built-in `new`.
- It relaxed a restriction on generic types referring to themselves in type-parameter constraints.
- `go fix` became the home of analysis-based modernizers.
- `go mod init` began choosing an older default `go` version to encourage compatibility with supported releases; set the intended version explicitly afterward.
- `go tool doc` was removed in favor of `go doc`.
- The Green Tea garbage collector became the default implementation, with a temporary opt-out experiment documented for the release.
- The runtime added an experimental goroutine-leak profile behind `GOEXPERIMENT`.
- The standard library added and changed cryptographic, HTTP, errors, logging, networking, and other APIs and defaults.
- Security and bug fixes continued through Go 1.26.5 by the review date.

Read the complete Go 1.26 release notes before upgrading; this list is an orientation, not a substitute.

## Rollout and rollback

- Produce reproducible binaries with embedded build metadata.
- Canary by service, platform, workload, or traffic slice.
- Compare errors, panics, latency, throughput, CPU, heap, GC, goroutines, file descriptors, and downstream load.
- Keep the previous toolchain and artifact available during the observation window.
- Roll back the artifact or toolchain before mixing emergency dependency and source changes.
- Preserve profiles, traces, crash reports, version metadata, and the exact build configuration for diagnosis.
- Remove temporary old-toolchain CI lanes and GODEBUG controls only after the supported window closes.
- Update developer documentation and the module's declared minimum version.

## Official sources

- [Go release history](https://go.dev/doc/devel/release)
- [Go 1.26 release notes](https://go.dev/doc/go1.26)
- [Go 1 compatibility](https://go.dev/doc/go1compat)
- [Go release policy](https://go.dev/doc/devel/release#policy)
- [Go, Backwards Compatibility, and GODEBUG](https://go.dev/doc/godebug)
- [Go modules reference](https://go.dev/ref/mod)
- [Go command documentation](https://pkg.go.dev/cmd/go)
- [Go security policy](https://go.dev/security/policy)
