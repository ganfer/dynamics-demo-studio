<div align="center">

# Dynamics Demo Studio

**From a customer website to a tailored Dynamics 365 demo.**

AI-assisted presales preparation for Dynamics 365 Sales and Customer Insights — right inside Microsoft Copilot.

[Get the latest release](https://github.com/ganfer/dynamics-demo-studio/releases) · [Quickstart (DE)](docs/QUICKSTART-DE.md) · [Build status](https://github.com/ganfer/dynamics-demo-studio/actions) · [Report an issue](https://github.com/ganfer/dynamics-demo-studio/issues/new/choose)

**Pilot · Pre-release · Sandbox only** · [MIT License](LICENSE)

![Illustrative dark-mode Copilot mockup showing the demo preparation workflow](docs/assets/copilot-preview-dark.webp)

*AI-generated concept preview with a fictional company. Not an actual Copilot screenshot or verified live deployment; progress indicators, Leads and interface elements are illustrative.*

</div>

---

## Overview

Dynamics Demo Studio aims to turn a public customer website into a connected Dynamics demo environment. Native-first orchestration is experimental; verified offline preparation remains available. Start with a website; the skill proposes a single coherent deployment to your selected verified demo sandbox, with explicit approval before writes.

| Explore | Generate | Present |
| --- | --- | --- |
| Company context, industry, products, audiences and visual identity | Synthetic Sales and Customer Insights data, branded campaign drafts and configuration recipes | Customer-specific storylines, synthetic KPIs, workshop questions and a demo guide |

## Quick start

1. Open [GitHub Releases](https://github.com/ganfer/dynamics-demo-studio/releases) or obtain the approved pilot package from your maintainer.
2. Choose the installation package for your Copilot host below. Do not upload the repository source ZIP.
3. Start with a prompt like:

   > Erstelle mir eine Dynamics 365 Demo für https://example.com im Corporate Design des Kunden.

Replace the example URL with the customer website. No Dataverse connection is needed for offline preparation. A compatible host can generate files without asking the consultant to install Python, use a CLI or access GitHub. If host code execution is unavailable, the skill provides the available content and an explicit fallback instead of claiming to have generated a ZIP.

### Choose your platform

| Platform | Package | Intended use |
| --- | --- | --- |
| Microsoft 365 Copilot Chat | `dynamics-demo-skill-vX.Y.Z.zip` | Personal skill; upload through the skill management UI where supported |
| Copilot Cowork | `dynamics-demo-plugin-vX.Y.Z.zip` | Shareable plugin; Plugins → Add → Upload; offline preparation and optional native orchestration |
| GitHub Copilot | `dynamics-demo-skill-vX.Y.Z.zip` | Extract to project or supported personal skill directory; [setup guide](docs/GITHUB-COPILOT.md); no native writes via local adapters in cloud agents |

An experimental offline-only ChatGPT and Codex package can also be built from source; see the [OpenAI pilot guide](docs/OPENAI-PLUGIN.md). It is not yet a published release asset or a verified live integration.

Host availability, licensing and organization policies apply. Installation and sharing in the live Copilot hosts still require acceptance testing.

[German step-by-step guide →](docs/QUICKSTART-DE.md) · [Connection and setup help →](.github/skills/dynamics-demo/references/troubleshooting.md)

## What you can prepare

| Area | Offline / guided capabilities | Native automation |
| --- | --- | --- |
| Customer discovery | Public company and brand research, evidence and assumptions separated | Not applicable |
| Dynamics 365 Sales | Synthetic core data plus linked leads, activities, quotes, orders and opportunity products | Experimental accounts, contacts and open opportunities |
| Customer Insights – Journeys | Branded emails, forms, landing pages, content blocks, segments, events and journey blueprints | Experimental native email drafts, static contact segments and linked segment-based draft journeys; other assets guided |
| Customer Insights – Data | CRM/commerce CSVs, matching recipes, transactions, alternative source variants, illustrative RFM, CLV and loyalty | Guided source and unification setup only |
| Onboarding | Setup assistant, scoped preflight, troubleshooting and admin handoff | Read-only checks; no administrative changes |
| Cleanup | Review-only plan and guided manual cleanup of verified, unchanged Sales records | No automatic deletion or rollback |

### Example output

A combined demo package can contain:

```text
demo-package/
├── START-HERE.md
├── customer-context.json
├── demo-guide.md
├── data/                 # Synthetic CSVs and validation manifest
├── campaign/             # HTML previews and logical blueprints
├── extended-data/        # Linked logical Sales, marketing and CI Data tables
├── native-setup/         # Guided configuration recipes
├── demo-session.json     # Revision identity
├── bundle-integrity.json # Whole-bundle checksums
└── bundle-manifest.json
```

Open `START-HERE.md` first and `campaign/index.html` for the marketing previews. Generated data and metrics are synthetic. Forms are disabled and all marketing content is draft-only.

## Native-first deployment (experimental)

Native deployment is **experimental, opt-in and sandbox-only**. Cowork must provide the separately connected official Microsoft Dataverse plugin for the integrated pilot. An experimental Sales-only path can use the official Dataverse MCP in GitHub Copilot for VS Code or CLI, subject to identical safety and exact-plan checks; see the [setup guide](docs/GITHUB-COPILOT.md). Native marketing is not supported by those pilot hosts. A separate experimental [Journeys pilot](.github/skills/dynamics-demo/references/journeys-pilot.md) supports exact template-to-draft planning through the documented Microsoft custom API when the actual official connector contract and dedicated template can be verified. [Automatic native email drafts](.github/skills/dynamics-demo/references/native-emails.md) are orchestrated through Microsoft's official Customer outreach skill, using the approved generated HTML and draft-only scope. No manual import is needed when the compatible host workflow is available. The [native-first workflow](.github/skills/dynamics-demo/references/native-first.md) coordinates Sales, email drafts, documented static contact segment creation and membership, and linked segment-based outreach draft journeys using verified native IDs. Other marketing creation remains guided; actual host and tenant integration is not yet tested. The shared skill contains neither credentials nor a native connector implementation.

The skill verifies available evidence about the target, identity, permissions and tool capabilities, prepares a specific deployment plan and requests explicit approval. Missing or unverified routes and dependencies are disclosed before approval and fall back to offline files. Required exact subplan and Microsoft host approvals remain. Forms, brand profiles, events and CI Data provisioning remain guided, not fully automated.

No agent-executed sending, publishing, activation, deletion or administrative configuration changes. The separate Journeys pilot can guide an authorized user through manual publication of one reviewed segment-based journey with an empty locked audience and independently blocked outbound delivery. No test email delivery is included. Never use production environments.

[Native deployment](.github/skills/dynamics-demo/references/native-deployment.md) · [Guided provisioning](.github/skills/dynamics-demo/references/provisioning.md) · [Controlled cleanup](.github/skills/dynamics-demo/references/rollback.md)

## Reuse a demo

Keep a verified bundle in approved work storage and ask the skill to create a new revision. Each revision has a fresh batch ID, preserves session lineage and never inherits native approvals or targets. See [Demo sessions](.github/skills/dynamics-demo/references/demo-session.md).

## Consultant website

A responsive landing page with downloads, example prompts and a fictional demo preview is prepared for GitHub Pages. The site is designed for GitHub Pages on the public repository. See the setup guide for deployment status and prerequisites. See [Website setup](docs/WEBSITE.md) and [Public release review](docs/PUBLIC-RELEASE.md).

## Documentation

| For | Resources |
| --- | --- |
| Consultants | [Quickstart (DE)](docs/QUICKSTART-DE.md) · [Troubleshooting](.github/skills/dynamics-demo/references/troubleshooting.md) |
| Administrators | [Tenant setup](.github/skills/dynamics-demo/references/administrator-guide.md) · [Repository setup](docs/REPOSITORY-SETUP.md) |
| Developers | [Development](docs/DEVELOPMENT.md) · [Releasing](docs/RELEASING.md) · [Changelog](CHANGELOG.md) |
| Release owners | [1.0 readiness](docs/RELEASE-READINESS.md) · [Native pilot checklist](docs/NATIVE-PILOT.md) |

## Project status

Automated checks cover the generators, five fictional industry scenarios, plan helpers, mocked adapters, package integrity and reproducibility. Each successful push to main creates the next patch pre-release. Stable releases require recorded acceptance of the exact candidate. The source version baseline is in the [plugin manifest](packaging/manifest.json); published versions are listed in [Releases](https://github.com/ganfer/dynamics-demo-studio/releases).

Live Copilot installation, native deployment, cross-tenant behavior and colleague acceptance remain unverified. The packages are not Microsoft-certified. This project is not a Microsoft product.

## Contributing, security and distribution

See [Contributing](CONTRIBUTING.md), [Security](SECURITY.md), [Privacy draft](docs/PRIVACY.md), [Terms draft](docs/TERMS.md) and [Licensing](docs/LICENSING.md). Keep customer outputs, real personal data, environment metadata and credentials in approved work storage, never in this repository.

The original project software and documentation are [MIT-licensed](LICENSE), including for commercial use. Third-party assets and trademarks retain their respective rights. Approved privacy and usage notices and applicable organizational approvals are still needed for broader supported deployment; the manifest currently points to draft notices. See [Licensing](docs/LICENSING.md).

---

<div align="center">

Built for Dynamics 365 consultants and presales teams.

</div>

### Richer demo content
Industry-specific fictional account names retain batch markers. Product-spotlight emails support approved hero images and verified existing native asset links; no automatic asset upload is claimed. Structured email-interaction branches use actual prior email references and exact normalized native readback. A [reusable CI Data sandbox](.github/skills/dynamics-demo/references/ci-data-adoption.md) can ingest newly created contacts through its existing Dataverse source and refresh schedule; the skill verifies profile adoption. Creating CI Data sources, unification, measures and segments from scratch remains guided. Live acceptance is pending.
