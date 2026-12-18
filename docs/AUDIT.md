# Independent-style engineering assessment
18 December 2026 · **NOT READY**

## Five material weaknesses
1. **Deployment evidence.** The non-root profile created all 14 resources after a stage tagging permission correction. A [live workflow](LIVE_TESTS.md) succeeded. One worker received the welcome audio. Supervisor delivery, independent bucket controls and actual charges remain unverified.
2. **First audio delivery.** Missing objects can return 403 without [bucket listing permission](https://docs.aws.amazon.com/AmazonS3/latest/API/API_GetObject.html). Added ListBucket only for the dedicated audio bucket. First playback and Hindi review remain outstanding.
3. **Failure recovery.** A failed execution start previously returned success. It now surfaces for retry with deterministic execution identity. Obsolete controls are suppressed before retry. A crash after acceptance can still duplicate a send. Four exhausted claims need operator investigation. Emergency text may repeat on webhook redelivery.
4. **Conflicting actions.** Added concurrent revision tests, strict action shape, older-date protection and a fix for reopening a confirmed need on later neutral answers. Test real DynamoDB contention before expanding.
5. **Scale and retention.** The one-trio aggregate rewrites growing history and eventually reaches the item limit. Restrict the demo to synthetic data, inspect item size and delete after review. There is no field adoption or outcome evidence.

## Subjective judging assessment
|Criterion|Score / 5|Reason|
|---|---:|---|
|Idea and impact|4|Confirmation addresses a concrete gap. Target adoption remains unverified.|
|AWS integration|3|Real timer, persistence and audio evidence. The HTTP endpoint passed three live checks. One Telegram delivery is documented. The full handoff remains open.|
|Design and usability|3|Hindi audio and buttons support access. One private chat screenshot confirms receipt. Audio comprehension remains untested.|
|Execution|3|Working local transitions and adversarial tests. Recovery still depends on operators.|
|Demo video|0|No recording exists.|

## Security review
No matching credentials in the repository pattern scan. It covers selected AWS keys, bot tokens and private keys in working files and Git patches. It cannot rule out arbitrary secrets. The named non-root deployment user was verified via STS. Inspect generated SAM role policies, confirm all four S3 public access settings and log retention, rotate any exposed secrets and check redacted error logs before recording. The live endpoint rejected the incorrect secret with HTTP 403. Participant registration and teardown remain untested.
