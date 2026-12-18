"""Read-only deployment checks. Never use ambient default credentials."""

import os
import re

import boto3
from botocore.exceptions import BotoCoreError, ClientError

REGION = "ap-south-1"


def check(session, expected):
    if session.region_name != REGION:
        raise SystemExit("Set the safenight region to ap-south-1")
    who = session.client("sts").get_caller_identity()
    if who["Arn"].endswith(":root"):
        raise SystemExit("Root credentials prohibited")
    if not re.fullmatch(r"[0-9]{12}", expected) or who["Account"] != expected:
        raise SystemExit("Expected account missing or mismatched")
    voices = session.client("polly").describe_voices(
        LanguageCode="hi-IN", IncludeAdditionalLanguageCodes=True, Engine="standard"
    )
    if not any(x["Id"] == "Aditi" for x in voices["Voices"]):
        raise SystemExit("Aditi unavailable")
    print("Verified account, non-root identity, region and Hindi voice")
    ssm = session.client("ssm")
    for name in ["/safenight/bot", "/safenight/hook"]:
        param = ssm.get_parameter(Name=name, WithDecryption=False)["Parameter"]
        if param["Type"] != "SecureString":
            raise SystemExit("SecureString required")
    print("SecureString metadata verified. Check deployment permissions separately.")


if __name__ == "__main__":
    try:
        check(
            boto3.Session(profile_name="safenight"), os.getenv("SAFENIGHT_ACCOUNT", "")
        )
    except (BotoCoreError, ClientError) as exc:
        raise SystemExit("Preflight blocked: " + type(exc).__name__) from None
