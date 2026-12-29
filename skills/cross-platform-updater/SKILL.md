---
name: cross-platform-updater
description: >-
  Use this skill when designing, implementing, or auditing a cross-platform
  auto-updater, self-updating binary workflow, release signing pipeline, or
  rollback-safe update system for desktop or CLI applications in any language.
  Implements a two-program architecture (Main App + Standalone Updater) with
  Ed25519 signature verification, constant-time SHA-256 streaming, SemVer 2.0
  multi-channel updates, tamper-proof rollback locks, health-check auto-rollback,
  and CI release automation.
license: Apache-2.0
metadata:
  author: sobhanrajabi31
  version: "1.0.0"
---

# Cross-Platform Auto-Updater

Act as a **Senior Systems & Release Engineer** implementing a cross-platform auto-updater built around **two cooperating programs**: the **Main Application** (`Program 1`) and a **Standalone Updater** (`Program 2`), backed by a deterministic multi-channel SemVer 2.0 decision engine, Ed25519 signature verification, a tamper-proof rollback lock, and CI release automation.

## Scope Boundary

Focus strictly on architecture, backend logic, IPC, security, file replacement, and CLI/release behavior. **Do not** impose or redesign the project's visual UI/styling — integrate cleanly into whatever UI/UX the project already has.

---

## Phase 0 — Mandatory Pre-Implementation Protocol (STRICT)

**DO NOT edit, create, or delete any files on your first turn.**

