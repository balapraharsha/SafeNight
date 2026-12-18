import hmac
import json
import os
import re

import boto3

import bot
from store import internal, process


def table():
    return boto3.resource("dynamodb").Table(os.environ["TABLE"])


class IgnoredMessage(Exception):
    """A valid Telegram update with no supported action."""


def parse(event):
    raw = event["body"]
    if len(raw) > 32768 or event.get("isBase64Encoded"):
        raise ValueError
    u = json.loads(raw)
    cb = u.get("callback_query")
    msg = cb["message"] if cb else u["message"]
    uid = (cb or msg)["from"]["id"]
    if (
        not cb
        and type(u["update_id"]) is int
        and isinstance(msg.get("text", ""), str)
        and not re.fullmatch(r"/[a-z]+", msg.get("text", ""))
    ):
        raise IgnoredMessage
    cmd = cb["data"] if cb else msg["text"]
    if (
        type(uid) is not int
        or uid <= 0
        or msg["chat"]["type"] != "private"
        or msg["chat"]["id"] != uid
    ):
        raise ValueError
    if (
        type(u["update_id"]) is not int
        or not re.fullmatch(r"/[a-z]+|[a-z0-9:]+", cmd)
        or len(cmd) > 64
        or (not cb and not cmd.startswith("/"))
    ):
        raise ValueError
    return str(uid), cmd, str(u["update_id"]), cb


def handler(event, context):
    try:
        if "headers" not in event:
            return internal(table(), event)
        if not hmac.compare_digest(
            event["headers"].get("x-telegram-bot-api-secret-token", "").encode(),
            bot.secret("hook").encode(),
        ):
            return {"statusCode": 403}
        try:
            uid, cmd, key, cb = parse(event)
        except IgnoredMessage:
            return {"statusCode": 200}
        except (ValueError, TypeError, AttributeError, KeyError):
            return {"statusCode": 400}
        t = table()
        user = t.get_item(Key={"pk": "user#" + uid}, ConsistentRead=True).get("Item")
        if user and (user.get("active") or cmd == "/start"):
            guidance_failed = False
            if cmd == "/emergency":
                try:
                    site = t.get_item(Key={"pk": user["site"]}, ConsistentRead=True)[
                        "Item"
                    ]
                    lang = bot.locale(site, uid)
                    guidance = bot.CATALOG[lang]["emergency"]
                except Exception:
                    lang = "hi-IN"
                    guidance = bot.EMERGENCY + "\n" + bot.CATALOG["en-IN"]["emergency"]
                try:
                    if lang == "hi-IN":
                        bot.send(uid, guidance)
                    else:
                        bot.send(uid, guidance, lang=lang)
                except Exception:
                    # Still queue the supervisor alert. Redelivery retries guidance.
                    guidance_failed = True
            if not user.get("active"):
                t.update_item(
                    Key={"pk": "user#" + uid},
                    UpdateExpression="SET active=:v",
                    ConditionExpression="attribute_exists(pk)",
                    ExpressionAttributeValues={":v": True},
                )
            process(t, user["site"], uid, cmd, key)
            if guidance_failed:
                return {"statusCode": 503}
            if cb:
                try:
                    bot.api("answerCallbackQuery", {"callback_query_id": cb["id"]})
                except Exception:
                    pass
        return {"statusCode": 200}
    except Exception:
        if "headers" not in event:
            raise RuntimeError("workflow failed") from None
        return {"statusCode": 503}
