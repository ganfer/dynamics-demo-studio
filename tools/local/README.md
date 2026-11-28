# Dataverse and CI Journeys — experimental local adapter

**Experimental; no live tenant tests.** Use Python 3.12 in an approved local terminal. These adapters make authenticated API calls and are separate from the hosted skill. For conditional native orchestration through official Cowork tools see [the hosted deployment guide](../../.github/skills/dynamics-demo/references/native-deployment.md). These local adapters are not a required setup step for consultants. No tokens in Copilot prompts, source files, logs or GitHub. Do not run in GitHub Actions or a cloud coding agent. Never use production, default or trial environments. Ask an admin to confirm the isolated Sandbox has no active automations or outbound marketing. The sandbox guard checks type and identity through Power Platform API (preview), but cannot guarantee isolation or prevent side effects of server automation.

## Setup
- Explicit Dataverse organization HTTPS URL (`https://yourorg.crm4.dynamics.com`), environment GUID and access via the approved work account. Commercial cloud only. A separate token for Power Platform API is required to verify the sandbox before writes. The identity needs minimal read/create permissions; no update/delete or publishing privileges are needed by the adapter itself. Conditional PATCH uses the platform's Upsert message; verify privileges and plugins with the admin.
- Use company-approved OAuth tooling to obtain short-lived delegated tokens for the exact Dataverse organization and `https://api.powerplatform.com`. Set `DATAVERSE_ACCESS_TOKEN` and `POWER_PLATFORM_ACCESS_TOKEN` in the approved local process environment using secure tooling. Never paste them into chat or put them in shell history. If token access or the preview API is blocked, stop; no bypass. No login flow is built in. Tokens are not refreshed; a long import may stop on expiration.
- Generate and validate logical CSVs with the existing offline generator. All IDs in the CSVs are logical keys; the adapter deterministically maps them to GUIDs per batch.
- Work in a local ignored output directory, not a personal repository. The following commands assume a shell with `URL`, `ENV_ID` set to the explicit approved target and `output/demo` already generated. Run from repository root.

## Discover and review
```bash
S=tools/local
python "$S/dataverse.py" discover --url "$URL" --tables account contact opportunity --out output/metadata.json
python "$S/dataverse.py" plan --url "$URL" --environment-id "$ENV_ID" --dataset output/demo --out output/import-plan.json
```
Discovery reads table/entity set and primary-key names, attribute types and valid-for-create/required flags, derived size/range and choice metadata for supported types, and N:1 relationship/navigation properties. Other tables may be requested by logical name for metadata only. Not a complete metadata export: no N:N relationships, alternate keys, multi-select choices, privileges, or application rules. No customer-record reads apart from identity and optional currency lookup. Offline planning is possible with `--metadata output/metadata.json`; for optional opportunity mapping, supply a separately verified currency GUID with `--currency-id`. With live planning, `--opportunities` resolves the active currency using the dataset's ISO code. Specify the same option on apply.

Review `import-plan.json` and the printed SHA-256. Default writes accounts and contacts; optional open opportunities reference the newly created contacts/accounts and an active currency. Closed opportunities, original timestamps, products, events, registrations, transactions and CI Data sources stay in CSV. Industry choices are not mapped. Missing required custom mappings and invalid lengths/ranges block planning; known server-owned/system defaults are left to Dataverse. Not all client business rules, alternate keys, precision constraints or plugin constraints can be predicted. Contact communication flags are all opted out, but not actual CI consent records. Use `.invalid` synthetic emails only; never enable communication.

## Create-only import — human operator only
After reviewing the exact plan, verify the isolation of the sandbox and use the plan SHA as printed. No automated approval. Use a fresh journal path. This command re-queries metadata and checks the SHA and actual sandbox organization before applying. Any differences stop the run.
```bash
python "$S/dataverse.py" apply --url "$URL" --environment-id "$ENV_ID" --dataset output/demo --approve-sha256 "$REVIEWED_SHA" --confirm-isolated-sandbox --log output/import-journal.jsonl
```
Each conditional PATCH sends `If-None-Match: *` to block updates; a conflict stops the run. Writes are sequential, at most 2,000. Retries only for explicit HTTP 429 and bounded Retry-After. No retry after uncertain writes. The journal records intent and confirmed creates and may contain partial results. Do not simply retry with a new journal; reconcile IDs and the state of the sandbox first. Automatic rollback is not implemented; deleting these rows can cascade into other data. A journal is not proof that a pending intent succeeded.

## Native CI Journeys drafts
The campaign kit's JSON blueprints are not native import files. `ci_drafts.py` is a separate experimental adapter for documented draft APIs. Copy `tools/local/ci-native-config-example.json` to the ignored local output directory, replace all example IDs, and replace the example query with one validated in the target segment designer and explicitly scoped to the synthetic audience. Remove unused segments/journeys. Never reuse the illustrative query without scoping; it is not guaranteed to match only demo data. Existing journey template IDs must be verified by the operator in the actual tenant; inspect all assets, audience, triggers and sender settings. No automated template creation, query translation, binding of generated emails, or publication. Plan generation is offline; it is not a native semantic validation.
```bash
python "$S/ci_drafts.py" plan --config output/ci-native.json --out output/ci-plan.json
# after explicit human review of the exact plan and sandbox isolation:
python "$S/ci_drafts.py" apply --config output/ci-native.json --approve-sha256 "$REVIEWED_CI_SHA" --confirm-isolated-sandbox --log output/ci-journal.jsonl
```
The adapter creates draft segment definitions, then inactive segment records linking the returned definition GUID. Journey creation calls `msdynmkt_CreateJourneyFromTemplate` with `Draft` explicitly set; it reports the returned native validation flag and stops if invalid. There are no publish or send paths. Native POST is non-idempotent; never retry uncertain/partial creates. A journey template may contain existing references: inspect in tenant before use. Even validated drafts must not be published by the harness.

## Sources
- https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/query-metadata-web-api
- https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/perform-conditional-operations-using-web-api
- https://learn.microsoft.com/en-us/rest/api/power-platform/environmentmanagement/environments/get-environment-by-id-for-user
- https://learn.microsoft.com/en-us/dynamics365/sales/developer/create-opportunity
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/real-time-marketing-api-segment
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/developer/create-journey-template-api

These local adapters do not create native HTML emails/forms, compliance profiles, product catalogs, custom-table records or CI Data sources; they do not rewrite templates or perform cleanup. The hosted skill separately provides experimental orchestration and guided provisioning. Do not use hosted cleanup planning with these legacy local journals. Do not treat the generic Dataverse Create API as proof that an application-specific record is valid or supported.
