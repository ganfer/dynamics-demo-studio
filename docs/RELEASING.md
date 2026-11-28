# Releasing Dynamics Demo Studio

GitHub tags and releases are the release version authority. The source manifest and skill heading are a development baseline, not a counter; release builds stamp the resolved version into both ZIPs without changing main. The app ID stays stable. The generated GitHub source archive contains the baseline, not the stamped installable files.

## Automatic patch releases

Every push to main (including a merged PR) starts Release. After tests, packaging, cross-job artifact checksums and version verification pass, the workflow publishes the next patch version: v0.8.0 → v0.8.1 → v0.8.2. Versions are compared numerically, not lexicographically. The highest reserved version among existing tags, releases (including drafts) and the source baseline determines the next patch. No release on PR builds; they may validate the release workflow without publishing.

The release workflow serializes runs with a queue of up to 100 pending runs. Runs do not replace earlier pending runs under normal load; GitHub does not guarantee strict push-time ordering and cancels overflow. Failed or canceled builds do not publish. A successful release for the same commit is skipped on an automatic rerun. No automatic version commits, tag-trigger loops or overwriting releases.

## Explicit version (manual start)

Go to [Actions > Release](https://github.com/ganfer/dynamics-demo-harness/actions/workflows/release.yml) > Run workflow, select main, enter the exact version (for example 0.9.0 or 1.0.0), and run. The version must be higher than all reserved versions. Subsequent main pushes increment its patch number. Use the optional stable checkbox only after live acceptance and only for major versions 1 or higher. All 0.x releases are pre-releases. Automatic releases remain pre-releases, even after 1.0. Stable releases require explicit version and acceptance. A same-version retry of an already published release on the same commit is skipped.

Do not create release tags manually. If a draft or unpublished tag remains after a failure, inspect it before retrying; versions are reserved and existing releases are never overwritten. A draft associated with the same commit blocks automatic retry. Check the actual asset checksums and target before finalizing an incomplete draft manually. Do not delete published versions or move tags.

## Distribution

Each release contains the Cowork plugin ZIP, Copilot Chat skill ZIP, fictional example ZIP, release-metadata.json, sbom.spdx.json, release-specific CHANGELOG.md and SHA256SUMS.txt. GitHub also provides source archives. Share the appropriate installation package through approved work channels. The repo stays private. GitHub release notes are generated relative to the previous published version where available. The release-specific changelog lists commits since the previous published tag. Maintain the repository CHANGELOG.md for substantive milestones; individual patch changes are documented by GitHub release notes.

Microsoft tenant validation is separate from release automation. A published pre-release is not production readiness or Microsoft certification. See [Development](DEVELOPMENT.md) for local candidate builds and [Native pilot](NATIVE-PILOT.md) for acceptance.

## Quality and integrity

The shared Quality gate runs critical Ruff rules, Actionlint (with a narrow exception for the upstream unsupported concurrency.queue key), a redacted Gitleaks scan of the tracked source snapshot, and coverage with a 60% initial combined line/branch coverage threshold. The release is blocked if this gate or artifact verification fails. This does not enforce main branch protection, scan all historical commits, or guarantee absence of secrets. Installation ZIPs are byte-reproducible for the same source, version and Python/zlib toolchain; the sample ZIP includes fresh batch identifiers. The SPDX document is an artifact inventory, not a full transitive build SBOM or signed attestation. The metadata records source SHA, workflow run, version, toolchain and archive hashes. A failed release leaves the prior working release available; download it manually or revert a faulty change by PR and publish a higher patch. Never move old tags.

## Stable release approval
`docs/release-approval.json` starts pending. After actual acceptance, record a higher explicit version, the exact tested candidate commit, scope (offline_first or native_sales), authorized approver and all required check statuses. For native_sales also record two_tenant_native_sales. Store sensitive evidence only in approved work storage. Commit only the approval record after testing; the stable gate verifies the candidate is an ancestor and that no other tracked paths changed. Then manually dispatch the release with that exact version and stable=true. This is a repository-level recorded decision, not independently authenticated proof or branch protection. Every new stable build needs fresh acceptance; automated main pushes still publish patch pre-releases.
