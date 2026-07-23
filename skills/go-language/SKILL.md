---
name: go-language
description: Apply the Go language specification and memory model to implement, explain, or review Go syntax, types, constants, expressions, control flow, functions, methods, interfaces, generics, reflection, errors, goroutines, channels, synchronization, and unsafe operations. Use for source-level language questions and correctness work; use a more specialized Go skill for modules, tooling, tests, applications, performance, security, or upgrades.
---

# Go Language

Use the language specification as the authority for language guarantees and the memory model as the authority for cross-goroutine visibility.

## Start with project context

1. Run `go version`.
2. Read the nearest `go.mod` and `go.work`, if present.
3. Run `go env GOOS GOARCH GOMOD GOWORK CGO_ENABLED`.
4. Search for build constraints, filename suffix constraints, generated-code notices, and existing package conventions.
5. Treat the `go` directive as the language version for the module. Do not assume the installed toolchain makes newer syntax legal.

## Load the right reference

- Read [references/language-guide.md](references/language-guide.md) for lexical rules, declarations, types, generics, interfaces, expressions, statements, functions, methods, reflection, errors, and `unsafe`.
- Read [references/concurrency.md](references/concurrency.md) for goroutines, channels, synchronization, atomics, cancellation, ownership, and happens-before reasoning.
- Read both when a language feature crosses a goroutine boundary or when type design affects concurrency.

## Implement or explain

1. State whether a conclusion is a specification guarantee, a standard-library contract, an implementation detail, or a convention.
2. Prefer the smallest type and control-flow design that expresses the invariant.
3. Preserve zero-value usefulness where practical.
4. Make aliasing, ownership, nil behavior, and lifetime explicit when they affect correctness.
5. Keep interfaces consumer-owned and small; accept interfaces and return concrete types unless the existing API requires otherwise.
6. Use generics only when one implementation genuinely serves multiple types without hiding useful type-specific behavior.
7. Propagate errors with useful context and preserve error identity when callers need `errors.Is` or `errors.As`.
8. Define goroutine termination, cancellation, channel ownership, and synchronization before launching concurrent work.

## Verify

- Format changed Go files with `gofmt`.
- Run the narrowest relevant `go test` first, then `go test ./...` when scope permits.
- Run `go vet ./...` for source changes.
- Run `go test -race ./...` when concurrency is changed and the platform supports it.
- Compile examples against the module's declared language version, not only the newest installed toolchain.

## Freshness rules

- Resolve exact identifiers with `go doc` or the version-matched package documentation.
- Recheck release notes before using features newer than the module's `go` directive.
- Treat experimental `GOEXPERIMENT` behavior as non-portable and label it explicitly.
