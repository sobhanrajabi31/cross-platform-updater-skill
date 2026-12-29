<div align="center">

<h1>🛡️ Cross-Platform Updater Skill</h1>

<p><strong>Cross-Platform · Ed25519 Signed · Multi-Channel SemVer · Rollback Lock · Crash Auto-Recovery</strong></p>

<p>
  <a href="https://github.com/sobhanrajabi31/cross-platform-updater-skill/releases"><img src="https://img.shields.io/badge/VERSION-v1.0.0-1f6feb?style=for-the-badge&logo=github" alt="Version v1.0.0" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/LICENSE-Apache--2.0-3fb950?style=for-the-badge" alt="Apache-2.0 License" /></a>
  <img src="https://img.shields.io/badge/SPEC-Agent%20Skills-79c0ff?style=for-the-badge" alt="Agent Skills Spec" />
  <a href="https://sobhanrajabi31.github.io/cross-platform-updater-skill/"><img src="https://img.shields.io/badge/DOCS-Live%20Site-21262d?style=for-the-badge&logo=readthedocs&logoColor=white" alt="Live Docs" /></a>
</p>

<p>
  <img src="https://img.shields.io/badge/PLATFORMS-Win%20%7C%20macOS%20%7C%20Linux-2ea043?style=for-the-badge" alt="Platforms" />
  <img src="https://img.shields.io/badge/CRYPTO-Ed25519%20%2B%20SHA--256-d29922?style=for-the-badge" alt="Ed25519 + SHA-256" />
  <a href="./CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRS-Welcome-3fb950?style=for-the-badge&logo=github" alt="PRs Welcome" /></a>
</p>

<p>
  <a href="https://github.com/sobhanrajabi31/cross-platform-updater-skill/actions/workflows/validate-skill.yml"><img src="https://github.com/sobhanrajabi31/cross-platform-updater-skill/actions/workflows/validate-skill.yml/badge.svg?branch=main" alt="Validate Skill" /></a>
  <img src="https://img.shields.io/badge/Antigravity-1f2937?style=flat-square" alt="Antigravity" />
  <img src="https://img.shields.io/badge/Claude%20Code-d97757?style=flat-square&logo=claude&logoColor=white" alt="Claude Code" />
  <img src="https://img.shields.io/badge/Cursor-111827?style=flat-square&logo=cursor&logoColor=white" alt="Cursor" />
  <img src="https://img.shields.io/badge/Codex-0f766e?style=flat-square" alt="Codex" />
  <img src="https://img.shields.io/badge/Gemini%20CLI-2563eb?style=flat-square&logo=googlegemini&logoColor=white" alt="Gemini CLI" />
  <img src="https://img.shields.io/badge/skills.sh-374151?style=flat-square" alt="skills.sh" />
</p>

<p>A production-grade <strong>Agent Skill</strong> for designing, implementing, and auditing a secure, <strong>cross-platform binary self-updater</strong> across desktop and CLI apps in any language.</p>

<p>
  <a href="https://sobhanrajabi31.github.io/cross-platform-updater-skill/">📖 Live Docs &amp; Simulator</a> ·
  <a href="#quick-install">⚡ Quick Install</a> ·
  <a href="#architecture-overview">🧩 Architecture</a> ·
  <a href="#security--engineering-guarantees">🛡️ Security Invariants</a> ·
  <a href="./SECURITY.md">🔒 Security Policy</a>
</p>

<p>
  <strong>English</strong> · <a href="./README.fa.md">فارسی</a>
</p>

</div>

---

<p align="center">
  <img src="./assets/banner.svg" alt="Cross-Platform Updater Skill Banner" width="100%" />
</p>

## Architecture Overview

```mermaid
flowchart LR
    GH["GitHub Releases\n(Archive + SHA256SUMS.txt + .sig)"] -->|HTTPS allowlist\nETag / 304 cache| App["Program 1\nMain Application"]
    App -->|"Ed25519 verify-before-parse\n64 KB streaming SHA-256"| Stage["update-staging-<pid>"]
    App -->|"--token-stdin\n(piped secret, no argv)"| Upd["Program 2\nStandalone Updater"]
    Upd -->|"exit_for_update <token>"| App
    Upd -->|"Atomic swap (.old backup)\n+ PING/PONG health check"| App
    Upd -.->|"Crash / timeout\nauto-rollback .old -> target"| App
```

## Security & Engineering Guarantees

| Pillar | Guarantee |
| :--- | :--- |
| **Two-Program Design** | Both `MainApp` and `Updater` (Mode A `--silent` + Mode B interactive console) ship together inside every platform archive. |
| **Verify-Before-Parse** | Mandatory **Ed25519** signature verification (`SHA256SUMS.txt.sig`) against a compiled public key **before** parsing `SHA256SUMS.txt`. |
| **Constant-Time Checks** | SHA-256 digests and per-process 128-bit exit tokens are verified in constant time; tokens flow over `--token-stdin`, never CLI argv. |
| **Network Hardening** | HTTPS-only, 4-host GitHub allowlist, no `@` userinfo, redirect re-validation, and strict streaming size caps (`128 B` sig, `1 MB` sums, `4 MB` API JSON, `max_asset_mb` `10..=2048`). |
| **SemVer 2.0 Channels** | `vX.Y.Z-test.<N>` pre-releases with a deterministic 4-rule decision matrix and `/releases/latest` fallback appended to the evaluated list. |
| **Tamper-Proof Rollback Lock** | Compiled `lock_rollback` + `min_rollback_version` (zero disk lock files), ``Rollback-Lock`` release stamps, and 5-tuple order-key non-leakage. |
| **Health-Check Rollback** | Relaunched binary must survive **and** answer IPC `PING`/`PONG` for `1.5s` within `10s`; otherwise `.old` is restored and `version.txt` is preserved. |
| **Safe-by-Design Phase 0** | The skill **forbids** editing any files on the first turn until the agent inspects the repo read-only, explains the architecture, and gets explicit user confirmation. |

