# DATA MODEL

Data has one string partition key pk. user#ID stores site and private onboarding status. site#random stores one synthetic trio ordered worker, primary, backup. Registration uses four conditional puts in one transaction. Nightly scheduling scans the small table and filters configured months locally.

The current check uses worker ID and local date, ordered answer indices and audit entries. A request holds needs, owner, status and action version. Only the owner can acknowledge or report. Only the worker can confirm the current report. Rejection invalidates old buttons. Audit entries contain time, actor, state and update key. Ledger and seen keys suppress replay under rev=:v. No GSI or TTL. Remove demo data after review. Never expire unresolved records. Split audit and deduplication rows before long use because the aggregate grows toward 400 KB.

## Bilingual update
The existing site item stores languages by registered Telegram ID. The menus map stores the latest unconsumed language prompt per participant. A conditional revision write both consumes the menu and persists the chosen locale. No backfill is required. Unset workers default to hi-IN and supervisors to en-IN. Accepted delivery entries include language and audioMode, which distinguish an upload, reuse, text fallback and a text-only job. New question results use catalog keys. Historical answers and request states remain unchanged.
