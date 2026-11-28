# Dynamics Demo Studio
Customer-aware synthetic demo planning and offline dataset generation for Dynamics 365 Sales, Customer Insights Journeys and Customer Insights Data. No hosting or external Python dependencies.

## Install
- Microsoft 365 Copilot Chat (Premium, subject to tenant policy): Agents > More agents > dropdown next to Add > Upload skill. Upload the skill ZIP from [GitHub Releases](https://github.com/ganfer/dynamics-demo-harness/releases), not the repository ZIP.
- Cowork: Customize > Skills > Add dropdown > Upload skill. Upload the same personal skill ZIP. For sharing, use the plugin ZIP from GitHub Releases via Cowork > Plugins > Add > Upload > Share. See [Quickstart](docs/QUICKSTART-DE.md).
- GitHub Copilot: open/clone the repository; the skill is in `.github/skills/dynamics-demo/SKILL.md`. Select or request the dynamics-demo skill.

Example: `Analysiere https://example.com und schlage mir drei passende Dynamics-Demos vor. Generiere danach ein synthetisches Sales- und Customer-Insights-Dataset.`

## Local run
```
python .github/skills/dynamics-demo/scripts/generate.py --config .github/skills/dynamics-demo/references/config-example.json --out output/demo
python .github/skills/dynamics-demo/scripts/validate.py output/demo
python -m unittest discover -s tests
python package.py
```
`package.py` creates a personal skill ZIP and a Microsoft 365 v1.28 skills-only plugin ZIP. Hosted packages exclude authenticated local adapters. The generator requires a new output directory. Output IDs are logical keys, not Dataverse GUIDs. CRM and commerce CSVs plus a separate truth mapping are intended for unification demos. Names are synthetic, email domains non-routable. All dates/amounts are fictional. The same configuration produces identical CSVs; each run gets a fresh manifest batch ID.

## Branded email drafts
```
python .github/skills/dynamics-demo/scripts/render_emails.py --config .github/skills/dynamics-demo/references/email-config-example.json --out output/emails
```
The host researches visual identity; the offline renderer creates HTML, plain text, subject/preheader metadata, brand profile and import checklist. Supports 12 campaign message types and optional approved local logo/hero assets. No live links or sending. Paste HTML into a draft in CI Journeys; bind assets, personalization, CTA and compliance in the tenant. Client rendering and tenant integration are not tested.

## Full campaign kit
```
python .github/skills/dynamics-demo/scripts/render_campaign.py --config .github/skills/dynamics-demo/references/campaign-config-example.json --out output/campaign
```
Open `index.html` for local branded previews. Includes email HTML, disabled forms, landing pages, content blocks and logical segment/journey JSON. `SETUP.md` explains manual tenant configuration. Campaign kit remains offline; see the separate native draft adapter below. No publication or sends.

## Experimental native integration (local pilot)
Read [the Dataverse adapter guide](.github/skills/dynamics-demo/references/dataverse.md) before running anything against a tenant. The default remains offline. `dataverse.py discover` reads metadata; `plan` maps generated accounts, contacts and optionally open opportunities to reviewed payloads; `apply` uses create-only conditional requests after independently checking the environment is a Sandbox. It rebuilds the plan and requires its exact SHA-256, creates a new journal, and stops on conflicts/ambiguous failures. Contacts use .invalid addresses and opt-out flags. This does not prevent sandbox automations from firing. `ci_drafts.py` plans and optionally creates inactive segment drafts and journey drafts from existing templates via documented APIs, with operator-provided native segment queries/template IDs. Both adapters are experimental: mocked tests only, no live tenant test.

Hosted offline generation remains the default. Version 0.6 adds experimental native deployment orchestration in Cowork through separately connected official Microsoft Dataverse and Customer Insights tools: create-only records and supported draft emails, segments and journeys when actual tool schemas, independently verified Sandbox and explicit approvals permit. See [native deployment](.github/skills/dynamics-demo/references/native-deployment.md). No automatic deployment from a Copilot Chat upload; native forms and brand profile import are not implemented. No generic custom table writes, closed opportunity lifecycle, product catalog, CI Data provisioning, deletion or rollback; unimported data remains available as CSV. Native segment queries are not semantically validated by the local script; review in CI first. Journey template content and connections are not automatically rewritten. Do not publish the generated drafts.

## Scope
Website research is performed by the host, not the Python code. If web access is disabled, provide public text instead. Keep customer-specific outputs and credentials out of personal GitHub; review organizational policies. No license selected yet. No claim of end-to-end tenant testing.

## Documentation
- https://learn.microsoft.com/en-us/plugins/build-copilot-chat-skills
- https://learn.microsoft.com/copilot/cowork/use-cowork
- https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills

## Internal sharing pilot
The plugin manifest uses a stable app ID. Its privacy and terms links point to draft documents in the private source repository: the owner must host approved, colleague-accessible notices and update `packaging/manifest.json` if required. The package has no embedded connector or tenant registration. Local ZIP checks are not Microsoft certification; upload and sharing require tenant policy approval. See [German quickstart](docs/QUICKSTART-DE.md).

## Releases
The version in `packaging/manifest.json` is canonical. See [release process](docs/RELEASING.md) and [changelog](CHANGELOG.md). Until the first GitHub Release is published, the previously committed v0.5.0 packages remain accessible [in this historical commit](https://github.com/ganfer/dynamics-demo-harness/tree/edcd7d04b09b99e0e28077149be0ac8509b4f7b7/releases/v0.5.0).

## Project governance
See [Contributing](CONTRIBUTING.md), [Security policy](SECURITY.md), [Repository settings](docs/REPOSITORY-SETUP.md) and [Licensing decision](docs/LICENSING.md). The repository is private and no public license has been granted.

## Self-service setup (0.7)
Ask the skill to check or troubleshoot the target sandbox. It guides users through official plugin setup, read-only observations, scoped readiness checks, connection changes, and administrator escalation. See [troubleshooting](.github/skills/dynamics-demo/references/troubleshooting.md). The classifier consumes host-supplied observations; it does not discover plugins, authenticate, or grant access itself. An unknown or blocked check prevents the corresponding native scope; offline generation remains available. Live Cowork onboarding remains unverified.

## Guided provisioning and controlled cleanup (0.8)
Combined demo bundles now include `native-setup/` recipes for marketing assets and CI Data. See [provisioning](.github/skills/dynamics-demo/references/provisioning.md) for supported native UI steps and truth-based validation. The [cleanup planner](.github/skills/dynamics-demo/references/rollback.md) uses sealed creation plans, verified receipts and fresh dependency checks; it does not delete records. No automatic CI Data setup, native form/brand/event creation or automatic rollback is claimed. See [two-tenant acceptance](docs/NATIVE-PILOT.md).