---

## Quick Install

### Universal Skills CLI
```bash
npx skills add sobhanrajabi31/cross-platform-updater-skill
```

### Per-Agent Installation
Copy `skills/cross-platform-updater` into your agent's skills directory:

| Agent | Workspace Path | Global Path |
| :--- | :--- | :--- |
| **Antigravity** | `.agents/skills/cross-platform-updater` | `~/.gemini/config/skills/cross-platform-updater` |
| **Claude Code** | `.claude/skills/cross-platform-updater` | `~/.claude/skills/cross-platform-updater` |
| **Cursor** | `.cursor/skills/cross-platform-updater` | `~/.cursor/skills/cross-platform-updater` |
| **Codex / Open Spec** | `.agents/skills/cross-platform-updater` | `~/.agents/skills/cross-platform-updater` |

**macOS / Linux (Bash / zsh):**
```bash
git clone https://github.com/sobhanrajabi31/cross-platform-updater-skill.git && mkdir -p .agents/skills && cp -R cross-platform-updater-skill/skills/cross-platform-updater .agents/skills/
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/sobhanrajabi31/cross-platform-updater-skill.git; New-Item -ItemType Directory -Force .agents\skills | Out-Null; Copy-Item -Recurse -Force cross-platform-updater-skill\skills\cross-platform-updater .agents\skills\
```

---

## Example Prompts

- *"Add a cross-platform auto-updater to this Rust desktop app using the `cross-platform-updater` skill."*
- *"Design an Ed25519-signed release and rollback-safe updater pipeline for my C#/.NET CLI tool."*
- *"Audit our existing self-updater against the `cross-platform-updater` security and IPC invariants."*

---

## Safe-by-Design Workflow

1. **Phase 0 (Read-Only):** Inspects your repository, explains how the two-program updater operates, asks 9 project-specific questions (OSes, install permissions, binary layout, IPC option A vs. B, signing secret, etc.), and **waits for approval**.
2. **Phase 1 — Shared Core:** Version identity, SemVer 2.0 decision engine, rollback lock, URL/crypto helpers, and unit tests.
3. **Phase 2 — Main App Client:** `--version`, `version.txt`, cached release checker, staged 64 KB downloader, IPC listener, `--token-stdin` launcher, and startup cleanup.
4. **Phase 3 — Standalone Updater:** `--silent` mode with health-check auto-rollback, interactive console mode, PID-reuse-safe exit wait, and Windows/Unix mechanics.
5. **Phase 4 — CI Release Automation:** Ed25519 signing, late macOS re-signing, ``Rollback-Lock`` stamping, and post-publish pre-release/tag cleanup.

---

## Skill Structure

```text
cross-platform-updater-skill/
├── assets/
│   └── banner.svg
├── scripts/
│   └── build_docs.py          # Zero-dependency GitHub Pages generator
└── skills/
    └── cross-platform-updater/
        ├── SKILL.md
        └── references/
            ├── architecture-and-ipc.md
            ├── security-and-signing.md
            ├── version-engine-and-rollback.md
            ├── platform-mechanics.md
            └── ci-release-automation.md
```

- [SKILL.md](./skills/cross-platform-updater/SKILL.md) — Core instructions, Phase 0 protocol, quick invariants, and phased workflow
- [architecture-and-ipc.md](./skills/cross-platform-updater/references/architecture-and-ipc.md) — Program 1/2 contracts, `--token-stdin`, IPC Option A/B, and health-check rollback
- [security-and-signing.md](./skills/cross-platform-updater/references/security-and-signing.md) — Host allowlist, Ed25519 verify-before-parse, size caps, and path validation
- [version-engine-and-rollback.md](./skills/cross-platform-updater/references/version-engine-and-rollback.md) — Discovery, caching, 4-rule SemVer 2.0 matrix, and tamper-proof rollback lock
- [platform-mechanics.md](./skills/cross-platform-updater/references/platform-mechanics.md) — Unix `noexec`, Windows copy/Defender retries, PID-reuse safety, and scope adaptations
- [ci-release-automation.md](./skills/cross-platform-updater/references/ci-release-automation.md) — Release signing, late macOS re-signing, and post-publish pre-release cleanup

---

## Contributing, Security & License

- Contributions are welcome under Apache-2.0 (Section 5) — see [CONTRIBUTING.md](./CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md).
- To report a security issue privately, see [SECURITY.md](./SECURITY.md).
- Copyright 2026 Sobhan Rajabi. Licensed under the [Apache License, Version 2.0](./LICENSE) — see [NOTICE](./NOTICE) for attribution details.
