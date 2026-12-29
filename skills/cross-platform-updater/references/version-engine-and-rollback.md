# Multi-Channel Version Engine & Tamper-Proof Rollback Lock

Both **Program 1** and **Program 2** must implement identical discovery, SemVer 2.0 comparison, decision rules, and rollback-lock logic — covered by unit tests in both binaries.

---

## Release Discovery, Caching & Rate Limits
1. Query `GET /releases?per_page=100` (4 MB JSON cap).
2. Filter out:
   - Draft releases
   - Releases missing any of: the platform archive, `SHA256SUMS.txt`, or `SHA256SUMS.txt.sig`
3. **Fallback for high-volume repos:** If the first 100 releases contain **no valid official release**, call `GET /releases/latest` and **append** it into the evaluated list so both official update discovery **and** `effective_floor` include it.
4. **Caching:** Store `ETag`, timestamp, and response body in `<data_dir>/releases-cache.json`. Send `If-None-Match` and reuse cached data on `304 Not Modified`.
5. **Startup cooldown:** Apply a **30-minute** cooldown to automatic startup update checks.
6. **Rate limits:** Return clear, actionable errors on HTTP `403` and `429`.

---

## SemVer 2.0 Pre-Release Scheme
- Official releases: `vX.Y.Z` (e.g., `v0.5.1`)
- Pre-releases: `vX.Y.Z-test.<N>` (e.g., `v0.5.1-test.1` → `v0.5.1-test.2` → `v0.5.1`)
- Pre-releases allow rapid test iterations without burning official version numbers.

### Total Order Key (5-Tuple)
Use this exact key for all comparisons and rollback-floor calculations:

```text
order_key = (major, minor, patch, !is_prerelease, prerelease_num)
```

Because `!is_prerelease` is `false` (`0`) for pre-releases and `true` (`1`) for official releases:
- `(0, 5, 1, false, 1)` (`v0.5.1-test.1`) < `(0, 5, 1, false, 2)` (`v0.5.1-test.2`) < `(0, 5, 1, true, 0)` (`v0.5.1`).
- An official release's rollback lock **never leaks** onto an earlier pre-release of the same `X.Y.Z`.

---

## 4-Rule Decision Engine

Evaluate in strict priority order:

| Priority | Condition | Result |
| :---: | :--- | :--- |
| **1** | `latest_official > local_ver`, OR (`latest_official == local_ver` AND `local_is_pre`) | `BothAvailable` if `latest_pre > latest_official`, else `OfficialOnly` (direct 1-step jump) |
| **2** | `pre_ver > local_ver`, OR (`pre_ver == local_ver` AND `pre_num > local_pre_num`), OR (`pre_ver == local_ver` AND `pre_num == local_pre_num` AND different valid hex commit SHA **on pre-release builds only**) | `PrereleaseAvailable` |
| **3** | Local pre-release is ahead of `latest_official` (no newer pre-release) | `OnPrereleaseAhead { official }` |
| **4** | Otherwise (official up-to-date) | `UpToDate` |

### Required Unit Test Scenarios (Run in Both Programs)
- Official `0.5.0` → official `0.5.1` available → `OfficialOnly`
- Official `0.5.0` → official `0.5.1` + pre `0.5.2-test.1` → `BothAvailable`
- Pre `0.5.1-test.2` → official `0.5.1` available → `OfficialOnly` (1-step jump)
- Pre `0.5.1-test.1` → pre `0.5.1-test.2` (no official `0.5.1`) → `PrereleaseAvailable`
- Pre `0.5.1-test.2+aaaa111` → pre `0.5.1-test.2+bbbb222` → `PrereleaseAvailable`
- Official `0.5.1+aaaa111` → official `0.5.1+bbbb222` → `UpToDate` (SHA tie-break is pre-release only)
- Pre `0.5.2-test.1` with only official `0.5.1` → `OnPrereleaseAhead { official: 0.5.1 }`
- Official `0.5.1` with no newer releases → `UpToDate`

---

## Tamper-Proof Rollback Lock
- Compile `lock_rollback` (`bool`) and `min_rollback_version` directly into **both** binaries (**zero disk lock files** that could be deleted or tampered with).
- Stamp ``Rollback-Lock: `v<effective_lock>` `` into every GitHub Release body.
- Compute `effective_floor` as the maximum **5-tuple `order_key`** across:
  - Compiled `min_rollback_version`
  - Any `Rollback-Lock` tags from applicable evaluated releases (including the `/releases/latest` fallback when triggered)
- **Non-leakage check:** If `v0.5.1` carries ``Rollback-Lock: `v0.5.1` ``, its order key is `(0, 5, 1, true, 0)` — strictly greater than `v0.5.1-test.2` `(0, 5, 1, false, 2)`, so it does not falsely block or leak onto pre-release ordering.
- When `lock_rollback == true` or a candidate target is strictly below `effective_floor`, **disallow rollback** by excluding ineligible versions from actionable downgrade options and transparently reporting the active rollback floor (`min_rollback_version` / data-compatibility lock) if the user inspects or requests a downgrade.
