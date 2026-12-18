from pathlib import Path
from unittest.mock import patch

import boto3
from moto import mock_aws

import store


def test_template():
    assert (
        Path("template.yaml")
        .read_text()
        .count(
            "arn:aws:states:${AWS::Region}:${AWS::AccountId}:stateMachine:${AWS::StackName}-flow"
        )
        == 2
    )


@mock_aws
def test_demo(monkeypatch):
    monkeypatch.setenv("MODE", "Demo")
    monkeypatch.setenv("FLOW", "demo")
    t = boto3.resource("dynamodb", region_name="ap-south-1").create_table(
        TableName="Test",
        KeySchema=[{"AttributeName": "pk", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "pk", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    roles = ["1", "2", "3"]
    site = "site#a"
    for u in roles:
        t.put_item(Item={"pk": "user#" + u, "active": True, "site": site})
    t.put_item(
        Item={
            "pk": site,
            "roles": roles,
            "rev": 0,
            "seen": [],
            "ledger": {},
            "months": [12],
        }
    )

    def get():
        return store.read(t, site)

    stale = get()
    with patch("store.bot.send") as send, patch("store.boto3.client") as client:
        for _ in range(2):
            store.internal(t, {"scheduled": "2026-12-18T15:30:00Z"})
        assert send.call_count == 1 and not store.save(t, stale)
        for i, j in enumerate("101"):
            for _ in range(2):
                store.process(t, site, "1", f"q:20261218:{i}:{j}", str(i))
        assert get()["request"]["state"] == "PRIMARY_NOTIFIED"
        assert client.return_value.start_execution.call_count == 2
        for step in [1, 2, 2]:
            store.internal(t, dict(site=site, step=step, kind="response", ref="2"))
        assert send.call_args.args[0] == "3"
        ref = get()["request"]["v"]
        store.process(t, site, "3", "give:" + ref, "9")
        send.side_effect = RuntimeError
        store.process(t, site, "1", "yes:9", "10")
        assert get()["request"]["state"] == "RESOLUTION_CONFIRMED"
        assert get()["ledger"]["10.0"]["status"] == "failed"
        send.side_effect = None
        store.drain(t, site)
        assert get()["ledger"]["10.0"]["status"] == "accepted"
