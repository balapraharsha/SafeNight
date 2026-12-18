# Staged three-person acceptance protocol

**Status · pending.** One worker has participated. No primary or backup has consented or received an alert. Do not run this flow on non-consenting accounts.

## Preparation

- [ ] Obtain separate consent for testing and recording. Agree on a synthetic shortage and a simulated handoff. Never create an actual hazard, make an emergency call, use real accommodation details or expose personal handles.
- [ ] Identify three different private chats. Use the [registration runbook](DEPLOYMENT.md) for an unused trio. For the current worker, first follow the [existing-site safeguards](DEMO_SCRIPT.md). Do not overwrite the current owner or edit a case to make it appear resolved. The current CLI registers new trios only. An existing-worker change needs a separately reviewed migration.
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
