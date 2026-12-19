# Contributions and dependencies

**Team Axiom** · Bala Praharsha Mannepalli · Rakesh sankar Pydi · Yasasswini Idimukkala

Bala Praharsha Mannepalli directed problem selection, product constraints, cloud choices, escalation rules, budget and evaluation criteria. He configured the non-root profile and bot, participated in Telegram testing and supplied the original screen captures. The roster records team membership. Individual engineering roles for other members have not been documented.

OpenAI Codex generated and edited the application, IAM templates, tests, deployment helpers and documentation, performed authorized AWS operations and reviewed results. See [AI disclosure](AI_DISCLOSURE.md). Confirm accuracy with the author before submitting.

## Dependency inventory
The project uses Python and its standard library with [Boto3](https://github.com/boto/boto3) and botocore for AWS. It uses the [SAM CLI](https://github.com/aws/aws-sam-cli) and its translator for packaging, [pytest](https://github.com/pytest-dev/pytest) and [Moto](https://github.com/getmoto/moto) for local checks, [Ruff](https://github.com/astral-sh/ruff) for linting and formatting and [uv](https://github.com/astral-sh/uv) for environment setup. Telegram is accessed through its Bot API. Third-party packages are not vendored. Direct development versions are pinned. Transitive packages and Lambda's runtime-provided SDK can change.

No project license was supplied. Preserve third-party notices, review license compatibility and screenshot permissions before public release. Selecting a redistribution license requires the author's decision.
