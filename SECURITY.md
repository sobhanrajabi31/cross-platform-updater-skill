# Security Policy

## Scope

This repository provides a **declarative Agent Skill** (`SKILL.md` and
reference documentation) plus a zero-dependency static documentation builder
(`scripts/build_docs.py`). It ships **no runtime binaries, no telemetry, and
no background install scripts**.

## Core Security Invariants of the Skill

Any change or pull request touching `skills/cross-platform-updater/` must
preserve these invariants:

- **Ed25519 verify-before-parse** for `SHA256SUMS.txt.sig` prior to parsing `SHA256SUMS.txt`
- **Constant-time verification** for SHA-256 digests and per-process 128-bit exit tokens
- **No secret tokens in CLI argv** (`--token-stdin` piped `stdin` only)
- **HTTPS-only strict GitHub host allowlist** with redirect re-validation and `@` userinfo rejection
- **Hard streaming size caps** (`128 B` signature, `1 MB` checksums, `4 MB` API JSON, `max_asset_mb` `10..=2048`)
- **Tamper-proof compiled rollback lock** with 5-tuple SemVer non-leakage

## Reporting a Vulnerability

If you discover a security flaw in the skill specification, documentation
builder, or GitHub Actions workflows:

1. **Do not open a public issue** with exploit details.
2. Open a **private report** via GitHub Security Advisories:
   `https://github.com/sobhanrajabi31/cross-platform-updater-skill/security/advisories/new`
3. Include the affected file, reproduction or reasoning, and suggested mitigation.

Reports are typically acknowledged within 72 hours.
