# SafeNight
**Warmth Without Silent Danger**

Winter Safety and Worker Welfare · AWS Winter Hacks 2026 · Mumbai, India

A night guard may know that burning charcoal indoors is dangerous and still have no blanket. SafeNight gives workers a private way to report that shortage in Hindi or English. A supervisor can accept responsibility and report delivery. **Only the worker can confirm that help arrived.**

[Read the final audit](docs/FINAL_READINESS_REPORT.md) · [Inspect AWS evidence](docs/HEALTH.json) · [Review the demo plan](docs/DEMO_SCRIPT.md)

## What actually ran

| Evidence | Result |
|---|---|
| [One worker on Telegram](docs/LIVE_TESTS.md) | Received Hindi prompts and audio. A later English session completed the same questionnaire. |
| [Mumbai deployment](docs/HEALTH.json) | 14 stack resources. HTTPS authentication checked. Recurring schedule disabled. |
| [Four AWS timer executions](docs/AWS_EVIDENCE.json) | Two synthetic runs tested outdated deadlines. Two additional executions ran on the worker-only site. |
| [Both languages](docs/BILINGUAL_EVIDENCE.json) | Telegram accepted Raveena through the webhook and a separate Aditi test attachment. Playback quality remains unverified. |
| [37 local tests](docs/TEST_REPORT.md) | Includes concurrent handlers, replay, retries, rejection and simulated cross-language closure. |
| **Pending live** | Two consenting supervisors, actual alert receipt, worker-confirmed closure and a recorded demo. |

### A worker reports indoor fuel

<img src="docs/images/worker-check.png" width="340" alt="Original Hindi Telegram session showing a heating question, an audio attachment, preventive guidance and a recorded assistance request">

This original pre-upgrade screenshot shows preventive guidance and a request acknowledgement. The request reached ESCALATED. No supervisor was assigned, so no supervisor received it. The case remains open. The current worker-only test configuration cannot arrange assistance.

## How a staged handoff works

1. In a registered private chat, use `/start` or `/language` to choose **English** (Raveena) or **हिन्दी** (Aditi). Everyone chooses independently.
2. The worker uses `/check` to answer three questions about fuel, alternatives and bedding. Unknown answers remain unverified. `/request` asks for help directly.
3. A shortage creates an assignment. In demo mode, two 15-second waits separate the primary notification, reminder and backup escalation. Actual delivery includes processing time. These intervals have no validated emergency meaning.
4. Supervisors use `/pending`. Workers use `/status`. A worker can reject a reported delivery and reopen the request. Silence cannot close it.
5. `/emergency` provides immediate guidance outside the questionnaire. SafeNight cannot detect carbon monoxide, diagnose exposure, call responders or verify physical delivery.

## Architecture

```mermaid
flowchart LR
    W[Worker] <--> T[Telegram]
    P[Primary and backup] <--> T
    T --> H[HTTP API] --> L[Lambda]
    E[Scheduler · disabled] --> L
    L <--> D[(DynamoDB)]
    L <--> F[Step Functions Standard]
    L --> R[Recipient language]
    R --> T
    R --> A[Polly Standard]
    R <--> S[(S3 audio and file IDs)]
    L --> K[SSM SecureString]
    L --> C[CloudWatch Logs]
```

The Lambda handler checks identity and role. A conditional DynamoDB write records the decision and outgoing jobs together. Standard workflows carry a version back to Lambda after waiting. A late button or timeout must still match the current state. Telegram acceptance and the database write are separate, so a retry can repeat a message.

[Service choices](docs/ARCHITECTURE.md) · [Data model](docs/DATA_MODEL.md) · [Decision records](docs/adr/) · [Security](docs/SECURITY.md) · [Product evidence](docs/PROBLEM_VALIDATION.md)

## Reproduce the local checks

Use Python 3.12, Git and uv. From the repository root in PowerShell run

```powershell
uv venv .tools --python 3.12
uv pip install --python .tools/Scripts/python.exe -r requirements-dev.txt
$env:Path = "$PWD\.tools\Scripts;$env:Path"
python -m pytest -q
ruff check --select E4,E7,E9,F src tests scripts
ruff format --check src tests scripts
python scripts/benchmark.py
python scripts/scan.py
sam validate --lint --region ap-south-1
```

Run the Git scanner in a checkout with history. Unit tests and the benchmark use local fixtures. For a separate authorized AWS deployment, read the [IAM guide](docs/iam/README.md) and [deployment and cleanup procedure](docs/DEPLOYMENT.md). Live verification requires consent and a dedicated bot. Never commit credentials or chat IDs.

The demo estimate is **$0.25** under a $2 planning ceiling. Actual charges are unknown. The current serial scheduler and one-trio data model are unsuitable for large fleets. [Cost model](docs/COST_ANALYSIS.md) · [Capacity projections](docs/SCALING.md) · [Known limits](docs/LIMITATIONS.md)

## Submission and authorship

[Judge profile](docs/PROJECT_PROFILE.md) · [Submission copy](docs/SUBMISSION.md) · [Acceptance checklist](docs/MANUAL_ACCEPTANCE.md) · [Interview guide](docs/ENGINEERING_INTERVIEW.md)

[Bala Praharsha Mannepalli](https://github.com/balapraharsha) directed the problem, requirements, budget and verification priorities. B.Tech in Computer Science and Engineering, Artificial Intelligence specialization · BS in Data Science, IIT Madras. Interests include AI/ML engineering, cloud computing, distributed systems and applied problem-solving.

OpenAI Codex assisted with implementation, deployment, tests and documentation. [Contributions](docs/CONTRIBUTIONS.md) · [AI disclosure](docs/AI_DISCLOSURE.md). The author has not selected a repository license. No open-source grant is implied.
