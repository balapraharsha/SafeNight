"""Render account-specific IAM files and a bounded SAM copy offline."""

import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
account = input("Full 12-digit target account ending 2674: ").strip()
if not re.fullmatch(r"[0-9]{8}2674", account) or account == "000000002674":
    raise SystemExit("Expected the actual account number ending in 2674.")
out = root / ".aws-sam" / "iam"
out.mkdir(parents=True, exist_ok=True)
for name in (
    "SafeNightRuntimeBoundary",
    "SafeNightRoles",
    "SafeNightStack",
    "SafeNightOperations",
):
    body = (root / "docs" / "iam" / (name + ".json")).read_text("ascii")
    data = json.loads(body.replace("000000002674", account))
    if len(json.dumps(data, separators=(",", ":"))) > 6144:
        raise SystemExit("Policy exceeds managed policy limit")
    (out / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n", "ascii")

sam = (root / "template.yaml").read_text("utf8")
boundary = (
    f"PermissionsBoundary: arn:aws:iam::{account}:policy/SafeNightRuntimeBoundary"
)
for key, addition in [
    ("      Runtime: python3.12", "      " + boundary),
    ("      Name: !Sub '${AWS::StackName}-flow'", "      " + boundary),
    (
        "            ScheduleExpressionTimezone: Asia/Kolkata",
        "            Name: safenight-demo-night\n            " + boundary,
    ),
    (
        "      PublicAccessBlockConfiguration:",
        f"      BucketName: safenight-demo-audio-{account}-ap-south-1",
    ),
]:
    if sam.count(key) != 1:
        raise SystemExit("Unexpected SAM structure. Review template changes.")
    sam = sam.replace(key, addition + "\n" + key)
(root / "safenight.local.yaml").write_text(sam, "utf8")
print(
    "Local JSON in .aws-sam/iam and bounded template in safenight.local.yaml. No AWS calls."
)
