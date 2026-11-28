# CI Data: reusable native demo sandbox
Full automatic creation of data sources, unification rules, measures and segments from an empty CI Data environment is not supported by the documented MCP tools. Do not write internal configuration tables or claim that the CSVs are native imports.

## One-time setup (authorized administrator)
Prepare an isolated sandbox with Customer Insights – Data installed and no real data, exports or unintended outbound processing. Connect the same Dataverse environment as a data source, including Contact, and configure unification using unique nonempty synthetic email addresses for this demo fixture. Ensure the source filters include only authorized synthetic demo records and that the exact source contact GUID is retained. Configure optional measures, activities and segments once, with approved source schema. This does not import the two logical CSV source fixtures; for a two-source matching demonstration use the guided recipes in provisioning.md. Reuse a separately prepared environment configuration where supported; do not overwrite another environment. Configure a permitted system refresh schedule in Settings > System > Schedule (daily or weekly). No automatic setup or schedule mutation by this skill. Existing processing may affect all configured sources: verify isolation.

## Each website run
Use the native-first Sales graph to create actual contacts in the verified Sandbox. The configured Dataverse source makes those records available to CI Data on its existing refresh schedule. Do not promise immediate ingestion. No need to manually upload a new CSV for this path. Verify that the CI Data connector independently targets the same authorized environment and that the dedicated source/unification configuration is present. If the connector cannot establish this, report unknown. If configuration is confirmed absent, report setup_required.

After the native-first graph has finished, use official read-only list_data_sources and get_customer_by_contact with each actual batch contact GUID. Obtain the unified ID and verify the exact synthetic email from the approved profile readback. Never search real contacts by name, inspect unrelated profiles or change configuration. If a lookup is pending or not found, leave it out of the observations and report pending_refresh_or_lookup. Do not conflate a successful refresh with successful ingestion. Record observations in approved storage:
- target: exact independently verified target from master request
- configured: true or false only with verified evidence
- evidence: actual source/configuration observation reference
- profiles: array of {source_id, contact_guid, profile_id, email, evidence}, one per verified batch contact; source_id is the logical CSV contact ID. No profile data beyond required fields.
Run scripts/ci_data_adoption.py with --bundle, --sealed, --request, --approved-digest, --receipts and --observation. The helper verifies the master graph, exact source/native GUID, synthetic email and distinct unified IDs. It cannot authenticate the host observations. Report actual verified count, missing IDs and remaining setup. Do not claim that CRM/commerce fixture sources, transactions, measures, RFM, CLV or CI Data segments were created just because contact profiles exist. No auto-triggered refresh, no tool-driven changes to CI Data configuration. Real tenant acceptance remains pending.

Microsoft references:
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/data/connect-dataverse
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/data/schedule-refresh
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/data/mcp-server-tools-reference
