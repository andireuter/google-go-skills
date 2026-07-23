---
name: go-security
description: Assess and harden Go code, services, dependencies, and builds against vulnerabilities and misuse, including govulncheck, untrusted input, path and command injection, SQL injection, HTTP hardening, cryptography, TLS, randomness, secrets, fuzzing, supply-chain controls, private modules, and FIPS 140-3 mode. Use when the task has a security, vulnerability, compliance, or adversarial-input dimension.
---

# Go Security

Base decisions on an explicit threat model, currently supported Go versions, reachable vulnerable code, and current official security documentation.

## Establish scope

1. Record `go version`, the module `go` and `toolchain` directives, platform, build tags, and deployment environment.
2. Identify assets, trust boundaries, attacker-controlled inputs, privileged operations, network exposure, secrets, and regulatory requirements.
3. Inspect dependencies, replacements, generated code, cgo, subprocesses, templates, SQL, file paths, URLs, and cryptographic configuration.
4. Do not expose credentials or sensitive scan output.

## Use the guide

Read [references/security.md](references/security.md) for vulnerability management, dependency and toolchain policy, input handling, injection defenses, HTTP and TLS, cryptography, randomness, secret handling, fuzzing, supply-chain controls, and FIPS 140-3.

## Assess and remediate

1. Run the current `govulncheck` workflow when permitted and distinguish reachable findings from informational dependency findings.
2. Prefer upgrading to a fixed supported version; otherwise remove the vulnerable call path or apply a documented mitigation.
3. Parse and validate untrusted input with explicit size, time, recursion, and resource limits.
4. Pass command arguments directly, parameterize SQL, escape at the output context, and constrain filesystem access.
5. Use `crypto/rand` and high-level standard cryptographic APIs. Never design a new protocol or primitive.
6. Configure HTTP clients, servers, and TLS with deadlines, body limits, redirect policies, and current secure defaults appropriate to the deployment.
7. Treat FIPS mode as one component of a compliance program, not proof of application compliance.

## Verify

- Run tests, fuzz regression cases, race tests, and `go vet`.
- Re-run vulnerability scanning after remediation.
- Test both rejection and safe handling of malicious, malformed, oversized, and canceled inputs.
- Confirm fixes on every supported Go release and target platform.
- Recheck release history and the Go security hub before making current-version, vulnerability, cryptographic, TLS, or FIPS claims.
