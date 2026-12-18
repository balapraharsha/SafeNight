# Controlled deployment
Use a dedicated non-root role in the intended Mumbai account. Use the dedicated safenight profile and set AWS_PROFILE to safenight and SAFENIGHT_ACCOUNT to the independently verified 12-digit ID. Confirm the region and STS identity. Avoid root keys, command-line tokens and shared bots. Never enter credentials into chat. If using IAM Identity Center, configure the profile with aws configure sso and sign in first.

Use the README environment and the [bounded IAM policies](iam/README.md). The deployed package embeds the Python handler in the template. No packaging bucket is needed. The HTTP API uses an explicit integration and route because the deployer can create an API but cannot import an OpenAPI body. Review template.yaml and the cost plan. The deployer needs CloudFormation, scoped IAM role creation and passing, and management permissions for the resources in the template. Confirm /safenight/bot and /safenight/hook are unused. Use a new stack name only after adapting the admin tool.

```powershell
$env:AWS_PROFILE='safenight'
$env:AWS_DEFAULT_REGION='ap-south-1'
$env:SAFENIGHT_ACCOUNT=Read-Host 'Expected account ID'
$who=aws sts get-caller-identity --profile safenight --output json | ConvertFrom-Json
if ($who.Account -ne $env:SAFENIGHT_ACCOUNT -or $who.Arn -like '*:root') {throw 'Identity mismatch or root'}
aws polly describe-voices --profile safenight --region ap-south-1 --language-code hi-IN --include-additional-language-codes
python scripts/admin.py secrets
python scripts/preflight.py
if ($LASTEXITCODE -ne 0) {throw 'Preflight blocked'}
sam validate --lint --profile safenight --region ap-south-1
if ($LASTEXITCODE -ne 0) {throw 'Invalid template'}
$env:SAFENIGHT_ACCOUNT | python scripts/render_iam.py
if ($LASTEXITCODE -ne 0) {throw 'Render failed'}
python scripts/package_inline.py
if ($LASTEXITCODE -ne 0) {throw 'Packaging failed'}
aws cloudformation deploy --profile safenight --region ap-south-1 --template-file inline.local.json --stack-name safenight-demo --capabilities CAPABILITY_IAM --tags Project=SafeNight Environment=Demo
if ($LASTEXITCODE -ne 0) {throw 'Deployment failed'}
python scripts/admin.py register
python scripts/admin.py hook
```

For the existing deployed bot, skip provisioning, secret creation and webhook setup. The current worker-only test record has unassigned supervisor slots and no scheduled months. Do not use it for actual assistance. Registration is conditional and cannot overwrite an existing identity. Use a separate approved trio or migrate the test record through a reviewed transaction before staging the handoff.

Enter the dedicated token privately at the hidden prompt. The script creates both Standard SecureStrings without overwriting. Register distinct approved numeric IDs in worker, primary, backup order. Keep the synthetic site key. All three must initiate /start before the scenario. Verify text and MP3 playback first. Review failed ledger entries before using `python scripts/admin.py reconcile`. Use a fresh Lambda environment after secret rotation.

Scheduler defaults to 21:00 India time, November through February. Edit ScheduleExpression before deployment for other times. Pilot mode sets 900 and 3600 seconds for response and follow-up. Demo sets 15 and 45. Optional integer site attributes delay and follow override seconds. Keep them positive and under 43200. Only after explicit approval use `python scripts/admin.py enable`. Use `disable` to pause.

## Removal
Run `python scripts/admin.py cleanup` only for the tagged demo. It disables the schedule, inventories resources and active runs, prompts for stopping, unlinking, deletion and secret removal separately. Verify the bucket and tag before confirmation. Review retained logs, SSM parameters and SAM-managed deployment artifacts separately. Never empty a shared SAM bucket. Cleanup has not been live-tested.

## Permission boundaries derived from template.yaml
These scopes reflect successful provisioning and selected read checks. Direct inspection of effective IAM was denied. The original stage creation needed apigateway:TagResource on the project API stage collection and default stage.

|Principal|Allowed work and boundary|
|---|---|
|SAM operator|Create, describe, execute and delete change sets, describe stack events and resources for safenight-demo in ap-south-1. Inline packaging requires no artifact bucket. The supplied CalledVia conditions expect CloudFormation forwarding direct caller permissions. Do not attach a separate provisioning role without revisiting those conditions.|
|Provisioning authority|Manage only the stack resources and tags. Create, inspect, update and remove the Data table, Audio bucket and public access block, HTTP API routes/stage/integration, Bot Lambda and invoke permission, Logs group and retention, Flow Standard definition, Night schedule and generated roles. Restrict IAM role policies and PassRole to project roles with service conditions for Lambda, Scheduler and States. Use permission boundaries on generated roles where required. Review generated names and any create operations without resource-level support in the change set.|
|Bot runtime|GetItem, PutItem, UpdateItem and Scan on Data. ListBucket on Audio and GetObject/PutObject on its keys. StartExecution on the named flow. GetParameter on the two exact paths. Polly SynthesizeSpeech has no resource ARN. Review SAM-generated CloudWatch write permissions.|
|Scheduler and States|Invoke only Bot. No table, S3 or bot-token access.|
|Setup operator|Read stack metadata, describe voices, create and read only the two Standard SecureStrings with necessary managed-key access, and conditionally put registration items in Data. Separate cleanup privileges for stopping demo runs, schedule updates, stack deletion, bucket emptying and optional parameter removal.|

## Live evidence gate
Record stack events and every logical resource after CREATE_COMPLETE. Check role policies and trust, table billing, API route and throttles, Lambda runtime, architecture and timeout, log retention, all four bucket controls, disabled schedule timezone, Standard type and SecureString metadata. Test a rejected header with no side effects. Verify the actual Telegram webhook and obtain each participant's /start before the staged flow. Record redacted timestamps, execution outcomes and the matching final audit. Do not infer worker receipt from a successful execution.
