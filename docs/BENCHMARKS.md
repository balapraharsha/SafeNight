# What the 1,000 runs measure
On 18 December 2026, Windows Python 3.12.13 ran `python scripts/benchmark.py` from the repository root. Each sequential iteration builds a fresh synthetic site and calls the real domain.transition function. perf_counter_ns measures elapsed time for fixture creation, transitions and assertions. Median uses the middle pair and p95 uses sorted sample 950. Optimization mode is rejected.

**Post-fix audit run · 1,000 of 1,000 completed. Median 100.9 µs and p95 157.1 µs.** The pre-fix run during the same audit measured 63.3 µs and 127.9 µs. This is an uncontrolled comparison on a shared machine. Do not attribute the difference to a particular code change. Each run repeats three answers, checks the blanket need, injects two timeout events, checks reminder destination and backup ownership, rejects a late primary action, accepts backup delivery, rejects supervisor closure, verifies the pending state and requires worker confirmation. The audit must contain exactly one REQUESTED event. Any failed assertion aborts the run.

These are repetitions of one path. No random distribution, concurrent handlers, network, service mocks, database, retry delays or real waits enter the timed loop. Telegram and AWS adapters are bypassed. The suite separately simulates failures and revision races. Timing cannot establish throughput, API latency, real escalation accuracy or worker outcomes. A separate [AWS execution](LIVE_TESTS.md) measured two waits on a synthetic stale event.

A one-way prompt lacks structured replies, need classification, assigned ownership, escalation, logical request deduplication, receipt confirmation, unresolved tracking and an action history. This is a capability comparison, with no timed baseline implementation.

## README verification rerun

The same local script completed 1,000 iterations during the README review. Median was 99.5 µs and p95 was 115.2 µs. The README retains the original post-fix figures for traceability. Neither sample measures end-to-end response time.
