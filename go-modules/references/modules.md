# Go modules, workspaces, and publishing

Last reviewed: 2026-07-23
Baseline: Go 1.26; command behavior and available directives must be checked against the active toolchain.
Status: Official module-system behavior with operational guidance.

## Contents

1. [Model](#model)
2. [Module files and directives](#module-files-and-directives)
3. [Version selection](#version-selection)
4. [Dependency workflows](#dependency-workflows)
5. [Workspaces](#workspaces)
6. [Private modules and supply chain](#private-modules-and-supply-chain)
7. [Vendoring](#vendoring)
8. [Repository layout](#repository-layout)
9. [Compatibility and major versions](#compatibility-and-major-versions)
10. [Publishing](#publishing)
11. [Diagnostics](#diagnostics)
12. [Official sources](#official-sources)

## Model

- A package is compiled from files in one directory selected for the active build context.
- A module is a versioned collection of packages rooted at a `go.mod`.
- The main module is selected from the working directory or workspace.
- A workspace in `go.work` combines multiple main modules for local development.
- Module paths identify distribution and form the prefix of package import paths.
- The module graph contains module versions; the package graph contains imported packages selected from those modules.
- The Go command downloads module zip files and metadata into caches; builds use package source extracted from selected modules.
- Published module versions are immutable because checksums authenticate content.

## Module files and directives

- `module` declares the module path.
- `go` declares the minimum Go language/toolchain semantics required by the module and influences command behavior.
- `toolchain` suggests a toolchain while preserving the module's minimum `go` version.
- `require` adds a minimum module-version requirement; indirect requirements still participate in graph pruning and selection.
- `replace` substitutes a module version or path in the main module or workspace only. Replacements do not propagate to consumers.
- `exclude` prevents one version from being selected.
- `retract` tells users that versions of the current module should not be used while preserving availability.
- `godebug` sets version-appropriate default compatibility behavior for main packages.
- `tool` records tool packages managed as module dependencies on supported releases.
- `ignore` and other newer directives must be confirmed with the active `go help go.mod` and reference before use.
- `go.sum` records cryptographic checksums for module content and `go.mod` files. It is not a lockfile.
- `go.work.sum` records checksums needed by a workspace beyond its modules' sums.

## Version selection

- Minimal Version Selection chooses the highest required version of each module path in the graph, not the newest version available globally.
- The main module's requirements and replacements control the build list.
- A dependency downgrade may force other downgrades to keep a consistent graph.
- Semantic versions communicate compatibility: v0 is unstable by convention; v1 is the first stable major; v2+ normally appears in the module path.
- Pseudo-versions encode a base version, timestamp, and revision for untagged commits.
- `+incompatible` marks versions from repositories without a compatible module path arrangement.
- Module queries include exact versions, revisions, branches, `latest`, upgrade, patch, and version ranges. Use an explicit query when reproducibility matters.
- The `go` command may switch toolchains under `GOTOOLCHAIN`; record both the invoking and selected versions during diagnosis.

## Dependency workflows

- Add or change a dependency with `go get module-or-package@query`.
- Change the module's Go version deliberately with the version-aware `go get go@version` workflow supported by the active toolchain.
- Use `go mod tidy` to add requirements needed by imports and tests and remove unused requirements and sums.
- Prefer `go mod tidy -diff` for preview on versions that support it.
- Use `go mod download` to populate or inspect cache content without building packages.
- Use `go mod verify` to check cached content against recorded hashes.
- Use `go mod why` to explain why packages or modules are needed.
- Use `go mod graph` and `go list -m -json all` to inspect selection.
- Use `go mod edit` for structured, scriptable edits only when higher-level commands cannot express the change.
- Review unexpected changes caused by lazy loading, graph pruning, test dependencies, tools, or a changed Go version.

## Workspaces

- Use `go work init` and `go work use` for simultaneous development across modules.
- Workspace `use` directives select local module roots.
- Workspace `replace` directives override module resolution across the workspace.
- `go work sync` writes workspace build-list versions back into module requirements; run it only when that synchronization is intended.
- Test each module outside the workspace before release.
- Do not rely on a workspace to publish untagged local dependencies.
- Decide whether `go.work` is shared project configuration or a developer-local file. Avoid committing machine-specific paths.
- A workspace does not merge module identities or release cycles.

## Private modules and supply chain

- Configure `GOPRIVATE` for private path patterns; it provides defaults for proxy and checksum bypass variables.
- Use `GONOPROXY` and `GONOSUMDB` only when their more specific behavior is required.
- Keep the public checksum database enabled for public modules.
- Configure authentication through supported VCS, credential helpers, or `GOAUTH`; never place credentials in module paths or committed environment files.
- Use `GOVCS` to restrict which version-control systems may serve public or private modules.
- Validate proxy and direct-fetch policy in CI, where local credentials and caches differ.
- Treat replacements to forks or local paths as security-relevant changes.
- Check reachable vulnerabilities with the current Go vulnerability tooling.

## Vendoring

- `go mod vendor` creates a vendor tree for packages needed to build and test packages in the main module.
- With appropriate module versions and vendor metadata, the Go command may use vendor mode automatically.
- `vendor/modules.txt` records selected modules and package metadata; do not hand-edit it.
- Regenerate vendor content after relevant module changes and review both additions and removals.
- Vendoring supports reproducible source availability but does not replace vulnerability scanning or license review.
- Workspaces and multiple modules require version-appropriate vendor behavior; check current command documentation.

## Repository layout

- Start a simple library with one module and one package at the repository root.
- Add subpackages for coherent capabilities, not arbitrary layering.
- Put commands in the root for a single command or under `cmd/<name>` for multiple commands and shared packages.
- Use `internal` to enforce import boundaries.
- Use multiple modules only for independent versioning, dependency, or ownership boundaries; each module adds release and tooling overhead.
- Avoid placing a `go.mod` in every service or package without a concrete boundary reason.
- Keep test data under `testdata`, which package discovery ignores.
- Keep examples and reusable libraries importable; keep deployment wiring near commands.

## Compatibility and major versions

- The Go 1 compatibility promise covers source compatibility subject to documented exceptions; module authors still design their own compatibility policy.
- Avoid removing, renaming, or changing exported behavior in minor and patch releases of stable modules.
- Adding a method to a public interface can break external implementations.
- Type aliases can support migrations, but import cycles and method ownership constrain them.
- For v2+, use a `/v2` module-path suffix except for defined special cases.
- A repository subdirectory may host the v2 module, or a major-version branch may keep files at the root; choose one documented release strategy.
- Use deprecation comments beginning with `Deprecated:` and retain working compatibility for the promised window.
- Retract bad published versions instead of deleting or retagging them.

## Publishing

- Confirm the module path matches its public repository and vanity import metadata.
- Ensure all non-standard dependencies are available at published versions; remove local replacements.
- Run tidy, verify, tests, race checks where relevant, vet, and documentation review.
- Test a fresh consumer outside the repository and workspace.
- Tag the commit with the semantic version; prefix the tag with a module subdirectory when the module is not at repository root.
- Never move or rewrite a published tag.
- Trigger discovery with official tooling and allow proxies and pkg.go.dev to observe the version.
- Publish a new version to correct any released content.

## Diagnostics

- "No required module provides package": inspect import path, active module/workspace, version, proxy, and private settings.
- Checksum mismatch: do not bypass it blindly; verify whether a published version was changed or a proxy/cache is compromised.
- Ambiguous import: find multiple modules providing the same package and remove or upgrade the obsolete path.
- Missing `go.sum`: run the command that resolves the required module in a permitted network environment.
- Works only in workspace: remove workspace context and find missing versions or replacements.
- Unexpected upgrade: inspect `go mod graph`, changed `go` version, and the command's version-selection rules.
- Toolchain loop or refusal: inspect `go`, `toolchain`, `GOTOOLCHAIN`, and available toolchain versions.

## Official sources

- [Go Modules Reference](https://go.dev/ref/mod)
- [Managing dependencies](https://go.dev/doc/modules/managing-dependencies)
- [go.mod file reference](https://go.dev/doc/modules/gomod-ref)
- [Multi-module workspaces tutorial](https://go.dev/doc/tutorial/workspaces)
- [Developing and publishing modules](https://go.dev/doc/modules/developing)
- [Organizing a Go module](https://go.dev/doc/modules/layout)
- [Publishing a module](https://go.dev/doc/modules/publishing)
- [Go command module documentation](https://pkg.go.dev/cmd/go)
- [Go vulnerability management](https://go.dev/doc/security/)
