# Go services, commands, and data access

Last reviewed: 2026-07-23
Baseline: Go 1.26; confirm exact HTTP, URL, TLS, logging, and database APIs against the target release.
Status: Application design guidance grounded in standard-library contracts.

## Contents

1. [Application boundaries](#application-boundaries)
2. [Configuration and commands](#configuration-and-commands)
3. [I/O and filesystem work](#io-and-filesystem-work)
4. [JSON and templates](#json-and-templates)
5. [HTTP servers](#http-servers)
6. [HTTP clients](#http-clients)
7. [Context, retries, and shutdown](#context-retries-and-shutdown)
8. [Structured logging](#structured-logging)
9. [Relational databases](#relational-databases)
10. [Transactions and connections](#transactions-and-connections)
11. [Testing](#testing)
12. [Official sources](#official-sources)

## Application boundaries

- Keep domain operations independent from HTTP, SQL drivers, environment variables, process exit, and global logging.
- Build dependencies in the executable entry point and pass them into components.
- Define interfaces at the consuming boundary only when multiple implementations or test seams justify them.
- Translate external inputs into validated domain values once.
- Translate domain errors into process exit codes, HTTP statuses, or database policy once at the outer boundary.
- Make ownership of listeners, clients, pools, files, timers, and goroutines explicit.

## Configuration and commands

- Parse flags with `flag` for simple commands; preserve an existing command framework when already adopted.
- Read environment variables in wiring code, validate all configuration before serving work, and avoid package-level environment reads.
- Keep secrets out of flags and logs when process listings or telemetry could expose them.
- Use `os.Exit` only from the outermost command path; deferred cleanup does not run after it.
- Send ordinary output and diagnostics to deliberate writers so commands are testable.
- Define exit codes and signal behavior as part of the command contract.
- Use `exec.CommandContext` or the supported equivalent for cancellable subprocesses.
- Pass argument vectors directly; invoke a shell only when shell semantics are explicitly required.
- Bound captured subprocess output and handle pipes concurrently to avoid deadlocks.

## I/O and filesystem work

- Accept `io.Reader` and `io.Writer` at streaming boundaries.
- Handle partial reads and writes according to interface contracts.
- Buffer when it reduces syscall or parsing overhead, and always flush when required.
- Set scanner token limits before processing large or adversarial records.
- Use `io.LimitReader` or explicit counting for untrusted bodies and files.
- Use `fs.FS` for read-only logical file trees and `os` for host mutations.
- Use `path` for slash-separated logical paths and `filepath` for host paths.
- Resolve and validate extraction paths before writing archive entries.
- Write critical files through a temporary file, flush and close, set permissions, then rename according to platform durability requirements.
- Clean up temporary resources on every failure path.

## JSON and templates

- Choose streaming `json.Decoder`/`Encoder` for streams and bounded `Marshal`/`Unmarshal` for in-memory values.
- Decide whether unknown fields, duplicate keys, large numbers, nulls, and trailing data are accepted.
- Use `json.Number` or typed fields when floating-point conversion would lose integer precision.
- Do not expose persistence or internal structs automatically as public wire contracts.
- Treat tags as compatibility surface.
- Use `html/template` for HTML and `text/template` only for non-HTML text.
- Keep template source trusted. Pass untrusted values as data so contextual escaping applies.
- Avoid constructing trusted template types from untrusted content.
- Parse templates during startup and fail before serving requests.

## HTTP servers

- Build an explicit `http.Server` and handler tree.
- Set appropriate read-header, read, write, idle, and total-operation deadlines for the deployment.
- Limit request bodies before decoding.
- Validate method, content type, path, query, headers, and host according to the route contract.
- Return consistent content types and structured error bodies without leaking internal details.
- Treat request bodies as streams and close them according to server-side contract.
- Put authentication, authorization, request IDs, limits, recovery, and logging in narrowly scoped middleware.
- Recover panics only at the transport boundary and terminate the affected request with a safe response.
- Do not expose diagnostic handlers on the public mux without access controls.
- Configure TLS from current guidance rather than copying old cipher lists or version floors.

## HTTP clients

- Reuse `http.Client` and `Transport`; they maintain connection pools and are safe for concurrent use as documented.
- Give clients a total timeout or ensure all calls have context deadlines and phase-specific transport limits.
- Always close response bodies; read or drain only when reuse and size policy make it safe.
- Check status codes before decoding success payloads.
- Limit response bodies and decompression expansion.
- Define redirect policy, credential forwarding, proxy behavior, and allowed schemes and hosts.
- Use `NewRequestWithContext` or the supported context-aware API.
- Retry only idempotent or explicitly replayable operations, with bounded attempts, backoff, jitter, and one clear retry owner.
- Respect server rate-limit and retry guidance without accepting unbounded waits.

## Context, retries, and shutdown

- Pass a request context through all blocking I/O.
- Derive narrower deadlines at external calls when the remaining request budget permits.
- Do not store request contexts for background work.
- On shutdown, stop accepting work, mark unready, cancel the application context, drain servers within a deadline, close owned resources, and report incomplete termination.
- Use signal notification with explicit stop/cancel cleanup.
- Make shutdown idempotent and safe after partial startup.
- Wait for application goroutines rather than allowing `main` to exit around them.
- Avoid retry multiplication across HTTP, database, queue, and business layers.

## Structured logging

- Use `log/slog` records with stable keys and levels.
- Pass request context when handlers extract tracing or request attributes.
- Do not log secrets, authorization headers, session identifiers, private keys, raw SQL parameters, or full untrusted bodies.
- Log errors once at the policy boundary with operation, correlation, and safe resource context.
- Keep cardinality bounded for attributes consumed as metrics or indexed fields.
- Flush or close custom handlers during shutdown when required.
- Test custom handlers with the standard conformance helpers where applicable.

## Relational databases

- Import a driver intentionally; `database/sql` supplies the pool and common API, not a network driver.
- Open a `*sql.DB` once for a configuration and reuse it. It represents a pool, not one connection.
- Validate connectivity with a context-aware ping when startup policy requires it.
- Use `QueryContext`, `QueryRowContext`, and `ExecContext` with bounded contexts.
- Parameterize values using the driver's placeholder syntax; never concatenate untrusted values into SQL.
- Close `Rows`, check `Rows.Err`, and scan every selected column deliberately.
- Understand `QueryRow` defers errors until `Scan`.
- Use nullable types, pointers, or domain conversion with an explicit SQL NULL policy.
- Keep SQL ownership near the package that maps rows into domain concepts.

## Transactions and connections

- Begin with `BeginTx` and an appropriate context and isolation level.
- Execute all transactional work through `*sql.Tx`; do not call the pool for operations intended to be atomic.
- Roll back on every non-commit path. A rollback after a successful commit returns an error that can normally be ignored.
- Treat commit failure as an unknown or failed outcome according to database semantics.
- Keep transactions short and avoid network calls or user interaction while locks are held.
- Retry serialization or deadlock failures only when the entire transaction is safe to replay.
- Tune open, idle, and lifetime connection limits from database capacity and workload evidence.
- Use `*sql.Conn` only when session affinity is required and always return it.
- Prepared statements may be managed across pooled connections; rely on documented semantics rather than assuming one server session.

## Testing

- Test domain services with in-memory fakes at real interfaces.
- Test HTTP handlers with `httptest` requests, recorders, and servers.
- Test clients with a controlled server or custom `RoundTripper`.
- Test SQL mapping and transaction behavior against a disposable instance of the actual database when dialect semantics matter.
- Cover malformed input, body limits, cancellation, timeouts, partial I/O, redirect policy, SQL errors, rollback, commit failure, pool exhaustion, and repeated shutdown.
- Run race tests for shared application state and shutdown.

## Official sources

- [Writing Web Applications](https://go.dev/doc/articles/wiki/)
- [net/http package](https://pkg.go.dev/net/http)
- [context package](https://pkg.go.dev/context)
- [encoding/json package](https://pkg.go.dev/encoding/json)
- [html/template package](https://pkg.go.dev/html/template)
- [log/slog package](https://pkg.go.dev/log/slog)
- [Accessing relational databases](https://go.dev/doc/database/)
- [database/sql package](https://pkg.go.dev/database/sql)
- [Executing transactions](https://go.dev/doc/database/execute-transactions)
- [Canceling database operations](https://go.dev/doc/database/cancel-operations)
- [Managing connections](https://go.dev/doc/database/manage-connections)
- [Avoiding SQL injection](https://go.dev/doc/database/sql-injection)
