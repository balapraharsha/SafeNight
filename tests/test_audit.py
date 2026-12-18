from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from threading import Barrier, Lock
from unittest.mock import Mock, patch
import json
import pytest
import app
import store
import bot
from domain import transition, WAIT, CLOSED


@pytest.fixture
def site(monkeypatch):
    # Synchronized conditional writes let competing handlers read the same revision.
    state = {
        "roles": ["1", "2", "3"],
        "pk": "site#a",
        "ledger": {},
        "rev": 0,
        "seen": [],
        "audit": [],
    }
    lock = Lock()

    def read(t, pk):
        with lock:
            return (
                deepcopy(state)
                if pk == state["pk"]
                else {"active": True, "site": state["pk"]}
            )

    def save(t, s):
        with lock:
            if state["rev"] != s["rev"]:
                return False
            s["rev"] += 1
            state.update(deepcopy(s))
            return True

    monkeypatch.setattr(store, "read", read)
    monkeypatch.setattr(store, "save", save)
    monkeypatch.setenv("FLOW", "mock")
    monkeypatch.setenv("MODE", "Demo")
    monkeypatch.setattr(bot, "send", Mock())
    monkeypatch.setattr(store.boto3, "client", Mock())
    return state


def race(s, a, b):
    barrier = Barrier(2, timeout=5)
    read = store.read

    def first(t, pk):
        snap = read(t, pk)
        if snap["rev"] == 0:
            barrier.wait()
        return snap

    with (
        patch("store.read", first),
        patch("store.drain"),
        ThreadPoolExecutor(2) as pool,
    ):
        futures = [pool.submit(store.process, None, s["pk"], *args) for args in (a, b)]
        for f in futures:
            f.result()


def test_competing_supervisors(site):
    transition(site, "1", "/request", "1", "20261218", 0)
    transition(site, "clock", "response:1:2", "2", "20261218", 1)
    race(site, ("2", "give:2", "3"), ("3", "give:2", "4"))
    assert site["request"]["state"] == WAIT and site["request"]["v"] == "4"
    assert [e[1] for e in site["audit"] if e[2] == WAIT] == ["3"]


def test_response_races_timeout(site):
    transition(site, "1", "/request", "1", "20261218", 0)
    transition(site, "2", "give:1", "2", "20261218", 1)
    race(site, ("1", "yes:2", "3"), ("clock", "confirm:2:2", "4"))
    assert site["request"]["state"] == CLOSED
    assert sum(e[2] == CLOSED for e in site["audit"]) == 1
    assert not transition(site, "clock", "confirm:2:2", "5", "20261218", 2)


def test_lost_execution_response(site):
    sf = store.boto3.client.return_value
    sf.exceptions.ExecutionAlreadyExists = FileExistsError
    sf.start_execution.side_effect = [TimeoutError(), FileExistsError()]
    args = (None, site["pk"], "1", "/request", "11")
    with pytest.raises(RuntimeError, match="Timer pending"):
        store.process(*args)
    assert site["request"]["state"] == "PRIMARY_NOTIFIED"
    store.process(*args)
    assert sf.start_execution.call_args_list[0] == sf.start_execution.call_args_list[1]
    assert site["ledger"]["11.1"]["status"] == "accepted"
    assert bot.send.call_count == 2


def test_delayed_schedule_and_old_buttons(site):
    for day in ["20261219", "20261218"]:
        store.process(None, site["pk"], "1", "/check", "night" + day, day)
    assert site["check"]["day"] == "20261219" and bot.send.call_count == 1
    assert not transition(site, "1", "q:20261218:0:0", "5", "20261219", 0)


def test_callback_replay(site):
    t = Mock()
    t.get_item.return_value = {"Item": {"active": True, "site": site["pk"]}}
    store.process(t, site["pk"], "1", "/check", "10", "20261218")
    u = {
        "update_id": 11,
        "callback_query": {
            "id": "cb",
            "from": {"id": 1},
            "message": {"chat": {"type": "private", "id": 1}},
            "data": "q:20261218:0:0",
        },
    }
    with (
        patch("app.table", return_value=t),
        patch("bot.secret", return_value="ok"),
        patch("bot.api"),
    ):
        for n in [11, 11, 12]:
            u["update_id"] = n
            assert (
                app.handler(
                    {
                        "headers": {"x-telegram-bot-api-secret-token": "ok"},
                        "body": json.dumps(u),
                    },
                    None,
                )["statusCode"]
                == 200
            )
    assert site["check"]["answers"] == [0]
    assert sum(x[2] == "REQUESTED" for x in site["audit"]) == 1
    assert sum(c.args[0] == "2" for c in bot.send.call_args_list) == 1


