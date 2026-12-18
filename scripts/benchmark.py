import sys
from pathlib import Path
from time import perf_counter_ns
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from domain import transition, CLOSED


def scenario():
    s = {"roles": ["w", "p", "b"], "pk": "site#sample"}

    def act(actor, cmd, key):
        return transition(s, actor, cmd, key, "20261218", key)

    act("w", "/check", "1")
    for i, j in enumerate("101"):
        cmd = f"q:20261218:{i}:{j}"
        act("w", cmd, str(i + 2))
        assert not act("w", cmd, "repeat")
    assert s["request"]["needs"] == ["blankets"]
    reminder = act("clock", "response:4:1", "5")
    assert reminder[0]["to"] == "p" and "Reminder" in reminder[0]["text"]
    escalation = act("clock", "response:4:2", "6")
    assert escalation[0]["to"] == "b" and s["request"]["owner"] == "b"
    assert not act("p", "give:6", "late")
    act("b", "give:6", "7")
    assert not act("b", "yes:7", "bad")
    assert s["request"]["state"] == "AWAITING_WORKER_CONFIRMATION"
    act("w", "yes:7", "8")
    assert s["request"]["state"] == CLOSED
    assert sum(a[2] == "REQUESTED" for a in s["audit"]) == 1


if not __debug__:
    raise SystemExit("Assertions required")
samples = []
for _ in range(1000):
    start = perf_counter_ns()
    scenario()
    samples.append((perf_counter_ns() - start) / 1000)
print(
    f"1000 complete, median {median(samples):.1f} us, p95 {sorted(samples)[949]:.1f} us"
)
