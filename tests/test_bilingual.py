from unittest.mock import Mock, patch
import json
import boto3
import pytest
from moto import mock_aws
import bot
import app
import store
from domain import transition, CLOSED, WAIT


def act(site, who, command, key):
    jobs = transition(site, who, command, key, "20261218", key)
    return [(job["to"], *bot.render(site, job)) for job in jobs if "to" in job]


@pytest.mark.parametrize("lang", ["hi-IN", "en-IN"])
def test_localized_journey(lang):
    site = {"pk": "site#test", "roles": ["1", "2", "3"]}
    words = bot.CATALOG[lang]
    menu = act(site, "1", "/start", "10")[0]
    assert menu[3] == [("English", "lang:en:10"), ("हिन्दी", "lang:hi:10")]
    choice = "lang:" + lang[:2] + ":10"
    assert not act(site, "2", choice, "11")
    assert not act(site, "1", "lang:fr:10", "12")
    assert words["welcome"] in act(site, "1", choice, "13")[0][2]
    assert not act(site, "1", choice, "14")
    prompt = act(site, "1", "/check", "15")[0]
    for i, answer in enumerate([1, 1, 0]):
        assert prompt[2] == words["q" + str(i)]
        assert all(
            not label.isascii() if lang == "hi-IN" else label.isascii()
            for label, _ in prompt[3]
        )
        cmd = prompt[3][answer][1]
        assert cmd == f"q:20261218:{i}:{answer}"
        prompt = act(site, "1", cmd, str(i + 16))[0]
    assert prompt[2] == words["normal"] and "request" not in site


def test_cross_language_resolution():
    s = {"pk": "site#test", "roles": ["1", "2", "3"]}
    for user, code in [("1", "hi"), ("2", "en"), ("3", "en")]:
        act(s, user, "/language", "m" + user)
        act(s, user, "lang:" + code + ":m" + user, "j" + user)
    act(s, "1", "/check", "1")
    for i, j in enumerate("101"):
        out = act(s, "1", f"q:20261218:{i}:{j}", str(i + 2))
    assert out[0][0:2] == ("2", "en-IN") and "More blankets needed" in out[0][2]
    assert out[1][1] == "hi-IN" and "मदद" in out[1][2]
    assert "Reminder" in act(s, "clock", "response:4:1", "5")[0][2]
    backup = act(s, "clock", "response:4:2", "6")[0]
    assert backup[0] == "3" and backup[3][-1] == ("Assistance provided", "give:6")
    verify = act(s, "3", "give:6", "7")[0]
    assert verify[2] == "क्या सहायता मिली?" and s["request"]["state"] == WAIT
    assert not act(s, "3", "yes:7", "8")
    assert "still needed" in act(s, "1", "no:7", "9")[0][2]
    act(s, "3", "give:9", "10")
    assert not act(s, "1", "yes:7", "11")
    assert act(s, "1", "yes:10", "12")[0][2] == bot.CATALOG["hi-IN"]["confirmed"]
    assert s["request"]["state"] == CLOSED


@mock_aws
def test_language_persists_on_open_request():
    t = boto3.resource("dynamodb", region_name="ap-south-1").create_table(
        TableName="Test",
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    request = {
        "id": "a",
        "state": "ESCALATED",
        "v": "123",
        "needs": ["blankets"],
        "owner": "3",
    }
    t.put_item(
        Item={
            "pk": "site#a",
            "roles": ["1", "2", "3"],
            "ledger": {},
            "seen": [],
            "rev": 0,
            "request": request,
            "check": {"day": "20261218", "answers": [0]},
        }
    )
    t.put_item(Item={"pk": "user#1", "active": True, "site": "site#a"})
    with patch("bot.send") as send:
        for key, cmd in [
            ("1", "/language"),
            ("2", "lang:en:1"),
            ("3", "/check"),
            ("4", "/language"),
            ("5", "lang:hi:4"),
            ("6", "lang:en:1"),
            ("7", "/check"),
        ]:
            store.process(t, "site#a", "1", cmd, key, "20261218")
            if cmd == "/check":
                assert (
                    send.call_args.args[1]
                    == bot.CATALOG["en-IN" if key == "3" else "hi-IN"]["q1"]
                )
    saved = store.read(t, "site#a")
    assert (
        saved["languages"] == {"1": "hi-IN"}
        and saved["request"] == request
        and saved["check"]["answers"] == [0]
    )


@pytest.mark.parametrize("lang", ["en-IN", "hi-IN"])
def test_emergency_language(lang):
    t = Mock()
    t.get_item.side_effect = [
        {"Item": {"active": True, "site": "site#a"}},
        {"Item": {"roles": ["1", "2", "3"], "languages": {"1": lang}}},
    ]
    event = {
        "headers": {"x-telegram-bot-api-secret-token": "ok"},
        "body": json.dumps(
            {
                "update_id": 1,
                "message": {
                    "text": "/emergency",
                    "from": {"id": 1},
                    "chat": {"type": "private", "id": 1},
                },
            }
        ),
    }
    with (
        patch("app.table", return_value=t),
        patch("bot.secret", return_value="ok"),
        patch("app.process"),
        patch("bot.send") as send,
    ):
        assert app.handler(event, None)["statusCode"] == 200
        assert (
            send.call_args.args[1] == bot.CATALOG[lang]["emergency"]
            and "112" in send.call_args.args[1]
        )


@mock_aws
def test_audio_reuse_and_locale_isolation(monkeypatch):
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    monkeypatch.setenv("BUCKET", "test-audio")
    boto3.client("s3").create_bucket(Bucket="test-audio")
    with (
        patch("bot.secret", return_value="test"),
        patch("bot.api", return_value="file-id") as api,
        patch("bot.audio", return_value=b"bytes") as audio,
    ):
        assert bot.send(1, "same", voice=True, lang="hi-IN") == "uploaded"
        assert bot.send(1, "same", voice=True, lang="hi-IN") == "reused"
        assert api.call_args.args[1]["audio"] == "file-id"
        assert bot.send(1, "same", voice=True, lang="en-IN") == "uploaded"
        assert audio.call_count == 2


def test_catalog_parity():
    assert set(bot.CATALOG) == {"en-IN", "hi-IN"}
    assert bot.CATALOG["en-IN"].keys() == bot.CATALOG["hi-IN"].keys()
    assert bot.VOICES == {"en-IN": "Raveena", "hi-IN": "Aditi"}
