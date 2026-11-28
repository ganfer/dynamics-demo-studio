# Connect Microsoft Dataverse

## Cowork
Only for requested environment discovery or native deployment. For ordinary offline demos no connection is needed.

1. If the plugin is missing, ask the Microsoft 365 administrator to install it for the user or approved group: Microsoft 365 admin center > Agents > Tools > Plugins > Microsoft Dataverse > Install. The user cannot add it before admin installation.
2. In Cowork open Plugins > Microsoft Dataverse. Select Connect next to the MCP server. Enter the sandbox instance URL and sign in with the authorized work account. Find the URL in Power Apps: select the environment > gear > Session details > Instance url.
3. For a different tenant/environment, disconnect and reconnect using the new URL and authorized identity. Invalidate all previous mappings and approvals.
4. Repeat read-only checks: actual connector, identity, organization URL, independent environment type and relevant table metadata. A successful sign-in alone is insufficient.
5. If permissions are denied, follow permissions.md. Do not ask for a password/token, broad admin access or bypass. Cowork's official Dataverse connection does not require adding Cowork as an allowed MCP client in Power Platform admin center; do not prescribe that as a universal fix.

Official documentation: https://learn.microsoft.com/en-us/copilot/cowork/dataverse-plugin

## GitHub Copilot in VS Code or CLI — experimental Sales-only pilot

- Have the Power Platform administrator confirm that Dataverse MCP is enabled and the Microsoft GitHub Copilot MCP client is allowed for the intended isolated Sandbox. Do not weaken policy or use a different identity to bypass a block.
- In VS Code use Command Palette > MCP: Add Server > HTTP, enter the approved environment origin plus `/api/mcp`, select a name and a suitable private configuration location, and open GitHub Copilot agent mode. For CLI use the official configuration guide below (global or approved project-scoped configuration). Do not commit actual environment configuration, IDs or credentials to the public repository.
- Use the signed-in authorized identity. Verify available tools, actual `create_record` schema, organization, environment type, identity, readback and scoped permissions independently before any write. Set preflight `host` to `github_copilot_vscode` or `github_copilot_cli`; `dv_plugin` means the configured official Dataverse MCP route in these hosts. An observed missing MCP connection is not proof of a missing Cowork plugin.
- Only schema-2 Sales creation can be proposed, using the same exact-plan approvals and receipt checks as Cowork. Native marketing remains blocked in these pilot hosts. If the host, schema, runtime or verified evidence is unavailable, generate the offline bundle. No direct HTTP or local adapter workaround. Actual integration is not yet tested. The standalone GitHub Copilot app and cloud agent are not covered by this pilot.

Official setup: https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-mcp-vscode

Administrator configuration: https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-mcp-disable
