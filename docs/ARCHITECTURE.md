# ARCHITECTURE

The webhook authenticates private updates and resolves the registered site. domain.py computes effects without networking. store.py commits state, audit and outgoing jobs under one revision check, then claims jobs with a short lease. A failed dispatch stays visible. Another update or manual reconciliation can retry it up to four claims.

Standard workflows wait twice and invoke Lambda with the original reference. Acknowledgement starts a separate follow-up timer. A changed request version makes older timers inert. A worker response racing a timeout competes for the same revision. A stale message can still arrive after a successful claim. No task tokens are issued. The timer history shows deadlines, while DynamoDB records the worker decision. Execution expiry cannot close a request.

Accepted means Telegram accepted a send. A crash before recording acceptance can duplicate the message. Starting a named execution twice is handled separately from Telegram retry.
