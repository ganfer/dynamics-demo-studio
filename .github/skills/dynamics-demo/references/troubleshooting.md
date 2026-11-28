# Guided preflight and troubleshooting
Respond in the user's language. Trigger on setup/connection/permissions errors, explicit environment checks or requested native deployment. A website-only native-first demo should attempt setup but must still provide offline output if setup is blocked. Diagnose read-only; do not attempt a write to test access.

## Host
Check actual exposed tools and script runtime. No plugin inventory tool means installation status is unknown, not missing. Ask the user to check the relevant UI, then repeat the available read-only probe. Cowork-specific UI instructions only for Cowork; other hosts require their own documented approved connection. If the host cannot coordinate these tools, offer offline files, not a workaround.

## Steps
1. Establish requested scope (Sales and/or native marketing); ask for sandbox URL only if not already supplied. No credentials or real personal data.
2. Collect observed check outcomes using trusted host tools, minimal authorized metadata and, for isolation, explicit user confirmation after review. Label unknowns. Never mark a plugin missing from mere absence of a tool, or a security role missing from a generic 403. An administrator may need to verify settings; don't claim a user assertion independently proves sandbox type.
3. Populate the schema in preflight-example.json with actual observations (never reuse fixture evidence). Run scripts/preflight.py --observations <new-json> --out <new-report> in the host runtime. This helper classifies observations; it cannot detect or authorize anything itself. If runtime unavailable, guide the user but block native writes.
4. Show a short status list: verified, blocked, unknown; separate Sales and marketing. Explain first actionable blocker, what to click, and who can fix it. If user cannot act, prepare the handoff below. Do not repeatedly ask to do the same failed step.
5. When the user says it is fixed, run the relevant read-only probe again and recompute from fresh evidence; no automatic success from confirmation. After account/target/connection change, discard all prior observations, IDs and approvals. Never retry a mutation to diagnose an error.
6. If one scope remains blocked, continue generating all offline materials. A ready scope may proceed only through native-deployment.md with a new explicit plan approval covering that subset. No automatic writes or silent scope reduction. A passed report is not authorization. The report distinguishes observed readiness from native_write_contract_available. Schema-2 marketing writes remain disabled even if connection checks pass; the separate experimental template draft pilot in journeys-pilot.md may plan a native Journey draft. Its independent tool, template, evidence and approval gates still apply. Native email creation is separately orchestrated through the official Customer outreach skill in native-emails.md; native-first.md adds a separate experimental static segment and linked outreach draft journey route. Other marketing assets remain guided.

## Error triage
- Sign-in expired/401: reconnect via official UI; do not ask for tokens. 403 may be role, environment access, DLP or Conditional Access; use returned details or admin logs before assigning a cause.
- 404 or missing table: check exact URL, installed application and discovered metadata; not proof of licensing failure.
- 429/read timeout: respect retry guidance and offer offline work; no loops. Ambiguous write: stop and reconcile, never repeat automatically.
- Confirmed policy block: IT/security; do not disable policies or switch to a personal identity. Unsupported tool: report manual fallback.
- Missing brand/compliance/sender: request approved reference or skip draft; no invented consent or configuration changes.

## Administrator handoff
Offer a short copyable message in the user's language with: purpose (synthetic demo, no send/publish), requested scope, observed check/status, sanitized error code/request ID and time if safe, specific verification requested, responsible role, and official doc link. Use placeholders for target/identity unless user explicitly wants to include them in an approved internal ticket. No tokens, raw payloads, customer data, or full logs. Do not send tickets or change settings automatically.
