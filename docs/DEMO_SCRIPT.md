# SafeNight recording plan · 2 minutes 48 seconds

**Unrecorded.** Use this script only after the [three-person acceptance run](MANUAL_ACCEPTANCE.md) succeeds. Every present-tense action must match the footage. Remove a claim if you cannot show it. Keep a visible “Staged assistance • 15-second demo waits” caption. Use a separate consented rehearsal for the rejection path. Allow 12 seconds of margin below three minutes and verify the official rules.

| Time | Screen and action | Narration |
|---|---|---|
| 0:00–0:18 | Title, a folded blanket and a private worker chat. Never light charcoal. | “Imagine finishing a night shift and finding there aren’t enough blankets. A warning about charcoal indoors matters. It still leaves a practical question. Who will bring something warm?” |
| 0:18–0:36 | Label three consented accounts W, P and B. W chooses हिन्दी. P and B choose English. Show the MP3 starting. | “SafeNight uses private Telegram chats. An administrator approves each participant. The worker can listen in Hindi, while the supervisor works in English. Both are responding to the same request.” |
| 0:36–0:57 | Play the actual Hindi question for four seconds. W chooses no indoor fuel, adequate bedding and insufficient blankets. | “The check asks about indoor fuel, alternatives and blankets. Listen to this prompt.” [Pause for audio.] “One answer says there aren’t enough blankets. That creates a request.” |
| 0:57–1:14 | P receives the English request. Show a clock and the primary reminder. P deliberately stays silent. | “The primary supervisor has the first opportunity to respond. We’ve shortened the waiting periods for this staged test. Here comes the reminder. We’ll leave it unanswered.” |
| 1:14–1:33 | Show the second Wait and the actual backup alert side by side. Include timing overhead. | “Step Functions keeps the timer while Lambda is idle. When the second wait ends, the handler checks the version again. The request is still open, so the backup takes responsibility.” |
| 1:33–1:54 | B accepts and reports staged delivery. Show the open confirmation state and Hindi prompt. | “Accepting a request and reporting delivery are separate decisions. Even after the backup reports delivery, the case remains open. The worker can say the blankets still haven’t arrived.” |
| 1:54–2:12 | W confirms receipt. Show a redacted DynamoDB transition and prior audit trail. | “The worker confirms this staged handoff. That answer closes the current request. An old button cannot confirm a later delivery, and silence never counts as receipt.” |
| 2:12–2:30 | Show the 112 guidance from a preannounced drill without placing a call. Show the architecture diagram. | “Emergency guidance bypasses the questionnaire. The bot cannot detect carbon monoxide or call emergency services. DynamoDB holds the decision history. Polly produces speech and S3 caches it.” |
| 2:30–2:48 | Show actual screen evidence, limitations and final title. | “This demonstration tests coordination. It doesn’t establish what happens in the field. Before a pilot, we need volunteers to review the language, privacy and response plan. SafeNight. Warmth Without Silent Danger.” |

## Existing test site

The first worker’s indoor-fuel request is escalated to an unassigned placeholder. The CLI registers new trios only. The simplest independent demo uses a fresh consenting trio while preserving the earlier site. To reuse the existing worker with two new supervisors, review a conditional enrollment migration first. Verify current membership and revision, avoid duplicate identities, preserve all answers and audit history and transfer unresolved ownership explicitly. A role list change alone does not change the owner on the request. Do not reset or close the case administratively. Demonstrate a fresh shortage only after legitimate worker confirmation and a fresh check date.

## Editing controls

Preserve original timestamps and identify cuts. Redact chat names, avatars, chat IDs, account numbers, endpoints, tokens and inputs. Include actual playback and actual receiving screens. For a pre-recorded drill label it as such. Do not present the original solo escalation as backup receipt. Keep raw recordings private and require approval before publishing.

## Backup recording plan if supervisors are unavailable

Use this distinct 2 minute 30 second version. Do not stage fake Telegram chats. Keep the phrases “one worker” and “local simulation” visible where appropriate.

| Time | Evidence | Narration |
|---|---|---|
| 0:00–0:18 | Title and blanket | “A safety warning cannot supply a blanket. SafeNight gives a worker a private way to report that shortage and ask for an accountable response.” |
| 0:18–0:45 | Actual worker screenshot and consented language menu | “This is our one-worker test. The worker reported indoor fuel. The bot displayed preventive guidance, attached Hindi audio and recorded a request. The screen shows what arrived.” |
| 0:45–1:10 | Show the actual bilingual bot and play a consented audio sample | “Each registered participant can select English or Hindi. The language changes the prompt while the answer identifiers stay the same.” |
| 1:10–1:40 | Redacted AWS console showing Standard waits and DynamoDB | “Here are the AWS timers and the escalated record. There was no assigned supervisor in this test. The notification did not arrive. The request remained open. A successful timer cannot establish receipt.” |
| 1:40–2:10 | Run python -m pytest tests/test_bilingual.py -k cross_language_resolution -v and show the assertions | “This separate local simulation tests the unverified handoff. An English backup reports delivery. The worker rejects in Hindi. A stale confirmation fails. Only the new confirmation closes the case.” |
| 2:10–2:30 | Architecture and limitations | “We still need two consenting supervisors and field usability review. SafeNight cannot detect gas or call responders. Our next test is actual receipt and resolution. Warmth Without Silent Danger.” |
