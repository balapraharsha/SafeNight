<div align="center">

# 🌙 SafeNight

### Warmth Without Silent Danger

**A night guard asks for blankets in Hindi. A supervisor responds in English. Only the worker can close the request.**

[![AWS](https://img.shields.io/badge/AWS-Mumbai-FF9900?style=for-the-badge)](docs/ARCHITECTURE.md)
[![Telegram](https://img.shields.io/badge/Telegram-Voice_%26_Buttons-168ACB?style=for-the-badge&logo=telegram&logoColor=white)](docs/LIVE_TESTS.md)
[![Tests](https://img.shields.io/badge/Local_tests-37_passed-167751?style=for-the-badge)](docs/TEST_REPORT.md)

Built for **AWS Winter Hacks 2026** · Team Axiom · English and हिन्दी

[Live test results](#live-test-results) · [Architecture](#architecture) · [Run locally](#run-locally) · [Project profile](docs/PROJECT_PROFILE.md)

</div>

---

## The problem

A night guard can understand the danger of burning charcoal indoors and still have nowhere warm to sleep. A reminder tells the guard what to avoid. Who sees the shortage, who takes responsibility if the first supervisor misses the message, and how does the guard say that help never arrived?

[Winter safety evidence and comparison with ordinary alerts](docs/PROBLEM_VALIDATION.md)

## What SafeNight does

<table>
<tr>
<td width="38%" align="center">
<img src="docs/images/worker-check.png" width="310" alt="Earlier Hindi Telegram check showing the indoor heating question, audio, guidance and a recorded request">
<br><sub>Original Hindi worker session · indoor fuel scenario</sub>
</td>
<td valign="top">

### 1. Ask in the worker’s language

The worker opens a private Telegram chat and answers three questions about indoor fuel, available warmth and blankets. Each question has buttons and an audio prompt.

### 2. Give the request an owner

A shortage goes to the primary supervisor. If the supervisor stays silent, SafeNight sends a reminder and then transfers the request to the backup. Each participant chooses their own language.

### 3. Ask the worker what happened

A supervisor can report that help arrived. The worker can confirm or choose **अभी भी ज़रूरत है** (Still needed) to reopen the request. Silence leaves it open.

</td>
</tr>
</table>

## Live test results

**35.52 seconds from reporting insufficient blankets to backup assignment.** Three people used the deployed bot in a staged test on 19 December 2026. The interval includes two short demo waits and processing time. It measures software escalation, not delivery of a blanket.

| Time in Mumbai | What happened |
|---|---|
| 22:05:44.966 | The worker answered **नहीं** to “क्या सभी के पास पर्याप्त कंबल हैं?” (Does everyone have enough blankets?) |
| 22:05:45 | AWS recorded the English primary notification. |
| 22:06:03.726 | AWS recorded one reminder for the primary. |
| 22:06:20.489 | Ownership transferred to the backup and triggered an English alert. |
| 22:08:59 check | After the primary tried the old Accept button, ownership and request version were unchanged. |

The tester confirmed that both supervisors received the expected messages. The times above come from AWS records.

**The worker had the final say.** The backup accepted the assignment and later reported assistance. The worker selected **अभी भी ज़रूरत है** (Still needed). The original request reopened, and an old Yes button had no effect. After the backup reported again, the worker chose **हाँ** on the new prompt. At 22:24:15 IST, DynamoDB recorded `RESOLUTION_CONFIRMED` on the same request.

[Staged run evidence](docs/STAGED_RUN.md) · [Manual acceptance](docs/MANUAL_ACCEPTANCE.md) · [Automated tests](docs/TEST_REPORT.md)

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

## How to use it

Registered participants use a private chat with the configured bot.

| Who | Commands |
|---|---|
| Everyone | `/start` activates a registered account. `/language` switches between English (Raveena) and Hindi (Aditi). |
| Worker | `/check` starts the daily questionnaire. `/request` asks for warmth directly. `/status` shows the current request. |
| Supervisor | `/pending` shows the current assignment and available actions. |

The bot offers emergency guidance through `/emergency`. It cannot detect carbon monoxide, diagnose exposure, dispatch responders or verify physical delivery. The demo schedule is disabled.

## Run locally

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

## Team Axiom

- [Bala Praharsha Mannepalli](https://github.com/balapraharsha)
- Rakesh sankar Pydi
- Yasasswini Idimukkala

[Contributions and dependencies](docs/CONTRIBUTIONS.md) · [AI assistance disclosure](docs/AI_DISCLOSURE.md) · [Submission materials](docs/SUBMISSION.md) · [Readiness report](docs/FINAL_READINESS_REPORT.md)

OpenAI Codex assisted with implementation, deployment, testing and documentation. No open-source license has been selected.
