# Modern idiomatic Go

Last reviewed: 2026-07-23
Baseline: Go 1.26; preserve the project's declared minimum version.
Status: Conventions and design guidance unless tied to a cited tool or package contract.

## Contents

1. [Source hierarchy](#source-hierarchy)
2. [Formatting and names](#formatting-and-names)
3. [Packages and files](#packages-and-files)
4. [API design](#api-design)
5. [Interfaces and generics](#interfaces-and-generics)
6. [Errors and cleanup](#errors-and-cleanup)
7. [Context and concurrency](#context-and-concurrency)
8. [Comments and documentation](#comments-and-documentation)
9. [Testing for maintainability](#testing-for-maintainability)
10. [Refactoring and review](#refactoring-and-review)
11. [Official tools](#official-tools)
12. [Official sources](#official-sources)

## Source hierarchy

- Treat the language specification and package documentation as authoritative for behavior.
- Treat release notes as authoritative for version changes and migration controls.
- Use Effective Go for enduring core-language idioms, but not as a complete modern guide: it predates modules, generics, and many library additions.
- Use standard-library source and examples as design evidence, not as a rule that every internal implementation must copy.
- Follow repository-specific contribution and style rules when they are more specific.

## Formatting and names

- Run `gofmt`; do not hand-maintain visual alignment or a separate formatting style.
- Use short names in small scopes and descriptive names where lifetime or scope is larger.
- Use `MixedCaps`, preserve common initialisms consistently, and avoid encoding types into names.
- Choose short, lower-case, single-word package names that make selectors read naturally.
- Avoid package-name repetition in exported identifiers: prefer `http.Client`-style names over redundant prefixes.
- Name one-method behavioral interfaces with an appropriate `-er` form when it reads naturally.
- Avoid `Get` in simple getter names; use `SetX` for setters when mutation is necessary.
- Name errors by meaning and keep sentinel errors rare and stable.
- Use comments to explain why, invariants, ownership, units, or surprising tradeoffs—not to restate syntax.

## Packages and files

- Give a package one coherent responsibility and keep its public surface smaller than its implementation.
- Put commands in `cmd/<name>` when a module contains multiple binaries or shared packages.
- Use `internal` to enforce repository or subtree boundaries.
- Avoid catch-all packages such as `util`, `common`, or `helpers`; name the capability.
- Keep executable wiring near `main` and domain logic in importable packages.
- Avoid package-level mutable state. When unavoidable, make initialization, concurrency, and test reset behavior explicit.
- Do not split files merely by type if workflow or responsibility gives a clearer grouping.
- Keep generated code clearly marked and regenerate it rather than manually editing it.
- Avoid import cycles by moving stable abstractions toward consumers or extracting a truly independent concept.

## API design

- Design from caller use cases and failure modes before choosing exported identifiers.
- Make the zero value useful when practical; otherwise provide a constructor and reject invalid values early.
- Return concrete types so APIs can grow methods without forcing callers through a broad interface.
- Accept the narrowest behavior needed at the boundary.
- Keep constructors simple. Use configuration structs when options form a coherent validated set; use functional options only when their flexibility justifies added complexity.
- Do not expose fields that would prevent preserving invariants in future releases.
- State ownership of slices, maps, byte buffers, readers, writers, callbacks, and returned views.
- Use `io.Reader`, `io.Writer`, and small standard interfaces at streaming boundaries.
- Avoid boolean parameters whose meaning is unclear at the call site; use named options, distinct methods, or an enum-like defined type.
- Express units in names or defined types when ambiguity is costly.
- Preserve backward compatibility for published v1+ modules; additions can still break users through interface growth, embedding, reflection, or behavior changes.

## Interfaces and generics

- Define interfaces where they are consumed, not preemptively beside implementations.
- Keep test seams aligned with real architectural boundaries.
- Do not return an interface merely to hide a concrete type.
- Add compile-time interface assertions only when intended conformance is important and non-obvious.
- Use a function type instead of an interface for a single injected operation when it is simpler.
- Use generics for uniform algorithms or containers, not to simulate inheritance or erase meaningful differences.
- Keep constraints minimal and name reusable constraints only when they form part of a real vocabulary.
- Prefer a concrete implementation over a generic abstraction when only one type is used.
- Judge generic APIs at their call sites, including inference, error messages, documentation, and discoverability.

## Errors and cleanup

- Return errors to the layer that can decide policy; libraries should not both log and return the same error.
- Add operation and resource context while preserving identity with `%w` when callers need it.
- Use `errors.Is` and `errors.As`; do not parse strings.
- Create sentinels only when callers need a stable branch. Prefer typed errors when structured data is part of the contract.
- Keep the successful path visually straight by returning early on errors.
- Defer cleanup immediately after acquisition when function scope matches resource lifetime.
- Handle close, flush, commit, and rollback errors when they affect correctness.
- Avoid panic for ordinary invalid input or environmental failure.
- Recover only at a boundary that can restore a valid invariant and produce a useful diagnostic.
- Do not hide partial success; document counts and errors for partial I/O or batch operations.

## Context and concurrency

- Put `context.Context` first, do not store it, and never pass nil.
- Do not add context to pure computation solely for consistency.
- Give every goroutine an owner, stop condition, and error path.
- Keep synchronization private to the type or component that owns the invariant.
- Do not expose channels unless channel ownership is intentionally part of the API.
- Avoid starting background goroutines in library constructors unless lifecycle and shutdown are explicit.
- Prefer synchronous APIs when callers can choose concurrency themselves.
- State whether methods are safe for concurrent use.

## Comments and documentation

- Start every exported declaration's doc comment with the declared name or a natural grammatical form recognized by Go documentation.
- Give each package a package comment that explains purpose, model, and important constraints.
- Put package comments in one clear location; use a separate `doc.go` only when it improves organization.
- Document semantics the type system cannot express: nil behavior, ownership, concurrency, blocking, ordering, units, errors, and compatibility.
- Use headings, links, lists, and preformatted blocks supported by Go doc comments; avoid raw presentation markup.
- Write runnable examples for common API use and edge behavior. Example output turns an example into a test.
- Check rendered documentation with `go doc` and pkg.go.dev conventions.

## Testing for maintainability

- Test exported behavior, important internal invariants, and regression cases.
- Prefer deterministic dependency injection to global replacement or timing sleeps.
- Use table tests when cases share structure and remain readable.
- Give failures inputs, got, and want in a consistent order.
- Use helpers only when they improve failure location and remove meaningful repetition.
- Keep golden files reviewable and update them through an explicit workflow.
- Avoid mocks that reproduce an entire dependency. Fake the smallest boundary needed.

## Refactoring and review

- Separate formatting, mechanical modernization, API changes, and behavior changes when practical.
- Establish tests before moving responsibilities.
- Preserve error identity, nil behavior, ordering, concurrency guarantees, and allocation-sensitive contracts.
- Review call sites, not only definitions.
- Flag correctness, security, and compatibility issues separately from optional preferences.
- Explain the consequence of a review finding and propose the smallest safe change.
- Remove dead abstractions after migration; do not leave two competing patterns without a transition reason.

## Official tools

- `gofmt` defines formatting.
- `go vet` reports selected suspicious constructs; a clean run is not proof of correctness.
- `go doc` inspects version-matched documentation.
- `go fix` applies version-specific modernizers and mutates source. Run it only on a clean, scoped tree, review the diff, and test.
- gopls provides editing, navigation, diagnostics, and refactoring based on the active build context.
- Third-party linters are project policy, not language authorities.

## Official sources

- [Effective Go](https://go.dev/doc/effective_go)
- [Go Doc Comments](https://go.dev/doc/comment)
- [How to Write Go Code](https://go.dev/doc/code)
- [Organizing a Go module](https://go.dev/doc/modules/layout)
- [Go command documentation](https://pkg.go.dev/cmd/go)
- [Go 1.26 release notes: modern go fix](https://go.dev/doc/go1.26)
- [The Go Programming Language Specification](https://go.dev/ref/spec)
