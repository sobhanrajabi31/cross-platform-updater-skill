# Architecture & IPC Specification

Detailed contract for **Program 1 (Main Application)**, **Program 2 (Standalone Updater)**, secret token handoff, local IPC transport, and post-launch health-check auto-rollback.

---

## Program 1 — Main Application (Updater Client)

Package Program 1 and Program 2 together inside every platform release archive.

### Version Identity (`--version`)
- Embed at compile time:
  - SemVer core (`X.Y.Z`)
  - Channel flag (`is_prerelease`)
  - `prerelease_num` (for pre-releases)
  - 7-character Git commit SHA
- Support `--version` printing:
  - Official: `X.Y.Z+<sha>`
  - Pre-release: `X.Y.Z-test.<N>+<sha>`
- Write the exact same string to `<data_dir>/version.txt` **only when the content has changed** (avoid unnecessary disk writes).

### Startup Hygiene
On startup, clean up leftover update artifacts:
- `.old` binaries
- `.App-Updater.exe.old` (Windows)
- `.App.app.old` (macOS)
- `update-staging*` directories older than **1 hour**

### Launching Program 2 & Token Handoff
- Generate a fresh per-process **128-bit random exit token** at startup.
- **DO NOT pass the exit token in CLI argv (`--token <secret>`)** — argv is readable via `/proc/<pid>/cmdline`, `ps`, and WMI.
- Pass `--token-stdin`, write the token over piped `stdin`, then **flush and close** the pipe.
- Launch location:
  - **Unix/POSIX:** launch the sibling updater binary directly from the install directory (avoids `noexec` mounts on `<data_dir>`).
  - **Windows:** prefer copying the updater to `<data_dir>/updater/` (skip-if-identical + retry), falling back to the sibling updater if blocked (e.g., AppLocker/WDAC).

---

## Single-Instance & Graceful Exit IPC Listener

The local IPC listener serves two roles:
1. **Single-instance `SHOW`** — focus/restore the existing application window when a second instance launches.
2. **Updater coordination:**
   - `PING` → responds `PONG` (liveness check for exit wait and post-launch health-check).
   - `exit_for_update <token>` → verifies `<token>` in **constant time** against the per-process 128-bit random token; on match, flushes application state and exits cleanly.

### Transport Choice (Pick One in Phase 0)
- **Option A (Recommended for strict local isolation):**
  - **Windows:** Per-user Named Pipe protected with SDDL granting access only to `SY` (SYSTEM), `BA` (Built-in Administrators), and `IU` (Interactive User).
  - **Unix/POSIX:** Unix Domain Socket with `0600` file permissions.
- **Option B (Simpler cross-platform fallback):**
  - Ephemeral loopback TCP socket bound to `127.0.0.1:0`, passing the assigned port to Program 2.

---

## Program 2 — Standalone Updater (Dual-Mode Executable)

### Mode A — `--silent` (App-Initiated In-Place Update)
1. **Validate inputs strictly:**
   - `--sha256` must be exactly 64 hex characters.
   - Target filename must contain no path separators or traversal segments.
   - Canonicalized `--staged` path must reside strictly inside canonicalized `--staging-dir`.
2. **Read exit token** from `stdin` (via `--token-stdin`).
3. **Re-verify SHA-256** of the staged file in **constant time**.
4. **Request graceful exit** by sending `exit_for_update <token>` over IPC.
5. **Wait for Program 1 exit** using PID-reuse-safe checks (see [platform-mechanics.md](./platform-mechanics.md)).
6. **Replace atomically**, keeping the previous binary as `.old` (do **not** delete `.old` yet).
7. **Relaunch with post-launch health-check:**
   - Within a **10s timeout**, confirm both:
     - `child.try_wait()` reports the new process is still running, **and**
     - IPC `PING`/`PONG` succeeds **and** the process remains alive for **1.5s** afterward.
   - **If healthy:** leave `.old` for Program 1's next startup cleanup.
   - **If the new version crashes or fails to respond:**
     1. Kill the unhealthy process.
     2. Roll back `.old` → target (with retry loop on Windows).
     3. Relaunch the previous healthy version.
     4. **Do NOT overwrite `version.txt`.**

### Mode B — Interactive Console (User-Initiated Recovery / Manual Update)
1. Detect installed version via `MainApp --version` (fallback: `<data_dir>/version.txt`).
2. Run the exact same Ed25519 + SHA-256 + SemVer decision engine as Program 1.
3. Prompt the user before downloading.
4. Wait if Program 1 is currently running (detect via IPC `PING`/`PONG`).
5. Install atomically (keeping `.old` for the new app's startup cleanup).
6. **Do NOT auto-relaunch** in interactive mode.
