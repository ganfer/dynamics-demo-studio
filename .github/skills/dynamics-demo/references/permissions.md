# Least-privilege troubleshooting
Never recommend System Administrator or System Customizer simply to create demo records. For each requested table, verify actual metadata and role privileges through approved read-only tools or the environment administrator. Typical relevant privileges are Read, Create, Append and Append To for lookups, at the minimum business-unit depth required. A role label is not proof of effective rights; teams, business units, field-level security and table-specific restrictions matter.

For marketing drafts, verify the actual supported Customer Insights operations and scoped application permissions, existing approved sender/compliance/brand references and draft status. Don't grant or change security roles, consent, or schema. If an error only says access denied, ask the admin to check the specific operation/privilege and policy; do not infer the root cause. No live test writes to probe permission.

Official source: https://learn.microsoft.com/en-us/copilot/cowork/dataverse-plugin
