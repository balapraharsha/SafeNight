# ENGINEERING INTERVIEW

**Who owns the truth?** DynamoDB records the decision. A timer carries a version and cannot override a newer worker response. Walk through the stale save in tests/test_store.py.

**Why can a message repeat?** Telegram acceptance and the subsequent database write are separate. A crash between them leaves an expired lease. Explain the trade between retrying and losing an alert.

**What would fail first at scale?** The site record grows with each audit entry and the scheduler scans all users. Split by site and date, use separate ledger items, expire only temporary deduplication keys and partition scheduled work.

**What did you measure?** Explain the synthetic baseline and demo budget. Distinguish directed requirements, Codex implementation and any future personal validation. Never describe a staged confirmation as physical evidence.

## Additional review
Explain how a retry after StartExecution loses its response. The ledger persists the timer intent, the same execution name is reused, and a later receipt cannot be inferred from that execution's success. Explain the two-thread stale-read tests and why suppressing dispatch limits what they prove. See [audit](AUDIT.md).
