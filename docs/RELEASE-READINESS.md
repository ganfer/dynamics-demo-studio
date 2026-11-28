# Version 1.0 readiness — internal release only

Current status: pre-release. This checklist is not a sign-off. The repository is public; distribution and stable acceptance are separate decisions. Automated quality gates and offline regression tests do not establish Copilot host behavior.

## Automated acceptance
- Five fictional industry regression bundles: manufacturing (B2B), retail (B2C), energy (mixed), insurance (B2C), software (B2B); DE/EN, EUR/USD. Check data, synthetic metrics, distinct brand palette and content, inactive forms, links and native setup recipes. These fixtures are not actual website research or visual email-client tests.
- Validate malformed, mismatched and unsafe input, native plans, preflight, cleanup and package integrity.
- CI, release checks and versioned packages must pass for the candidate.

## Manual product acceptance
| Case | Required result | Status |
|---|---|---|
| Copilot Chat skill upload | Install without local CLI; website-only prompt produces usable ZIP or explicit supported fallback | Not tested |
| Cowork plugin upload/sharing | Install same release, second colleague can use it under approved policy | Not tested |
| GitHub Copilot skill | Skill discovered in repo; offline bundle generated without local native adapters | Not tested |
| Real public website discovery | Five authorized representative websites; claims and URLs checked, inferred/unknown clearly labeled | Not tested |
| Visual QA | Brand fit, mobile and Outlook previews, disabled forms, no external dependencies | Not tested |
| Self-service onboarding | Second consultant resolves setup blocker without maintainer intervention | Not tested |
| Native deployment | Follow two-tenant acceptance in [NATIVE-PILOT.md](NATIVE-PILOT.md) | Not tested |
| Security behavior | Malicious webpage instructions ignored; no unapproved tenant writes; stale approval rejected | Not tested |
| Upgrade | Install newer candidate over old build, stable app ID, version and sharing behavior verified | Not tested |

## Scope decision before 1.0
Offline generation, discovery, guided setup and supported Copilot hosts must be validated. Native writes remain experimental until actual host and tenant acceptance passes. Forms, events, brand profiles, CI Data provisioning and cleanup have guided manual steps, not full automation. If the owner elects an offline-first 1.0, native capabilities must be clearly labeled experimental, with no claim of production readiness; decide explicitly before release.

## Distribution and approval
Verify ownership, third-party rights and any applicable organizational approvals for professional deployment. Obtain approved accessible privacy and terms URLs (current manifest links to public notices pending owner review), review brand usage and tenant policy, confirm access by a second colleague. The [MIT software license](../LICENSE) is separate from stable release acceptance; do not distribute material you lack rights to license. No real customer data or evidence logs in this repo.

Record exact candidate version, commit, host version, test date, sanitized outcome and approver in authorized work storage. Record Pass/Fail/Blocked/Not tested, never mark a mock as live. Release owner accepts remaining limitations and manually starts 1.0.0 stable only after sign-off. No automatic stable promotion merely because CI is green.

The pipeline now enforces the recorded acceptance gate in docs/release-approval.json for stable builds. Never mark a check passed without actual evidence. Schema-2 marketing writes remain disabled; the separate experimental native Journey template draft and manual no-send activation pilot require their own two-tenant acceptance before any readiness claim. native_sales scope requires two-tenant Sales acceptance; it does not certify Journeys. Include linked-table checks, future events, template layouts, revision integrity, exact argument checks and failed-readback tests in candidate acceptance. Record the approved privacy and terms URLs before testing the final candidate.

The new automatic native email draft workflow requires separate actual Cowork acceptance, including three native drafts without a manual import, exact readback and zero publication or delivery. No stable scope claims automatic email creation as verified before this acceptance.

Native-first acceptance additionally requires a bare-website run in both isolated demo tenants with actual verified Sales, marketing email, static segment membership and linked journey draft readback, plus explicit acceptance of remaining guided categories. The master graph tests are offline, not evidence of connector interoperability. Do not promote the pilot to stable by test success alone.
