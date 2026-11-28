# Connect Microsoft Dataverse (Cowork)
Only for requested environment discovery or native deployment. For ordinary offline demos no connection is needed.

1. If the plugin is missing, ask the Microsoft 365 administrator to install it for the user or approved group: Microsoft 365 admin center > Agents > Tools > Plugins > Microsoft Dataverse > Install. The user cannot add it before admin installation.
2. In Cowork open Plugins > Microsoft Dataverse. Select Connect next to the MCP server. Enter the sandbox instance URL and sign in with the authorized work account. Find the URL in Power Apps: select the environment > gear > Session details > Instance url.
3. For a different tenant/environment, disconnect and reconnect using the new URL and authorized identity. Invalidate all previous mappings and approvals.
4. Repeat read-only checks: actual connector, identity, organization URL, independent environment type and relevant table metadata. A successful sign-in alone is insufficient.
5. If permissions are denied, follow permissions.md. Do not ask for a password/token, broad admin access or bypass. Cowork's official Dataverse connection does not require adding Cowork as an allowed MCP client in Power Platform admin center; do not prescribe that as a universal fix.

Official documentation: https://learn.microsoft.com/en-us/copilot/cowork/dataverse-plugin
