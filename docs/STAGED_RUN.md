# SafeNight · Staged Telegram demonstration

19 December 2026 · Mumbai · Three consenting accounts · Times in IST

The worker used Hindi. The primary and backup supervisors used English. Participants reported what appeared in Telegram. AWS supplied the event times below. A Telegram send accepted by the API does not independently establish human receipt.

## Blanket request · BLK-001 to BLK-015

| Time | Evidence |
|---|---|
| 22:03:04.292 | The questionnaire timer started. It completed before the first answer. The resulting unverified-status message was separate from the blanket request. |
| 22:04:14.405 | Worker reported no indoor fuel. |
| 22:05:03.785 | Worker selected warm bedding. |
| 22:05:44.966 | Worker reported insufficient blankets. DynamoDB recorded a request for blankets only. |
| 22:05:45 | Primary notification recorded. |
| 22:05:48.522 | The matching Step Functions Standard response execution began. |
| 22:06:03.726 | Reminder recorded after a 15.044-second wait. |
| 22:06:20.489 | Automatic transfer to the backup after a second 15.092-second wait. Both supervisors reported the expected messages via the tester. |
| 22:06:22.129 | The execution succeeded. Both Lambda tasks succeeded. |
| 22:08:59 | One additional update after the reported stale Accept tap. Revision 172 advanced to 173. Owner, request version, 50 jobs and 21 audit entries stayed unchanged. Ignored updates do not identify the exact button. |
| 22:11:53 | Read-only recheck confirmed the backup still owned the open request. Seven executions visible. Recurring schedule disabled. CloudWatch log search denied. |
| 22:16:07.624 | Backup acknowledged the request. The 45-second follow-up returned it to ESCALATED at 22:16:55. |
| 22:19:39.003 | Backup reported assistance. The worker received the Hindi prompt. The timer finished without closing the request. |
| 22:20:52.522 | Worker rejected the report. The same request reopened, then escalated again at 22:21:27. |
| 22:22:27 check | After the old Yes button was tapped, the version and owner were unchanged. |
| 22:23:14.801 | The backup reported again. The worker received a fresh Hindi prompt. |
| 22:23:51.587 | The second confirmation workflow finished. The request was still open. |
| 22:24:15.281 | Worker confirmed the latest report. The only closure on this blanket request matched the worker account. |
| 22:24:43 check | DynamoDB revision 224, RESOLUTION_CONFIRMED. All 11 visible executions across sessions succeeded. Schedule disabled. Log search denied. |

The response execution took 33.607 seconds. From request creation to ownership transfer, 35.523 seconds elapsed. These measurements describe one staged run with 15-second demo waits. No physical delivery or field response time was measured.

## Earlier indoor-fuel case · OPS-001 and ACT-005 to ACT-008

An operator transferred the old case from a placeholder to the enrolled backup. The backup reported assistance at 21:59:11 without a recorded acknowledgement. The worker received the Hindi confirmation prompt and confirmed at 22:00:12. The worker audit entry matched the closing version. This verifies closure on that case only.

## Remaining acceptance steps

The pre-transfer backup queue and a duplicate tap after closure were not tested live. Separate negative checks remain in the manual protocol.

[Detailed observations](LIVE_TESTS.md) · [Acceptance protocol](MANUAL_ACCEPTANCE.md) · [Submission checklist](SUBMISSION_CHECKLIST.md)
