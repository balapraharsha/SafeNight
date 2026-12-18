"""Run a non-messaging AWS integration probe and collect redacted evidence."""

import json
import os
import sys
from pathlib import Path
from datetime import datetime, timezone
import boto3
from botocore.exceptions import ClientError


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import bot
import store

root = Path(__file__).resolve().parents[1]


def main():
    boto3.setup_default_session(profile_name="safenight", region_name="ap-south-1")
    identity = boto3.client("sts").get_caller_identity()
    if identity["Account"] != os.environ["SAFENIGHT_ACCOUNT"] or not identity[
        "Arn"
    ].endswith(":user/safenight-deployer"):
        raise SystemExit("Unexpected identity")
    cf = boto3.client("cloudformation")
    stack = "safenight-demo"
    status = cf.describe_stacks(StackName=stack)["Stacks"][0]["StackStatus"]
    rows = cf.list_stack_resources(StackName=stack)["StackResourceSummaries"]
    res = {
        r["LogicalResourceId"]: r["PhysicalResourceId"]
        for r in rows
        if "PhysicalResourceId" in r
    }
    evidence = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "region": "ap-south-1",
        "stack": status,
        "resources": {r["LogicalResourceId"]: r["ResourceStatus"] for r in rows},
    }
    sch = boto3.client("scheduler").get_schedule(Name="safenight-demo-night")
    evidence["schedule"] = [sch["State"], sch["ScheduleExpressionTimezone"]]
    if sch["State"] != "DISABLED":
        raise SystemExit("Unexpected scheduler state")
    logs = boto3.client("logs").describe_log_groups(logGroupNamePrefix=res["Logs"])
    evidence["retentionDays"] = logs["logGroups"][0]["retentionInDays"]
    os.environ["BUCKET"] = res["Audio"]
    s3 = boto3.client("s3")
    try:
        evidence["blockPublicAccess"] = s3.get_public_access_block(Bucket=res["Audio"])[
            "PublicAccessBlockConfiguration"
        ]
    except ClientError as e:
        evidence["blockPublicAccess"] = e.response["Error"]["Code"]
    first = bot.audio(bot.WELCOME)
    evidence["audio"] = {
        "bytes": len(first),
        "cacheMatches": first == bot.audio(bot.WELCOME),
    }
    table = boto3.resource("dynamodb").Table(res["Data"])
    pk = "probe#stale-timer-v1"
    sf = boto3.client("stepfunctions")
    run = (
        res["Flow"].replace(":stateMachine:", ":execution:")
        + ":safenight-stale-timer-v1"
    )
    if "--start" in sys.argv:
        # No registered users or chat IDs. A stale timeout should enqueue no jobs.
        table.put_item(
            Item={
                "pk": pk,
                "roles": ["probe-worker", "probe-primary", "probe-backup"],
                "rev": 0,
                "seen": [],
                "ledger": {},
                "audit": [],
                "request": {"state": "AWAITING_WORKER_CONFIRMATION", "v": "newer"},
            },
            ConditionExpression="attribute_not_exists(pk)",
        )
        sf.start_execution(
            stateMachineArn=res["Flow"],
            name="safenight-stale-timer-v1",
            input=json.dumps(
                {"site": pk, "kind": "response", "ref": "old", "delay": 15}
            ),
        )
    execution = sf.describe_execution(executionArn=run)
    history = sf.get_execution_history(executionArn=run, includeExecutionData=False)[
        "events"
    ]
    evidence["probe"] = {
        "status": execution["status"],
        "events": [[x["type"], x["timestamp"].isoformat()] for x in history],
    }
    if "--replay" in sys.argv:
        if execution["status"] != "SUCCEEDED":
            raise SystemExit("Wait for initial probe")
        sf.start_execution(
            stateMachineArn=res["Flow"],
            name="safenight-stale-timer-v1-replay",
            input=execution["input"],
        )
    try:
        replay = sf.describe_execution(executionArn=run + "-replay")
        evidence["replay"] = {
            "status": replay["status"],
            "sameInput": replay["input"] == execution["input"],
            "start": replay["startDate"].isoformat(),
        }
        if "stopDate" in replay:
            evidence["replay"]["stop"] = replay["stopDate"].isoformat()
    except sf.exceptions.ExecutionDoesNotExist:
        pass
    item = store.read(table, pk)
    evidence["probe"].update(
        uniqueEvents=len(item["seen"]),
        revision=int(item["rev"]),
        jobs=len(item["ledger"]),
        requestState=item["request"]["state"],
    )
    print(
        status,
        evidence["audio"],
        evidence["blockPublicAccess"],
        execution["status"],
        len(item["seen"]),
    )
    (root / "docs" / "AWS_EVIDENCE.json").write_text(
        json.dumps(evidence, indent=2) + "\n", "utf8"
    )


if __name__ == "__main__":
    try:
        main()
    except ClientError as e:
        raise SystemExit(e.operation_name + " " + e.response["Error"]["Code"]) from None