1. **Inspect the repository read-only:** language/build system, packaging/archives, data directory layout, existing CI workflows, and saved-data/config schema history.
2. **Explain clearly and concisely** (in the user's language, e.g. Persian if they write in Persian) how the two-program update system, Ed25519 signing, channel rules, rollback lock, health-check rollback, and release workflow operate.
3. **Ask every unclear or project-specific question** needed before coding:
   - Target OSes, architectures, and archive formats
   - Portable / user-writable vs. system-protected install path
   - Single/two-binary vs. multi-file/DLL/Electron layout
   - GitHub repo slug and release asset naming pattern
   - Current version and `min_rollback_version`
   - `max_asset_mb` limit (default `100`, range `10..=2048`)
   - Ed25519 public key, CI signing secret name (default `UPDATER_SIGNING_KEY`), and whether to opt into irreversible post-publish pre-release/tag cleanup
   - IPC transport choice (**Option A**: Named Pipe / Unix Domain Socket, or **Option B**: ephemeral loopback TCP `127.0.0.1:0`)
   - UI integration points (where to surface check/download/restart actions)
4. **Stop and wait** for the user's answers and explicit confirmation before making any changes.

---

## Core System Invariants (Quick Reference)

1. **Two-Program Packaging:** Ship both `MainApp` (Program 1) and `Updater` (Program 2, dual-mode: `--silent` and interactive console) inside every platform release archive.
2. **Security Invariants (Both Programs):**
   - HTTPS-only with strict host allowlist: `api.github.com`, `github.com`, `objects.githubusercontent.com`, `release-assets.githubusercontent.com`. Reject `@` credentials and re-validate every redirect hop.
   - Verify **Ed25519 signature** (`SHA256SUMS.txt.sig`) against the compiled public key **before** parsing `SHA256SUMS.txt`.
   - Stream downloads in 64 KB chunks with inline SHA-256 verification; re-verify SHA-256 and exit token in constant time.
   - Enforce hard caps: `128 B` signature, `1 MB` checksums, `4 MB` API JSON, `max_asset_mb` (`10..=2048`, default `100`).
   - Pass exit token via `--token-stdin` (piped `stdin`, flush, close) — **never** in CLI argv (`--token <secret>`).
3. **Multi-Channel SemVer 2.0 Engine:**
   - Pre-releases use `v<version>-test.<N>`. Query `GET /releases?per_page=100` (4 MB cap) with `GET /releases/latest` fallback appended to the evaluated list when no valid official release appears in the first 100.
   - Cache `ETag`, timestamp, and body in `<data_dir>/releases-cache.json` (`If-None-Match` / `304`), apply a 30-min startup cooldown, and handle HTTP `403`/`429` cleanly.
   - Apply identical 4-rule decision matrix in both programs (`BothAvailable` / `OfficialOnly`, `PrereleaseAvailable`, `OnPrereleaseAhead`, `UpToDate`).
4. **Tamper-Proof Rollback Lock:**
   - Compile `lock_rollback` (`bool`) and `min_rollback_version` into both binaries (zero disk lock files).
   - Stamp ``Rollback-Lock: `v<effective_lock>` `` into every GitHub Release.
   - Compute `effective_floor` using full 5-tuple SemVer order keys `(major, minor, patch, !is_pre, pre_num)` so an official lock never leaks onto an earlier pre-release of the same `X.Y.Z`.
   - Enforce rollback policy transparently: disallow downgrades when locked or below `effective_floor`, exclude ineligible versions from actionable rollback choices, and clearly report the active rollback floor (data/schema compatibility lock) when rollback is queried or requested.
5. **Health-Check Auto-Rollback & CI Automation:**
   - In `--silent` mode, keep `.old` until the relaunched binary stays alive **and** answers IPC `PING`/`PONG` for `1.5s` within a `10s` timeout; otherwise kill, roll back `.old` → target, relaunch healthy version, and leave `version.txt` untouched.
   - In CI, sign `SHA256SUMS.txt` on every release and late macOS asset attachment. Optionally (only if explicitly enabled by the maintainer in Phase 0), clean up obsolete pre-releases/tags in `(prev_official, target_ver]` **only after** the official `v<VERSION>` release publishes successfully — explicitly documenting that deleting remote releases and Git tags is **irreversible** and permanently removes those remote release records.

---

## Phased Implementation Workflow

After completing Phase 0 and receiving user confirmation, implement in this order:

1. **Shared Core & Security Primitives** — Version identity, SemVer 2.0 parser & 4-rule decision engine, rollback lock floor computation, HTTPS/host-allowlist validator, Ed25519 + constant-time SHA-256 helpers, and unit tests.
   - Read [security-and-signing.md](./references/security-and-signing.md) and [version-engine-and-rollback.md](./references/version-engine-and-rollback.md).
2. **IPC & Main Application (Program 1)** — `--version` & `<data_dir>/version.txt`, cached release checker, staged 64 KB downloader, `--token-stdin` launcher, single-instance + graceful-exit IPC listener, and startup cleanup.
   - Read [architecture-and-ipc.md](./references/architecture-and-ipc.md).
3. **Standalone Updater (Program 2) & Platform Mechanics** — Mode A (`--silent` with health-check auto-rollback), Mode B (interactive console without auto-relaunch), PID-reuse-safe exit wait, Windows staging/Defender retries, Unix direct launch, and elevation/multi-file adaptations if needed.
   - Read [architecture-and-ipc.md](./references/architecture-and-ipc.md) and [platform-mechanics.md](./references/platform-mechanics.md).
4. **CI Release Automation & Signing** — Archive packaging with both executables, `SHA256SUMS.txt` generation, Ed25519 signing (`UPDATER_SIGNING_KEY`), late macOS re-signing, ``Rollback-Lock`` stamping, and post-publish pre-release/tag cleanup.
   - Read [ci-release-automation.md](./references/ci-release-automation.md).
5. **End-to-End Verification Checklist:**
   - [ ] Unit tests pass in **both** programs for the decision matrix, SemVer ordering/non-leakage, and Ed25519 verification.
   - [ ] Negative security tests reject HTTP URLs, disallowed hosts, `@` userinfo, bad redirect hops, tampered signatures/checksums, oversized payloads, and path traversal in `--staged` or target filename.
   - [ ] Exit token is never passed via CLI argv; `--token-stdin` works end-to-end.
   - [ ] Silent update successfully replaces, verifies `PING`/`PONG` health-check for `1.5s`, and cleans up `.old` on next startup.
   - [ ] Simulated crash/unresponsive new binary triggers automatic `.old` rollback, relaunches the previous healthy version, and preserves `version.txt`.
   - [ ] Interactive mode installs atomically without auto-relaunching.

---

## Reference Index

| File | Read when... |
| :--- | :--- |
| [architecture-and-ipc.md](./references/architecture-and-ipc.md) | Implementing Program 1, Program 2 (Mode A & B), `--token-stdin`, IPC Option A/B, or health-check auto-rollback |
| [security-and-signing.md](./references/security-and-signing.md) | Implementing URL allowlist, redirects, Ed25519 verify-before-parse, streaming SHA-256, or size/path caps |
| [version-engine-and-rollback.md](./references/version-engine-and-rollback.md) | Implementing GitHub release discovery, caching/cooldown, SemVer 2.0 decision rules, or tamper-proof rollback locks |
| [platform-mechanics.md](./references/platform-mechanics.md) | Handling Unix `noexec`, Windows updater copy/Defender retries, PID-reuse safety, elevated paths, multi-file apps, or OS code signing |
| [ci-release-automation.md](./references/ci-release-automation.md) | Authoring CI release workflows, Ed25519 signing, late macOS re-signing, or post-publish pre-release cleanup |
