# Session 42 — offline acceptance increment

Baseline: feat/platform-mock-registry e90c5369d83990594e575a3942fdf3435d62e8ec.
CI run 50865300195: Ubuntu and Windows core jobs successful (57 dependency-free
and six integration tests configured). This is baseline evidence, not new-head CI.

## Pre-change decision record

Hypothesis: a persistent, scoped fixture workspace with a durable stop fence,
explicit recovery and a read-only status export reduces accidental replay and
operator confusion. Expected value: risk reduction, not realized profit.
Evidence: existing desktop fixture uses an in-memory DB, mobile shows simulated
checkboxes, Windows delivery is absent; CI above verifies core mocks only.
Unknowns: full Master Roadmap unavailable in branch; real Windows installation,
approved native media binaries, profitability and platform effects unverified.
Simplest alternative: keep CLI and manual status; use stdlib SQLite/Tk and
a source-only Windows portable ZIP rather than introduce an installer dependency.
Failure modes: abandoned run, concurrent start, stale completion, cross-shop
status/cache leakage, stale imported status and unsafe package contents.
Acceptance: two fixture shops, restart persistence, stop fencing, explicit
discard/no replay, scoped sanitized import/export, package smoke test, all-agent
evidence matrix with mock versus missing clearly distinguished.
Rollback: revert additive commits; preserve DB separately; no migration of
existing queue or credentials. Do not pilot live or activate paid services.

## Session 42 local acceptance (2026-12-22 ICT)

- Python 3.12.16: 65 tests passed (63 dependency-free/core including six
  new tests, plus two encrypted-backup tests using installed cryptography).
  Pinned A02/A03 adapter test files taken from CI's exact repository revisions
  via read-only repository connector. No dependency installation.
- Node: 11 status validation checks passed (valid, malformed, unsafe flags,
  scope, state, timestamps, result shape, size, redaction).
- Actual FFmpeg synthetic PCM -> H.264/AAC MP4 -> decode: 3,963 bytes;
  no TTS engine available here; full Vietnamese two-shop self-test attempted
  and blocked at native binary preflight. GUI and Windows runner not available
  locally. No actual profit or platform effect.
- Portable ZIP: generated twice with equal SHA-256, ZIP integrity verified,
  extracted launcher's Python module --help executed on Linux. Windows command
  launcher smoke added to Windows CI; unsigned source-only, not a standalone
  installer, runtime and approved native binaries must be installed separately.
- Stop polls durable fence every 100 ms while native child runs; kill and wait
  confirmed by real child test. Explicit operator confirmation needed before
  abandoning a previous process. No automatic replay or resume.
- Completed preview bytes and scoped synthetic audio cache/ledger persist in
  SQLite under LOCALAPPDATA (or local share on non-Windows). Never use real
  account data. A new run removes the previous preview. Status snapshot is
  local, untrusted, read-only; timestamp is not a live heartbeat.

## Eight-agent acceptance coverage (offline only)

| Agent | Executed evidence | Remaining acceptance |
|---|---|---|
| AI01 orchestration | test_a02 (lease review, bounded retry); test_a03 (transactional cap, paid disabled); test_desktop_workspace | Graph + Huey dependency integration not locally rerun; baseline CI green; daily/shop caps not proved by these mocks |
| AI02 research | test_affiliate_mvp (manual CSV/evidence); test_extraction_gateway (scoped cache and cap) | Authorized API integration, pagination/signatures and verified sources absent |
| AI03 opportunity | test_product_scoring, test_profit_risk | Real commission, reversal and demand evidence absent |
| AI04 production | test_audio_cache, test_cached_tts, test_offline_pipeline; real FFmpeg encode/decode | Native Vietnamese speech and GUI end-to-end blocked; asset licensing and all production capabilities not accepted |
| AI05 compliance | test_content_gate and test_mvp_review (manual review, no publish) | Human compliance review and platform policy acceptance pending |
| AI06 distribution | test_platform_mock, test_binding_gate (20 synthetic workspace bindings); package smoke | Actual platform packaging, links and scheduling policy not accepted; ZIP is desktop packaging only |
| AI07 execution | test_bound_queue, test_worker_supervisor, test_native_stop, test_security, test_desktop_workspace | Live browser/authorization and platform risk responses not tested; no evasion |
| AI08 analytics | test_profit_ledger, test_reconciliation, test_profit_risk | Actual settled revenue and attributable costs unknown; no profitability claim |

This covers all eight agent responsibilities with partial offline evidence,
not acceptance of all 31 capabilities. Keep manifest candidate status unchanged.
New CI is configured on the existing feature branch; only report its conclusion
after checking the actual workflow run. No merge.

## GitHub verification after explicit user approval

Feature branch updated without merge to 121e4c4909a22b98598600ee62a929e2024470b1
(parent f838f0d24625e5b709245219e52e997d7594ae42). All 16 changed files
matched locally tested Git blob hashes. New-head Core mock CI
https://github.com/market-VietNam/AI00-Auto-MMO-Desktop/actions/runs/50926550474
completed successfully on both Ubuntu 24.04 (job 157207997684) and
Windows 2025 (job 157207997150): core 63-test suite, mobile status parser,
source portable build and Windows launcher smoke, dependency audit, six
integration/consumer tests, and candidate lock/audit steps passed.
This is exact code-head evidence, not native GUI, Vietnamese TTS, standalone
installer, real platform or full 31-capability acceptance.
The following documentation-only roadmap/evidence commit skips duplicate CI;
the executable tree remains unchanged. No merge, real posting, live platform
calls or paid services authorized.
