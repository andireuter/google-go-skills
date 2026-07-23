# Go toolchain guide

Last reviewed: 2026-07-23
Baseline: Go 1.26; ask the active `go` command for exact flags and defaults.
Status: Official tool behavior plus diagnostic workflow.

## Contents

1. [Installation and environment](#installation-and-environment)
2. [Command map](#command-map)
3. [Build selection](#build-selection)
4. [Builds, runs, and installs](#builds-runs-and-installs)
5. [Inspection and documentation](#inspection-and-documentation)
6. [Generation, formatting, fixes, and analysis](#generation-formatting-fixes-and-analysis)
7. [Caches and reproducibility](#caches-and-reproducibility)
8. [Cross-compilation, cgo, and assembly](#cross-compilation-cgo-and-assembly)
9. [Compiler, linker, and low-level tools](#compiler-linker-and-low-level-tools)
10. [gopls and editors](#gopls-and-editors)
11. [Diagnostics](#diagnostics)
12. [Official sources](#official-sources)

## Installation and environment

- Verify an installation with `go version` and `go env`.
- `GOROOT` identifies the toolchain distribution; do not normally set it manually.
- `GOPATH` holds downloaded source, installed commands, and caches outside module source; it is not the module workspace model.
- `GOENV` identifies the per-user Go environment file. Use `go env -w` sparingly because it affects future projects.
- `GOTOOLCHAIN` controls bundled versus downloadable toolchain selection.
- `GOOS` and `GOARCH` select the target; architecture feature variables refine supported instruction levels.
- `CGO_ENABLED`, compiler variables, and external linker configuration affect cgo builds.
- Record `go env -changed` when diagnosing machine-specific behavior.
- Do not disclose authentication-related environment values.

## Command map

- `go bug`: prepare a toolchain bug report.
- `go build`: compile packages and dependencies.
- `go clean`: remove selected build artifacts or caches; avoid global cleaning without evidence.
- `go doc`: render documentation for packages and symbols.
- `go env`: inspect or set Go environment configuration.
- `go fix`: apply registered source modernizers.
- `go fmt`: run gofmt over packages.
- `go generate`: run source-declared generators.
- `go get`: adjust dependencies, module Go version, and tool dependencies according to current semantics.
- `go install`: compile and install commands or packages according to version rules.
- `go list`: inspect packages, modules, files, dependencies, templates, and JSON metadata.
- `go mod`: maintain modules.
- `go work`: maintain workspaces.
- `go run`: build and run a main package.
- `go telemetry`: inspect or configure Go telemetry.
- `go test`: compile and test packages.
- `go tool`: run bundled tools.
- `go version`: report versions and inspect Go binary version metadata.
- `go vet`: run selected analysis checks.
- Use `go help` for additional topics including build constraints, build modes, caches, environment, file types, modules, authentication, packages, test flags, cgo, private modules, VCS, and proxy protocol.

## Build selection

- A package consists of buildable `.go` files in one directory for the active context.
- `_test.go` files participate only in tests.
- Filename suffixes such as `_GOOS`, `_GOARCH`, and combined forms constrain selection.
- `//go:build` expressions constrain files. Keep any legacy `// +build` form consistent only when supporting older tools that require it.
- cgo import and directives alter file selection and external compilation.
- `go list -json` exposes `GoFiles`, `CgoFiles`, ignored files, imports, errors, and target metadata.
- Package patterns such as `.`, `./...`, `std`, `cmd`, `all`, and `module/...` have precise meanings; confirm before using broad patterns.
- Build tags should describe capabilities or targets, not ad hoc developer preferences.

## Builds, runs, and installs

- `go build` writes a named executable for a command when requested and caches intermediate package results.
- `go run` is for build-and-execute workflows, not deployment artifacts.
- `go install package@version` installs a command without modifying the current module when the versioned form's restrictions are met.
- Use `-trimpath` when reproducible path removal is a requirement and understand its debugging tradeoff.
- Use `-ldflags`, `-gcflags`, and `-asmflags` only with version-matched documentation; internal flags are not stable APIs.
- Build modes vary by platform and cgo configuration.
- Embedded files are selected at compile time through `embed`; verify patterns and absence rules.
- A successful cross-build does not prove runtime behavior on the target.

## Inspection and documentation

- Use `go list -json` or `go list -m -json` as a machine-readable source of project facts.
- Use templates only for compact stable queries; prefer JSON for tooling.
- Use `go doc package.Symbol` for active-version API details.
- Use `go version -m binary` to inspect build and module metadata embedded in a Go binary.
- Use `go env` for derived directories and target values rather than hard-coded paths.
- Use `go tool buildid` and other bundled tools only when their documented purpose matches the investigation.
- Use `go test -x`, `go build -x`, or `-work` to inspect executed steps and temporary work directories.

## Generation, formatting, fixes, and analysis

- `go generate` is not part of `go build`; run it explicitly and only for trusted directives.
- Generators run arbitrary commands with package-specific environment. Pin generator versions through the module's supported tool mechanism or documented installation workflow.
- Generated files should carry the standard generated-code marker and be reproducible.
- `gofmt` is the formatting authority. `go fmt` applies it to packages.
- `go vet` runs selected analyzers and is not a comprehensive linter or proof of safety.
- Go 1.26 modernized `go fix` around analysis-based fixers. It mutates source; inspect help, scope it, and review every diff.
- Some analyzer and generator binaries require a newer toolchain than the application; pin and document tool versions separately.

## Caches and reproducibility

- The build cache keys action inputs and normally requires no manual maintenance.
- Test results may be cached when commands and environment permit. Use `-count=1` only to request re-execution.
- The module cache stores immutable downloaded modules; `go clean -modcache` is disruptive.
- `GOCACHEPROG` and remote-cache behavior are version-sensitive and operationally significant.
- Reproducibility requires pinned source, dependencies, tools, target, relevant environment, and build flags—not merely a warm cache.
- Inspect `go env GOCACHE GOMODCACHE` rather than assuming locations.
- Cache corruption should be demonstrated before cleaning; preserve logs and hashes first.

## Cross-compilation, cgo, and assembly

- Set `GOOS` and `GOARCH` for pure-Go cross-builds and confirm the target is supported by `go tool dist list`.
- Cross-cgo requires a target C compiler, headers, libraries, and correct external-linker configuration.
- cgo calls cross a language and runtime boundary. Keep pointer passing, callback, thread, signal, and allocator rules explicit.
- Use `runtime/cgo.Handle` rather than smuggling Go pointers through C storage.
- Put platform implementations behind constrained files with a portable fallback where possible.
- Go assembly uses architecture-specific Plan 9-derived syntax and ABI conventions. Read the assembler guide and compiler output for the exact toolchain.
- Avoid assembly unless measured need or platform access justifies maintenance across architectures and releases.

## Compiler, linker, and low-level tools

- `go tool compile` and `go tool link` are normally orchestrated by `go build`.
- Compiler diagnostic flags may reveal inlining, escape, bounds-check, or optimization decisions but are unstable implementation interfaces.
- `go tool asm`, `cgo`, `compile`, `cover`, `fix`, `link`, `preprofile`, and `vet` expose bundled low-level operations in Go 1.26; query `go tool` for the actual set.
- `go tool nm`, `objdump`, `addr2line`, `pack`, `buildid`, `trace`, and `pprof` availability can vary by release packaging.
- Do not call internal tools directly in production build scripts when the `go` command provides a supported interface.
- Linker flags and binary-section assumptions may change across releases; check target release notes.

## gopls and editors

- gopls derives package state from the workspace, build flags, environment, and module graph.
- Keep gopls compatible with the Go versions and module features in use.
- Diagnose editor-only errors by comparing its environment and workspace root with command-line `go list`.
- Configure build tags consistently between editor, tests, and CI.
- Use gopls for navigation, rename, imports, diagnostics, code actions, and formatting; review semantic refactors like any source mutation.
- Large or multi-module repositories may need explicit workspace configuration to avoid loading unrelated trees.

## Diagnostics

- "package not in std": inspect import path, module graph, and toolchain version.
- "build constraints exclude all Go files": inspect target tuple, tags, suffixes, cgo, and generated files.
- "requires go >= X": distinguish toolchain availability from the module's language directive.
- Works in editor but not CI: compare `go env`, workspace root, build tags, tool versions, and generated files.
- Linker or cgo failure: capture the external compiler/linker command and target libraries.
- Stale generated output: identify the generator version and reproduce from a clean checkout.
- Nondeterministic build: compare source, dependency sums, toolchain, environment, paths, timestamps, cgo inputs, and flags.

## Official sources

- [Command go](https://pkg.go.dev/cmd/go)
- [Go command documentation index](https://pkg.go.dev/cmd)
- [Go environment variables](https://pkg.go.dev/cmd/go#hdr-Environment_variables)
- [Build constraints](https://pkg.go.dev/cmd/go#hdr-Build_constraints)
- [Go assembler guide](https://go.dev/doc/asm)
- [cgo command](https://pkg.go.dev/cmd/cgo)
- [gopls documentation](https://go.dev/gopls/)
- [Installing Go](https://go.dev/doc/install)
- [Go release notes](https://go.dev/doc/devel/release)
