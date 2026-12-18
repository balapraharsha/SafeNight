import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from functools import lru_cache

import boto3

from pathlib import Path

VOICES = {"en-IN": "Raveena", "hi-IN": "Aditi"}
CATALOG = {
    lang: json.loads(Path(__file__).with_name(lang + ".json").read_text("utf8"))
    for lang in VOICES
}
WELCOME = CATALOG["hi-IN"]["welcome"]
EMERGENCY = CATALOG["hi-IN"]["emergency"]
LEGACY = {
    "मदद का अनुरोध दर्ज हुआ।": "reported",
    "पुष्टि अधूरी है।": "incomplete",
    "कोई खतरा या कमी दर्ज नहीं हुई। No hazard or unmet heating need reported.": "normal",
    "Accept": "accept",
    "Assistance provided": "provided",
    "हाँ": "yes",
    "अभी नहीं": "still",
    "क्या सहायता मिली?": "received",
    "Worker status unverified. No emergency inferred.": "unverified",
    "Some answers unverified.": "partial",
    "Receipt unconfirmed. Follow up directly.": "missing",
    "Emergency guidance requested. Follow up immediately.": "alert",
}


def locale(site, uid):
    return site.get("languages", {}).get(
        uid, "hi-IN" if uid == site.get("roles", [uid])[0] else "en-IN"
    )


def render(site, job):
    lang = locale(site, job["to"])
    words = CATALOG[lang]

    def translate(part):
        return words.get(LEGACY.get(part, part), part)

    text = " • ".join(
        ", ".join(translate(piece) for piece in group.split(", "))
        for group in job["text"].split(" • ")
    )
    if job["text"] == "welcome":
        text += "\n/check /request /status /emergency /language"
    if (
        job["to"] == site["roles"][0]
        and site["roles"][1].startswith("unassigned-")
        and (
            job["text"] in ("registered", "reported", "open", "welcome")
            or job["text"].split(" • ")[0].isupper()
        )
    ):
        text += "\n" + words["unassigned"]
    return lang, text, [(translate(label), data) for label, data in job["buttons"]]


@lru_cache
def secret(name):
    return boto3.client("ssm").get_parameter(
        Name="/safenight/" + name, WithDecryption=True
    )["Parameter"]["Value"]


def audio_key(script, lang):
    # Preserve existing Hindi objects. English occupies a separate namespace.
    return (
        ("" if lang == "hi-IN" else "en-IN/Raveena/")
        + hashlib.sha256(script.encode()).hexdigest()
        + ".mp3"
    )


def audio(script, lang="hi-IN"):
    s3 = boto3.client("s3")
    args = dict(
        Bucket=os.environ["BUCKET"],
        Key=audio_key(script, lang),
    )
    try:
        return s3.get_object(**args)["Body"].read()
    except s3.exceptions.NoSuchKey:
        data = (
            boto3.client("polly")
            .synthesize_speech(
                Text=script,
                VoiceId=VOICES[lang],
                LanguageCode=lang,
                Engine="standard",
                OutputFormat="mp3",
            )["AudioStream"]
            .read()
        )
        s3.put_object(**args, Body=data, ContentType="audio/mpeg")
        return data


class InvalidAudioId(RuntimeError):
    pass


def api(method, payload):
    headers = {"Content-Type": "application/json"}
    if isinstance(payload, bytes):
        headers["Content-Type"] = "multipart/form-data; boundary=SafeNightBoundary"
    else:
        payload = json.dumps(payload).encode()
    request = urllib.request.Request(
        "https://api.telegram.org/bot" + secret("bot") + "/" + method, payload, headers
    )
    for attempt in range(3):
        delay = 0.25 * 2**attempt
        try:
            with urllib.request.urlopen(request, timeout=2) as r:
                reply = json.load(r)
                if reply.get("ok") is True:
                    if method == "sendAudio":
                        return reply["result"]["audio"]["file_id"]
                    return True
                raise RuntimeError("Telegram rejected delivery")
        except urllib.error.HTTPError as e:
            if (
                e.code == 400
                and method == "sendAudio"
                and headers["Content-Type"] == "application/json"
            ):
                raise InvalidAudioId() from None
            if e.code == 429:
                delay = json.load(e).get("parameters", {}).get("retry_after", 1)
                if delay > 3:
                    break
            elif e.code < 500:
                break
        except OSError:
            pass
        if attempt < 2:
            time.sleep(delay)
    raise RuntimeError("Telegram delivery failed") from None


def send(uid, text, buttons=(), voice=False, lang="hi-IN", script=None):
    rows = [[dict(text=t, callback_data=d)] for t, d in buttons]
    if text not in [words["emergency"] for words in CATALOG.values()]:
        rows.append([dict(text=CATALOG[lang]["urgent"], callback_data="/emergency")])
    api(
        "sendMessage",
        dict(chat_id=uid, text=text, reply_markup=dict(inline_keyboard=rows)),
    )
    if voice:
        try:
            script = script or text
            cache = None
            if os.getenv("BUCKET"):
                token_hash = hashlib.sha256(secret("bot").encode()).hexdigest()[:24]
                cache = dict(
                    Bucket=os.environ["BUCKET"],
                    Key="telegram/"
                    + token_hash
                    + "/"
                    + audio_key(script, lang)
                    + ".id",
                )
                s3 = boto3.client("s3")
                try:
                    file_id = s3.get_object(**cache)["Body"].read().decode()
                except s3.exceptions.NoSuchKey:
                    file_id = None
                if file_id:
                    try:
                        api("sendAudio", {"chat_id": uid, "audio": file_id})
                        return "reused"
                    except InvalidAudioId:
                        pass
            header = f'--SafeNightBoundary\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{uid}\r\n--SafeNightBoundary\r\nContent-Disposition: form-data; name="audio"; filename="check.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'
            file_id = api(
                "sendAudio",
                header.encode()
                + audio(script, lang)
                + b"\r\n--SafeNightBoundary--\r\n",
            )
            if cache:
                try:
                    s3.put_object(**cache, Body=file_id.encode())
                except Exception:
                    print("Audio ID cache unavailable")
            return "uploaded"
        except Exception:
            print("Audio unavailable")
            return "fallback"
