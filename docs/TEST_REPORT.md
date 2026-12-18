# TEST REPORT

18 December 2026 · Windows, Python 3.12.13. Fifteen local pytest cases passed, including parameterized checks. Moto simulated DynamoDB and S3. Tests covered stale revisions, duplicate schedules, repeated answers, primary timeout, escalation, rejection, confirmation, failed delivery recovery, HTTP 429, network timeout, fallback, onboarding, malformed input, emergency ordering and header rejection. SAM validate --lint passed.

Interleaving tests simulate stale reads. Real simultaneous clients, deployed ASL, IAM, audio intelligibility and cleanup remain unverified. Token expiry tests do not apply to Wait states. The domain timeout events are injected.
