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
32 tests passed on 18 December 2026. Eight new pytest cases cover two onboarding and normal questionnaire paths, invalid and stale selections, recipient-specific escalation, worker rejection and final confirmation, a persisted mid-check switch over an escalated request, both emergency paths, file-ID reuse and catalog parity. The original normal-result assertion now checks the language-independent result key. The two-language tests use local simulations including Moto. The three-role flow has no live verification.

The packaged handler was also imported locally and exercised for language selection and the English first question. CloudFormation updated the existing stack. See [worker evidence](BILINGUAL_EVIDENCE.json) for the separate live scope.
