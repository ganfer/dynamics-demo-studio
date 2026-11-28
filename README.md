# Dynamics Demo Studio

Customer-aware demo and presales assistant for Dynamics 365 Sales, Customer Insights – Journeys and Customer Insights – Data. Start with a public customer website to prepare a synthetic demo, brand-aligned marketing drafts and a consultant walkthrough.

[![CI](https://github.com/ganfer/dynamics-demo-harness/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ganfer/dynamics-demo-harness/actions/workflows/ci.yml)

**Status: private pilot / pre-release.** The source baseline is defined in [the plugin manifest](packaging/manifest.json); actual versions are assigned automatically in [GitHub Releases](https://github.com/ganfer/dynamics-demo-harness/releases). Each successful main push creates a patch release, with manual version overrides via the release workflow. Automated tests cover generators, packaging, five fictional industry scenarios, plan helpers and mocked local adapters; installation, live native deployment and cross-tenant behavior still require the [integration pilot](docs/NATIVE-PILOT.md). No production use.

## Get started

1. Obtain the matching package from [GitHub Releases](https://github.com/ganfer/dynamics-demo-harness/releases), if a release has been published, or an approved maintainer-provided pilot build. If there is no release yet, maintainers can use the build instructions in [Development](docs/DEVELOPMENT.md). Do not upload the repository ZIP.
2. In **Copilot Cowork**, upload the plugin ZIP (Plugins > Add > Upload). For personal use, upload the skill ZIP in the host's skill settings where supported. Organization policy, access and platform availability apply.
3. Ask: “Erstelle mir eine Dynamics Demo für https://example.com im Corporate Design des Kunden.” Replace the example URL with the actual customer website.

**[Deutsche Kurzanleitung](docs/QUICKSTART-DE.md)** · [Setup and troubleshooting](.github/skills/dynamics-demo/references/troubleshooting.md)

No GitHub access, local Python or CLI is required for a colleague using a compatible Copilot host. A host without code execution can provide available content and configurations, but not claim to have generated a complete ZIP.

## Capabilities

| Capability | Offline / guided | Native automation |
|---|---|---|
| Company and brand research | Host web tools; evidence and assumptions separated | Not applicable |
| Sales | Synthetic accounts, contacts, products, opportunities and CSVs | Experimental Cowork orchestration for accounts, contacts and open opportunities only |
| CI Journeys | Branded HTML emails, forms, pages, content blocks, segment and journey blueprints | Experimental draft-only email, segment and journey creation if supported by actual official tools |
| Forms, brand profiles, events | Configuration recipes and supported UI guidance | Not implemented |
| CI Data | CRM/commerce CSVs, matching and merge recipes, transaction data and truth comparison | Source and unification setup guided, not automated |
| Setup and troubleshooting | Scoped checks, rechecks and administrator handoff | Read-only host evidence; no automated admin changes |
| Cleanup | Review-only plan for verified, unchanged Sales rows; guided manual cleanup | No automatic delete or rollback |

Native deployment is **opt-in, experimental and sandbox-only**. The shared skill does not contain a connector or credentials. Cowork must provide the separately connected official Microsoft Dataverse and, for native marketing, Customer Insights plugins. The exact target and identity must be verified, the preflight must pass for the requested scope, and a specific creation plan must be approved. Missing capabilities fall back to offline files. No send, publication, activation, automatic deletion or agent-driven administrative configuration changes.

## Supported hosts

| Host | Intended use |
|---|---|
| Microsoft 365 Copilot Chat | Personal skill, offline preparation where upload and runtime are available |
| Copilot Cowork | Shareable plugin, offline preparation and conditional native orchestration |
| GitHub Copilot | Repository skill for developer/technical preparation; no direct tenant writes via local adapters in cloud agents |

The Microsoft 365 plugin and skill packages are locally/CI tested, not Microsoft-certified. Approved colleague-accessible privacy and terms URLs are still required for broader distribution; the manifest currently points to private repository drafts.

## Documentation

| Audience | Guide |
|---|---|
| Consultants | [Quickstart (DE)](docs/QUICKSTART-DE.md), [Troubleshooting](.github/skills/dynamics-demo/references/troubleshooting.md) |
| Native setup | [Deployment](.github/skills/dynamics-demo/references/native-deployment.md), [Provisioning](.github/skills/dynamics-demo/references/provisioning.md), [Cleanup](.github/skills/dynamics-demo/references/rollback.md) |
| Maintainers | [Development](docs/DEVELOPMENT.md), [Release process](docs/RELEASING.md), [Changelog](CHANGELOG.md) |
| Administrators | [Repository settings](docs/REPOSITORY-SETUP.md), [Tenant setup](.github/skills/dynamics-demo/references/administrator-guide.md), [Pilot checklist](docs/NATIVE-PILOT.md) |

See [Contributing](CONTRIBUTING.md), [Security](SECURITY.md), [Privacy draft](docs/PRIVACY.md), [Terms draft](docs/TERMS.md) and [Licensing decision](docs/LICENSING.md). Keep customer outputs, real personal data, environment metadata and credentials in approved work storage, never in GitHub. This private pilot grants no public license.

See [1.0 release readiness](docs/RELEASE-READINESS.md) for scope, manual acceptance and distribution requirements. Automated tests are not proof of live Copilot or native tenant behavior.
