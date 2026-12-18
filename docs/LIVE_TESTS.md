# Live AWS verification · Mumbai

On 18 December 2026 the non-root deployment profile ran one Standard execution against a synthetic DynamoDB record. [Redacted evidence](AWS_EVIDENCE.json) includes service timestamps and stack resource statuses, with no participant identifiers, account IDs, secret values or endpoint URLs.

The record started in AWAITING_WORKER_CONFIRMATION with a newer request version. The workflow received an older response deadline. The two configured 15-second waits measured 15.038 and 15.061 seconds between state entry and exit. Both Lambda tasks succeeded. DynamoDB retained two unique event keys, zero notification jobs and the original unresolved state. The execution took 33.420 seconds including Lambda and orchestration. This checks stale-event handling. It does not establish notification delivery, elapsed time to actual assistance or worker receipt.

Polly Aditi generated 29,353 bytes of Hindi welcome audio using the deployment identity. A repeated cache read matched byte for byte. No Telegram playback was tested. Scheduler reported DISABLED in Asia/Kolkata. CloudWatch Logs reported three-day retention. S3 direct GetPublicAccessBlock inspection was denied by the deployment role. All four blocking controls are configured in the stack.

To refresh evidence in the authenticated project environment run python scripts/aws_evidence.py without --start. The initial write was conditional. Do not create additional records to replay the same run. Keep the separate worker-facing recording gated on consent and actual private Telegram sessions.

A second Standard execution replayed the exact same input at 15:13:59 India time and succeeded at 15:14:30. The record stayed at revision 2 with two unique events, zero jobs and the pending confirmation state. This is a live duplicate processing check with synthetic data.
