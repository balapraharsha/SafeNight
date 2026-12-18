# Capacity and cost model

**Decision** · Keep this deployment at demonstration scale. One Lambda scans the table and processes participants sequentially. An individual site binds one worker and two unique supervisors. Reusing the same supervisor account across sites is unsupported. The table below is a workload model, not a deployment recommendation.

## Explicit assumptions

One check per worker-night. All workers answer three questions. Three text prompts, three audio attachments and one final text make seven outbound calls per normal check. Ten percent need assistance. Budget six additional sends for each such case (primary, recorded notice, reminder, backup, confirmation and receipt). Ignore retries, extra /start, reminder audio and emergency traffic. One six-transition check timer plus two six-transition assistance timers per affected worker gives 7.2 transitions per worker on average. Assume two API requests per second sustained and a burst of four as configured. Reserve 20 outbound calls per second for planning. Telegram describes [approximately 30 messages per second for free broadcasts](https://core.telegram.org/bots/faq). Actual per-chat limits, retries and audio latency can lower throughput.

| Workers | Telegram sends | Send time at 20/s | Minimum time for 3 answers each at 2/s | Transitions | Standard cost | Estimated night | 30 nights |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 760 | 38 s | 150 s | 720 | $0.02052 | $0.14 | $4.22 |
| 1,000 | 7,600 | 380 s | 1,500 s | 7,200 | $0.2052 | $1.41 | $42.16 |
| 10,000 | 76,000 | 3,800 s | 15,000 s | 72,000 | $2.052 | $14.05 | $421.56 |

Standard uses $0.0000285 per transition from the project’s Mumbai price lookup. Nightly estimates use $0.0014052 per worker from the [cost worksheet](COST_ANALYSIS.md). Multiply unrounded values by 30. The non-orchestration portion is a planning allowance for small records. Growing items can invalidate it. Extra storage, retries, taxes and operational staffing are excluded. These projections are outside the approved demo spend and were not run.

## Which constraint breaks first?

- **100** · Even 0.5 seconds per initial worker would require 50 seconds against the 28-second Lambda timeout. At least 200 initial sends are needed. The worker-only site has zero scheduled months. No live fleet fan-out has been verified. Validate a small staggered cohort before contemplating operation.
- **1,000** · A synchronized check can put late responses past demo deadlines. Each additional answer requires database reads, conditional writes and delivery claims. Bound concurrency, distribute dispatch over time, and separate the consented roster from history before raising limits.
- **10,000** · The 72,000 transitions alone would exceed $2 for one night. A full scan would include approximately 40,000 identity and site records under today's model. Redesign assignments, load-test backpressure, set per-site quotas and budget separately before attempting deployment. No such changes were provisioned.

The [DynamoDB item limit](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Constraints.html) is 400 KB, including attribute names. A site accumulates history, seen keys and notification metadata. At an illustrative 4 KiB per night, even an empty item has fewer than 100 nights of headroom after overhead. Measure actual growth and split records before long-running use. Never expire an unresolved case.

## Measured separately

The [local benchmark](BENCHMARKS.md) measures Python assertions and state changes. The [AWS sample](LIVE_TESTS.md) measures two waits and supporting tasks. Neither measures sustained user throughput, Telegram reading time or dispatch performance under load.
