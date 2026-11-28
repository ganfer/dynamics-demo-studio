# Guided native marketing and Customer Insights - Data setup
Read only when the user requests these assets or native setup. The offline bundle's native-setup manifests are configuration recipes, not Dynamics imports. Never say that a record or configuration has been created until native readback confirms it. No undocumented internal APIs, generic writes to marketing/system tables, browser automation or user credential collection.

## Marketing Forms, Brand Profiles and Events
Read native-setup/marketing.json. Guide the consultant through the native UI in their language. Show one asset at a time, using the generated brand, copy, field list and event details. Verify the actual environment and available permissions before any action. No publish, registration submission, Teams meeting creation, sender verification change or actual consent.
- Brand profile: Settings > Customer engagement > Brand profiles. Prefer an approved existing profile; if a new profile is appropriate, guide the user to create it using approved sender identities, business unit, organization details and brand assets. Never invent sender domains or modify existing profiles. Visual colors/font choices belong in the generated HTML; don't claim they are native brand profile fields.
- Marketing forms: Channels > Forms > New. Select contact/lead audience and approved template, map the exact native fields, matching strategy and existing consent configuration. Copy reviewed labels and styling from the manifest and preview. For event registration forms, use the event's Form tab. Save only an unpublished draft and validate it visually; no live embed or test submission.
- Events: Events > New real-time event. Review title, time zone, start/end, format, event type and registration configuration. Synthetic historical dates are historical fixture data, not proposed upcoming webinar dates; ask for a future schedule if needed. Save only an unpublished event; avoid external integrations. No automatic registration creation.
- Supported Microsoft Configuration Migration Tool can transfer approved non-live assets between environments of matching app/schema versions. This is a separately approved administrator workflow requiring an exported native template; our JSON is not a CMT package. Do not import a template blindly or overwrite existing assets. Keep tenant-specific assets outside GitHub.

Sources:
https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/brand-profiles
https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/real-time-marketing-form-create
https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/set-up-event
https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/transfer-data

## Customer Insights - Data
The current documented Customer Insights MCP profile tools read ingested data and unified profiles; they do not provision sources or unification rules. Do not use generic Dataverse writes to simulate configuration. Use native-setup/ci-data.json and the actual validated data CSVs.
1. Verify isolated CI Data environment, app/license and authorized storage. Never mix demo rows with existing customer sources. If sharing a sandbox cannot be safely isolated, stop.
2. Guide the consultant to Data > Data sources > Add data source > Power Query, choose an approved connector (Text/CSV where applicable), and select the two source CSVs stored in approved accessible work storage. Never upload them to public URLs. Name sources uniquely for this demo. Review row counts, text types and primary key source_id. Do not ingest unification_truth.csv.
3. In Unify, select the two source tables, map fields, review deduplication within each source by nonempty exact synthetic email, then matching across sources by the same rule and merge preferences. This is fixture-specific, not a production matching recommendation. Do not replace existing configuration.
4. Ask the consultant to review and initiate unification only in the isolated demo environment. This can trigger processing, so no automatic refresh or schedule. Wait for actual completion; verify counts and compare source-to-profile mapping against the truth file. Where authorized and available, use MCP list_data_sources and get_customer_by_source_id for only the known synthetic source IDs. Map actual unified ID into contact_id in a local validation CSV and use provisioning.compare_unification; native IDs need not match synthetic IDs. If readback is unavailable report unverified, not passed.
5. Transactions are optional activity data; first map synthetic contact_id to native profiles through the verified source mappings. Never guess a native relationship. Configure activities/measures only after review; manual if not supported. No automatic environment copy, reset or source deletion.
6. A supported configuration-copy workflow can be considered by the administrator for a fresh target; data sources may still require manual creation. Do not copy an environment over an existing CI Data installation.

Sources:
https://learn.microsoft.com/en-us/dynamics365/customer-insights/data/mcp-server-tools-reference
https://learn.microsoft.com/en-us/dynamics365/customer-insights/data/connect-power-query
https://learn.microsoft.com/en-us/dynamics365/customer-insights/data/data-unification
https://learn.microsoft.com/en-us/dynamics365/customer-insights/data/manage-environments

For future events use actual generated upcoming dates; review time zone. For richer unification demos use the alternate source_variants and variant_truth files in extended-data as a separate fixture, per references/demo-session.md. Never combine the alternative fixture with default sources. RFM, CLV, loyalty and simulated interactions are logical demo tables and are not configured native measures.

For a requested native Journey draft or separate manual no-delivery lifecycle review use [Journeys pilot](journeys-pilot.md). The above form, event, brand and CI Data instructions remain unchanged and draft/guided only.

For native-first demos with an already configured isolated Dataverse source, prefer the reusable CI Data ingestion and verification path in [CI Data adoption](ci-data-adoption.md). The multi-source CSV recipes above remain available for manual setup; the two paths are not equivalent.
