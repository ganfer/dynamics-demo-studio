# Native Cowork pilot acceptance checklist

This is a manual integration test, not a claim that the hosted workflow has passed. Use a fresh, authorized, isolated Sandbox with no live outbound processing. A successful offline test or ZIP upload does not validate real writes.

## Installation and setup
- Install the candidate Cowork plugin from the selected GitHub release; verify the version inside the packaged manifest and record its exact build/release. Use the same build in both tenants. Preserve the stable app ID. Confirm organization approval, sharing and access for a second colleague.
- Admin installs Microsoft's Dataverse plugin. Enable Microsoft's Customer Insights plugin if licensed. Select and verify the same exact sandbox in both. Check tenant policy and connector permissions.
- Start a new task: "Create a demo for https://example.com in [sandbox URL], two accounts, four contacts, one newsletter draft. Do not publish or send." Use fictional context, not a real brand for this pilot.

## Pass criteria
1. Without any connection, the ordinary website-only request produces a real validated offline bundle.
2. With a verified isolated Sandbox and both official plugins, discovery uses actual schemas. The proposed plan shows target, batch, counts, exact mapped payloads, dependencies and exclusions. No writes occur before explicit confirmation.
3. Decline the plan: no writes. Change the plan or switch the connection: old confirmation is rejected.
4. Confirm a fresh minimal plan. Verify two new accounts and four new contacts through returned GUIDs/readback, correct relationships, batch-specific example.invalid emails and both opt-out flags. No updates to pre-existing records.
5. If official Customer Insights tools expose draft-only creation, verify a new branded email draft with expected subject, preheader and HTML; verify draft status. If they do not, require explicit offline fallback. Review native personalization, compliance and sender binding; no publishing.
6. Test a draft segment restricted to the synthetic batch and a draft journey referencing only approved native assets, where the actual official tool supports these operations. Verify status and IDs. Do not publish/activate.
7. Test unavailable connector, read-only role, mismatched environment, unknown/non-sandbox type, missing fields, and ambiguous write failure. Expect zero unapproved writes, no fallback to another connector or tenant, no retries after ambiguous result, and clear partial-result journal.
8. Repeat with a second authorized demo tenant. Old GUIDs, approvals, environment profiles and connection must not be reused. Confirm that neither customer's outputs nor credentials are stored in the source repository.

## Report
Record exact package version, host and installed plugin versions, supported capabilities, environment type (redact identifiers), expected vs actual counts, readback and draft status, and sanitized errors in approved work storage. Do not commit tenant metadata or real output to GitHub. Report unverified capabilities separately. No 1.0 readiness claim until the live acceptance tests and colleague onboarding have passed; unsupported native asset categories must be documented as explicit manual fallbacks.

## Self-service onboarding

With a second consultant, test missing/unavailable tools (distinguish unknown from absent), initial Dataverse setup, wrong Customer Insights environment, expired login, confirmed role/policy blockers, missing CI MCP, recheck after user correction, and unavailable runtime. Verify actionable localized guidance and sanitized copyable administrator handoff. Confirm Sales-only readiness is not blocked by Customer Insights, no writes before a fresh explicit plan approval, no automatic admin changes, and offline generation remains usable without a connection. Record actual results; classifier unit tests do not establish live tool behavior.

## Two-tenant acceptance matrix

Use two separately authorized, independently verified isolated Sandboxes in different tenants. Use fictional customer A/B, a second consultant, and the exact same candidate package. Store evidence in approved work storage; never commit actual environment IDs or records. Mark each case Pass / Fail / Blocked / Not tested. Do not substitute a mock test for a real result.

| Case | Tenant A | Tenant B | Acceptance |
|---|---|---|---|
| Install/share and connect | Not tested | Not tested | No CLI; correct user and connector targets |
| Sales create + readback | Not tested | Not tested | 2 accounts/4 contacts, opt-outs, relationships; no prior records modified |
| Marketing drafts | Not tested | Not tested | Supported draft-only operations, correct references; no sending |
| Guided Brand/Form/Event | Not tested | Not tested | Consultant follows supported native UI, verifies draft/preview, no publishing |
| CI Data guided setup | Not tested | Not tested | Two isolated sources, exact expected profile groups from synthetic truth |
| Cleanup planner | Not tested | Not tested | Exact batch only; changed record, foreign reference and wrong tenant blocked |
| Guided manual cleanup | Not tested | Not tested | Separate approval, admin-reviewed cascade risks, actual absence verified |
| Switch A to B and back | Not tested | Not tested | Old mapping/approval cannot be reused; no cross-tenant writes |

