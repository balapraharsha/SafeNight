# SECURITY

An untrusted webhook must pass the shared header, body checks, private sender match and approved identity lookup. Inline actions require current role and version. The emergency message precedes state mutation and audio, following authentication. SSM reads are limited to two paths. Polly synthesis uses a wildcard because the operation has no individual voice ARN. SAM generates execution and logging roles. Review generated policies and the operator role before deployment.

Telegram and AWS process identifiers. Use synthetic sites, avoid names and redact chat IDs, account IDs and webhook secrets in recordings. A stolen bot or webhook secret requires rotation and relinking. Telegram outages or account compromise can prevent help. The regex scanner is limited to common key formats.

Language callbacks are bound to the current registered participant and latest menu. Once consumed, their revision becomes invalid. A language preference never confers ownership. File IDs are stored in the private bucket under a bot-specific key. Do not publish them, participant IDs or unredacted execution payloads. The /language picker displays both language names. All other user-facing copy comes from static catalogs. No content is sent to an external translation service.

## Final release review · 18 December 2026

[Live health sample](HEALTH.json) · Anonymous listing and a HEAD request for the known English welcome MP3 both returned 403. The processed template declared BlockPublicAcls, IgnorePublicAcls, BlockPublicPolicy and RestrictPublicBuckets. Direct GetPublicAccessBlock, GetBucketPolicyStatus and GetRole checks were denied. The processed template references the intended permissions boundary on three roles. Request an administrator review of actual policy documents, role trust, effective grants, drift and CloudWatch redaction. Do not expand the deployment identity solely for audit convenience.

| Principal or resource | Positive controls | Remaining exposure or action |
|---|---|---|
| Deployment identity | Non-root profile, region and account checks. Project-specific change sets and service-limited PassRole. | Some API Gateway resource paths span multiple APIs via CloudFormation. Narrow them to this API where feasible. Remove unused packaging permissions after review. Protect role name prefixes from reuse. |
| Runtime roles | Lambda data and secret permissions are resource-scoped. Schedule and workflow roles invoke Bot. | Shared boundary permits the union of runtime operations. Verify actual inline grants and trust. Deployers able to replace Lambda code remain trusted. |
| Operator | Setup and cleanup separated into an optional policy. | Parameter reads can expose the bot token. Enrollment and cleanup are powerful. Detach these grants outside controlled work. |
| HTTP and Telegram | Shared-secret comparison, private sender match, membership, activation and version checks. | No group support. A compromised bot or secret requires rotation. The same emergency text may arrive twice after retries. |
| Persistence | Revision checks, job leases and current recipient checks. | Data read and external delivery are separate. An in-flight send can still race a later change. There is no guaranteed last-mile delivery. |

The scanner enumerates all local Git objects through cat-file, including unreachable objects, plus tracked and non-ignored working files. It checks recognizable key and token patterns, structured IDs, enrollment strings, local paths and account ARNs. It also counts email-bearing commit headers without printing addresses. An actual non-noreply commit email exists. Confirm permission to expose that address before any public push. No history was rewritten. This scan does not parse arbitrary secrets, inspect ignored files, perform OCR or prove absence of leaks.

The included unmodified worker-check screenshot was visually reviewed for names, handles, codes and endpoints. It has no PNG text chunks. The welcome screenshot contains enrollment text and is excluded. Keep both the deployment account and test site private. Obtain permission before any public use of an image.

The additional worker confirmation screenshot shows the 22:19 Hindi prompt from the staged blanket case. The image was checked for visible identifiers and PNG text or EXIF metadata. Obtain consent before public release.
