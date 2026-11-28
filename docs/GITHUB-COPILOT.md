# Install Dynamics Demo Studio in GitHub Copilot

Use the versioned dynamics-demo-skill-vX.Y.Z.zip from [Releases](https://github.com/ganfer/dynamics-demo-studio/releases). The same portable skill archive is used by Copilot Chat, but the installation process differs. Do not use the Cowork plugin ZIP or GitHub's source archive. The archive contains SKILL.md at its root alongside scripts, schemas and references.

## Project skill (including GitHub cloud agent)

1. Download the desired release and check its published SHA256SUMS.txt against the ZIP if required by your policy.
2. Create a folder named dynamics-demo inside .github/skills/ in your target project. Extract the ZIP into this folder, retaining all subdirectories.
3. Verify the following structure:

```text
.github/skills/dynamics-demo/
├── SKILL.md
├── scripts/
├── schemas/
└── references/
```

For a cloud agent, the skill files must be available in the target repository and branch used by the agent. Commit them only in a repository authorized for this purpose. Never commit generated customer demo data, credentials or tenant-specific configuration.

## Personal skill (supported local hosts)

Extract the same ZIP into ~/.copilot/skills/dynamics-demo/ in your home directory. On Windows, use your user profile directory instead of ~. Keep SKILL.md at that directory's root. Personal files on your computer are not automatically available to GitHub's cloud agent. Check the actual host's skill management and organization settings. The manual extraction method does not need a command-line installer.

## Experimental native Sales pilot (VS Code and Copilot CLI only)

Microsoft documents a direct [Dataverse MCP connection](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-mcp-vscode) for these two hosts. Have the Power Platform administrator verify the allowed client and environment policy. Connect the approved Sandbox endpoint via the supported client configuration and sign in with your work identity. See the detailed [Dataverse setup](../.github/skills/dynamics-demo/references/setup-dataverse.md).

The skill can propose schema-2 Sales creation after host-specific read-only preflight and explicit approval of the exact plan. This does not establish real connector compatibility: independently verify Sandbox, connection, schema, permissions, actual readback and isolation. If any check fails, use offline output. Marketing remains offline/guided in this pilot; Cowork is still the experimental outreach route. Neither the standalone GitHub Copilot app nor the cloud agent is covered by this native pilot. No local adapter or raw HTTP fallback.

## Start and update

Open a new agent session, check that dynamics-demo is discoverable, and ask for a demo based on https://example.com. Replace the example website with a public customer URL. Review the generated output; use approved storage. No native Dynamics writes via local adapters in cloud agents. If the host lacks web access or code execution, follow the skill's explicit fallback. To update, replace only the dynamics-demo skill folder with a new verified ZIP (do not merge obsolete files into it), then check discovery again. Preserve any unrelated skills and demo outputs separately.

Official host guidance: [GitHub Copilot agent skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) and [VS Code agent skills](https://code.visualstudio.com/docs/agent-customization/agent-skills). Actual installation and end-to-end host acceptance are still pending; this guide describes supported directory conventions, not a verified live installation. Distribution rights and organization policy still apply.
