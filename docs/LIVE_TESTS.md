# Live AWS verification · Mumbai

On 18 December 2026 the non-root deployment profile ran one Standard execution against a synthetic DynamoDB record. [Redacted evidence](AWS_EVIDENCE.json) includes service timestamps and stack resource statuses, with no participant identifiers, account IDs, secret values or endpoint URLs.

The record started in AWAITING_WORKER_CONFIRMATION with a newer request version. The workflow received an older response deadline. The two configured 15-second waits measured 15.038 and 15.061 seconds between state entry and exit. Both Lambda tasks succeeded. DynamoDB retained two unique event keys, zero notification jobs and the original unresolved state. The execution took 33.420 seconds including Lambda and orchestration. This checks stale-event handling. It does not establish notification delivery, elapsed time to actual assistance or worker receipt.

Polly Aditi generated 29,353 bytes of Hindi welcome audio using the deployment identity. A repeated cache read matched byte for byte. No Telegram playback was tested. Scheduler reported DISABLED in Asia/Kolkata. CloudWatch Logs reported three-day retention. S3 direct GetPublicAccessBlock inspection was denied by the deployment role. All four blocking controls are configured in the stack.

To refresh evidence in the authenticated project environment run python scripts/aws_evidence.py without --start. The initial write was conditional. Do not create additional records to replay the same run. Keep the separate worker-facing recording gated on consent and actual private Telegram sessions.

A second Standard execution replayed the exact same input at 15:13:59 India time and succeeded at 15:14:30. The record stayed at revision 2 with two unique events, zero jobs and the pending confirmation state. This is a live duplicate processing check with synthetic data.

## HTTP and bot identity
CloudFormation reached UPDATE_COMPLETE with all 14 resources created after the tagging permission correction. Telegram getMe confirmed a valid dedicated bot. The [redacted HTTP probe](HTTP_EVIDENCE.json) shows a 403 for the wrong secret, a 400 for malformed input with the right secret and a 200 for a synthetic unregistered private sender. These requests came from the verification script. They do not prove receipt by a Telegram user.

## Live Telegram delivery
The webhook reported the deployed HTTPS URL, no pending messages and no delivery error during the welcome check. A one-time private enrollment message identified the consenting worker. No supervisors were enrolled. DynamoDB recorded activation and accepted dispatch. The supplied Telegram screenshot shows the Hindi welcome, check and help buttons, an emergency button, and check.mp3 (00:09, 55.1 KB). This confirms receipt. Listening and comprehension have not been established.

The original screenshot is held locally outside version control because it includes onboarding text. Its SHA-256 is A8710C3E8481D3B4D31BC2A3E24B18206FE606862150BD5291A9666EAAA1FFB7. See [redacted Telegram state](TELEGRAM_EVIDENCE.json). The shorter Polly cache probe above used the welcome phrase alone. The delivered greeting includes the command list.

## Worker hazard branch
The 09:57:45 UTC snapshot shows one answer, indoor fuel. The Telegram screenshot shows preventive guidance, a request acknowledgement and question two. Both the check and response executions succeeded. DynamoDB recorded REQUESTED → RETRY_PENDING → ESCALATED. No supervisor account was enrolled. Failed or superseded notifications do not establish receipt. The request remains unresolved. The private screenshot SHA-256 is 6d3358722510fa7f613c2c64692b7ba2be0929a2f888f935a962410b17853a4c.
