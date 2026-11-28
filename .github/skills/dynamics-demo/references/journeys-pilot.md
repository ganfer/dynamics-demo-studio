# Native Journeys pilot — template drafts and guided no-send activation

This optional experimental path is separate from the existing Sales-only schema 2 and local adapters. It is not an automatic live integration. Start offline, generate and verify the campaign bundle; read environment.md and native-deployment.md. Use the official Microsoft Cowork plugins. The following steps require explicit user intent, independently verified same-tenant isolated Sandbox and delegated identity. Do not take a user assertion, label or guessed URL as proof. No real personal data or actual consent changes. If missing tools, evidence, permissions or code runtime, stop and use guided setup.

## 1. Prepare native assets

Use generated copy, HTML and configurations. For native email creation use [automatic native email drafts](native-emails.md) in the same task; use manual email setup only as a fallback. Guide the consultant through approved sender/compliance bindings and a dedicated demo segment. No automatic publish, segment creation, form/event publishing, raw marketing table writes or undocumented API calls by Demo Studio. Existing tenant brand profiles may be used only with approval. Use synthetic opted-out contacts for offline demos; for the activation pilot create a static segment with no members and no mechanism to add members. Do not read unrelated customer records or sent emails. The user creates and reviews a dedicated native journey template matching the selected blueprint, with only demo assets and no external actions. Never clone an existing operational journey. Verify the template GUID, contents, audience, exact references, schedule, no side effects, and scoped permission from trusted read-only evidence. For a full campaign with different stages repeat per asset; unsupported assets remain guided.

## 2. Experimental native journey draft

Microsoft documents the custom API msdynmkt_CreateJourneyFromTemplate with explicit Draft mode. Dataverse MCP documents invoke_api; actual host availability and argument schema must be discovered. Use only the official verified Dataverse tool on the same independently verified Sandbox; discover exact two keys for API name and parameter object. If the tool uses any other shape or the API cannot be verified, do not execute. No JSONPath modifications, merge entities, optional parameters, status changes or publish mode. The source must be one journey in a verified generated campaign bundle. Template must already match it; this does not translate our logical journey JSON into Microsoft's native representation.

Prepare request JSON with exactly these keys:
- target: independently verified target object as defined in native_plan.py (same verified Dataverse connection, environment/organization/tenant/identity, Sandbox).
- journey_id: logical ID in campaign/journeys.json.
- template_id: actual dedicated native template GUID.
- tool: exact discovered official invoke_api tool name.
- binding: api_key and parameters_key (actual discovered argument names).
- evidence: exactly DRAFT_CHECKS in scripts/journeys_pilot.py. Each value is an object with status "pass", source (bounded actual trusted evidence reference in approved work storage), observed_at (UTC ISO timestamp). Do not invent evidence. Unknown or older than 15 minutes blocks. The script checks shape/freshness, not evidence truth.

Use the host runtime:
```sh
python scripts/journeys_pilot.py draft --bundle BUNDLE --request request.json --out draft-plan.json
```
The helper constructs the exact arguments and batch-marked unique name. Show plan, target, actual template, references, source, parameters, omitted assets, possible side effects and digest to the consultant. Require separate explicit confirmation of this exact plan and digest. Immediately before mutation independently recheck target, identity, permissions, isolation, template and name; if any evidence/argument changes reseal and reapprove. Run:
```sh
python scripts/journeys_pilot.py verify-draft --bundle BUNDLE --request request.json --sealed draft-plan.json --approved-digest DIGEST
```
Only if verified, call the exact official tool with the plan arguments and confirm its host approval card. Reject changed parameters or cards containing publish/send or a different target. Do not use a generic marketing creation call. If no callable matching tool or approval card is available, hand off to the user in the native UI. No retry on unknown outcome; reconcile by read-only exact name and returned GUID. Microsoft API response can include a created ID even with validation errors. Read back exact GUID, actual Draft status, ETag, mapped content, audience and errors. Report created-but-unverified separately; stop if anything unexpected. Record actual receipts, evidence, times and digest outside the bundle in authorized work storage. No automatic deletion or update. The existing schema-2 Sales journal/rollback does not support this pilot; no reuse of Sales approvals.

## 3. Optional manual live review — no delivery

Only on an explicit new request, after successful native draft readback, independently check the same authorized isolated Sandbox. This pilot allows **one segment-based journey, empty static audience, zero eligible recipients, independently enforced outbound delivery block and no external actions**. A sandbox, fake emails, or opt-outs alone do not establish isolation. Do not change consent, sender verification or outbound policy to get a pass. Do not activate a trigger-based journey, dynamic segment, recurring entry, actual contact, SMS/push, external webhook, real mailbox or public form. If any prerequisite is not independently verified, leave drafts inactive. No automatic publish action is authorized.

Prepare the activation request with target, journey_id, native_journey_id, etag, segment_id, audience_count=0, eligible_count=0, native_status="Draft", start_at and end_at (explicit timezone, future within 24h), and exact LIVE_CHECKS evidence. Verify the record is newly created for this batch, matches the blueprint and only dedicated assets, native references, resolved email placeholders/compliance, no external effects, verified empty locked segment and no reentry or trigger. Use official read-only validation where exposed; do not guess validation result. The user must review the schedule and how to stop the journey. If email or segment publication is required, it must be handled by the authorized consultant through supported native UI, under the same no-delivery isolation checks and independent explicit approval; do not publish shared assets. Re-read the actual draft and audience after any such change.

```sh
python scripts/journeys_pilot.py activation --bundle BUNDLE --request live-request.json --out live-review.json
python scripts/journeys_pilot.py verify-activation --bundle BUNDLE --request live-request.json --sealed live-review.json --approved-digest DIGEST
```
Show this separate review and obtain explicit approval of digest. Before any human click, recheck all evidence, ETag, native status and schedule; changed evidence requires new approval. Explain the native Publish button in Journeys and ask the authorized user to perform the action themselves. The helper does not publish. Read back status (e.g. Publishing, Scheduled, Live, Stopped/Completed) only via approved read-only capability; distinguish pending from verified. If no readback, state unverified. Stop and notify the consultant if unexpected audience or status appears; guide the user to stop via native UI, not a tool-driven update. A live record with zero audience demonstrates lifecycle, not delivery or analytics. Actual test email delivery, trigger execution and automated publication remain out of scope until tested and separately approved. Never claim native execution without receipts.

## Official references
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/use-customer-insights-copilot-cowork-skills
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/ci-mcp-server
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/developer/create-journey-template-api
- https://learn.microsoft.com/en-gb/power-apps/maker/data-platform/data-platform-mcp
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/journey-start
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/journeys-overview

Microsoft documents broader outreach abilities; standalone CI MCP documents create_journey and validate_email, not an equivalent generic publish endpoint. No live host contract or tenant behavior has yet been validated for this implementation. This is an experimental, fail-closed plan and human handoff, not certified automation.

For the default integrated demo prefer the official outreach draft route in native-first.md, using newly created verified segment and email IDs, without requiring a template. This document describes the optional template-specific and manual activation pilot only.
