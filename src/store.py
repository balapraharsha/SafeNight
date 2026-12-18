import hashlib
import json
import os
from datetime import datetime, timedelta, timezone

import boto3

import bot
from domain import transition


def read(t, pk):
    return t.get_item(Key={"pk": pk}, ConsistentRead=True)["Item"]


def save(t, s):
    old = s["rev"]
    s["rev"] += 1
    try:
        t.put_item(
            Item=s, ConditionExpression="rev=:v", ExpressionAttributeValues={":v": old}
        )
        return True
    except t.meta.client.exceptions.ConditionalCheckFailedException:
        return False


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()[:24]


def process(t, site, uid, cmd, key, day=None):
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    for _ in range(6):
        s = read(t, site)
        if key in s["seen"]:
            break
        jobs = transition(
            s, uid, cmd, key, day or now.strftime("%Y%m%d"), now.isoformat()
        )
        s["seen"].append(key)
        for i, j in enumerate(jobs):
            s["ledger"][key + "." + str(i)] = {**j, "status": "created", "tries": 0}
        if save(t, s):
            break
    else:
        raise RuntimeError("conflict")
    drain(t, site)


def dispatch(t, s, j, name):
    if "timer" in j:
        kind = j["timer"]
        demo = os.environ["MODE"] == "Demo"
        delay = int(
            s.get("follow", 45 if demo else 3600)
            if kind == "follow"
            else s.get("delay", 15 if demo else 900)
        )
        payload = {"site": s["pk"], "kind": kind, "ref": j["ref"], "delay": delay}
        client = boto3.client("stepfunctions")
        try:
            client.start_execution(
                stateMachineArn=os.environ["FLOW"],
                name=digest(s["pk"] + name),
                input=json.dumps(payload),
            )
        except client.exceptions.ExecutionAlreadyExists:
            pass
    else:
        if j["to"].startswith("unassigned-") or j["to"] not in s["roles"]:
            raise RuntimeError("No assigned recipient")
        recipient = read(t, "user#" + j["to"])
        if not recipient.get("active") or recipient.get("site") != s["pk"]:
            raise RuntimeError("Inactive or reassigned recipient")
        lang, text, buttons = bot.render(s, j)
        script = bot.CATALOG[lang]["welcome"] if j["text"] == "welcome" else None
        mode = bot.send(j["to"], text, buttons, j["voice"], lang, script)
        return {
            "language": lang,
            "audioMode": mode if isinstance(mode, str) else "none",
        }


def drain(t, site):
    timer_failed = False
    ledger = read(t, site)["ledger"]
    for name in sorted(
        (k for k, v in ledger.items() if v["status"] not in ("accepted", "superseded")),
        key=lambda k: ("timer" in ledger[k], k),
    ):
        s = read(t, site)
        j = s["ledger"][name]
        now = int(datetime.now().timestamp())
        if (
            j["status"] in ("accepted", "superseded")
            or j.get("lease", 0) > now
            or j["tries"] >= 4
        ):
            continue
        # Do not replay obsolete controls after a later transition.
        req = s.get("request", {})
        check = s.get("check", {})
        controls = [
            data for _, data in j.get("buttons", []) if not data.startswith("/")
        ]
        stale = any(
            (
                data.split(":")[1:3]
                != [check.get("day"), str(len(check.get("answers", [])))]
            )
            if data.startswith("q:")
            else data.split(":")[-1] != s.get("menus", {}).get(j["to"])
            if data.startswith("lang:")
            else data.split(":")[-1] != req.get("v")
            for data in controls
        )
        if "pendingReceipt" in j:
            stale |= (
                req.get("v") != j["pendingReceipt"]
                or req.get("state") != "AWAITING_WORKER_CONFIRMATION"
            )
        if "incompleteDay" in j:
            stale |= (
                check.get("day") != j["incompleteDay"]
                or len(check.get("answers", [])) >= 3
            )
        if stale:
            j.update(status="superseded", lease=0)
            if not save(t, s):
                raise RuntimeError("conflict")
            continue
        j.update(status="attempted", lease=now + 35, tries=j["tries"] + 1)
        if not save(t, s):
            raise RuntimeError("conflict")
        try:
            delivery = dispatch(t, s, j, name)
            status = "accepted"
        except Exception:
            timer_failed |= "timer" in j
            status = "failed"
            print("Delivery pending reconciliation")
        for _ in range(6):
            s = read(t, site)
            entry = s["ledger"][name]
            if entry["lease"] != now + 35:
                break
            entry.update(status=status, lease=0)
            if status == "accepted":
                entry.update(delivery or {})
                entry.pop("buttons", None)
                entry.pop("text", None)
                if (
                    j.get(
                        "primaryNotice", j.get("text", "").startswith("Help requested")
                    )
                    and s["request"]["state"] == "REQUESTED"
                    and s["request"]["v"] == name.split(".")[0]
                ):
                    s["request"]["state"] = "PRIMARY_NOTIFIED"
                    s["audit"].append([now, "system", "PRIMARY_NOTIFIED", name])
            if save(t, s):
                break
        else:
            raise RuntimeError("ledger conflict")
    if timer_failed:
        raise RuntimeError("Timer pending retry")


def internal(t, event):
    if "step" in event:
        cmd = f"{event['kind']}:{event['ref']}:{event['step']}"
        process(t, event["site"], "clock", cmd, digest(cmd))
        return
    stamp = datetime.fromisoformat(
        event["scheduled"].replace("Z", "+00:00")
    ).astimezone(timezone(timedelta(hours=5, minutes=30)))
    day = stamp.strftime("%Y%m%d")
    page = {}
    while True:
        result = t.scan(**page)
        for s in result["Items"]:
            if (
                s["pk"].startswith("site#")
                and stamp.month in s["months"]
                and read(t, "user#" + s["roles"][0]).get("active")
            ):
                process(t, s["pk"], s["roles"][0], "/check", "night" + day, day)
        if "LastEvaluatedKey" not in result:
            break
        page = {"ExclusiveStartKey": result["LastEvaluatedKey"]}
