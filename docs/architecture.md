# Desktop architecture

Windows x64 first; UI framework pending selection. Python backend with replaceable module adapters. AI01 LangGraph is the selected orchestrator; its PoC is not accepted yet. A03 gateway selection pending. Cloud-first, free-first, optional Ollama. No paid calls until billing and budget enforcement are tested.

## Integration contract
Each module declares ID, version, upstream, license, capabilities, input/output schema and health check. Tasks carry task_id, schema_version, capability_id and idempotency_key. Results carry status, data, error and usage. Never pass secrets in task payloads. Use bounded retries and explicit timeouts. Pin dependencies and verify licenses before distribution.

## Distribution
Build installer and portable archive on clean Windows, verify checksums, test restore and rollback, publish versioned GitHub Releases. No installer exists yet. Store operational data outside installation directory; use OS credential storage. Backups must exclude plaintext credentials and be tested before migration.
