# Security & Signing Specification

All rules in this document apply identically to **Program 1 (Main App)** and **Program 2 (Standalone Updater)**.

---

## Network & Redirect Security
- **HTTPS-only:** Reject `http://` and all non-HTTPS schemes.
- **Strict host allowlist:** Allow only:
  - `api.github.com`
  - `github.com`
  - `objects.githubusercontent.com`
  - `release-assets.githubusercontent.com`
- **Reject credentials in URLs:** Deny any URL containing `@` userinfo.
- **Re-validate every redirect hop:** Do not let the HTTP client silently follow redirects to unvalidated hosts or downgraded schemes. Validate scheme, host allowlist, and absence of `@` on each redirect target.

---

## Ed25519 Verification & Checksums
1. Download `SHA256SUMS.txt` and `SHA256SUMS.txt.sig` from the target release.
2. Verify the **Ed25519 signature** (`SHA256SUMS.txt.sig`) against the **compiled-in public key** **strictly before parsing** `SHA256SUMS.txt`.
3. If the signature is missing, malformed, wrong length, or invalid, abort immediately without parsing checksums or downloading the archive.
4. Parse the verified `SHA256SUMS.txt` to extract the expected 64-hex SHA-256 digest for the target platform archive.
5. Stream the release archive in **64 KB chunks** into `<data_dir>/update-staging-<pid>`, computing SHA-256 inline while enforcing `max_asset_mb`.
6. Compare the computed digest against the expected digest in **constant time**.
7. In Program 2 (`--silent`), re-verify the staged file's SHA-256 in **constant time** before terminating Program 1 or replacing any files.

---

## Hard Size Caps

| Artifact | Hard Cap | Notes |
| :--- | :--- | :--- |
| `SHA256SUMS.txt.sig` | `128 B` | Ed25519 raw/encoded signature cap |
| `SHA256SUMS.txt` | `1 MB` | Verified before parsing |
| GitHub Releases API JSON | `4 MB` | Applies to `/releases?per_page=100` and `/releases/latest` |
| Platform release archive | `max_asset_mb` | Default `100 MB`, clamped to `10..=2048 MB` |

Always enforce caps during streaming reads (do not buffer unbounded responses into memory before checking length).

---

## Argument & Path Validation (Program 2 `--silent`)
- `--sha256`: must match exactly 64 hexadecimal characters (`[0-9a-fA-F]{64}`).
- Target filename: plain filename only — reject `/`, `\`, `..`, drive letters, or NUL bytes.
- `--staged`: canonicalize both `--staged` and `--staging-dir` (resolving symlinks and relative segments) and assert `--staged` is strictly contained within `--staging-dir`.
- Exit token: read strictly from piped `stdin` (`--token-stdin`), compare in **constant time** against the per-process 128-bit random token. Never log or write the token to disk.