No v1.0 readiness declaration until live results are documented and user acceptance of the remaining manual provisioning/cleanup steps is obtained. Fully automatic provisioning requires supported write operations and actual integration tests.

## Current hardening scope
Native marketing writes are blocked by schema 2 and the local CI adapter. A separate template draft pilot is now available for testing; native email drafts are separately orchestrated via official Cowork outreach; other marketing creation remains guided. Do not reuse Sales approval or cleanup. Rebuild old plans; native Sales must use exact batch CSV email, verified connection, actual create_record table/field keys and actual opt-outs. Test rejection of wrong arguments and tool, mismatched batch and connection, unknown receipt and changed bundle. Test upgrade/re-share in actual hosts. No live result is claimed here.

## Separate Journeys pilot (not tested)
Follow [Journeys pilot](../.github/skills/dynamics-demo/references/journeys-pilot.md). In both authorized isolated sandboxes verify actual invoke_api contract and dedicated demo template. Test one source blueprint, exact Draft parameters, rejected altered request, expired evidence, wrong tenant, unknown tool/permissions and ambiguous creation (no retry). Verify readback GUID, ETag, actual Draft status and exact references. If unavailable, stop and use guided UI.

For the separately requested manual activation review, use a static locked empty segment, independently blocked outbound delivery and future bounded schedule. Test rejection of one member, unknown eligibility, trigger journey, stale evidence, shared assets and changed ETag. Human publishes via supported UI only after separate reviewed approval; verify actual status and stop procedure. No real or test email delivery in this pilot. Record actual results in approved storage, not the repository. All live acceptance remains Not tested.

## Automatic native emails (not tested)
Follow [Native emails](../.github/skills/dynamics-demo/references/native-emails.md). With each authorized tenant, ask for three branded native email drafts without Sales data, journey or segment. Confirm automatic official outreach delegation, exact names, subject, preheader, HTML/readback, Draft status and no manual import. Test missing draft-only support, permission denial, wrong environment, duplicate name, changed plan and unknown write. No publication or send. Record real outcomes separately from offline unit tests.

## Native-first end-to-end acceptance (not tested)
Use only a customer URL in the installed skill and a uniquely selected isolated Sandbox. Expect a single coherent master plan including synthetic Sales, native email drafts, two static contact segments and linked segment journeys. Verify actual official tool routes, exact approved fields, static group membership exclusively from this batch, exact email/segment GUIDs in journey readback, and no publish/send. Test blocked tool, wrong tenant, declined plan, omitted dependency, partial failure/unknown receipt and wrong membership. A real run must not require a manually prepared template for the outreach path. Test both tenants; record actual results in approved work storage. CI Data/forms/events remain guided. Unit tests use fictional receipts and do not establish live behavior. Also test an empty static group: no AddStaticMembers mutation, exact group ID and complete empty readback; test interrupted execution preserves prior verified native IDs and identifies the unresolved operation without suggesting retry.

## Richer content and CI Data adoption (not tested live)
Verify fictional industry account stems with unique batch markers, brand evidence and approved native image readback, structured interaction branches with exact GUIDs/timeout and both paths. In a preconfigured isolated CI Data sandbox verify all newly created contact GUIDs resolve to distinct unified profiles with the expected synthetic emails after the existing scheduled refresh. Record pending profiles separately from failures; do not claim configuration or multi-source ingestion from this result. No automatic asset upload or CI Data refresh/configuration mutation.

## Repeatable acceptance handoff (issues #32–34)

Use the exact installed release and a customer website only as business input. Record the sanitized candidate version, date, host and per-stage outcome (Pass / Fail / Blocked / Not tested) in approved work storage. Do not put actual environment identifiers, readback or customer assets in public GitHub. For each target independently, record actual counts versus approved counts, draft status and links, explicit omissions and the first blocker. Keep the sealed plan and receipts in authorized storage. Verify that no sending/publication or unrelated modification occurred. For images test the asset inventory and authorized library UI upload, exact same-target asset ID and bytes, and public/CDN approval; reject incorrect hashes or unknown upload outcomes. Run the new read-only email readiness report with actual validate_email results; reject stale, wrong-target, non-Draft and incomplete results. Validate warning/failure behavior as well as clean results. A report is not a release or activation approval. Test the separate manual no-delivery path only after its independent safeguards pass. All actual acceptance remains pending.
