import json
from unittest.mock import Mock, patch

import app


def invoke(uid=1, secret="ok", chat="private", registered=True):
    t = Mock()
    t.get_item.return_value = {"Item": {"site": "a"}} if registered else {}
    event = {
        "headers": {"x-telegram-bot-api-secret-token": secret},
        "body": json.dumps(
            {
                "update_id": 1,
                "message": {
                    "chat": {"type": chat, "id": uid},
                    "from": {"id": uid},
                    "text": "/start",
                },
            }
        ),
    }
    with (
        patch("app.bot.secret", return_value="ok"),
        patch("app.table", return_value=t),
        patch("app.bot.send") as send,
        patch("app.process", return_value=None) as proc,
    ):
        status = app.handler(event, None)["statusCode"]
        return status, send.called, proc.called


def test_registration():
    assert invoke() == (200, False, True)
    assert invoke(registered=False) == (200, False, False)
    assert invoke(secret="bad") == (403, False, False)
    assert invoke(chat="group") == (400, False, False)
