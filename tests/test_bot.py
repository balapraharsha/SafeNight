from unittest.mock import Mock, patch

import bot


def test_fallback():
    with patch("bot.api") as api, patch("bot.audio", side_effect=ValueError):
        bot.send(1, bot.WELCOME, voice=True)
        assert api.call_count == 1 and api.call_args.args[1]["text"] == bot.WELCOME


def test_audio():
    with patch("bot.api") as api, patch("bot.audio", return_value=b"MP3"):
        bot.send(1, bot.WELCOME, voice=True)
        assert api.call_args.args[0] == "sendAudio" and b"MP3" in api.call_args.args[1]


def test_throttled():
    import io
    import urllib.error

    error = urllib.error.HTTPError(
        "https://example.org",
        429,
        "limited",
        {},
        io.BytesIO(b'{"parameters":{"retry_after":2}}'),
    )
    with (
        patch("bot.secret", return_value="mock"),
        patch("bot.time.sleep") as delay,
        patch(
            "bot.urllib.request.urlopen",
            side_effect=[error, TimeoutError(), io.BytesIO(b'{"ok":true}')],
        ),
    ):
        assert bot.api("sendMessage", {})
        assert [c.args[0] for c in delay.call_args_list] == [2, 0.5]


def test_cache(monkeypatch):
    from moto import mock_aws
    import boto3
    import io

    monkeypatch.setenv("BUCKET", "mock-audio")
    with mock_aws():
        s3 = boto3.client("s3", region_name="us-east-1")
        s3.create_bucket(Bucket="mock-audio")
        with patch("bot.boto3.client") as client:
            client.side_effect = [
                s3,
                Mock(
                    **{
                        "synthesize_speech.return_value": {
                            "AudioStream": io.BytesIO(b"mp3")
                        }
                    }
                ),
                s3,
            ]
            assert bot.audio("hello") == bot.audio("hello") == b"mp3"
            assert client.call_count == 3
