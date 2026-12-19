# Acceptance audit • 18 December 2026
Windows, Python 3.12.13. The original 15 pytest cases passed before changes. Run `python -m pytest -q` from the repository root with the README environment. Numbers below refer to the original acceptance list, independent of pytest parameter counts.

|Scenarios|Evidence and scope|
|---|---|
|1–2|test_app exercises approved /start activation and unknown sender rejection. The administrator registration transaction still needs live verification.|
|3–9|test_domain and test_store cover scheduled creation, all three answers, no reported hazard, indoor fuel, missing blankets, unknowns and request creation.|
|10–14|test_resolution covers acceptance, delivery, confirmation, rejection and reopening. test_audit guards against accidentally reopening a resolved need on a later neutral answer.|
|15|test_app records emergency text before the write and checks for 112. No network timing measured.|
|16–19|test_store replays scheduled events and updates. test_callback_replay uses a private callback twice and repeats the same button under a fresh update ID.|
|20–25|test_timeout and test_demo inject missing worker and supervisor deadlines, reminder, backup, repeated escalation and late response.|
|26–27|Two threads read the same revision behind a barrier. A synchronized fake conditional write forces the loser to reload. Compare primary and backup delivery, then confirmation against its timeout. Dispatch is suppressed in these races. Moto separately rejects a stale DynamoDB save.|
|28|No callback tokens exist in this Wait-state design. Stale timer references are exercised separately.|
|29–31|HTTP 429 and socket timeout, negative Telegram response, S3 reuse and text fallback are simulated.|
|32|No SendTaskSuccess operation. The equivalent failure test commits first, loses StartExecution response and retries the same name and input without duplicate sends.|
|33|A final confirmation timeout leaves the request open. Whole execution expiry still requires AWS evidence.|
|34–38|Private chat, wrong header, foreign worker, worker role misuse, supervisor confirmation and old buttons are rejected locally.|
|39–40|Malformed JSON is rejected. Captured emergency stdout is empty. CloudWatch and third-party error paths remain unverified.|

Additional coverage checks default profile exclusion through code review, root/account/region rejection through tests, malformed actions, superseded controls and out-of-order dates. SAM lint checks structure only. These tests are local. See [live AWS checks](LIVE_TESTS.md) for the separate deployment evidence.
Pre-upgrade run on 18 December 2026 · 24 passed in 5.11 seconds. Ruff E4/E7/E9/F and format checks passed.

## Bilingual regression run
32 tests passed on 18 December 2026. Eight new pytest cases cover two onboarding and normal questionnaire paths, invalid and stale selections, recipient-specific escalation, worker rejection and final confirmation, a persisted mid-check switch over an escalated request, both emergency paths, file-ID reuse and catalog parity. The original normal-result assertion now checks the language-independent result key. The two-language tests use local simulations including Moto. At that point the three-role flow had only local coverage. See the 19 December update below.

The packaged handler was also imported locally and exercised for language selection and the English first question. CloudFormation updated the existing stack. See [worker evidence](BILINGUAL_EVIDENCE.json) for the separate live scope.

## Final defect audit
All five additional regression tests failed against the previous implementation. After the corrections the suite passed 37 cases.

| Reproduced problem | Regression check |
|---|---|
| Failed confirmation follow-up could reach backup after closure | Retry now checks both pending state and request version |
| Failed incomplete-check warning could reach primary after completion | Retry now checks date and remaining answers |
| Reassigned recipient could receive an old site's delivery | Require active site membership at dispatch |
| Unsupported private media prompted unnecessary webhook retries | Acknowledge ignored content without database access |
| A failed emergency guidance send prevented alert processing | Still attempt the independent alert and return a retryable status |

The packaging check also compares syntax trees before and after escaping Unicode. A processed-template mismatch was observed and corrected. The final embedded code matched the CloudFormation response. This does not establish post-fix audio playback.

The 19 December rerun passed all 37 tests in 15.48 seconds. Ruff checks passed and all 18 files were formatted. [Live evidence](STAGED_RUN.md) separately covers both supervisor deliveries.

Remaining gaps include live duplicate confirmation after closure, real IAM binding inspection, production-level contention, replay after a crash between Telegram acceptance and recording it, timer exhaustion, long-term item growth, cold starts under load, clinical review and actual teardown. No line coverage percentage was measured.

## README verification rerun

All 37 tests passed in 20.35 seconds. Ruff passed E4, E7, E9 and F checks. All 18 Python files passed the format check. This was a local rerun. The live observations retain their original dates.
