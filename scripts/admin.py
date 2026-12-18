import getpass
import sys
import secrets
import re
import os
from pathlib import Path
import boto3
from boto3.dynamodb.types import TypeSerializer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import bot
import store

STACK = "safenight-demo"


def main(action):
    boto3.setup_default_session(profile_name="safenight", region_name="ap-south-1")
    identity = boto3.client("sts").get_caller_identity()
    if identity["Arn"].endswith(":root"):
        raise SystemExit("Use a scoped deployment identity")
    account = identity["Account"]
    if account != os.environ.get("SAFENIGHT_ACCOUNT"):
        raise SystemExit("Wrong account")
    cf = boto3.client("cloudformation")
    ssm = boto3.client("ssm")
    if action == "secrets":
        token = getpass.getpass("Dedicated test bot token (hidden): ")
        if not re.fullmatch(r"[0-9]+:[\w-]{25,}", token):
            raise SystemExit("Invalid token")
        for name, value in [("bot", token), ("hook", secrets.token_urlsafe(32))]:
            ssm.put_parameter(
                Name="/safenight/" + name,
                Value=value,
                Type="SecureString",
                Tier="Standard",
                Overwrite=False,
            )
        return
    stack = cf.describe_stacks(StackName=STACK)["Stacks"][0]
    if {"Key": "Project", "Value": "SafeNight"} not in stack["Tags"]:
        raise SystemExit("Project tag missing")
    out = {i["OutputKey"]: i["OutputValue"] for i in stack.get("Outputs", [])}
    items = cf.list_stack_resources(StackName=stack["StackId"])[
        "StackResourceSummaries"
    ]
    resources = {i["ResourceType"]: i["PhysicalResourceId"] for i in items}
    if action not in ("cleanup", "disable") and stack["StackStatus"] not in (
        "CREATE_COMPLETE",
        "UPDATE_COMPLETE",
    ):
        raise SystemExit("Stack deployment incomplete")
    if action in ("register", "reconcile"):
        t = boto3.resource("dynamodb").Table(out["Table"])
    if action == "hook":
        if input("Replace webhook on dedicated test bot? Type LINK: ") == "LINK":
            print(
                bot.api(
                    "setWebhook",
                    dict(
                        url=out["Webhook"],
                        secret_token=bot.secret("hook"),
                        allowed_updates=["message", "callback_query"],
                    ),
                )
            )
    elif action == "register":
        roles = [
            getpass.getpass(role + " approved chat ID: ")
            for role in ["Worker", "Primary", "Backup"]
        ]
        if len(set(roles)) != 3 or not all(
            re.fullmatch("[1-9][0-9]{0,15}", u) for u in roles
        ):
            raise SystemExit("Three distinct IDs required")
        site = "site#" + secrets.token_hex(4)
        rows = [
            dict(
                pk=site,
                roles=roles,
                months=[11, 12, 1, 2],
                rev=0,
                ledger={},
                seen=[],
                audit=[],
            )
        ] + [dict(pk="user#" + u, site=site, active=False) for u in roles]
        encode = TypeSerializer().serialize
        boto3.client("dynamodb").transact_write_items(
            TransactItems=[
                {
                    "Put": {
                        "TableName": t.name,
                        "Item": encode(row)["M"],
                        "ConditionExpression": "attribute_not_exists(pk)",
                    }
                }
                for row in rows
            ]
        )
        print(site)
    elif action == "reconcile":
        os.environ.update(
            FLOW=resources["AWS::StepFunctions::StateMachine"],
            BUCKET=resources["AWS::S3::Bucket"],
            MODE=stack["Parameters"][0]["ParameterValue"],
        )
        store.drain(t, input("Site key: "))
    elif action in ("cleanup", "disable", "enable"):
        scheduler = boto3.client("scheduler")
        name = resources["AWS::Scheduler::Schedule"].split("/")[-1]
        schedule = scheduler.get_schedule(Name=name)
        if (
            action == "enable"
            and input("Authorize recurring checks? Type ENABLE: ") != "ENABLE"
        ):
            return
        scheduler.update_schedule(
            **{
                k: schedule[k]
                for k in (
                    "Name",
                    "ScheduleExpression",
                    "ScheduleExpressionTimezone",
                    "Target",
                    "FlexibleTimeWindow",
                )
            },
            State="ENABLED" if action == "enable" else "DISABLED",
        )
        if action != "cleanup":
            return
        print(stack["StackId"])
        for i in items:
            print(i["LogicalResourceId"], i["PhysicalResourceId"])
        sf = boto3.client("stepfunctions")
        runs = [
            x["executionArn"]
            for page in sf.get_paginator("list_executions").paginate(
                stateMachineArn=resources["AWS::StepFunctions::StateMachine"],
                statusFilter="RUNNING",
            )
            for x in page["executions"]
        ]
        print(runs)
        if runs:
            if input("Type STOP to stop listed executions: ") != "STOP":
                return
            for arn in runs:
                sf.stop_execution(executionArn=arn)
        if input("Type UNLINK to remove Telegram webhook: ") == "UNLINK":
            bot.api("deleteWebhook", {})
        if (
            input("Type DELETE safenight-demo to erase stack, data and audio: ")
            != "DELETE safenight-demo"
        ):
            return
        boto3.resource("s3").Bucket(resources["AWS::S3::Bucket"]).objects.all().delete()
        cf.delete_stack(StackName=stack["StackId"])
        cf.get_waiter("stack_delete_complete").wait(StackName=stack["StackId"])
        print(
            "Retained",
            [
                i["LogicalResourceId"]
                for i in cf.list_stack_resources(StackName=stack["StackId"])[
                    "StackResourceSummaries"
                ]
                if i["ResourceStatus"] != "DELETE_COMPLETE"
            ],
        )
        print(
            "Logs remaining",
            len(
                boto3.client("logs").describe_log_groups(
                    logGroupNamePrefix=resources["AWS::Logs::LogGroup"]
                )["logGroups"]
            ),
        )
        if (
            input("Type ERASE to remove /safenight/bot and /safenight/hook: ")
            == "ERASE"
        ):
            ssm.delete_parameters(Names=["/safenight/bot", "/safenight/hook"])
        print("Review SAM packaging bucket, retained parameters and billing.")
    else:
        raise SystemExit("Unknown action")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except Exception as error:
        raise SystemExit(type(error).__name__) from None
