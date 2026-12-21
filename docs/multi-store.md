# Multi-store PoC

Local SQLite workspace registry only. Bulk create is idempotent by generated name. Active flags represent desired state, not running jobs. No real platform accounts, credentials, AI calls or publishing.

Run tests from root in PowerShell: `$env:PYTHONPATH = 'src'; py -m unittest discover -s tests -v`.

Next: persistent task queue with store-scoped idempotency, leases, fair scheduling, per-store limits, isolated results, and global budget reservations. Start with two cloud calls and one browser worker; benchmark before increasing. Stop must prevent new dispatch, not imply cancellation of external actions already submitted.
