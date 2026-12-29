# Platform Mechanics & Scope Adaptations

OS-specific execution, file-replacement safety, PID-reuse protection, and scope boundaries.

---

## Updater Launch Strategy
- **Unix / POSIX (Linux, macOS):**
  - Launch the **sibling updater binary directly** from the install directory.
  - Avoid copying to `<data_dir>`, which may be mounted with `noexec`.
- **Windows:**
  - Prefer copying the updater to `<data_dir>/updater/` (skip-if-identical check + short retry loop) so the original directory can be cleanly updated.
  - If execution from `<data_dir>/updater/` is blocked (e.g., AppLocker or WDAC policy), fall back to launching the sibling updater binary directly.

---

## PID-Reuse-Safe Exit Wait
Never rely solely on raw `/proc/<pid>` existence or a simple PID check — operating systems reuse PIDs rapidly.

- **Linux:** Match `readlink("/proc/<pid>/exe")` against the expected target executable path (stripping any trailing `" (deleted)"` suffix) **alongside** IPC `PING`/`PONG` polling.
- **macOS / BSD:** Combine process exit observation with IPC `PING`/`PONG` checks.
- **Windows:** Wait on an opened process handle (`OpenProcess` + wait) rather than PID polling alone, paired with IPC `PING`/`PONG`.

---

## Windows Defender & File-Lock Retries
- Close all extracted archive/file handles **immediately** before attempting renames or swaps.
- Wrap all file `rename`, `remove`, and `.old` rollback operations in short retry loops (e.g., **150 ms** backoff interval) to tolerate transient antivirus/Defender or indexer locks.

---

## Install Scope & Distribution Notes

| Concern | Default Scope | Adaptation Needed When... |
| :--- | :--- | :--- |
| **Install Permissions** | Portable / user-writable directories | App installs under `Program Files`, `/Applications`, or `/usr/local/bin` → requires an OS-native elevation flow (e.g., UAC / `osascript` / `pkexec`), implemented **only** when explicitly requested and approved by the project owner in Phase 0; never install or modify system services automatically |
| **Binary Layout** | Two-binary static/single-file swap | App is multi-file (DLLs, Electron, asset directories) → use **directory-level or manifest-based replacement** with cleanup of obsolete files from the previous version |
| **OS Code Signing (Optional)** | Ed25519 update verification only | Production distribution → macOS Gatekeeper/TCC stability benefits from **Apple Developer ID + Notarization**; Windows SmartScreen/Defender trust benefits from **Authenticode signing** |
