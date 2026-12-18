import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from functools import lru_cache

import boto3

WELCOME = "सेफनाइट में आपका स्वागत है। रात की जाँच के लिए चेक दबाएँ।"
EMERGENCY = "खुद को खतरे में डाले बिना सभी को तुरंत खुली हवा में ले जाएँ। अभी 112 पर कॉल करें और तुरंत चिकित्सा सहायता लें। कमरे में वापस न जाएँ। इस बॉट ने कॉल नहीं किया है।"


@lru_cache
def secret(name):
    return boto3.client("ssm").get_parameter(
        Name="/safenight/" + name, WithDecryption=True
    )["Parameter"]["Value"]


def audio(script):
    s3 = boto3.client("s3")
    args = dict(
        Bucket=os.environ["BUCKET"],
        Key=hashlib.sha256(script.encode()).hexdigest() + ".mp3",
    )
    try:
        return s3.get_object(**args)["Body"].read()
    except s3.exceptions.NoSuchKey:
        data = (
            boto3.client("polly")
            .synthesize_speech(
                Text=script,
                VoiceId="Aditi",
                LanguageCode="hi-IN",
                Engine="standard",
                OutputFormat="mp3",
            )["AudioStream"]
            .read()
        )
        s3.put_object(**args, Body=data, ContentType="audio/mpeg")
        return data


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
                if json.load(r).get("ok") is True:
                    return True
                raise RuntimeError("Telegram rejected delivery")
        except urllib.error.HTTPError as e:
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


def send(uid, text, buttons=(), voice=False):
    rows = [[dict(text=t, callback_data=d)] for t, d in buttons]
    if text != EMERGENCY:
        rows.append([dict(text="आपातकाल • Emergency", callback_data="/emergency")])
    api(
        "sendMessage",
        dict(chat_id=uid, text=text, reply_markup=dict(inline_keyboard=rows)),
    )
    if voice:
        try:
            header = f'--SafeNightBoundary\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{uid}\r\n--SafeNightBoundary\r\nContent-Disposition: form-data; name="audio"; filename="check.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'
            api(
                "sendAudio",
                header.encode() + audio(text) + b"\r\n--SafeNightBoundary--\r\n",
            )
        except Exception:
            print("Audio unavailable")
