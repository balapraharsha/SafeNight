import pytest

from domain import CLOSED, WAIT, transition


@pytest.fixture
def flow():
    s = {"roles": ["1", "2", "3"], "pk": "site#a"}

    def act(cmd, user="1"):
        act.i += 1
        return transition(s, user, cmd, str(act.i), "20261218", act.i)

    act.i = 0
    return s, act


@pytest.mark.parametrize(
    "answers,need",
    [
        ("101", "blankets"),
        ("000", "indoor fuel"),
        ("120", "warmth"),
        ("232", None),
        ("110", None),
    ],
)
def test_answers(flow, answers, need):
    s, a = flow
    a("/check")
    assert len(a("/check")) == 1
    for i, j in enumerate(answers):
        cmd = f"q:20261218:{i}:{j}"
        a(cmd)
        assert not a(cmd)
    assert len(s["check"]["answers"]) == 3
    if need:
        assert need in s["request"]["needs"]
    else:
        assert "request" not in s
        assert ("No hazard" in s["check"]["result"]) == (answers == "110")
    assert not a("check:20261218:2", "clock")


def test_timeout(flow):
    s, a = flow
    a("/check")
    assert a("check:20261218:1", "clock")[0]["to"] == "1"
    assert "unverified" in a("check:20261218:2", "clock")[0]["text"]
    a("/request")
    assert "Reminder" in a("response:4:1", "clock")[0]["text"]
    assert a("response:4:2", "clock")[0]["to"] == "3"
    assert not a("response:4:2", "clock")
    assert not a("ack:4", "2")
    assert not a("give:6", "2")
    a("give:6", "3")
    assert s["request"]["state"] == WAIT


def test_resolution(flow):
    s, a = flow
    a("/request")
    r = s["request"]
    a("/request")
    assert r["id"] == "1"
    assert not a("ack:1")
    assert not a("ack:1", "3")
    a("ack:1", "2")
    assert r["state"] == "ACKNOWLEDGED"
    assert not a("response:1:2", "clock")
    a("follow:5:1", "clock")
    assert r["owner"] == "3"
    a("give:7", "3")
    assert not a("yes:8", "3")
    assert not a("yes:8", "4")
    a("confirm:8:2", "clock")
    assert r["state"] == WAIT
    a("no:8")
    assert r["state"] == "REOPENED"
    assert not a("yes:8")
    a("give:12", "3")
    a("yes:14")
    assert r["state"] == CLOSED
    assert not a("yes:14")
