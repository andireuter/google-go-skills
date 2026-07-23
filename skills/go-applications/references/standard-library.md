# Standard-library selection and contract map

Last reviewed: 2026-07-23
Baseline: Go 1.26.
Status: Categorized navigation index. Enumerate the active toolchain with `go list std` and resolve exact symbols with `go doc` or the version-matched package page.

## Contents

1. [Selection rules](#selection-rules)
2. [Complete dynamic index](#complete-dynamic-index)
3. [Core data and text](#core-data-and-text)
4. [I/O, files, and archives](#io-files-and-archives)
5. [Encoding and structured data](#encoding-and-structured-data)
6. [Time, math, and collections](#time-math-and-collections)
7. [Concurrency and runtime](#concurrency-and-runtime)
8. [Networking and services](#networking-and-services)
9. [Cryptography and security](#cryptography-and-security)
10. [Processes and operating systems](#processes-and-operating-systems)
11. [Source tools and binary formats](#source-tools-and-binary-formats)
12. [Testing and diagnostics](#testing-and-diagnostics)
13. [Contract checklist](#contract-checklist)
14. [Official sources](#official-sources)

## Selection rules

- Search the standard library before adding a dependency, but preserve an existing project's supported abstractions.
- Choose packages by contract, not only by similarly named functions.
- Read the package overview, concurrency guarantees, examples, deprecations, security notes, and version-added markers.
- Use interfaces such as `io.Reader`, `io.Writer`, `fs.FS`, `http.RoundTripper`, and `slog.Handler` at real boundaries.
- Avoid copying an entire dependency's abstraction into a local wrapper without a concrete portability or testing need.
- Do not use internal standard-library packages; they are not available or supported externally.
- Treat `syscall` as frozen and prefer higher-level packages or supported `golang.org/x/sys` APIs when the standard library lacks the required facility.
- Treat experimental packages and `GOEXPERIMENT` APIs as version- and platform-bound.

## Complete dynamic index

- Run `go list std` with the active toolchain to enumerate every public standard package for that release and target.
- Run `go list -json std` when file selection, imports, or package metadata is needed.
- Open [pkg.go.dev/std](https://pkg.go.dev/std) for the current browsable index.
- Use `go doc package`, `go doc package.Symbol`, and `go doc -all package` for installed version details.
- Verify whether a package is new, deprecated, frozen, experimental, or platform-specific before relying on it.
- Do not freeze a copied symbol inventory into application code or skill guidance.

## Core data and text

- `builtin`: predeclared identifiers and built-ins; behavior is defined by the language specification.
- `bytes`: byte-slice search, split, transform, reader, and buffer operations.
- `strings`: UTF-8 string operations, builders, replacers, and readers.
- `unicode`, `unicode/utf8`, `unicode/utf16`: character properties and encodings.
- `strconv`: explicit numeric, boolean, quoting, and string conversions.
- `fmt`: formatted I/O and scanning; convenient but not always the narrowest or fastest API.
- `errors`: construction, wrapping traversal, identity, and type matching.
- `regexp`, `regexp/syntax`: RE2-style regular expressions with guaranteed linear-time matching for supported syntax.
- `text/scanner`, `text/tabwriter`, `text/template`, `text/template/parse`: lexical and presentation utilities.
- `html`, `html/template`: context-aware HTML escaping; keep trusted template source separate from untrusted data.
- `cmp`, `slices`, `maps`: generic comparison and collection helpers on supported releases.
- `sort`: ordering for older, interface-based, or specialized cases.
- `iter`: iterator conventions used by modern collection APIs on supported language versions.
- `reflect`: runtime type inspection; prefer typed APIs when possible.
- `unsafe`: tightly constrained operations outside normal type safety.

## I/O, files, and archives

- `io`: streaming interfaces and composition helpers; honor partial results and error contracts.
- `bufio`: buffered readers, writers, and scanners. Configure scanner limits for untrusted or large tokens.
- `io/fs`: filesystem interfaces, path rules, directory walking, subtrees, and adapters.
- `os`: files, directories, environment, processes, and platform abstractions.
- `path`: slash-separated logical paths such as URL paths and embedded files.
- `path/filepath`: operating-system filesystem paths and volume semantics.
- `embed`: compile-time embedding into strings, bytes, or `embed.FS`.
- `archive/tar`, `archive/zip`: archive formats; defend extraction against path traversal, links, sizes, and resource exhaustion.
- `compress/bzip2`, `compress/flate`, `compress/gzip`, `compress/lzw`, `compress/zlib`: streaming compression formats and limits.
- `hash`, `hash/adler32`, `hash/crc32`, `hash/crc64`, `hash/fnv`, `hash/maphash`: non-cryptographic hashes and interfaces.
- `io/ioutil` remains for compatibility but its functions have modern homes in `io` and `os`.

## Encoding and structured data

- `encoding`: binary marshaling interfaces used by multiple encoders.
- `encoding/base32`, `base64`, `hex`: textual encodings, not encryption.
- `encoding/binary`: byte-order and binary layout operations; do not equate Go struct layout with wire format.
- `encoding/csv`: record-oriented CSV with configurable field and error behavior.
- `encoding/gob`: Go-specific typed streams; not a universal or untrusted interoperability format.
- `encoding/json`: JSON tokens, streaming, marshaling, field tags, numbers, and unknown-field policy.
- `encoding/pem`, `encoding/asn1`: security-adjacent encodings requiring protocol-specific validation.
- `encoding/xml`: XML tokens, marshaling, namespaces, and streaming.
- `mime`, `mime/multipart`, `mime/quotedprintable`: media types, messages, and multipart bodies with explicit limits.
- `net/mail`, `net/textproto`: message and text-protocol helpers with protocol-specific edge cases.

## Time, math, and collections

- `time`: instants, durations, locations, timers, tickers, parsing, formatting, and monotonic components.
- `time/tzdata`: embed timezone database data when deployment cannot provide it.
- `math`, `math/big`, `math/bits`, `math/cmplx`: floating-point, arbitrary precision, bit primitives, and complex operations.
- `math/rand` and `math/rand/v2`: deterministic pseudo-randomness by version; never use for secrets.
- `container/heap`, `container/list`, `container/ring`: specialized mutable collections.
- `index/suffixarray`: substring indexing for appropriate workloads.
- `unique` and other newer identity/interning facilities require version-matched API review.

## Concurrency and runtime

- `context`: deadlines, cancellation, causes, and request-scoped values.
- `sync`: mutexes, once, wait groups, conditions, maps, pools, and version-specific helpers.
- `sync/atomic`: typed atomic primitives and memory-ordering contracts.
- `runtime`: goroutine, scheduler, finalization, metrics, caller, and environment interfaces; many details are implementation-specific.
- `runtime/debug`: GC controls, memory limit, build info, stack and crash behavior.
- `runtime/metrics`: stable names and histogram/value access for runtime metrics.
- `runtime/pprof`, `runtime/trace`: profiling and execution tracing.
- `weak` or experimental lifetime APIs, when present, require exact release documentation and careful GC semantics.

## Networking and services

- `net`: listeners, connections, resolvers, addresses, and dialers.
- `net/netip`: compact comparable IP addresses and prefixes.
- `net/url`: URL parsing, reference resolution, queries, escaping, and version-sensitive validation.
- `net/http`: clients, transports, servers, requests, responses, handlers, cookies, and protocol behavior.
- `net/http/cookiejar`: RFC-aware cookie storage.
- `net/http/httptest`: test servers, recorders, and requests.
- `net/http/httptrace`: client-request event tracing.
- `net/http/httputil`: dump and proxy helpers; check deprecations and security notes.
- `net/rpc`, `net/smtp`: frozen packages retained for compatibility; evaluate protocol requirements carefully.
- `expvar`: simple process metrics over HTTP.
- `log`: basic structured-by-convention logging.
- `log/slog`: structured records, levels, attributes, groups, contexts, and handlers.

## Cryptography and security

- `crypto`: common interfaces and algorithm identifiers.
- `crypto/rand`: cryptographically secure randomness.
- `crypto/aes`, `crypto/cipher`: block ciphers and modes; prefer authenticated encryption.
- `crypto/hmac`: keyed message authentication.
- `crypto/sha256`, `sha512`, `sha3`: modern hash families selected by protocol.
- `crypto/md5`, `sha1`, `des`, `rc4`, `dsa`: legacy or insecure for many uses; follow package warnings.
- `crypto/ecdh`, `ecdsa`, `ed25519`, `rsa`: public-key operations with protocol-specific key and padding choices.
- `crypto/elliptic`: lower-level curve APIs; prefer higher-level modern key packages.
- `crypto/mlkem`, `crypto/hpke`, and other newer post-quantum or hybrid facilities require target-version review.
- `crypto/tls`: TLS clients, servers, certificates, sessions, and protocol configuration.
- `crypto/x509`, `x509/pkix`: certificates, roots, verification, and PKIX structures.
- `crypto/subtle`: constant-time building blocks, not a substitute for protocol expertise.
- `crypto/fips140`: version-specific FIPS module status and controls on supported releases.

## Processes and operating systems

- `flag`: standard command-line flag parsing for simple command interfaces.
- `os/exec`: subprocess creation without shell interpolation by default; manage context, pipes, output limits, and process trees.
- `os/signal`: process-signal delivery and cancellation integration.
- `syscall`: frozen low-level compatibility surface.
- `plugin`: runtime plugin loading on limited platforms with strict build compatibility; often unsuitable for general extension systems.
- `log/syslog`: platform-limited syslog support.
- `runtime/cgo`: safe handles and cgo runtime integration.

## Source tools and binary formats

- `go/ast`, `go/parser`, `go/token`, `go/scanner`, `go/printer`, `go/format`: parse, inspect, and rewrite Go source while preserving syntax semantics.
- `go/types`, `go/constant`, `go/importer`: type checking and compile-time values.
- `go/build`, `go/build/constraint`: package and constraint interpretation; prefer `go list` for module-aware command facts.
- `go/doc`, `go/doc/comment`: documentation extraction and comment syntax.
- `go/version`: Go version comparison and validation.
- `debug/buildinfo`: embedded Go build information.
- `debug/dwarf`, `debug/elf`, `debug/macho`, `debug/pe`, `debug/plan9obj`, `debug/gosym`: binary and debug formats.

## Testing and diagnostics

- `testing`: tests, benchmarks, fuzzing, examples, and test lifecycle.
- `testing/fstest`: filesystem contract testing.
- `testing/iotest`: reader and writer test helpers.
- `testing/quick`: property-style randomized checks with limitations.
- `testing/slogtest`: structured logging handler conformance.
- `testing/synctest` and other version-sensitive testing facilities require exact supported-release documentation.
- `net/http/pprof`: HTTP endpoints for runtime profiles; expose only on protected diagnostic listeners.

## Contract checklist

- Verify nil and zero-value behavior.
- Verify concurrency safety.
- Verify whether inputs or returned buffers are retained or mutated.
- Verify partial-result and error semantics.
- Verify cancellation, deadline, and cleanup behavior.
- Verify resource and size limits for untrusted input.
- Verify platform and build constraints.
- Verify version-added, deprecated, frozen, or experimental status.
- Verify security notes and release-specific default changes.

## Official sources

- [Standard library index](https://pkg.go.dev/std)
- [Go package documentation](https://pkg.go.dev/)
- [Go documentation index](https://go.dev/doc/)
- [Go release notes](https://go.dev/doc/devel/release)
- [Go command: list packages](https://pkg.go.dev/cmd/go#hdr-List_packages_or_modules)
