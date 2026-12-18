# ARCHITECTURE

The webhook authenticates private updates and resolves the registered site. domain.py computes effects without networking. store.py commits state, audit and outgoing jobs under one revision check, then claims jobs with a short lease. A failed dispatch stays visible. Another update or manual reconciliation can retry it up to four claims.

Standard workflows wait twice and invoke Lambda with the original reference. Acknowledgement starts a separate follow-up timer. A changed request version makes older timers inert. A worker response racing a timeout competes for the same revision. A stale message can still arrive after a successful claim. No task tokens are issued. The timer history shows deadlines, while DynamoDB records the worker decision. Execution expiry cannot close a request.

Accepted means Telegram accepted a send. A crash before recording acceptance can duplicate the message. Starting a named execution twice is handled separately from Telegram retry.

## Recipient language and audio

```mermaid
sequenceDiagram
    participant W as Worker · हिन्दी
    participant L as Lambda
    participant D as DynamoDB
    participant P as Primary · English
    participant B as Backup · English
    W->>L: Structured blanket answer
    L->>D: Save need and versioned notification jobs
    D-->>L: Recipient preferences
    L->>P: English request and reminder
    Note over L,B: Standard timer expires without acknowledgement
    L->>B: English follow-up
    B->>L: Report assistance
    L->>W: क्या सहायता मिली?
    W->>L: Confirm or reject
    L->>D: Record decision against current version
```

This diagram describes the locally exercised flow. The live supervisor demonstration is pending. The Lambda bundle embeds two static JSON catalogs. The dispatcher resolves each recipient’s language when claiming work, while callback action, date, answer index and request version stay independent of display text. The emergency path reads preference before sending instructions, with both texts as a fallback if preference lookup fails. No audio or state mutation precedes that guidance.

The first voice attachment uses a private cached MP3 or Polly Standard. Subsequent sends can use the Telegram audio file ID stored under a bot-specific hash in S3. An invalid ID triggers reupload. Text is sent first. The Hindi object names retain compatibility with the original cache. English uses a separate Raveena namespace.

## Why these services?

| Component | Decision and consequence |
|---|---|
| HTTP API | One HTTPS POST integration with throttling. Authentication still runs in Lambda. |
| Lambda | Short, event-driven Python processing with no resident workers. Slow Telegram calls can consume the 28-second deadline. |
| DynamoDB on-demand | Conditional writes serialize competing decisions. The aggregate grows and every write replaces it. |
| Step Functions Standard | Durable waits with execution history. Old versions still incur transitions until completion. |
| EventBridge Scheduler | One timezone-aware trigger, deliberately disabled. Serial dispatch limits scale. |
| Polly Standard | English and Hindi synthesis from fixed scripts. No predictive model or speech recognition. |
| S3 | Cache private audio objects and bot-specific file IDs. A missing object or invalid ID may require another upload. |
| SSM Parameter Store | Two Standard SecureStrings keep secrets outside source and templates. Cached values require rotation planning. |
| IAM | Separate runtime roles with bounded delegation. Bootstrap permissions still deserve review. |
| CloudWatch Logs | Short-lived failure diagnostics. Three days limits retention and investigation time. |
| SAM and CloudFormation | Reproducible resource descriptions and reviewed changes. Inline packaging avoids a separate artifact bucket while code fits the template. |
