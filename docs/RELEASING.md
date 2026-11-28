# Releasing Dynamics Demo Studio

The canonical version is the `version` property of `packaging/manifest.json` (MAJOR.MINOR.PATCH). Keep the app ID stable. Update CHANGELOG.md for user-facing changes.

1. Make changes on a branch and open a PR. Merge after CI passes.
2. On main, bump the manifest version and update the changelog before the next release.
3. Open Actions > Release > Run workflow on main, or push a matching tag (e.g. v0.5.0). The workflow runs the tests, builds the plugin, skill and fictional example, and publishes a GitHub Release with SHA256SUMS.txt. Major version zero is marked pre-release.
4. Verify the release and its assets before sharing with coworkers. The repository is private; distribute ZIP files through approved internal channels or share the Cowork plugin after tenant approval.

The workflow refuses to overwrite existing releases or reuse an existing tag from a manual main run. If publishing fails after draft creation, inspect the draft and its assets in GitHub; do not delete or reuse a published version. For corrections increment the version. No credentials or customer data belong in git or the release.

CI artifacts are for development; do not commit generated ZIPs. Microsoft tenant validation and deployment are separate from software release automation.
