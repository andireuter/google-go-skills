---
name: go-applications
description: Design and implement Go applications with the standard library, including package selection, I/O, files, encodings, JSON, templates, logging, time, context, processes, command-line programs, HTTP clients and servers, REST services, graceful shutdown, and database/sql. Use for application architecture and standard-package integration rather than language syntax or module mechanics.
---

# Go Applications

Prefer the standard library when it satisfies the requirement, while preserving the architecture and dependencies of an existing project.

## Inspect the application

1. Read `go.mod`, `go.work`, entry points, internal packages, configuration, tests, and deployment code.
2. Run `go version` and `go env GOOS GOARCH GOMOD GOWORK CGO_ENABLED`.
3. Identify process boundaries, data ownership, cancellation paths, timeouts, trust boundaries, persistence, and shutdown behavior.
4. Check existing frameworks and packages before proposing replacements.

## Load the right reference

- Read [references/standard-library.md](references/standard-library.md) to select standard packages and respect their core contracts.
- Read [references/services-and-data.md](references/services-and-data.md) for HTTP, JSON, templates, context, commands, processes, `database/sql`, transactions, connection pools, and graceful shutdown.
- Resolve exact symbols with `go doc <package-or-symbol>` or the version-matched package page.

## Design

1. Keep domain logic independent from transports, storage drivers, environment access, and process exit.
2. Pass dependencies explicitly; avoid mutable package globals.
3. Pass `context.Context` as the first parameter across cancellable boundaries and never store it for later use.
4. Define timeouts, size limits, retry ownership, idempotency, and cleanup at external boundaries.
5. Stream large data with `io.Reader` and `io.Writer` rather than loading it all into memory.
6. Return structured errors internally and translate them once at the application boundary.
7. Use parameterized SQL and transaction methods on `*sql.Tx`; never mix transaction and pool operations unintentionally.
8. Shut down by stopping intake, canceling work, draining within a deadline, and closing owned resources.

## Verify

- Format and test the changed packages.
- Use `httptest`, temporary directories, fake clocks or dependencies, and disposable databases where appropriate.
- Run race tests for shared-state or shutdown changes.
- Test malformed and oversized inputs, cancellation, partial I/O, unavailable dependencies, transaction rollback, and repeated shutdown.
- Recheck security-sensitive HTTP, template, URL, SQL, and cryptography behavior with current official documentation.
