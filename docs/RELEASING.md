# Releasing Dynamics Demo Studio

The canonical version is the `version` property of `packaging/manifest.json` (MAJOR.MINOR.PATCH). Keep the app ID stable. Update CHANGELOG.md for user-facing changes.

1. Make changes on a branch and open a PR. Merge after CI passes.
2. Before releasing, submit any needed version bump (manifest and skill header) and changelog update in a PR. Merge after CI. Do not bump again for an unpublished candidate unless necessary.
3. Open Actions > Release > Run workflow on main, or push a matching tag (e.g. v0.8.0). The workflow runs the tests, builds the plugin, skill and fictional example, and publishes a GitHub Release with SHA256SUMS.txt. Major version zero is marked pre-release.
4. Verify the release and its assets before sharing with coworkers. The repository is private; distribute ZIP files through approved internal channels or share the Cowork plugin after tenant approval.

The workflow refuses to overwrite existing releases or reuse an existing tag from a manual main run. If publishing fails after draft creation, inspect the draft and its assets in GitHub; do not delete or reuse a published version. For corrections increment the version. No credentials or customer data belong in git or the release.

CI artifacts are for development; do not commit generated ZIPs. Microsoft tenant validation and deployment are separate from software release automation.

If no release exists yet, build a maintainer-only candidate using [Development](DEVELOPMENT.md) or download its successful CI artifact. Do not confuse a successful CI artifact with a published GitHub Release. Historical v0.5.0 packages are obsolete pilot artifacts and should not be used for new onboarding.
