# Dynamics Demo Harness · 0.4.0
Customer-aware synthetic demo planning and offline dataset generation for Dynamics 365 Sales, Customer Insights Journeys and Customer Insights Data. No hosting or external Python dependencies.

**Bootstrap status:** The v0.4.0 source archive still needs to be imported into this repository. The commands and links below refer to the complete source archive. Local tests have passed; live tenant integration has not been tested.

## Install
- Microsoft 365 Copilot Chat (Premium, subject to tenant policy): Agents > More agents > dropdown next to Add > Upload skill. Upload the skill ZIP, not the repository ZIP.
- Cowork: Customize > Skills > Add dropdown > Upload skill. Upload the same personal skill ZIP. This is not a tenant-distributed plugin manifest.
- GitHub Copilot: open/clone the repository once the source is imported; the skill is in `.github/skills/dynamics-demo/SKILL.md`.

Example: `Analysiere https://example.com und schlage mir drei passende Dynamics-Demos vor. Generiere danach ein synthetisches Sales- und Customer-Insights-Dataset.`

## Local run
```
python .github/skills/dynamics-demo/scripts/generate.py --config .github/skills/dynamics-demo/references/config-example.json --out output/demo
python .github/skills/dynamics-demo/scripts/validate.py output/demo
python -m unittest discover -s tests
python package.py
```
The generator requires a new output directory. Output IDs are logical keys, not Dataverse GUIDs. Names are synthetic, email domains non-routable.

## Marketing assets
The offline renderers produce branded email HTML and a campaign kit with disabled form previews, landing pages, content blocks and logical segment/journey JSON. Native email/form creation is not implemented; bind personalization, CTA and compliance in the target tenant.

## Experimental native integration (local pilot)
The default remains offline. The Dataverse adapter discovers metadata, plans imports and performs create-only conditional requests after independently checking the environment is a Sandbox and receiving an exact plan approval. The CI adapter creates inactive segment and journey drafts using documented APIs and operator-provided native queries/template IDs. Both adapters are experimental: mocked tests only, no live tenant test. No publishing or sends; no automatic rollback.

Start with the pilot configuration at `pilot/config.json`: two accounts and four contacts. Review the target sandbox and ensure no active outbound marketing or automations before any write. Use only approved work-account authentication tooling and never place tokens, tenant metadata or customer outputs in this personal repository. Hosted Copilot skill execution remains offline for authenticated API operations; use approved tools or a human-operated local terminal.

## Scope
Website research is performed by the host, not Python. If web access is disabled, provide public text instead. No license selected yet. No claim of end-to-end tenant testing.

## Documentation
- https://learn.microsoft.com/en-us/plugins/build-copilot-chat-skills
- https://learn.microsoft.com/copilot/cowork/use-cowork
- https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills
