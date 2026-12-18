"""Local pattern audit. Never print a matching line or private address."""

import re
import subprocess
from collections import Counter
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args])


patterns = {
    "AWS key": rb"(?:AKIA|ASIA)[A-Z0-9]{16}|(?i:aws_secret_access_key)\s*=\s*[a-zA-Z0-9/+]{35,}",
    "Telegram token": rb"[0-9]{7,12}:[a-zA-Z0-9_-]{30,}",
    "private key": rb"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "participant": rb"user#[0-9]{6,}|(?i:chat_id|telegram_id)[\"']?\s*[:=]\s*[\"']?[0-9]{6,}",
    "enrollment": rb"demo[0-9]{25,}|[?&]start=[a-zA-Z0-9_-]{20,}",
    "service token": rb"gh[pours]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{45,}|xox[baprs]-[a-zA-Z0-9-]{20,}",
    "assigned secret": rb"""(?i:password|api_key|secret_token|bot_token|tasktoken)["']?\s*[:=]\s*["'][a-zA-Z0-9/=_+.-]{20,}""",
    "local path": rb"(?i:[a-z]:[\\/]users[\\/][a-z0-9_.-]+[\\/])",
    "account ARN": rb"arn:aws:[a-z0-9-]+:[a-z0-9-]*:(?!000000002674|000000000000)[0-9]{12}:",
}
rules = {k: re.compile(v) for k, v in patterns.items()}
counts = Counter()
findings = []


def inspect(data, where):
    for name, rule in rules.items():
        if rule.search(data):
            findings.append((name, where))


# Read every local object, including packed, merged and unreachable objects.
with subprocess.Popen(
    ["git", "cat-file", "--batch-all-objects", "--batch"], stdout=subprocess.PIPE
) as proc:
    for header in iter(proc.stdout.readline, b""):
        oid, kind, size = header.split()
        data = proc.stdout.read(int(size))
        if proc.stdout.read(1) != b"\n":
            raise RuntimeError("Incomplete object")
        counts[kind.decode()] += 1
        inspect(data, oid[:10].decode())
        if kind == b"commit" and re.search(
            rb"(?m)^(?:author|committer) .*<[^>]+@(?!(?:users\.)?noreply\.github\.com>)[^>]+>",
            data,
        ):
            counts["commits with non-noreply email"] += 1
        if kind == b"blob" and re.search(rb"[\w.+-]+@[\w-]+\.[a-z]{2,}", data):
            counts["blobs with email-like text"] += 1
    if proc.wait():
        raise SystemExit("Git object scan failed")
for raw in git("ls-files", "--cached", "--others", "--exclude-standard", "-z").split(
    b"\0"
):
    if raw:
        path = Path(raw.decode())
        if path.is_file():
            counts["working files"] += 1
            inspect(path.read_bytes(), str(path))
print(dict(counts))
if findings:
    print(findings)
    raise SystemExit("Review possible sensitive content")
print(
    "No matching sensitive-content patterns. Review commit identities before sharing."
)
