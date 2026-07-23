---
name: go-toolchain
description: Install, configure, build, run, inspect, and diagnose Go projects with the official toolchain, including go commands, help topics, environment variables, caches, build constraints, code generation, documentation, cross-compilation, compiler and linker tools, cgo, assembler, ports, telemetry, and gopls. Use when command behavior, build configuration, platform targeting, or tool output is central.
---

# Go Toolchain

Prefer the installed tool's own help and version-matched documentation over remembered flags.

## Discover the environment

1. Run `go version` and `go env GOROOT GOPATH GOENV GOTOOLCHAIN GOOS GOARCH CGO_ENABLED GOMOD GOWORK`.
2. Read `go.mod`, `go.work`, build scripts, CI configuration, `//go:build` lines, filename suffixes, and generated-code directives.
3. Run `go env -changed` when environment drift is plausible.
4. Identify whether a toolchain is local, auto-downloaded, containerized, or pinned by the module.

## Use the guide

Read [references/toolchain.md](references/toolchain.md) for the command map, build selection, caches, environment, generation, inspection, cross-compilation, cgo, assembler, compiler/linker tools, telemetry, and gopls.

## Choose commands

1. Run `go help <command-or-topic>` before using unfamiliar or version-sensitive flags.
2. Use `go list -json` to inspect packages and files rather than guessing build selection.
3. Separate build errors, test failures, toolchain-version failures, dependency failures, and platform failures.
4. Prefer package patterns scoped to the task before `./...`.
5. Do not clean global caches as a first response; cache deletion destroys useful evidence and makes builds slower.
6. Treat `go generate`, `go fix`, `go mod tidy`, `go get`, and some tool invocations as source mutations. Review their outputs and diffs.
7. Keep cgo and assembly paths isolated, documented, and guarded by correct build constraints.

## Verify

- Build the affected packages for the host.
- Test the actual target tuple when cross-platform behavior matters.
- Use `go vet`, `go tool` diagnostics, or gopls only for the question they can answer.
- Confirm generated output is reproducible and checked in only when the repository expects it.
- Report the exact Go version, target, command, and first actionable error when handing off a failure.
