from unittest.mock import patch

import bot


def test_fallback():
    with patch("bot.api") as api, patch("bot.audio", side_effect=ValueError):
        bot.send(1, bot.WELCOME, voice=True)
        assert api.call_count == 1 and api.call_args.args[1]["text"] == bot.WELCOME


def test_audio():
    with patch("bot.api") as api, patch("bot.audio", return_value=b"MP3"):
        bot.send(1, bot.WELCOME, voice=True)
        assert api.call_args.args[0] == "sendAudio" and b"MP3" in api.call_args.args[1]
