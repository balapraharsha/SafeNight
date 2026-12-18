"""Package the bounded SAM template inline without an artifact bucket."""

import ast
import json
from pathlib import Path
from samtranslator.yaml_helper import yaml_parse

root = Path(__file__).resolve().parents[1]
template = yaml_parse((root / "safenight.local.yaml").read_text("utf8"))
props = template["Resources"]["Bot"]["Properties"]
if props.pop("CodeUri") != "src/" or "PermissionsBoundary" not in props:
    raise ValueError("Render the bounded SAM template first")
# Combine the four modules in dependency order, preserving the bot namespace.
parts = ["import sys\nbot = sys.modules[__name__]"]
for name in ("bot", "domain", "store", "app"):
    tree = ast.parse((root / "src" / (name + ".py")).read_text("utf8"))
    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "CATALOG"
        ):
            catalogs = {
                lang: json.loads((root / "src" / (lang + ".json")).read_text("utf8"))
                for lang in ("en-IN", "hi-IN")
            }
            parts.append("CATALOG=" + repr(catalogs))
            continue
        if isinstance(node, ast.ImportFrom) and node.module in ("domain", "store"):
            continue
        if isinstance(node, ast.Import) and node.names[0].name == "bot":
            continue
        parts.append(ast.unparse(node))
code = "\n".join(parts)
# Keep CloudFormation's processed representation ASCII-safe as well as JSON.
escaped = code.encode("ascii", "backslashreplace").decode("ascii")
if ast.dump(ast.parse(escaped)) != ast.dump(ast.parse(code)):
    raise ValueError("Unicode escape conversion changed handler semantics")
code = escaped
compile(code, "index.py", "exec")
props.update(Handler="index.handler", InlineCode=code)
payload = json.dumps(template, ensure_ascii=True).encode()
if len(payload) > 51200:
    raise ValueError("CloudFormation request too large")
(root / "inline.local.json").write_bytes(payload)
print("Inline SAM bytes", len(payload))
