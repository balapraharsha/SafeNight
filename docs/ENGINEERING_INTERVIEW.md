# SafeNight engineering interview guide

Use the repository when answering. Describe decisions you directed and work you personally verified. [Contributions](CONTRIBUTIONS.md) and [AI disclosure](AI_DISCLOSURE.md) distinguish the product brief from Codex-assisted work.

## Customer and ownership

**1. What customer problem is narrower than winter safety?** A worker can know charcoal is dangerous and still lack a blanket. The product captures the shortage, makes one person accountable and asks the worker to verify delivery.

**2. What evidence supports the idea?** Public-health guidance and North India case reports establish the hazard. They cannot establish guard-specific prevalence or acceptance. Start with the [source review](PROBLEM_VALIDATION.md).

**3. Which part would you measure first in a pilot?** Measure the share of eligible workers who can privately complete a check without assistance. Track confirmed receipt against all requests, keeping unreachable workers visible. Avoid drawing health conclusions.

**4. What happens if a supervisor retaliates against someone reporting a shortage?** The prototype cannot prevent retaliation. A field deployment needs a safe reporting policy, independent escalation and voluntary participation. Do not enroll vulnerable people before those safeguards exist.

**5. How do you describe your contribution accurately?** Identify the requirements and trade-offs you directed. Point to generated code and test evidence separately. Explain the unresolved live handoff. Avoid claiming personal implementation or operation of steps you did not perform.

## Architecture

**6. Why Telegram?** Private inline buttons support structured answers and audio in an existing client. Each participant must initiate contact. Device access, privacy and Telegram adoption are constraints.

**7. Why choose HTTP API and Lambda?** One authenticated POST route needs little idle capacity. Lambda handles short updates. Synchronous sends can still consume the 28-second function deadline, so measure slow-call behavior before scaling.

**8. Why Standard Step Functions?** The state machine waits without keeping Lambda running. Each timer carries a check date or request version. The clock can finish while assistance remains outstanding.

**9. Why no callback tokens?** A button updates authoritative DynamoDB state. Wait tasks later read that state. This removes token storage, expiry and callback resumption but spends transitions even on early replies.

**10. What is the source of truth?** A site record contains the current check, request, roles, versions, ledger and audit. Step Functions execution success only reports progress through a timer.

**11. What does the scheduler do?** A disabled Scheduler rule supplies the scheduled timestamp. The function converts it to Asia/Kolkata, filters configured months and activated workers, then uses a local-date deduplication key.

**12. What makes bilingual escalation possible?** An answer index maps to a canonical need such as blankets. Each notification uses the recipient’s preference at dispatch. The worker can answer in Hindi while the primary sees English.

## Concurrency and recovery

**13. Where is the atomic commit?** store.save conditionally replaces the site item using its prior revision. The transition, seen key and outgoing intents are recorded together. No transaction includes Telegram or the workflow engine.

**14. What if two handlers read the same revision?** One conditional write succeeds. The loser reloads current state and repeats authorization and transition logic. The transition loop permits six attempts. Tests synchronize two readers with a barrier.

**15. Why does update deduplication alone fail?** A second tap can generate another Telegram update. The question index, current menu key or request version must also match. Repeating an already consumed confirmation has no effect.

**16. How can a late primary response cause trouble?** A stale acknowledgement might reclaim an escalated case. Escalation changes both owner and version. A former owner's old button cannot satisfy both conditions.

**17. What if the worker rejects a delivery?** Rejection issues a new version, records REOPENED and starts another response timer. A subsequent confirmation must correspond to a new delivery report.

**18. What stops an acknowledgement from suppressing help forever?** Acknowledgement starts a distinct follow-up timer. Demo mode defaults to 45 seconds. A changed delivery version invalidates that timer. An unanswered backup escalation still needs manual oversight.

**19. What if StartExecution succeeds but the client times out?** A stable execution name is derived from site and job key. Retrying the committed intent reuses that name. An existing execution is treated as already started. Check execution history separately for failure.

**20. Can Telegram receive a duplicate?** Yes. Acceptance can precede a crash before the ledger write. A 35-second claim limits simultaneous sends, but later reconciliation can send again. Four claims are allowed. There is no always-on repair worker.

**21. How did the audit improve stale notifications?** A failed receipt follow-up without buttons could survive closure. The job now records its expected version. A late incomplete-check alert also carries its check date. Regression tests reproduce both races.

**22. Why can a green timer coexist with an unanswered worker?** A Lambda invocation can record a failed notification for later repair and return successfully. The live worker-only site demonstrated this. Check actual recipient evidence as well as execution state.

## Security and operations

**23. How is the webhook protected?** The header is compared to the SSM secret before parsing. The chat must be private, the sender must own it, and an administrator must have registered the identity. A secret alone does not establish a worker role.

**24. What prevents cross-site delivery?** The dispatch path checks current role membership, activation and the recipient's site binding. A reassigned identity fails closed. A change after the final read remains a narrow race.

**25. What does the permissions boundary do?** It caps the SAM-created roles. The inline role grants still decide which actions each role can take. The processed template declares the boundaries. Direct IAM inspection was denied.

**26. What did the S3 checks prove?** Anonymous listing and HEAD of a known MP3 both returned 403. The processed template sets four public-access blocks. That sample cannot prove the deployed bucket policy or rule out all other access paths.

**27. Why store Telegram file IDs as well as MP3s?** The MP3 avoids repeated synthesis. A cached bot-specific ID can avoid uploading the same bytes twice. An invalid ID triggers another upload. Text is sent before speech delivery.

**28. What is the emergency failure path?** Authentication and a preference read precede guidance. No normal questionnaire or write must complete first. If Telegram guidance fails, the updated handler still attempts the supervisor alert and returns a retryable response. It cannot call 112.

## Cost, scaling and judgment

**29. What precisely did the benchmark measure?** A local timer surrounds a scripted domain journey with assertions. No AWS client, Telegram, disk or real wait is timed. Repeat the benchmark and explain why its median is not an API latency.

**30. What fails at 1,000 workers?** A serial scan and outbound work exceed one Lambda deadline. The HTTP stage allows two requests per second sustained. Three thousand answers alone take about 1,500 seconds at that rate. See [capacity model](SCALING.md).

**31. How would you reduce write amplification?** Separate the mutable request from append-only audit and notification records. Keep transactional invariants explicit. Expire deduplication entries only after defining a replay window. No unresolved case should expire.

**32. Why might cost exceed the current estimate?** Retries, larger conditional writes, abuse of the endpoint and long retention all add charges. At 10,000 worker-nights the projected transitions alone exceed the demo ceiling. Billing access was denied.

**33. How did you test for packaging drift?** Compare the locally generated handler to the processed CloudFormation template. After observing replacement characters, escape non-ASCII source and compare Python syntax trees before packaging. The new processed template matched byte for byte.

**34. What is the honest release decision?** Keep the demo private until two additional participants consent. Prove the handoff, obtain a worker decision and record a redacted video. Do not use a simulated backup or an AWS success badge to imply delivery.
