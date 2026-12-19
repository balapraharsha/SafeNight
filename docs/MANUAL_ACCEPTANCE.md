# Staged three-person acceptance protocol

## Manual acceptance session · 18–19 December 2026

**Baseline only · 20:39:53 IST (UTC+05:30).** Mumbai stack UPDATE_COMPLETE, schedule DISABLED. One activated worker, English selected, language menu already present. Existing ESCALATED case and three answers are protected. DynamoDB revision 75, 14 seen updates, 19 ledger entries, 7 audit events. Four earlier Step Functions executions succeeded. CloudWatch retention is three days. FilterLogEvents returned AccessDeniedException. No new Telegram action or case was created by this check.

| Test ID | Interaction time (IST) | Expected result | Actual result | Evidence | Status |
|---|---|---|---|---|---|
| MA-001 | Awaiting tester | Send /language once. A fresh English and हिन्दी menu appears. Existing language, answers and request remain unchanged. No new timer. | Awaiting tester observation | Compare the new menu reference and accepted worker job to the baseline. Check execution history and record log availability. | PENDING |
| ENR-001 | Both Start taps reported, exact times unknown. Checked 19 Dec 2026 at 20:20:58 IST | Friend 1 and Friend 2 linked as primary and backup after invitation enrollment | Neither role linked. Both placeholders remain. No enrollment audit entry. Start alone cannot register an unknown sender. Invitation processing is unconfirmed. | Strong DynamoDB read, revision 75. Existing ESCALATED request and three answers unchanged. Webhook matched, queue 0. Four previous executions, no new run expected. CloudWatch FilterLogEvents denied. Schedule disabled. | FAIL — enrollment incomplete |
| ENR-002 | 19 Dec 2026, 20:23:39 IST enrollment audit. Verified 20:24:36 IST | Two distinct supervisor records linked to existing worker site in primary and backup order | Both linked. Both inactive pending plain /start. Existing ESCALATED request still has placeholder owner. | DynamoDB revision 76, SUPERVISORS_ENROLLED, both site references matched. Webhook restored, queue 0. Four previous executions, no new run expected. Log access denied. Schedule disabled. | PASS — role linkage only |
| ACT-001 | Both receipts reported, exact interaction times unavailable. Verified 19 Dec 2026 at 20:25:34 IST | Each supervisor sends /start privately and receives the language menu | Tester confirmed both menus arrived. Both accounts active on the worker site, separate menu references, no selection yet. | DynamoDB rev 86, two new updates and two new jobs. Each menu matched its recipient and was accepted on the first attempt. Webhook queue 0. Four historical executions, none new as expected. CloudWatch FilterLogEvents denied. Schedule disabled. Prior ESCALATED case unchanged. | PASS |
| ACT-002 | Tester reported completion. Exact tap times unavailable. Verified 19 Dec 2026 at 20:26:26 IST | Both select English, receive supervisor greetings and play audio | Both active with en-IN saved and menus consumed. Tester reported completion. Telegram accepted both sends on the first attempt. Playback is participant-reported. | DynamoDB rev 92, two new updates and two new jobs. Primary reused a Telegram file ID, backup uploaded audio. Webhook queue 0. Four earlier executions, none new as expected. CloudWatch FilterLogEvents denied. Schedule disabled. Existing ESCALATED case unchanged. | PASS |
| ACT-003 | Exact interaction times unavailable. Verified 19 Dec 2026 at 20:27:16 IST | Both supervisors send /pending and see no assigned request | Tester confirmed both saw “No assigned request.” Neither owned the earlier ESCALATED case. | DynamoDB rev 98, two new updates, one accepted English text job per supervisor on first attempt. Request, check and roles digest unchanged. Webhook queue 0. Four historical executions, no new timer. CloudWatch FilterLogEvents denied. Schedule disabled. | PASS |
| ACT-004 | Checked 19 Dec 2026 at 21:35:42 IST. Interaction time unknown. | Worker selects हिन्दी and plays the Hindi greeting. Expect hi-IN and an accepted audio job. | No tester confirmation. Worker still en-IN with menu open. | DynamoDB revision 107, no new worker job since ACT-003. Earlier case unchanged. Webhook queue empty, four historical executions, no new timer. CloudWatch log search denied. Schedule disabled. | PENDING |

