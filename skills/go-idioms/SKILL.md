---
name: go-idioms
description: Write, refactor, document, and review clear idiomatic Go, including naming, formatting, package and API design, error handling, comments, examples, compatibility, static analysis, and safe modernization with gofmt, go vet, and go fix. Use for maintainability, code review, style, public API, documentation, or modernization tasks rather than language-spec or performance investigations.
---

# Go Idioms

Optimize for clarity at the call site, predictable ownership, small APIs, and changes that remain easy to review.

## Establish context

1. Read `go.mod`, `go.work`, package comments, exported declarations, tests, and nearby code.
2. Run `go version` and `go env GOMOD GOWORK GOOS GOARCH`.
3. Identify the supported Go version, public compatibility obligations, generated files, and repository-specific checks.
4. Preserve an established local convention unless it conflicts with correctness or an explicit project rule.

## Use the guide

Read [references/idioms.md](references/idioms.md) before making broad style, API, documentation, error-handling, or modernization changes. It reconciles classic Effective Go advice with modules, generics, modern errors, current tooling, and the Go 1 compatibility model.

## Review or refactor

1. Separate correctness issues from readability suggestions and optional preferences.
2. Prefer package structure and names that make call sites read naturally.
3. Keep exported APIs minimal; avoid premature interfaces, configuration surfaces, and abstraction layers.
4. Make resource ownership and cleanup visible. Accept `context.Context` first when an operation may block or be canceled; never store it in a struct.
5. Return errors instead of logging them at library boundaries. Add context without destroying identity.
6. Write doc comments for exported APIs and non-obvious invariants; write examples when usage is easier to show than describe.
7. Refactor in behavior-preserving slices and keep tests passing between slices.

## Use tools safely

- Run `gofmt` on changed files and `go vet ./...`.
- Use `go doc` to check the public surface and comments.
- Treat `go fix` as a source mutation: confirm the installed version, inspect available modernizers, run only within the requested scope, review the diff, and test afterward.
- Do not use a linter's preference as a language rule. Explain the underlying maintenance benefit.

## Validate

Run focused tests, then `go test ./...`. Add `go test -race ./...` for concurrency-affecting refactors. For public APIs, check downstream compatibility or representative consumers when available.
