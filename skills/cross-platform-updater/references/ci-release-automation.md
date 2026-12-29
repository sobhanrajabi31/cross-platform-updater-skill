# CI Release Automation & Signing

Release pipeline requirements ensuring every published archive is verifiable, signed, and rollback-stamped.

---

## Packaging & Ed25519 Signing
1. Build and package **both** executables (`MainApp` and `Updater`) together inside every platform release archive.
2. Generate `SHA256SUMS.txt` covering all platform release archives.
3. Sign `SHA256SUMS.txt` into `SHA256SUMS.txt.sig` using **Ed25519** and the CI secret `UPDATER_SIGNING_KEY` (or the project's chosen secret name from Phase 0).
4. **Late Asset Re-Signing:** Whenever additional platform assets (e.g., macOS builds) are attached later to an existing release, regenerate `SHA256SUMS.txt` and re-sign `SHA256SUMS.txt.sig` immediately.
5. **Rollback-Lock Stamp:** Stamp the release body with:
   ```markdown
   Rollback-Lock: `v<effective_lock>`
   ```
   on every published GitHub Release.

---

## Optional Post-Publish Pre-Release Cleanup (Irreversible)
> **Irreversible Remote Action:** Deleting remote GitHub Releases and Git tags permanently removes those release records and attached assets from the remote repository and cannot be automatically undone. Only enable this step when the repository owner explicitly opts in during Phase 0 (otherwise retain pre-release history or support a dry-run mode).

When publishing an **official** `v<VERSION>` release with cleanup explicitly enabled:
1. Publish `v<VERSION>` with its verified archives, `SHA256SUMS.txt`, `SHA256SUMS.txt.sig`, and `Rollback-Lock` stamp **first**.
2. **Immediately AFTER** the official release publishes and verifies successfully (**never before**), remove obsolete pre-releases and their Git tags in the half-open interval:
   ```text
   (prev_official, target_ver]
   ```
   For example, after `v0.5.1` publishes cleanly (with `prev_official = v0.5.0`), remove `v0.5.1-test.1`, `v0.5.1-test.2`, etc.
3. If the official publish step fails for any reason, abort cleanup and leave all existing pre-releases and tags intact.

---

## Required CI Test Matrix
Run unit tests for **both** Program 1 and Program 2 on every PR and release build covering:
- Full 4-rule multi-channel decision matrix (all scenarios in [version-engine-and-rollback.md](./version-engine-and-rollback.md))
- SemVer 2.0 5-tuple ordering and official-to-pre-release rollback-lock non-leakage
- Ed25519 signature verification (valid key/sig passes; tampered checksums, wrong key, truncated/oversized sig fail)
- URL allowlist and redirect validation (rejects HTTP, unknown hosts, `@` credentials)
- Path validation (rejects `..`, separators in target filename, `--staged` outside `--staging-dir`, non-64-hex `--sha256`)
