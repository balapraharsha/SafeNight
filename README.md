# SafeNight
**Warmth Without Silent Danger** · Winter Safety and Worker Welfare  
WeMakeDevs AWS Winter Hacks 2026 · Python 3.12 · AWS SAM · **Live in AWS Mumbai · Single-worker Telegram delivery verified**

A night guard can know that an indoor brazier is dangerous and still have no other way to keep warm. SafeNight asks about heating and bedding in Hindi over Telegram. A report of missing blankets goes to a named supervisor. If the supervisor stays silent, the backup gets the request. Only the worker can confirm that help arrived.

The prototype targets night guards and workers in employer-provided housing. It cannot detect gas, diagnose exposure, dispatch responders or verify physical delivery. Telegram access and adoption remain open questions. [Evidence](docs/PROBLEM_VALIDATION.md) · [Demo storyboard](docs/DEMO_SCRIPT.md) · [Build status](BUILD_STATUS.md)

**Deployed in Mumbai** · All 14 stack resources reached CREATE_COMPLETE. [HTTPS tests](docs/HTTP_EVIDENCE.json) confirmed secret rejection, payload validation and handling of an unregistered private sender. The authenticated Telegram webhook delivered Hindi text, inline buttons and a nine-second MP3 to one approved worker account. [Telegram verification](docs/TELEGRAM_EVIDENCE.json). The first answer reported indoor fuel. Both live timers succeeded and the request reached ESCALATED. No supervisor was assigned, so delivery failed and the request remains open.

**AWS evidence · 18 December 2026** · A live Mumbai Standard execution ran two timed Lambda invocations against a synthetic DynamoDB record. An outdated deadline left the newer request awaiting confirmation and created zero notifications. Polly generated a 29,353-byte Hindi MP3, and S3 returned matching bytes. [Redacted AWS history](docs/AWS_EVIDENCE.json) · [Verification notes](docs/LIVE_TESTS.md). The three-person Telegram demonstration remains unverified. [Engineering audit](docs/AUDIT.md) · [Submission draft](docs/SUBMISSION.md)

## One staged night
1. Each administrator-approved participant starts a private chat. The worker uses `/check` or receives a scheduled check. Polly reads each question and Telegram displays the same text.
2. The worker answers **No → Adequate warm bedding → No**. The third answer opens a blanket request. An indoor fuel report triggers preventive guidance immediately. Unknown answers stay unverified.
3. The primary can accept responsibility or report delivery. In demo mode, silence triggers a reminder after 15 seconds and escalation after another 15 seconds. These are staged intervals.
4. The worker confirms or reopens the request. Silence leaves it unresolved. `/emergency` bypasses the questionnaire. `/request`, `/status`, `/help` and supervisor `/pending` support follow-up.

## Architecture
```mermaid
flowchart LR
  W[Worker] <--> T[Telegram]
  P[Primary and backup] <--> T
  T --> H[HTTP API] --> L[Lambda]
  L --> T
  E[Scheduler · disabled] --> L
  L <--> D[(DynamoDB)]
  L <--> F[Step Functions Standard]
  L --> A[Polly]
  L <--> S[(Private S3)]
  L --> K[SSM SecureString]
  L --> C[CloudWatch]
```
SAM and CloudFormation define AWS resources and IAM roles. [Architecture](docs/ARCHITECTURE.md) · [Records and consistency](docs/DATA_MODEL.md) · [Decisions](docs/adr/)

## Run locally
From the repository root in PowerShell with uv, Python 3.12 and Git installed, run

```powershell
uv venv .tools --python 3.12
uv pip install --python .tools/Scripts/python.exe -r requirements-dev.txt
$env:Path = "$PWD\.tools\Scripts;$env:Path"
python -m pytest -q
ruff check --select E4,E7,E9,F src tests scripts
python scripts/benchmark.py
python scripts/scan.py
sam validate --lint --region ap-south-1
```

The 24 local tests include a simulated DynamoDB handoff. [Test results](docs/TEST_REPORT.md) · [Benchmarks](docs/BENCHMARKS.md). A private Telegram screenshot confirms receipt. It contains an enrollment code and is excluded from Git. No end-to-end video has been recorded.

[Deployment and Telegram enrollment](docs/DEPLOYMENT.md) requires a scoped AWS identity, a dedicated test bot and three consenting test users. The demo allowance is $0.25 with scheduling disabled. [Cost assumptions](docs/COST_ANALYSIS.md) · [Security](docs/SECURITY.md)

## Before a pilot
Verify the three-account flow, obtain Hindi safety review, validate access with workers and split the bounded demo record into separately retained items. [Known limits](docs/LIMITATIONS.md) · [Submission checklist](docs/SUBMISSION_CHECKLIST.md)

## Author
[Bala Praharsha Mannepalli](https://github.com/balapraharsha) · B.Tech in Computer Science and Engineering, Artificial Intelligence specialization · BS in Data Science, IIT Madras. Interests include AI/ML engineering, cloud computing, distributed systems and applied problem-solving.

Bala directed the problem definition, AWS constraints and workflow requirements. Codex generated the implementation, tests and documentation. [Contributions](docs/CONTRIBUTIONS.md) · [AI disclosure](docs/AI_DISCLOSURE.md)
