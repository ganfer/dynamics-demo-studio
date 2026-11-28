# Administrator setup and handoff
Use only approved work channels. This skill does not change tenant settings.

- Microsoft 365 administrator: verify Cowork access and approved plugin installation/assignment; check the organization's custom plugin and sharing policies.
- Power Platform/environment administrator: verify exact environment URL, environment ID/type and isolation, installed Dataverse and Dynamics applications, and MCP availability for Customer Insights. Check DLP and tenant restrictions with IT; never disable controls to make a demo work.
- Dynamics administrator: verify effective security roles, team/business unit access, metadata and required create privileges for approved demo scope; review flows, webhooks, plugins and outbound integrations. Sandbox does not imply isolation.
- Licensing administrator: confirm relevant Copilot and Customer Insights entitlements and user access.
- IT/security: investigate explicit Conditional Access or cross-tenant policy failures; approved guest identity/access only.

After a change, the consultant reconnects if necessary and repeats read-only checks. If independent sandbox evidence is unavailable in the host, use offline delivery. Do not accept a screenshot or self-reported label as proof for native writes.

Sources: https://learn.microsoft.com/en-us/copilot/cowork/dataverse-plugin and https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/use-customer-insights-copilot-cowork-skills
