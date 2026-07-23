---
name: go-upgrades
description: Plan, implement, and validate Go language, toolchain, module-version, and standard-library upgrades, including the Go 1 compatibility promise, go and toolchain directives, release notes, deprecations, experiments, modernizers, migration sequencing, GODEBUG compatibility controls, and supported-release policy. Use when changing Go versions or adapting code to release-specific behavior.
---

# Go Upgrades

Upgrade the toolchain, module language version, dependencies, and source behavior as separate observable steps.

## Inventory

1. Record the current and target `go version`.
2. Read every `go.mod`, `go.work`, CI image, container file, bootstrap configuration, and deployment runtime.
3. Run `go env GOTOOLCHAIN GOOS GOARCH CGO_ENABLED GOMOD GOWORK GOEXPERIMENT`.
4. Identify supported platforms, cgo or assembly, generators, analyzers, vendoring, and public compatibility obligations.
5. Capture a clean baseline from tests, race checks, benchmarks, binaries, and production signals appropriate to the change.

## Use the guide

Read [references/upgrades.md](references/upgrades.md) for compatibility guarantees and limits, release-note review, supported releases, `go` and `toolchain` directives, dependency sequencing, `go fix`, `GODEBUG`, experiments, standard-library changes, cgo and platform risks, and rollback.

## Upgrade in stages

1. Read the release notes for every skipped major Go release and relevant minor security releases.
2. Upgrade the toolchain in CI and development while keeping the module language version unchanged; run the full validation matrix.
3. Update generators, analyzers, and tools, then regenerate and review diffs.
4. Update the module `go` directive deliberately and adopt newly available language or library behavior separately.
5. Run applicable `go fix` modernizers only after establishing a clean baseline; inspect every source change.
6. Upgrade dependencies independently so toolchain regressions remain distinguishable from module changes.
7. Use `GODEBUG` compatibility settings only as temporary, documented migration controls with an owner and removal target.

## Validate and roll out

- Run formatting, vet, tests, race tests, fuzz seeds, integration tests, and representative builds for all targets.
- Compare benchmarks, profiles, binary properties, and production canary signals when runtime or compiler changes matter.
- Test modules both inside and outside workspaces.
- Document minimum supported Go version, deployment prerequisites, known behavior changes, rollback steps, and temporary compatibility settings.

## Freshness rules

Always recheck the current release history, target release notes, package docs, security notices, and GODEBUG documentation. Label experiments and never present a planned future default as a stable guarantee.