Record the manual interaction time separately from the AWS observation time. Mark PASS or FAIL only after comparing the participant observation with applicable backend evidence. If evidence is incomplete, describe the gap. Investigate any failure before advancing. Keep identifiers and raw logs private.

**Setup verified through ACT-003.** Both supervisors are active. Their empty queues match the old request’s placeholder ownership. Complete ACT-004 before testing a handoff. Do not create another request while this case remains unresolved.

## Preparation

- [ ] Obtain separate consent for testing and recording. Agree on a synthetic shortage and a simulated handoff. Never create an actual hazard, make an emergency call, use real accommodation details or expose personal handles.
- [x] Verify three distinct active chats on the same site. Both supervisors selected English. See ENR-002 through ACT-003.
- [ ] Review [existing-site safeguards](DEMO_SCRIPT.md) before any ownership change. Preserve the case and its audit history.
- [ ] Verify Mumbai, demo mode, no site-level overrides, disabled schedule and a fresh local check date. Use the existing bot and no extra deployment. Ensure the site has no outstanding real needs. Confirm the budget before rehearsal.
- [ ] Each participant sends /start. Worker chooses हिन्दी. Primary and backup choose English. Record the greetings, buttons and actual audio playback, with participant consent. Each person confirms what they heard. Compare to the catalogs.
- [ ] Synchronize clocks. Capture UTC or show offsets. Keep raw chats and execution inputs private. Use labels W, P and B in the evidence log.

## Main run

| Step | Action and expected observation | Evidence required |
|---|---|---|
| 1 | W sends /check. Select नहीं, गर्म बिस्तर, नहीं. Verify each question and the reported shortage. | Three answers, one blanket request and one initial owner |
| 2 | P opens the private notification but deliberately does not respond. B checks /pending before escalation. | P confirms actual English receipt. B cannot see the request yet |
| 3 | Wait for the primary reminder and then backup assignment. The two waits are 15 seconds each plus processing. | Count one reminder. Capture timer history and B’s actual English alert. Record any delay |
| 4 | P presses the old Accept button. B checks /pending. | Owner stays B, version unchanged by P |
| 5 | B accepts then reports the staged delivery promptly. | ACKNOWLEDGED and AWAITING_WORKER_CONFIRMATION are distinct. W receives the Hindi question |
| 6 | Keep the confirmation unanswered for both confirmation waits. | Worker reminder and unconfirmed follow-up. No closure after timeout |
| 7 | W rejects. Try the stale confirmation button. | REOPENED, original request ID retained, old action ignored |
| 8 | B reports the staged delivery again. W confirms only the new prompt. | W confirms receipt. RESOLUTION_CONFIRMED and a worker audit event. Repeat button does not close twice |
| 9 | Check history after timers finish. | Separate AWS execution success from actual Telegram receipt and the final database decision |

## Separate negative checks

- [ ] With consent and a fresh check date, exercise the no-shortage flow in English and Hindi, including a mid-check language change. Confirm audio intelligibility and correct fallback. Do not reset the live check to shorten the rehearsal.
- [ ] On a clearly announced drill, test /emergency without calling 112. Confirm immediate text in both languages and verify the supervisor follow-up separately. Stop the drill if there is an actual emergency.
- [ ] Capture the evidence below before any teardown. Verify scheduling is still disabled. Record remaining unresolved requests. Use guarded cleanup only after explicit authorization.

## Evidence record

For every row record run label, participant role, locale, event time, actual screen observation, redacted state, result and reviewer. Match request versions privately. Keep identity, location, raw URLs, headers, bot tokens, file IDs and account numbers out of submissions. A send accepted by Telegram alone cannot pass a receipt check. Mark a missing observation pending, record failures as failures and rerun after fixes.
