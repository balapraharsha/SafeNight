<div align="center">

<img src="docs/images/safenight-logo.png" width="320" alt="SafeNight — Winter Safety at Work">

# SafeNight

### Warmth Without Silent Danger.

**Preventive safety. Accessible communication. Accountable assistance.**

[![AWS](https://img.shields.io/badge/AWS-ap--south--1-FF9900?style=flat-square)](docs/HEALTH.json)
[![Python](https://img.shields.io/badge/Python-3.12-346994?style=flat-square&logo=python&logoColor=white)](requirements-dev.txt)
[![Telegram](https://img.shields.io/badge/Telegram-English_%2B_Hindi-168ACB?style=flat-square&logo=telegram&logoColor=white)](docs/BILINGUAL_EVIDENCE.json)
[![Regression suite](https://img.shields.io/badge/Regression-37_passed-087E72?style=flat-square)](docs/TEST_REPORT.md)

Built by **Team Axiom** for **[WeMakeDevs AWS Winter Hacks 2026](https://www.wemakedevs.org/aws/winter)**

[Live demonstration](#live-demonstration) · [Architecture](#system-architecture) · [Engineering](#engineering-deep-dive) · [Getting started](#getting-started) · [Meet the team](#meet-the-team)

</div>

---

## Executive summary

SafeNight is a bilingual Telegram application for winter safety at work. Workers use voice prompts and buttons to report a shortage of blankets or a need for safer heating. Each request has an owner, a response deadline and a record of what happened.

In a staged test, a worker reported a blanket shortage in Hindi. The primary supervisor received the request in English. When the supervisor did not respond, SafeNight sent a reminder and transferred responsibility to the backup in **35.52 seconds**.

**Only the worker can close a request.** In the same test, the worker rejected the first delivery report and confirmed the second. The full exchange stayed on one request.

## Engineering at a glance

| Measure | Result | Evidence |
|---|---|---|
| Regression suite | **37 passed** | [Test report](docs/TEST_REPORT.md) |
| Synthetic benchmark | **1,000 completed** repetitions of one local scenario | [Method and timings](docs/BENCHMARKS.md) |
| AWS Step Functions | **11 of 11 succeeded** across staged and synthetic sessions as of 19 December 2026 | [Live test log](docs/LIVE_TESTS.md) |
| AWS deployment | **14 stack resources** in Mumbai | [Health snapshot](docs/HEALTH.json) |
| Automatic escalation | **35.52 seconds** in one staged run | [Event timeline](docs/STAGED_RUN.md) |
| Supported languages | **English and Hindi** with independent voice preferences | [Audio evidence](docs/BILINGUAL_EVIDENCE.json) |
| Estimated demo cost | **$0.25** under a $2 planning ceiling | [Cost assumptions](docs/COST_ANALYSIS.md) |

## The problem

A night guard may understand the risks of burning charcoal indoors and still lack enough bedding for a cold night. Who will bring a blanket if the first supervisor misses the message?

A reminder can tell workers what to avoid. A checklist can record a shortage. SafeNight connects that report to a named role, tracks missed responses and gives the worker a way to challenge a delivery claim.

[Winter safety sources and comparison with conventional alerts](docs/PROBLEM_VALIDATION.md)

## Live demonstration

### One worker. One request. One accountable resolution.

Three consenting participants used the deployed Telegram bot on 19 December 2026. The worker chose Hindi. Both supervisors chose English. The shortage and delivery were staged.

| Worker check | Worker confirmation |
|:---:|:---:|
| <img src="docs/images/worker-check.png" width="278" alt="Hindi heating question, audio attachment and guidance from the earlier indoor-fuel test"> | <img src="docs/images/worker-confirmation.png" width="217" alt="Hindi Telegram prompt asking whether help arrived, with Yes and Still needed buttons"> |
| Earlier indoor-fuel scenario | Blanket request at 22:19 IST |

| Time in Mumbai | What happened |
|---|---|
| 22:05:44 | The worker answered **नहीं** to “क्या सभी के पास पर्याप्त कंबल हैं?” (Does everyone have enough blankets?) |
| 22:06:03 | AWS recorded a reminder after the primary left the English request unanswered. |
| 22:06:20 | The backup became responsible. The primary’s old **Accept** button could no longer change the case. |
| 22:16:07 | The backup accepted. After the follow-up deadline, the request escalated again. |
| 22:19:39 | The backup reported assistance. The worker received **क्या सहायता मिली?** (Did you receive assistance?) |
| 22:20:52 | The worker chose **अभी भी ज़रूरत है** (Still needed). The same case reopened. The old **हाँ** button had no effect. |
| 22:23:14 | The backup reported assistance again. SafeNight issued a fresh confirmation prompt. |
| 22:24:15 | The worker selected **हाँ** (Yes). DynamoDB recorded `RESOLUTION_CONFIRMED` for the original request. |

Times come from AWS events. Participants confirmed message receipt separately. The 35.52-second interval measures assignment to the backup, including two 15-second demo waits. Physical delivery time was not measured.

[Verified walkthrough](docs/STAGED_RUN.md) · [Acceptance checks and retries](docs/MANUAL_ACCEPTANCE.md) · [Recording storyboard](docs/DEMO_SCRIPT.md)

**Demo access** · The Telegram bot accepts enrolled accounts only. The walkthrough above documents the live run. A demo video has yet to be published.

## Core capabilities

| Participant | Actions |
|---|---|
| Everyone | Activate a registered account with `/start`. Use `/language` at any time to choose English (Raveena) or हिन्दी (Aditi). |
| Worker | Use `/check` for three questions about indoor fuel, available warmth and blankets. Listen to audio, answer with buttons, request assistance through `/request` or review it with `/status`. |
| Primary supervisor | View assignments with `/pending`, accept responsibility and report assistance. A missed response triggers a reminder and escalation. |
| Backup supervisor | Take over an escalated request. Report assistance and respond again if the worker rejects the report. |

The worker can use `/emergency` without completing the questionnaire. [English](src/en-IN.json) and [Hindi](src/hi-IN.json) use static text catalogs. Only labels and speech change with the language. Button identifiers and permissions stay the same.

## System architecture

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

[Architecture notes](docs/ARCHITECTURE.md) · [Data model](docs/DATA_MODEL.md) · [Decision records](docs/adr/) · [SAM template](template.yaml)

## Engineering deep dive

**What if two people tap at once?** The [transition function](src/domain.py) computes the next state and outgoing jobs together. The [store](src/store.py) writes both only if the DynamoDB revision still matches. A competing handler reloads the latest record and evaluates the action again.

**What if an old message arrives late?** SafeNight records processed update IDs to suppress replays. Buttons and timers carry an action version. After a transfer or rejection, a late action must still match both the current version and the authorized participant. This protected the blanket request twice during the staged run.

**What if Telegram accepts a message and Lambda fails?** A short lease limits simultaneous sends. The delivery ledger tracks attempts and allows up to four per job. If Lambda fails after Telegram accepts a message but before the database records success, a retry can duplicate the message. Exhausted jobs may require operator review.

**What if the worker stays silent?** The confirmation workflow can finish successfully while the request remains open. In the staged run, the timer finished at 22:23:51. Only the worker’s action at 22:24:15 closed the case.

## AWS integration

| Service | Responsibility |
|---|---|
| Amazon API Gateway and AWS Lambda | Receive Telegram webhooks, authenticate requests and evaluate actions. |
| Amazon DynamoDB | Persist roles, languages, answers, ownership, audit events and outgoing jobs together. |
| AWS Step Functions Standard | Wait for responses without keeping a Lambda invocation running. Check the current version at each deadline. |
| Amazon EventBridge Scheduler | Support recurring local-time checks. **Disabled** in the demo. |
| Amazon Polly Standard and Amazon S3 | Synthesize fixed prompts and cache MP3s and bot-specific Telegram file IDs for reuse. |
| AWS Systems Manager Parameter Store and IAM | Store bot and webhook secrets as SecureStrings and separate deployment permissions from runtime access. |
| Amazon CloudWatch Logs | Retain runtime logs for three days. |
| AWS SAM and CloudFormation | Define and deploy the stack from versioned infrastructure code. |

## Testing and validation

- **Local regression tests** cover duplicate updates, competing writes, retries, stale controls, role checks and bilingual state transitions. See the [test suite](tests/).
- **Local benchmark** measured a median of 100.9 µs and p95 of 157.1 µs in the documented post-fix run. It excludes network calls, AWS services and real waits. These values describe local computation only.
- **Live validation** combines participant observations, DynamoDB records and Step Functions history. The [earlier synthetic timer evidence](docs/AWS_EVIDENCE.json) covers stale events separately. The [manual log](docs/LIVE_TESTS.md) retains failed attempts and successful retries.

## Security

The [webhook handler](src/app.py) checks the secret header, private sender and registered identity. A wrong secret returned HTTP 403 in the deployed check. The template declares all four S3 public-access blocks. Anonymous bucket listing and an object metadata request both returned 403.

The deployment identity lacked access to inspect effective IAM roles, bucket policy status and CloudWatch log contents. Those checks remain open for an authorized reviewer. Keep tokens, participant identifiers and raw execution inputs out of screenshots and commits.

[Security review](docs/SECURITY.md) · [Scoped IAM policies](docs/iam/README.md)

## Cost and scalability

The **$0.25 demo estimate** assumes one stack, three chats and ten rehearsals in one day. Billing access was unavailable. The following projections assume one check per worker per night, a 10% assistance rate and 20 outbound messages per second.

| Workers | Estimated sends per night | Time to send at 20/s | Estimated 30-night cost |
|---:|---:|---:|---:|
| 100 | 760 | 38 s | $4.22 |
| 1,000 | 7,600 | 380 s | $42.16 |
| 10,000 | 76,000 | 3,800 s | $421.56 |

The deployment processes scheduled checks sequentially and stores a growing history in one item per site. Larger deployments would need staggered delivery, a different supervisor assignment model and bounded storage. No fleet load test was performed.

[Cost worksheet](docs/COST_ANALYSIS.md) · [Capacity assumptions and bottlenecks](docs/SCALING.md)

## Getting started

### Run locally

Use Git, Python 3.12 and uv. From an authorized checkout, open PowerShell at the repository root. The tests and benchmark use local fixtures.

```powershell
uv venv .tools --python 3.12
uv pip install --python .tools/Scripts/python.exe -r requirements-dev.txt
$env:Path = "$PWD\.tools\Scripts;$env:Path"
python -m pytest -q
ruff check --select E4,E7,E9,F src tests scripts
ruff format --check src tests scripts
python scripts/benchmark.py
python scripts/scan.py
```

The scanner needs a checkout with Git history. It checks known patterns and cannot guarantee that every secret or identifier has been caught.

### Deploy a separate test environment

1. Install the AWS CLI and SAM CLI. Prepare a dedicated non-root profile for `ap-south-1` and review the [IAM guide](docs/iam/README.md).
2. Follow the [deployment runbook](docs/DEPLOYMENT.md) for account verification, private secret entry, preflight, `sam validate --lint`, packaging and CloudFormation deployment.
3. Register three consenting test accounts on a dedicated bot and configure the webhook. Leave recurring schedules disabled. Follow the [acceptance protocol](docs/MANUAL_ACCEPTANCE.md) before recording.

## Limitations

SafeNight coordinates self-reported needs. It cannot detect carbon monoxide, diagnose exposure, contact emergency responders or verify physical delivery. A working phone, Telegram access, staffed supervisors and available supplies are essential. The current model binds one worker to two distinct supervisors. The staged test provides no evidence of reduced injuries or mortality.

[Operational limits](docs/LIMITATIONS.md) · [Readiness report](docs/FINAL_READINESS_REPORT.md)

## Developer profile

**[Mannepalli Bala Praharsha](https://github.com/balapraharsha) · Team lead**

Bala defined the worker-confirmation requirement, escalation rules, AWS service choices and demo budget. He configured the non-root AWS profile and Telegram bot, participated in the live acceptance tests and supplied the Telegram screenshots.

One decision shaped the design throughout the project. A supervisor can report delivery, but the worker decides whether the need has been met. That rule is enforced in the [state transitions](src/domain.py) and exercised in the [three-person test](docs/STAGED_RUN.md).

[Engineering decisions](docs/adr/) · [Contributions and tools](docs/CONTRIBUTIONS.md) · [AI assistance disclosure](docs/AI_DISCLOSURE.md)

## Meet the team

**Team Axiom** · AWS Winter Hacks 2026

| Member | Role | Profiles |
|---|---|---|
| Mannepalli Bala Praharsha | Team lead | [GitHub](https://github.com/balapraharsha) · [LinkedIn](https://linkedin.com/in/mannepalli-bala-praharsha) |
| Yasasswini Idimukkala | Team member | [GitHub](https://github.com/yasasswini08) · [LinkedIn](https://www.linkedin.com/in/idimukkala-yasasswini) |
| Rakesh Sankar Pydi | Team member | [GitHub](https://github.com/rakeshpydi) · [LinkedIn](https://linkedin.com/in/rakeshpydi) |

OpenAI Codex assisted with implementation, infrastructure, tests, deployment and documentation. No AI model runs in the application. No open-source license has been selected.

[Project profile](docs/PROJECT_PROFILE.md) · [Submission materials](docs/SUBMISSION.md)
