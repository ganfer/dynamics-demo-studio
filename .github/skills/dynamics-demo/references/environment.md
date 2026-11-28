# Environment isolation and capability discovery

The plugin is tenant-independent and carries no tenant URL, IDs, credentials or custom connector. A customer's website is not an environment identifier. Every run starts with read-only research and local bundle preparation. In native-first mode a unique selected, independently verified sandbox is used for the native proposal; approval is required before writes.

For requested discovery, use references/troubleshooting.md to guide connection setup and classify only actual observations. For discovery-only requests do not require write permissions or native-plan approval. For requested native deployment run the full scoped preflight. Then, get the exact target URL and compare it with the active approved connector's organization URL. In Cowork use the Microsoft Dataverse plugin, if enabled: Plugins > Microsoft Dataverse > Connect, enter the instance URL and sign in. To switch, disconnect and reconnect with the new URL. In other hosts use only the available approved tools. Cross-tenant access is not guaranteed by plugin installation; guest access, tenant consent, MCP enablement, security roles and Conditional Access can block it. Never ask for tokens or passwords.

Collect only metadata needed for this demo. Record the target URL, tenant/environment identifiers if returned by trusted tools, organization ID, verified type, identity status, detected tables, field metadata, available actions, source and time. Mark unavailable values `unknown` rather than guessing. No record contents unless strictly needed and explicitly authorized. Do not copy profile into personal GitHub. A change in connection, identity, URL or environment invalidates the profile and any mappings, IDs and approvals.

Use the results to adapt the offline bundle and setup instructions. For native-first or explicit deployment, follow `references/native-deployment.md` (relative to the skill root). Verify every connector independently, including the Customer Insights plugin's environment selector. Native create-only operations are experimental and conditional on available official host tools, independent target checks and explicit approvals. If any check fails, return file-only output. Never silently select another environment or execute publish/delete. The separately requested manual no-delivery review in journeys-pilot.md is a user-operated UI step only. Local authenticated adapters remain source-only.

Sources:
- https://learn.microsoft.com/en-us/copilot/cowork/dataverse-plugin
- https://learn.microsoft.com/en-us/plugins/build-copilot-chat-skills
