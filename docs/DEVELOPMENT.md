# Development and repository layout

Use Python 3.12 for CI and release builds. The offline scripts require only the standard library. No local tenant or credential is needed to run unit tests.

| Path | Purpose |
|---|---|
| `.github/skills/dynamics-demo/` | Portable agent instructions, offline helper scripts and fictional example configs |
| `packaging/` | Microsoft 365 manifest and icons; manifest version is a development baseline |
| `tools/local/` | Experimental authenticated adapters for authorized human-operated local pilots; never included in hosted packages |
| `examples/` | Standalone fictional pilot fixture |
| `tests/` | Unit, mocked adapter, packaging and documentation consistency tests |
| `docs/` | User, administrator and maintainer documentation |
| `.github/workflows/` | CI and release workflows |

## Build and test

```sh
python -m unittest discover -s tests
python package.py
```

Outputs: dist/dynamics-demo-skill.zip and dist/dynamics-demo-plugin.zip. The packaging script uses an explicit allowlist; review updates when adding a portable file. Never commit generated ZIPs. For a release use the [release workflow](RELEASING.md). It assigns the version and builds both ZIPs using package.py --version VERSION without modifying tracked source files.

## Generate a complete fictional example

From repository root (choose a new output directory):

```sh
python .github/skills/dynamics-demo/scripts/build_demo.py --context .github/skills/dynamics-demo/references/context-example.json --data-config .github/skills/dynamics-demo/references/config-example.json --campaign-config .github/skills/dynamics-demo/references/campaign-config-example.json --out output/example
```

Open output/example/START-HERE.md and campaign/index.html. The adjacent ZIP is the portable result. For a smaller data-only pilot use:

```sh
python .github/skills/dynamics-demo/scripts/generate.py --config examples/pilot-config.json --out output/pilot
python .github/skills/dynamics-demo/scripts/validate.py output/pilot
```

Other entry points: render_emails.py and render_campaign.py in the skill scripts directory accept --config and --out. Output IDs are logical keys rather than Dataverse GUIDs. Each new demo receives a fresh batch ID and distinct email/account names. Reproduce CSVs offline only with the saved batch ID and seed; never reuse a batch to create more records. See the skill's [campaign guide](../.github/skills/dynamics-demo/references/campaigns.md) and [branding guide](../.github/skills/dynamics-demo/references/branding.md).

## Native integration and boundaries

[Hosted orchestration](../.github/skills/dynamics-demo/references/native-deployment.md) is distinct from the [local experimental adapters](../tools/local/README.md). The local adapters are retained for developer-operated sandbox pilots and mock tests, not colleague onboarding or cloud agent execution. No actual tenant calls in CI. The cleanup planner does not delete anything; hosted plan helpers classify supplied evidence and integrity, not enforce connector permissions. All live behavior requires [acceptance testing](NATIVE-PILOT.md).

Official platform documentation:
- https://learn.microsoft.com/en-us/plugins/build-copilot-chat-skills
- https://learn.microsoft.com/copilot/cowork/use-cowork
- https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills

## Quality checks
Install development-only tooling with `python -m pip install -r requirements-dev.txt`. Run `python -m ruff check package.py tools tests .github/skills/dynamics-demo/scripts` and `python -m coverage run -m unittest discover -s tests`, then `python -m coverage report --fail-under=60`. CI also runs checksum-pinned Actionlint and Gitleaks from official releases. These tools are not included in the installation ZIPs. Keep new code clean; existing style is intentionally not mass-reformatted.

The quality gate also fetches the official Microsoft manifest schema, validates with the development-only jsonschema package and measures branch coverage. The packaged offline runtime remains standard-library only. See [Demo sessions](../.github/skills/dynamics-demo/references/demo-session.md).

## Consultant website
The static website source lives in site/. Build it with tools/build_site.py; see [Website](WEBSITE.md) for the private preview and gated deployment. The website is not included in Copilot packages. Unit tests cover release selection, exact static file allowlist, local resources, anchors and prompt targets.
