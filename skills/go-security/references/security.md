# Go security guide

Last reviewed: 2026-07-23
Baseline: Go 1.26; vulnerability, TLS, cryptography, FIPS, and supported-release facts require live verification.
Status: Security workflow and standard-library guidance, not legal or compliance certification.

## Contents

1. [Threat model and support policy](#threat-model-and-support-policy)
2. [Vulnerability management](#vulnerability-management)
3. [Dependencies and build supply chain](#dependencies-and-build-supply-chain)
4. [Untrusted input and resource limits](#untrusted-input-and-resource-limits)
5. [Filesystem, command, SQL, and template injection](#filesystem-command-sql-and-template-injection)
6. [HTTP clients and servers](#http-clients-and-servers)
7. [Cryptography and randomness](#cryptography-and-randomness)
8. [TLS and certificates](#tls-and-certificates)
9. [Secrets and sensitive data](#secrets-and-sensitive-data)
10. [Fuzzing and adversarial tests](#fuzzing-and-adversarial-tests)
11. [FIPS 140-3](#fips-140-3)
12. [Incident and remediation workflow](#incident-and-remediation-workflow)
13. [Official sources](#official-sources)

## Threat model and support policy

- Identify the protected asset, attacker capabilities, trust boundaries, entry points, privileges, and impact.
- Separate confidentiality, integrity, availability, authenticity, and compliance requirements.
- Record Go version, OS/architecture, cgo, build tags, crypto mode, dependency graph, network exposure, and deployment isolation.
- Prefer a currently supported Go release and current security patch. Go generally supports the two newest major releases, but recheck current policy.
- Treat memory safety as risk reduction, not immunity from logic, protocol, injection, denial-of-service, race, supply-chain, or unsafe/cgo defects.
- Prioritize reachable vulnerable behavior and exposed attack paths without ignoring dependency or toolchain findings.

## Vulnerability management

- Use the current `govulncheck` tool and Go vulnerability database for Go modules and the standard library.
- Capture tool version, database timestamp, Go version, module graph, scan mode, and build context.
- Source analysis can distinguish known vulnerable symbols that are reachable from those only present in dependencies; binaries contain less call information in some modes.
- Read each advisory, affected symbols, introduced and fixed versions, call stacks, exploit preconditions, and ecosystem notes.
- Prefer upgrading to a fixed supported version.
- If no upgrade is possible, remove the vulnerable call path or apply a bounded, tested mitigation.
- Re-run the scanner after remediation and test the affected path.
- A clean vulnerability scan does not detect unknown vulnerabilities, insecure configuration, or application logic defects.

## Dependencies and build supply chain

- Review new dependencies for ownership, maintenance, release history, license, vulnerability history, transitive graph, and necessity.
- Keep the public checksum database enabled for public modules.
- Configure `GOPRIVATE`, proxy exceptions, VCS policy, and authentication narrowly for private modules.
- Treat `replace`, local forks, vendored changes, generators, compiler plugins, and cgo libraries as privileged supply-chain inputs.
- Never execute unreviewed `go generate` directives or install arbitrary tools from untrusted modules.
- Pin tool versions in reproducible workflows; `@latest` is useful for interactive security tools only when freshness is the explicit goal and the result is recorded.
- Build from reviewed source and verified module sums in controlled CI.
- Scan shipped binaries or SBOM/build metadata when source graphs may differ from deployment artifacts.

## Untrusted input and resource limits

- Put explicit limits on bytes, tokens, fields, nesting, recursion, decompression, archive entries, image dimensions, durations, and concurrent work.
- Validate syntax first, then semantics, authorization, and cross-field invariants.
- Reject trailing data when one complete message is expected.
- Decide duplicate-key, unknown-field, Unicode-normalization, numeric-range, and null policies.
- Stream input where practical and stop reading after limits or cancellation.
- Avoid allocating directly from untrusted size fields before validating them.
- Bound regex, parsing, and matching work; Go regexp matching is linear for supported syntax, but surrounding processing can still be expensive.
- Treat fuzz corpus and error messages as attacker-controlled data.

## Filesystem, command, SQL, and template injection

- Filesystem: establish a trusted root, normalize with the correct path package, reject escape, handle symlinks and race conditions, and use least-privilege permissions.
- Archive extraction: validate every resulting path and link, file type, entry count, expanded size, and overwrite policy.
- Commands: pass executable and argument vector directly. Never concatenate untrusted input into a shell command.
- Subprocesses: control environment, working directory, inherited descriptors, output size, deadline, and process-tree termination.
- SQL: use driver parameters for values. Whitelist identifiers or query structure that cannot be parameterized.
- Transactions: avoid leaking partial authorization or inconsistent state after errors.
- HTML: use `html/template` with trusted template source and untrusted data values.
- URLs: validate scheme, host, port, redirect destination, userinfo, and resolved address when server-side request forgery matters.

## HTTP clients and servers

- Configure server header/read/write/idle timeouts appropriate to the protocol and workload.
- Limit request header and body sizes and bound multipart form processing.
- Authenticate before expensive work and authorize every protected object or action.
- Normalize and validate routing inputs once; avoid conflicting proxy and application interpretations.
- Set security-relevant cookie attributes deliberately.
- Return generic client errors and log safe diagnostic context separately.
- Protect debug, metrics, trace, and pprof endpoints on separate listeners or strong access controls.
- For clients, define total deadline, DNS/connect/TLS/header timeouts, response-size limits, redirects, proxies, and allowed destinations.
- Do not forward credentials across untrusted redirects.
- Reuse clients and transports to avoid resource exhaustion.
- Apply retry limits and idempotency rules so attackers or outages cannot amplify load.

## Cryptography and randomness

- Use high-level, modern standard-library primitives that match an established protocol.
- Use `crypto/rand` for keys, nonces, salts, tokens, and security decisions.
- Do not use `math/rand` for secrets.
- Prefer authenticated encryption and validate nonce uniqueness requirements.
- Use password-specific, memory-hard or deliberately expensive password hashing from an appropriate maintained package; general fast hashes are not password hashes.
- Use HMAC or a specified signature scheme rather than raw hash concatenation.
- Avoid legacy primitives and modes flagged by their package documentation.
- Use constant-time comparison for secret authentication values where timing exposure matters.
- Never implement custom encryption, signature, certificate validation, or key exchange without expert protocol review.
- Plan key generation, storage, rotation, revocation, destruction, and algorithm migration together.

## TLS and certificates

- Start from current Go defaults; avoid old copied cipher-suite and curve lists.
- Set minimum versions or algorithms only when deployment policy requires a stricter or compatible boundary.
- Verify server names and certificate chains. Do not disable verification in production.
- Keep root pools, client authentication, session behavior, and ALPN explicit when customized.
- Protect private keys and renew certificates before expiry.
- Test handshake failure, hostname mismatch, expired certificates, rotation, and clock skew.
- Read target release notes for changing defaults, GODEBUG migrations, post-quantum key exchange, and deprecated algorithms.
- Separate application authorization from possession of a valid TLS certificate unless the protocol explicitly binds them.

## Secrets and sensitive data

- Load secrets through the deployment's secret mechanism rather than source, flags, images, or committed environment files.
- Minimize lifetime and copies, but do not claim deterministic erasure for ordinary Go memory.
- Redact authorization headers, cookies, tokens, private keys, password inputs, and sensitive payloads from logs and errors.
- Avoid putting secrets in URLs because proxies, histories, and telemetry may record them.
- Restrict crash dumps, profiles, traces, and heap artifacts; they can contain application data.
- Use short-lived credentials and scoped identities.
- Go 1.26 includes an experimental `runtime/secret` package on limited platforms; it is not a stable or general secret-storage solution.

## Fuzzing and adversarial tests

- Fuzz parsers, decoders, archive readers, protocol state machines, validators, and canonicalization logic.
- Assert no panic, bounded output, round trips, semantic equivalence, and stable rejection.
- Seed with valid, malformed, boundary, ambiguous, and historically vulnerable inputs.
- Keep targets deterministic and bounded.
- Run race detection on adversarial concurrent paths.
- Add regression tests for every security defect and minimized fuzz failure.
- Complement fuzzing with manual authorization, state-transition, and resource-exhaustion tests.

## FIPS 140-3

- Go provides version-specific mechanisms that can support applications operating with a FIPS 140-3 cryptographic module.
- Verify the exact Go release, `GOFIPS140` selection, `GODEBUG` enforcement mode, module version, validation status, supported platforms, and algorithm behavior.
- Distinguish available, pending, and validated module versions.
- Enabling FIPS mode does not make the whole application compliant.
- Compliance also depends on deployment environment, key management, approved algorithms, operating procedures, evidence, and the applicable regulatory interpretation.
- Expect unavailable algorithms or behavior differences under strict enforcement and test every required flow.
- Do not enable FIPS mode when there is no compliance requirement.

## Incident and remediation workflow

- Preserve advisory, scan, build, and deployment evidence without exposing secrets.
- Determine affected source, binaries, versions, platforms, reachable calls, and exploit preconditions.
- Contain exposed services or features when risk warrants it.
- Apply the smallest supported fix, usually a patched Go or module version.
- Validate behavior, performance, compatibility, and security tests.
- Rebuild and redeploy all affected artifacts; cached old binaries remain vulnerable.
- Communicate impact and required action without overstating certainty.
- Add regression tests, dependency policy, monitoring, and ownership to prevent recurrence.

## Official sources

- [Go security hub](https://go.dev/doc/security/)
- [Go vulnerability management](https://go.dev/security/vuln/)
- [govulncheck](https://pkg.go.dev/golang.org/x/vuln/cmd/govulncheck)
- [Go vulnerability database](https://vuln.go.dev/)
- [Go security policy](https://go.dev/security/policy)
- [Go fuzzing](https://go.dev/doc/security/fuzz/)
- [FIPS 140-3 compliance](https://go.dev/doc/security/fips140)
- [crypto package family](https://pkg.go.dev/crypto)
- [crypto/tls](https://pkg.go.dev/crypto/tls)
- [crypto/x509](https://pkg.go.dev/crypto/x509)
- [Go release history](https://go.dev/doc/devel/release)
