# AI Auto MMO — mandatory engineering rules
Derived from user 1.md and approved Profit-first, Safety-first, Automation-second strategy. Safety is a hard constraint, never traded for profit.

## Before every change
Record hypothesis, expected incremental realized net profit or risk reduction, evidence and unknowns, simplest alternative, failure modes, acceptance test and rollback. Prefer a 1–2 shop authorized pilot before scaling to 10–20. Stop or defer work without measurable value. Never claim mock tests establish profitability.

## Hard rules
- No merge, live platform API or paid activation under current authorization.
- Isolate mutable account state, credentials, browser profiles, queues, private caches and media by shop/account. Public nonpersonal product evidence may be shared with provenance and expiry. Shared budget ledger must be transactional.
- Pin upstream versions; keep business logic in adapters, not upstream cores. Evaluate license, security, maintenance, actual cost and benchmark before replacement. Preserve rollback.
- LLM emits schema-validated proposals only. Executors independently enforce permissions, quota, budget, compliance and ownership.
- Immediately pause affected account on 403, 429, CAPTCHA, checkpoint or authentication failure. No evasion, infinite retries or automatic re-enable. Other accounts remain isolated.
- Human approval for first login, credential changes, withdrawals, appeals, compensation/refunds and uncertain external effects. Never bypass CAPTCHA.
- Use authorized connections; no proxy or content variations to evade platform controls. Create genuinely useful differentiated content.
- Desktop primary, cloud contingency only with verified free quota and fenced ownership. No blind replay on uncertain publication.

## Job contract
Require run_id, shop_id, account_id, platform, product_id, stage, status, idempotency_key, content_id, binding_revision, action, attempt, created_at, error_code, error_message. Record latency_ms, estimated and actual cost, currency and FX provenance. Unknown is not zero. Idempotency scoped to account/content/action/revision; reconcile external effects before replay.
Statuses: draft, pending_human, approved, rejected, scheduled, running, published, paused_risk, failed, uncertain, cancelled, reconciled. Per-account concurrency one. Media artifacts/{shop_id}/{run_id}; redact secrets from traces and screenshots.

## Agent responsibilities
AI01: transactional daily/shop/system and monthly caps, bounded retries, cost-aware routing, no paid fallback without approval.
AI02: authorized APIs, OAuth/signatures/pagination, public evidence cache, source timestamps.
AI03: rank expected affiliate commission net of reversals and attributable costs, not sales volume; flag unknowns.
AI04: separate content generation from posting, licensed assets, genuine useful variants, inexpensive CPU render first.
AI05: mandatory compliance gate before scheduling/publishing; check unsupported claims, medical claims, price/offer accuracy, rights and disclosure; uncertainty goes to human review.
AI06: validate platform packaging, links, assets and authorized schedule; respect platform limits.
AI07: per-account lock, immediate circuit breaker, redacted diagnostic traces; no unauthorized browser publishing.
AI08: track per-shop/niche realized net profit, cost/video, cost/order, CTR and retention where available; distinguish estimated, validated and paid commission. Do not scale on views alone.

## Profit and risk feedback
Profit = received commission minus actual attributable costs, including allocated shared costs and taxes where applicable; never confuse GMV with income. Track labor/time separately. Missing cost or revenue means incomplete result. Prespecify experiment window, sample and stop rules; account for delayed settlement. Compare alternatives, propose retain/improve/retire, never autonomously increase spend or publish. Risk gate overrides all profit recommendations. Test offline before authorized pilot. Report actual CI evidence, unresolved blockers and decisions; no zero-error or income guarantee.

## Session 62 — quality and integration policy
Safety remains a hard gate; maximize useful content quality and realized net profit subject to cost and latency budgets. Prefer local native/library/CLI adapters for deterministic work; consider optional local MCP for research/browser tools only when measured benefit exceeds runtime, security and maintenance overhead. No new fork by default; no deletion/archive before dependency and regression review. No remote MCP, live platform calls or paid activation under current authorization. Pin and audit any MCP runtime; allowlist tools, isolate accounts, bound execution and output, treat tool output as untrusted, and fail closed.
Video acceptance must include actual decode, target aspect/resolution (1080p default), intelligible Vietnamese speech, subtitle accuracy/sync, licensed assets, factual claims and human review of visual/audio quality. Do not upscale or rerender without benefit; cache scoped intermediates. SEO/marketing acceptance includes evidence-backed search intent, truthful title/description/CTA, platform-specific packaging, disclosure, and offline validation of affiliate destination and tracking identifiers; live link verification requires separate authorization. No guaranteed rankings or conversion. Measure quality, latency, resource use and actual cost; unknown is not zero.
