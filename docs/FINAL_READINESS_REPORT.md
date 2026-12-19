# SafeNight · Final readiness report

**Team Axiom** · Bala Praharsha Mannepalli · Rakesh sankar Pydi · Yasasswini Idimukkala

**NOT READY for submission** · 19 December 2026 · AWS Mumbai · Feature freeze in effect

**Worker-confirmed closure passed on a staged case after manual transfer.** The English-speaking backup reported assistance and the worker confirmed in Hindi. ACT-006 did not record acknowledgement. BLK-004 through BLK-006 verified primary receipt, reminder and automatic escalation on a fresh blanket request. The case remains open.

The application is suitable for a private engineering walkthrough. Public submission is blocked by the missing public repository, final video and release review. Both supervisors are now active, and the worker confirmed the manually transferred case. There is no evidence of real-world harm reduction.

## Verified results

| Area | Evidence and limits |
|---|---|
| Deployment | [Health snapshot](HEALTH.json) on 18 December at 10:42 UTC. Stack UPDATE_COMPLETE. All 14 resources complete. No new services. Scheduler DISABLED in Asia/Kolkata. |
| Live worker | [Original worker screen](images/worker-check.png), [bilingual evidence](BILINGUAL_EVIDENCE.json) and [test notes](LIVE_TESTS.md). One worker began in Hindi and finished the same check after selecting English. A second questionnaire was completed fully in Hindi. A fresh English-only live run remains pending. |
| Speech | Telegram accepted the English welcome through the webhook and the Hindi sample through a direct approved worker test. Cached MP3 and Telegram file sizes matched. On 19 December the primary reused a Telegram file ID and the backup received an upload. English playback was participant-reported. |
| Supervisor setup | [ENR-002 through ACT-003](MANUAL_ACCEPTANCE.md) verified linkage, activation and empty queues. ACT-004 initially failed verification. At 21:52 IST on 19 December, ACT-004-R1 verified Hindi persistence, Telegram file reuse and participant-reported playback. |
| Timers | Seven executions observed by 19 December. The first four succeeded. Two concern the worker-only site and two exercised the same synthetic stale input. Replay held the synthetic item at revision 2 with zero jobs. [History](AWS_EVIDENCE.json). |
| [Live escalation](STAGED_RUN.md) | Automatic backup assignment took 35.523 seconds. Stale primary action left ownership unchanged. At 22:11 IST the backup still owned the open blanket request. |
| Local tests | [37 passed](TEST_REPORT.md), including five failures reproduced before correction. Configured Ruff checks and formatting passed. No percentage coverage claim. |
| Benchmark | 1,000 sequential local cases completed. Post-fix median 100.9 µs and p95 157.1 µs. [Method](BENCHMARKS.md) excludes network calls and waits. One live synthetic timer took 33.420 seconds. |
| Cost | $0.25 demo planning estimate against a $2 ceiling. A project-filtered billing request was denied. Actual charges and remaining credits are unknown. [Cost model](COST_ANALYSIS.md) and [capacity projections](SCALING.md). |

## Correctness and recovery

The audit added five failing cases before correcting the handlers. Two prevent failed notifications outliving the condition they describe. A third prevents a reassigned account from receiving another site's queued data. The fourth acknowledges unsupported Telegram messages without touching the database. The fifth keeps supervisor alert processing available when worker emergency guidance fails. It cannot guarantee delivery on either channel.

CloudFormation returned replacement characters in its processed inline source. The packaging step now escapes non-ASCII characters and checks Python syntax tree equivalence. After the in-place update the processed handler matched the bundle. The pre- and post-update check, request and role digests matched. No participant message or case decision was fabricated to obtain this evidence.

Conditional writes and version checks protect logical transitions. An external send can still succeed just before a crash. Reconciliation is bounded and may require an operator. Item growth, simultaneous real recipients, exhausted retries, teardown and sustained throughput remain unverified. The current model couples one worker to two unique supervisors and does not support fleet-wide shared supervisors.

## Security and release findings

- The webhook matched Telegram. Wrong-secret traffic returned 403, malformed authenticated input returned 400, and an ignored media update returned 200. Two secret parameters were SecureStrings. Log retention was three days.
- The processed template declared all four S3 public-access blocks and three runtime boundaries. Anonymous listing and a known object HEAD returned 403. Direct policy, public-access configuration and IAM role reads were denied. An administrator must confirm effective controls. [Permission findings](SECURITY.md).
- The local Git object scan found no matches for its sensitive-content patterns. Commit identities contain a non-noreply email. Obtain approval for visibility before publishing. The welcome screenshot with enrollment data stays excluded. Review consent for the included screenshot.
- No project license is present. Do not imply an open-source license. The author should decide distribution terms and verify dependencies, contributions and the [AI disclosure](AI_DISCLOSURE.md). The GitHub repository was subsequently verified private. Public release remains unauthorized.

## Submission order

1. **Confirm the entry requirements now.** The [event page](https://www.wemakedevs.org/aws/winter) lists the close as midnight IST on Sunday 20 December 2026. Check the portal countdown, registration, check-in, student verification and any additional interview eligibility criteria. No selection prediction is warranted.
2. **Arrange the demonstration.** Use the [manual protocol](MANUAL_ACCEPTANCE.md) with explicit consent. OPS-001 transferred the open case manually. ACT-008 verified closure. Complete the fresh blanket case and retest acknowledgement. Never reset or close it administratively for a video. If participants cannot be arranged, use the [one-worker fallback](DEMO_SCRIPT.md) and label simulated steps. That option leaves the full integration goal open.
3. **Record and review.** Show AWS and real participant evidence in a YouTube video under three minutes, public or unlisted. Test signed-out access. The [official rules](https://www.wemakedevs.org/aws/winter/rules) require a public repository and short writeup as well. The review ZIP does not contain commit history and cannot replace the repository.
4. **Authorize publication separately.** Approve repository identity, licensing, evidence and links. Use the [submission copy](SUBMISSION.md), [judge profile](PROJECT_PROFILE.md) and [final checklist](SUBMISSION_CHECKLIST.md). The [review](AUDIT.md) and [34 interview answers](ENGINEERING_INTERVIEW.md) are preparation aids.
5. **Keep cost controls in place.** Leave scheduling disabled. After judging, review unresolved records and retention with the owner. If retirement is approved, follow [guarded cleanup](DEPLOYMENT.md) with `python scripts/admin.py cleanup`. It disables scheduling and prompts before destructive steps. Independently verify remaining parameters, logs, IAM policies and charges. Cleanup has not been executed.
