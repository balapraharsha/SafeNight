# Controlled deployment
Use a dedicated non-root role in the intended Mumbai account. Set AWS_PROFILE to its local name and SAFENIGHT_ACCOUNT to the independently verified 12-digit ID. Confirm the region and STS identity. Avoid root keys, command-line tokens and shared bots. Never enter credentials into chat. If using IAM Identity Center, configure the profile with aws configure sso and sign in first.

Use the README environment. Review template.yaml and the cost plan. The deployer needs CloudFormation, packaging S3, scoped IAM role creation and passing, and management permissions for the resources in the template. Confirm /safenight/bot and /safenight/hook are unused. Use a new stack name only after adapting the admin tool.

```powershell
$env:AWS_PROFILE='safenight'
$env:AWS_DEFAULT_REGION='ap-south-1'
$env:SAFENIGHT_ACCOUNT=Read-Host 'Expected account ID'
$who=aws sts get-caller-identity --output json | ConvertFrom-Json
if ($who.Account -ne $env:SAFENIGHT_ACCOUNT -or $who.Arn -like '*:root') {throw 'Identity mismatch or root'}
aws polly describe-voices --language-code hi-IN --include-additional-language-codes
python scripts/admin.py secrets
sam validate --lint
sam deploy --stack-name safenight-demo --resolve-s3 --capabilities CAPABILITY_IAM --tags Project=SafeNight Environment=Demo --confirm-changeset
python scripts/admin.py register
python scripts/admin.py hook
```

Enter the dedicated token privately at the hidden prompt. The script creates both Standard SecureStrings without overwriting. Register distinct approved numeric IDs in worker, primary, backup order. Keep the synthetic site key. All three must initiate /start before the scenario. Verify text and MP3 playback first. Review failed ledger entries before using `python scripts/admin.py reconcile`. Use a fresh Lambda environment after secret rotation.

Scheduler defaults to 21:00 India time, November through February. Edit ScheduleExpression before deployment for other times. Pilot mode sets 900 and 3600 seconds for response and follow-up. Demo sets 15 and 45. Optional integer site attributes delay and follow override seconds. Keep them positive and under 43200. Only after explicit approval use `python scripts/admin.py enable`. Use `disable` to pause.

## Removal
Run `python scripts/admin.py cleanup` only for the tagged demo. It disables the schedule, inventories resources and active runs, prompts for stopping, unlinking, deletion and secret removal separately. Verify the bucket and tag before confirmation. Review retained logs, SSM parameters and SAM-managed deployment artifacts separately. Never empty a shared SAM bucket. Cleanup has not been live-tested.
