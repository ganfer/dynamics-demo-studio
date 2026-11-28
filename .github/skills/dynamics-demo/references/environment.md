# Environment isolation and capability discovery

The plugin is tenant-independent and carries no tenant URL, IDs, credentials or custom connector. A customer's website is not an environment identifier. Every run starts in offline mode.

For requested discovery, get the exact target URL and compare it with the active approved connector's organization URL. In Cowork use the Microsoft Dataverse plugin, if enabled: Plugins > Microsoft Dataverse > Connect, enter the instance URL and sign in. To switch, disconnect and reconnect with the new URL. In other hosts use only the available approved tools. Cross-tenant access is not guaranteed by plugin installation; guest access, tenant consent, MCP enablement, security roles and Conditional Access can block it. Never ask for tokens or passwords.

Collect only metadata needed for this demo. Record the target URL, tenant/environment identifiers if returned by trusted tools, organization ID, verified type, identity status, detected tables, field metadata, available actions, source and time. Mark unavailable values `unknown` rather than guessing. No record contents unless strictly needed and explicitly authorized. Do not copy profile into personal GitHub. A change in connection, identity, URL or environment invalidates the profile and any mappings, IDs and approvals.

Use the results to adapt the offline bundle and setup instructions. In this version hosted operations are read-only. If the connector is absent, mismatched, not authorized, or cannot verify an attribute, tell the user and offer file-only output. Never silently select a different environment. No native publication, writes or cleanup from the shared plugin. For a developer-operated experiment, see the source repository's local adapter guide; it is not part of this hosted workflow.

Sources:
- https://learn.microsoft.com/en-us/copilot/cowork/dataverse-plugin
- https://learn.microsoft.com/en-us/plugins/build-copilot-chat-skills
