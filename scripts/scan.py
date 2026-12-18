import subprocess
import re
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args])


pattern = re.compile(
    rb"(?:AKIA|ASIA)[A-Z0-9]{16}|[0-9]{7,12}:[a-zA-Z0-9_-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?i:aws_secret_access_key)\s*=\s*[a-zA-Z0-9/+]{35,}"
)
for commit in git("rev-list", "--all").splitlines():
    if pattern.search(git("show", "--format=", commit.decode())):
        raise SystemExit("Inspect history")
for path in (
    git("ls-files", "--cached", "--others", "--exclude-standard").decode().splitlines()
):
    if pattern.search(Path(path).read_bytes()):
        raise SystemExit("Inspect " + path)
print("No matching credential patterns")
