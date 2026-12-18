# Mumbai demo budget · 18 December 2026
Planning estimates in USD, no credits or free tier. One stack, three approved chats, one day, ten rehearsals, fewer than 500 invocations and 1,000 transitions, under 10 MB logs, under 2,500 synthesized characters, cached MP3s, no paid Telegram features. Tax and unrelated account usage excluded.

|Component|Allowance|
|---|---:|
|Packaging, storage and deployment|0.10|
|Standard orchestration including retries|0.05|
|Polly Standard|0.01|
|API, compute, table, logs, key calls and transfer|0.09|
|Total|0.25|

AWS Price List API AmazonStates SKU Q52QCQF6YBG4687U quoted $0.0000285 per Mumbai transition. Six transitions per completed two-wait timer yield $0.000171 per worker-night in orchestration. Two additional timers for escalation and confirmation add $0.000342. Acknowledgement adds four transitions. Polly Standard lists $4 per million characters.

Illustrative small-record model allows $0.001 extra per check and $0.002 extra per assistance case for compute, storage operations, delivery and logging. At 10% assistance, one night costs 10 × $0.0014052 ≈ $0.014, 100 ≈ $0.14 and 1,000 ≈ $1.41 plus fixed costs. Those are sensitivity estimates, outside tested scale. Rewriting a growing record increases costs. Repeated nights can exceed $2. Disabled idle storage under 20 MB is estimated under $0.01 per month without traffic. A public endpoint can still incur charges. Review a $1 AWS Budgets alert, which may lag and cannot cap spending.

Consulted 18 December 2026 · [States](https://aws.amazon.com/step-functions/pricing/) · [Polly](https://aws.amazon.com/polly/pricing/) · [HTTP](https://aws.amazon.com/api-gateway/pricing/) · [Lambda](https://aws.amazon.com/lambda/pricing/) · [DynamoDB](https://aws.amazon.com/dynamodb/pricing/on-demand/) · [S3](https://aws.amazon.com/s3/pricing/) · [CloudWatch](https://aws.amazon.com/cloudwatch/pricing/) · [Scheduler](https://aws.amazon.com/eventbridge/pricing/) · [SSM](https://aws.amazon.com/systems-manager/pricing/) · [KMS](https://aws.amazon.com/kms/pricing/). Allowances are rounded estimates, not itemized regional quotes. [Cleanup](DEPLOYMENT.md).

## Audit update
Rechecked public AWS pricing on 18 December 2026. At the previously retrieved Mumbai rate, 1,000 transitions cost $0.0285. At $4 per million Polly Standard characters, 2,500 characters cost $0.0100. The combined $0.0385 fits the $0.06 orchestration and speech allocation. The remaining $0.19 allowance covers the other components under the small-demo assumptions above. The $0.25 planning total leaves $1.75 against the $2 ceiling. No free tier assumed. Regional rates for every line could not be independently refreshed. No actual billing report was obtained. The non-root profile executed a completed deployment and two short timer tests. The inline deployment avoided a packaging bucket. The disabled schedule limits recurring work. Data, audio and log storage still incur potential charges until cleanup.

## Two-language allowance
The two greetings and three questions per language total 310 Hindi and 332 English Unicode characters. At the documented Polly Standard rate, one synthesis of all ten scripts is approximately $0.00257 before any credits. This fits inside the original $0.01 voice allowance. The existing S3 bucket stores cached MP3s and Telegram file IDs. Small extra S3 requests and preference writes use the existing requests allowance. No new service or recurring job was added. The $0.25 estimate remains a plan against the $2 ceiling. Actual charges were not measured.

## Release audit
The Project=SafeNight filtered [Cost Explorer](https://aws.amazon.com/aws-cost-management/aws-cost-explorer/pricing/) request returned AccessDeniedException. No usage total was retrieved. The published primary-view price is $0.01 per request. Reserving a cent for the attempted query still leaves the planning total well below $2. The estimate is not a statement of available credits. A privileged reviewer should check the Mumbai service breakdown and cost allocation tag activation, then reconcile any untagged resources. Keep scheduling disabled and review idle storage after judging.

[100, 1,000 and 10,000 worker scenarios](SCALING.md) model projected use. No load test or extra provisioning was performed.
