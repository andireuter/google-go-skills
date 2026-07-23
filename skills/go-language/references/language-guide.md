# Go language guide

Last reviewed: 2026-07-23
Baseline: Go 1.26; verify version-marked features against the module's `go` directive.
Status: Specification-backed unless labeled convention or implementation detail.

## Contents

1. [Authority and versioning](#authority-and-versioning)
2. [Source, tokens, and declarations](#source-tokens-and-declarations)
3. [Types and values](#types-and-values)
4. [Constants and conversions](#constants-and-conversions)
5. [Composite data](#composite-data)
6. [Functions and methods](#functions-and-methods)
7. [Interfaces](#interfaces)
8. [Generics](#generics)
9. [Expressions and statements](#expressions-and-statements)
10. [Errors, defer, panic, and recover](#errors-defer-panic-and-recover)
11. [Reflection and unsafe](#reflection-and-unsafe)
12. [Correctness checklist](#correctness-checklist)
13. [Official sources](#official-sources)

## Authority and versioning

- Use the language specification for syntax, typing, evaluation, initialization, and built-in behavior.
- Use package documentation for library contracts. A common idiom is not a language guarantee.
- Use the memory model for inter-goroutine observation and synchronization.
- Treat compiler escape, layout, inlining, scheduling, and allocation choices as implementation details unless an API explicitly promises them.
- The installed toolchain may compile several language versions. The `go` directive selects the language version for packages in a module.
- Check version annotations in the specification and release notes before using newer syntax or built-ins.

## Source, tokens, and declarations

- Go source is UTF-8. Identifiers are Unicode letters and digits; export is determined by an initial Unicode upper-case letter.
- Semicolons are inserted lexically. Keep opening braces on the same line as the controlling declaration or statement.
- Package clauses precede imports and top-level declarations. Import paths identify packages; package names are local identifiers.
- Distinguish declaration from assignment. `:=` declares at least one new non-blank variable in the current scope and may reassign other variables already declared in that scope.
- Track scope precisely: package block, file block for imports, function scopes, statement scopes, and scopes introduced by `if`, `for`, `switch`, and clauses.
- Initialization follows dependency order, then file order chosen by the compiler from files presented to it. Do not encode correctness in the lexical order of separate files.
- Package initialization completes before importing packages can initialize. All `init` functions run before `main`.
- Use blank imports only for an intentional initialization side effect and document why it is required.
- Treat `//go:` directives as toolchain interfaces with exact placement and syntax requirements.

## Types and values

- Distinguish defined types, aliases, and unnamed types. Defined types are distinct even when their underlying types match.
- Assignment requires identity or assignability, not merely similar representation.
- Every variable has a zero value. Decide whether that zero value is useful, invalid-but-detectable, or dangerous, and document non-obvious cases.
- Numeric types do not convert implicitly. Make narrowing, signedness, and architecture-dependent `int` or `uintptr` decisions explicit.
- Strings are immutable byte sequences, usually UTF-8 by convention rather than guarantee. Indexing yields bytes; ranging decodes runes and reports byte indexes.
- Function, map, slice, channel, pointer, and interface values can be nil. Their permitted nil operations differ.
- Interface nilness contains both dynamic type and dynamic value. An interface holding a typed nil pointer is not itself nil.
- Values copied into interfaces may be copied; pointer receivers and addressability determine method availability.
- Type assertions inspect the dynamic type. Prefer the two-result form when failure is expected.
- Comparability is type-specific. Slices, maps, and functions are not comparable except to nil; interfaces panic on equality when their dynamic values are not comparable.

## Constants and conversions

- Constants may be untyped and have higher precision than machine numeric types.
- A constant receives a concrete type when context requires it; verify representability at that point.
- Conversions change type according to specification rules; they do not validate semantic range or encoding.
- Converting between strings and byte or rune slices has defined content behavior and usually allocates; confirm performance separately.
- Floating-point conversion and comparison require explicit tolerance and exceptional-value policy when used for measurements or external data.
- Avoid converting integers to strings when the intent is decimal formatting; use `strconv`.

## Composite data

- Arrays are values whose length is part of the type. Assignment copies the entire array.
- Slices are descriptors over backing arrays. Copies can alias the same elements; append may reuse or replace the backing array.
- State whether functions retain a caller-provided slice, mutate elements, or return aliases.
- Use full slice expressions when limiting capacity prevents accidental overwrite through append.
- A nil slice and empty non-nil slice both have length zero but may serialize differently.
- Maps are reference-like descriptors. A nil map can be read but not assigned into. Iteration order is unspecified.
- Test presence with the comma-ok form when the element zero value is meaningful.
- Concurrent map access requires synchronization unless all goroutines only read after publication.
- Struct equality is available only when all fields are comparable. Field tags are part of the struct type and are interpreted by packages, not by the language.
- Embedded fields promote names but do not create inheritance. Resolve ambiguity and API exposure deliberately.
- Channels have element type and direction. A nil channel blocks forever; a closed channel receives zero values with `ok == false`; sending to or closing a closed channel panics.

## Functions and methods

- Functions are first-class values and closures capture variables, not snapshots, unless a new value is explicitly introduced.
- Multiple results are ordinary tuple-like assignment operands; use them for values plus status or error.
- Named results are variables in the function scope. Use them when they clarify contracts, not merely to enable bare returns.
- Deferred-call arguments are evaluated when `defer` executes; deferred functions run in last-in-first-out order when the surrounding function returns.
- Method receivers are ordinary parameters with method-set rules. Choose pointer receivers for mutation, non-copyable state, or consistency across a type's method set.
- A value may call an addressable pointer-receiver method through compiler shorthand, but interface method sets do not receive that shorthand.
- Method values bind a receiver; method expressions leave the receiver explicit.
- Variadic parameters are slices inside the function. Passing an existing slice with `...` shares its elements for the call.

## Interfaces

- Define interfaces at the consuming boundary when possible.
- Keep interfaces focused on the behavior actually required.
- Return concrete types unless callers need multiple implementations behind a stable abstraction.
- Document semantic contracts that signatures cannot express: partial writes, concurrency safety, ownership, blocking, and error identity.
- Do not add an interface solely for mocking; a function value or small boundary may be simpler.
- Type switches branch on dynamic types. Handle nil and unexpected implementations deliberately.
- Interface satisfaction is implicit. Add compile-time assertions only when they communicate an important intended relationship.

## Generics

- Use type parameters for algorithms and data structures whose operations are genuinely uniform across a type set.
- A constraint is an interface describing permitted type arguments; ordinary value interfaces and constraint-only interfaces serve different roles.
- `any` means no operation beyond those available for all types. `comparable` permits equality and map keys.
- Approximation terms such as `~T` admit defined types with underlying type `T`.
- Union terms describe alternatives in type sets. Keep constraints readable and minimal.
- Type inference uses function arguments and constraint relationships; specify type arguments when inference is unclear or produces the wrong API.
- Avoid generic interfaces that obscure simpler concrete or behavioral designs.
- Remember that operations are permitted only when valid for every type in the constraint's type set.
- Confirm generic alias, self-referential constraint, built-in, and iterator-related behavior against the module language version.

## Expressions and statements

- Evaluation order is specified for function calls, method calls, and communication operands within an expression, but do not depend on unspecified ordering between unrelated operations.
- Short-circuit `&&` and `||` evaluate left to right.
- `if`, `for`, and `switch` may introduce scoped initialization variables.
- `for` is the only loop statement. Range behavior depends on the ranged expression and the module language version.
- Map range order is unspecified and may vary during one process.
- `switch` cases do not fall through by default. `fallthrough` is explicit and restricted.
- Type switches refine the declared variable's type within single-type cases.
- `select` chooses among ready communications pseudo-randomly; a default clause makes it non-blocking.
- Labels apply to break, continue, and goto under specification restrictions. Prefer structured control flow.

## Errors, defer, panic, and recover

- `error` is a conventional interface. Nil means success unless an API documents otherwise.
- Return errors for expected operational failure; reserve panic for violated internal invariants or unrecoverable initialization where the package contract supports it.
- Add context with `%w` when callers should retain error identity.
- Use `errors.Is` and `errors.As` rather than equality or type assertions across wrapped chains.
- Do not inspect error strings for program logic.
- Check cleanup errors when they can affect correctness, especially buffered writes and transactions.
- Recover only in the same goroutine as the panic and only at a boundary that can restore a valid contract.
- Convert panic to error only when the boundary documents that behavior and preserves diagnostic context.

## Reflection and unsafe

- Use reflection when type information is necessarily dynamic, such as serialization or framework boundaries.
- Check `reflect.Value` validity, kind, addressability, settability, and nil rules before operations that can panic.
- Prefer `TypeFor[T]` or direct typed APIs when available for the supported version.
- Cache reflection metadata only after measuring and make caches concurrency-safe.
- Use `unsafe` only for a documented systems requirement that cannot be met safely.
- Keep unsafe operations small, test architecture assumptions, respect pointer-liveness rules, and never treat `uintptr` as a durable pointer.
- Recheck `unsafe` package documentation for the exact compiler version; its valid patterns are narrower than what may appear to work.

## Correctness checklist

- Confirm language version and target architecture.
- Check nil, zero, empty, boundary, overflow, and malformed cases.
- Check slice and map aliasing and retention.
- Check method sets, interface nilness, and comparability.
- Check cleanup on every return path.
- Check goroutine termination and memory-model synchronization.
- Run formatting, tests, vet, and the race detector where applicable.

## Official sources

- [The Go Programming Language Specification](https://go.dev/ref/spec)
- [The Go Memory Model](https://go.dev/ref/mem)
- [Go release notes](https://go.dev/doc/devel/release)
- [Builtin package documentation](https://pkg.go.dev/builtin)
- [reflect package](https://pkg.go.dev/reflect)
- [unsafe package](https://pkg.go.dev/unsafe)