def test_recovery_skips_obsolete_controls(site):
    bot.send.side_effect = [TimeoutError(), None, None]
    store.process(None, site["pk"], "1", "/request", "1")
    store.process(None, site["pk"], "clock", "response:1:2", "2")
    assert site["ledger"]["1.0"]["status"] == "superseded"
    assert bot.send.call_args.args[0] == "3"
    assert not transition(site, "2", "give:extra:2", "8", "20261218", 0)


def test_confirmed_need_does_not_reopen_on_next_answer(site):
    for n, (actor, cmd) in enumerate(
        [
            ("1", "/check"),
            ("1", "q:20261218:0:0"),
            ("2", "give:1"),
            ("1", "yes:2"),
            ("1", "q:20261218:1:1"),
        ]
    ):
        transition(site, actor, cmd, str(n), "20261218", n)
    assert site["request"]["state"] == CLOSED
    assert not transition(site, "4", "/status", "7", "20261218", 7)


def test_rejected_telegram_result():
    import io

    with (
        patch("bot.secret", return_value="mock"),
        patch("bot.urllib.request.urlopen", return_value=io.BytesIO(b'{"ok":false}')),
    ):
        with pytest.raises(RuntimeError, match="rejected"):
            bot.api("sendMessage", {})


def test_failed_unconfirmed_notice_does_not_survive_confirmation(site):
    store.process(None, site["pk"], "1", "/request", "10")
    store.process(None, site["pk"], "2", "give:10", "11")
    bot.send.side_effect = TimeoutError
    store.process(None, site["pk"], "clock", "confirm:11:2", "12")
    assert site["ledger"]["12.0"]["status"] == "failed"
    bot.send.reset_mock(side_effect=True)
    store.process(None, site["pk"], "1", "yes:11", "13")
    assert site["request"]["state"] == CLOSED
    assert [call.args[0] for call in bot.send.call_args_list] == ["1"]
    assert site["ledger"]["12.0"]["status"] == "superseded"


def test_unverified_notice_expires_after_completion(site):
    for key, cmd in enumerate(["/check", "q:20261218:0:1", "q:20261218:1:1"]):
        store.process(None, site["pk"], "1", cmd, str(key), "20261218")
    bot.send.side_effect = TimeoutError
    store.process(None, site["pk"], "clock", "check:20261218:2", "3")
    bot.send.reset_mock(side_effect=True)
    store.process(None, site["pk"], "1", "q:20261218:2:0", "4", "20261218")
    assert [call.args[0] for call in bot.send.call_args_list] == ["1"]


def test_reassigned_recipient_cannot_receive_old_site_data(site):
    read = store.read

    def moved(t, pk):
        return (
            {"active": True, "site": "site#different"}
            if pk == "user#2"
            else read(t, pk)
        )

    with patch("store.read", moved):
        store.process(None, site["pk"], "1", "/request", "6")
    assert [call.args[0] for call in bot.send.call_args_list] == ["1"]
    assert site["request"]["state"] == "REQUESTED"


def test_ignored_telegram_media_is_acknowledged():
    event = {
        "headers": {"x-telegram-bot-api-secret-token": "ok"},
        "body": json.dumps(
            {
                "update_id": 42,
                "message": {
                    "from": {"id": 1},
                    "chat": {"type": "private", "id": 1},
                    "photo": [],
                },
            }
        ),
    }
    with patch("bot.secret", return_value="ok"), patch("app.table") as table:
        assert app.handler(event, None)["statusCode"] == 200
        table.assert_not_called()


def test_emergency_delivery_failure_still_records_alert():
    t = Mock()
    t.get_item.return_value = {
        "Item": {"active": True, "site": "site#a", "roles": ["1", "2", "3"]}
    }
    event = {
        "headers": {"x-telegram-bot-api-secret-token": "ok"},
        "body": json.dumps(
            {
                "update_id": 9,
                "message": {
                    "from": {"id": 1},
                    "chat": {"type": "private", "id": 1},
                    "text": "/emergency",
                },
            }
        ),
    }
    with (
        patch("bot.secret", return_value="ok"),
        patch("app.table", return_value=t),
        patch("bot.send", side_effect=TimeoutError),
        patch("app.process") as process,
    ):
        assert app.handler(event, None)["statusCode"] == 503
        process.assert_called_once_with(t, "site#a", "1", "/emergency", "9")
