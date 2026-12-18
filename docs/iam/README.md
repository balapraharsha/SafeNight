# SafeNight deployment permissions • Mumbai

This kit targets the safenight-deployer IAM user, stack safenight-demo and ap-south-1. It makes no AWS calls. The four source JSON documents use **000000002674 as a placeholder**. The suffix alone cannot identify the account. Use the rendered copies only.

## Prepare offline

From the SafeNight directory run the following in PowerShell.

```powershell
.tools\Scripts\python.exe scripts\render_iam.py
```

Enter the 12-digit account ID shown in the account menu of the intended AWS Console session. The renderer checks the suffix and writes four JSON documents in .aws-sam/iam plus safenight.local.yaml in the project root. Both locations are Git-ignored. Keep these copies private. Regenerate after template changes. The renderer never reads credentials. SAM builds can replace .aws-sam contents.

## Console instructions for the administrator

1. Sign in with a non-root administrator authorized to manage customer policies and the specified user. Confirm the entire account ID and the user ARN under IAM → Users → safenight-deployer. Stop if the identity belongs to another account. If this is an ordinary IAM role, use IAM → Roles instead. Manage IAM Identity Center users through permission sets.
2. Before granting access, inspect the user's existing policies, groups and boundary. These allows do not subtract other permissions. Reserve the stack name and role prefixes below. Check for conflicting resources, especially an existing stack with a CloudFormation service role.
3. Open [IAM → Policies](https://console.aws.amazon.com/iam/home#/policies) → Create policy → JSON. Replace the editor contents with the rendered SafeNightRuntimeBoundary.json. Review the validation panel. Resolve errors before proceeding. Choose Next, enter SafeNightRuntimeBoundary as the policy name, leave the default path / and choose Create policy. Do **not** attach this policy to the deployer. It limits the three generated service roles.
4. Repeat for SafeNightStack.json and SafeNightRoles.json using the file names without .json. Create SafeNightOperations only for a person authorized to handle bot secrets, enrollment, reconciliation and cleanup.
5. Open IAM → Users → safenight-deployer → Permissions → Add permissions → Add permissions. Select Attach policies directly. Filter by Customer managed, select SafeNightStack and SafeNightRoles, choose Next, verify the account, user and policy names and choose Add permissions. For an IAM role use Permissions → Add permissions → Attach policies, select the two and choose Add permissions.
6. Only if this identity must run the full setup and administration scripts, repeat step 5 for SafeNightOperations. It allows reading the two bot secrets, erasing them, writing enrollment data, stopping executions and removing cached audio. Detach it when finished. The stack policy alone includes destructive stack lifecycle permissions and schedule updates. A deployer able to replace Lambda code must be trusted with runtime data even without direct secret access.
7. Confirm the Permissions tab shows only the intended policies and no new boundary on the deployer. Review IAM Access Analyzer findings. Verify the account, role trust and boundary at change-set review before any separately authorized deployment.

## Required deployment differences

The existing SAM source omits permissions boundaries. This policy deliberately refuses unbounded role creation. Use the generated safenight.local.yaml for a fresh stack. It adds the boundary to Bot, Bot.Night and Flow, gives the schedule the name safenight-demo-night and sets the private audio bucket name. Do not apply this variant over a live stack without reviewing replacement effects.

The [inline packaging runbook](../DEPLOYMENT.md) avoids any artifact bucket. Only if switching to S3 packaging, replace --resolve-s3 in the original runbook with --s3-bucket safenight-demo-artifacts-ACCOUNTID-ap-south-1 --s3-prefix safenight-demo and include --template-file safenight.local.yaml. Replace ACCOUNTID with the full numeric ID. Use an existing private packaging bucket in the same account and region, with S3-managed encryption. Its creation is intentionally outside these permissions. The separate audio bucket belongs to the stack. Keep the safenight profile, Mumbai region, CAPABILITY_IAM, stack name and project/environment tags. Do not pass a CloudFormation service role. The CalledVia conditions require CloudFormation forwarding the caller's permissions. A service role or a path without this context can fail closed. No policy here creates users, credentials or managed policies.

## Scope and residual risks

- SafeNightStack covers the exact stack and SAM transform, named flow and schedule, Bot function, Data table, HTTP API, audio bucket and Lambda log group. CloudWatch metrics and alarms are absent from the template. Only CloudWatch Logs permissions are included. Packaging uses a separate object prefix. The bucket location and listing permissions operate on the bucket, so dedicate it to this project.
- SafeNightRoles allows creation and inline policy writes through CloudFormation only with the administrator-controlled SafeNightRuntimeBoundary. The generated role prefixes are safenight-demo-BotRole-, safenight-demo-BotNightRole- and safenight-demo-FlowRole-. PassRole is separately limited to Lambda, Scheduler and States respectively. The only attachable managed policy is AWSLambdaBasicExecutionRole on BotRole. No right to remove or replace the boundary or modify its versions is granted. Deletion and inspection use the reserved name prefixes. Prefixes cannot prove ownership. Never reuse them for unrelated roles. IAM is global.
- SafeNightRuntimeBoundary is a maximum across the three runtime roles. The generated SAM grants further restrict each role. It grants nothing on its own. Do not use the boundary as an ordinary runtime permissions policy.
- The only full-resource wildcards cover Polly DescribeVoices and SynthesizeSpeech, CloudFormation ValidateTemplate, States ValidateStateMachineDefinition and Logs DescribeLogGroups. These calls lack a single target resource. All are restricted by aws:RequestedRegion. GetCallerIdentity needs no explicit grant.
- API Gateway V2 ARNs omit the account and the API ID is generated. The bootstrap policy allows CloudFormation-mediated API and tag changes across matching Mumbai paths. This is the broadest exception. After creation, replace /apis/* with the exact API ARN and its child paths, scope the tags path to that API and remove API creation if no replacement is expected. Review changes before granting this in a shared account.
- The SSM scope is exactly /safenight/bot and /safenight/hook. The scripts use Standard SecureString with the AWS-managed SSM key. No arbitrary KMS grants are included. A customer-managed key would require a separate key-specific review. DynamoDB transaction enrollment uses PutItem on the project table.
- Local checks established valid JSON, the managed-policy size limit, template lint and the three boundary-bearing roles in the offline SAM transform. A later live deployment required an additional apigateway:TagResource grant on the generated API stages collection and default stage through CloudFormation. No grant, IAM simulation or teardown was performed by the renderer. IAM console validation and organizational controls can still affect deployment.

## AWS references

[Policy editor](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_create-console.html) · [Attachment](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_manage-attach-detach.html) · [Boundary evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html) · [IAM actions](https://docs.aws.amazon.com/service-authorization/latest/reference/list_awsidentityandaccessmanagementiam.html) · [CloudFormation](https://docs.aws.amazon.com/service-authorization/latest/reference/list_awscloudformation.html) · [API Gateway V2](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonapigatewaymanagementv2.html) · [CalledVia](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html#condition-keys-calledvia)
