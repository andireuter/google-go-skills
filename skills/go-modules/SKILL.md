---
name: go-modules
description: Create, diagnose, and maintain Go packages, modules, workspaces, dependencies, go.mod, go.sum, private-module access, proxies, authentication, project layouts, semantic import versioning, compatibility, vendoring, and module publishing. Use when Go dependency resolution, module graphs, repository layout, releases, or workspace behavior is central.
---

# Go Modules

Treat `go.mod` and `go.sum` as tool-managed declarations of the selected module graph, and treat published versions as immutable.

## Inspect before changing

1. Run `go version`.
2. Read all relevant `go.mod`, `go.sum`, `go.work`, and `vendor/modules.txt` files.
3. Run `go env GOMOD GOWORK GOPROXY GOPRIVATE GONOPROXY GONOSUMDB GOSUMDB GOVCS`.
4. Use `go list -m -json all`, `go mod graph`, `go mod why -m`, and `go mod download -json` selectively to explain the current graph.
5. Identify module boundaries, nested modules, replacements, excludes, retractions, tool dependencies, and private-module rules.
6. Never print credentials, tokens, or credential-helper output.

## Use the guide

Read [references/modules.md](references/modules.md) for module structure, Minimal Version Selection, directives, workspaces, dependency changes, private modules, vendoring, layouts, compatibility, major versions, and publishing.

## Make controlled changes

1. State the desired graph or release outcome before running a mutating command.
2. Prefer `go get module@version` for dependency and Go-version changes, and `go mod tidy` for reconciling requirements with imports.
3. Use `go work` for simultaneous local work across modules; do not commit a personal workspace unless the repository intends to share it.
4. Use `replace` for deliberate local or forked development, not as an unpublished dependency mechanism.
5. Review changes to both `go.mod` and `go.sum`; explain unexpected transitive movement.
6. Preserve the supported Go version unless the task explicitly changes it.

## Validate

- Run `go mod tidy -diff` when supported before applying tidy.
- Run `go mod verify`.
- Run `go list -deps ./...` and the relevant tests.
- Test outside a workspace before publishing so hidden local replacements do not mask missing versions.
- For releases, verify tag placement, semantic version, module path, major-version suffix, license, package docs, and a clean consumer install.

## Freshness rules

Recheck the current modules reference and `go help` for version-sensitive command behavior. Never infer a module's latest or safe version without current authoritative package and vulnerability information.
