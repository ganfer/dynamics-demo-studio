# Connect Dynamics 365 Customer Insights (Cowork)
Connection checks are optional for guided marketing setup and required for the experimental native template draft pilot (journeys-pilot.md). Native marketing email creation is separately orchestrated through the official Customer outreach skill (native-emails.md); other marketing writes remain restricted. Offline campaigns and Sales-only deployment do not need this plugin.

1. In Microsoft 365 Copilot open Cowork > Customize > Plugins. Enable Dynamics 365 Customer Insights; use Show more if hidden. If not available, ask IT to verify availability and policy.
2. Open the plugin details and settings icon. Choose the same exact environment as the verified Dataverse connection. Verify both connectors independently using trusted host evidence; a display name is insufficient.
3. Confirm access to the appropriate Customer Insights app and license. Microsoft documents a Dataverse MCP server enabled for this environment as a prerequisite for this plugin. Ask the Power Platform administrator to check this if disabled or unknown; do not confuse with the Dataverse Cowork plugin's client allowlist exception.
4. Inspect actual tools and draft-only semantics. Never invoke a combined create-and-publish skill from Demo Studio; avoid reading real customer records or sent emails just for style. Check approved brand, sender, compliance and unsubscribe bindings if needed by the draft.
5. If the tool does not expose safe draft creation, continue with the offline campaign. Never invent an API, use private table writes or bypass approval cards.

Official documentation:
- https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/use-customer-insights-copilot-cowork-skills
- https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-mcp
