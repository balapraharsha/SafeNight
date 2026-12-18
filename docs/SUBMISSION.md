# SafeNight submission draft

## Elevator pitch • 50 words
SafeNight helps night guards request safer warmth using bilingual Telegram audio and buttons. When a worker reports missing blankets, a supervisor receives the request. Silence triggers a reminder and backup escalation. Only the worker can confirm delivery. The prototype uses AWS to keep unresolved needs visible after a missed response.

## Project summary • 150 words
A warning about indoor charcoal offers little comfort to someone who lacks blankets. SafeNight gives night guards and workers in shared accommodation a way to report that shortage and follow the response.

A private Telegram check asks about indoor fuel, alternative warmth and bedding. Workers choose English or Hindi independently of their assigned supervisors. An administrator assigns a primary supervisor and a backup. If the primary stays silent, a timed reminder precedes escalation. A supervisor can report delivery, but only the worker can confirm receipt. Rejection reopens the request. Silence leaves it unresolved.

AWS Lambda processes authenticated updates. DynamoDB records decisions and notification attempts. Step Functions manages deadlines while Polly and S3 supply reusable audio. Local simulations exercise repeated answers, late responses and competing updates. Live timers passed. One worker received Hindi Telegram audio. The prototype cannot detect carbon monoxide or summon responders. Worker adoption and effectiveness remain open questions.

## Technical description and AWS choices

An operator enrolls three consenting private chat identities in a conditional DynamoDB transaction. Each participant activates their own chat through /start. The HTTP API supplies the HTTPS endpoint and throttling. Lambda authenticates the Telegram secret and validates the sender before reading site membership. Emergency guidance precedes workflow writes. Inline answers carry a question index and date. Delivery controls carry a request version.

The Python transition function returns changes and outgoing jobs. DynamoDB on-demand stores those together in one conditional site write so a competing handler must reload the winning revision. A short lease bounds concurrent dispatch. Named Standard executions use durable waits without keeping compute active. Confirmation timers can finish with an unresolved request. Inspect the table separately to establish receipt.

Scheduler supplies one disabled local-time trigger. Polly Standard voices fixed English and Hindi scripts. Private S3 stores MP3s and bot-specific Telegram file IDs. A shared request version keeps the same ownership and confirmation rules across languages. SSM isolates bot and webhook secrets from the template. IAM separates runtime authority from deployment. Three-day CloudWatch logs limit retention. SAM describes the resources for CloudFormation.

## Recording checklist
- [ ] Confirm consent, hide names, chat IDs, account identifiers, webhook details and console notifications.
- [ ] Show “Staged delivery • 15-second demo intervals” throughout. Use a fresh synthetic trio or a new local date.
- [ ] Capture playback and three answers, then primary silence, reminder and backup receipt. Preserve timestamps.
- [ ] Capture the backup report, worker prompt and separate confirmation. Show the redacted request state and audit.
- [ ] Match reminder and timeout events to the same Standard execution. Show completed executions separately from confirmed receipt.
- [ ] Show emergency text without calling anyone. Follow the [160-second script](DEMO_SCRIPT.md).
- [ ] Check sound, captions, redactions and official duration limits. Add genuine evidence to README only after review.
