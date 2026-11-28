# Product website / GitHub Pages

The consultant-facing landing page is in site/. It is deliberately separate from the technical documentation and skill packages. The page is English (with German and English example prompts), responsive, keyboard accessible by design, and uses local CSS, JavaScript and the existing labeled AI concept illustration. There are no analytics, third-party scripts, browser-side API requests or cookies implemented by the page. GitHub hosting and external links have their own policies.

## Preview locally (maintainer only)

From the repository root, choose a new ignored output folder:
```sh
python tools/build_site.py --out output/site-preview
python -m http.server 8080 --bind 127.0.0.1 --directory output/site-preview
```
Open http://127.0.0.1:8080. Without release metadata, the buttons point to the GitHub Releases list instead of inventing an asset URL.

For release-aware preview using approved GitHub CLI authentication:
```sh
mkdir -p output
gh api --paginate --slurp 'repos/ganfer/dynamics-demo-studio/releases?per_page=100' > output/site-releases.json
python tools/build_site.py --releases output/site-releases.json --out output/site-release-preview
```

Only the explicit static files and approved fictional screenshot enter the generated site. No source ZIP, raw release API JSON, private documents, credentials or customer-generated data are copied into the Pages artifact. The release resolver chooses the numerically highest complete published version including pre-releases, verifies the required ZIP asset names and checksums-file presence, labels the actual channel, and constructs canonical download links. It does not verify archive hashes itself; the Release workflow performs that check. If no suitable release exists, use the listing links.

## Publish only after public-release acceptance

Follow [Public release review](PUBLIC-RELEASE.md) first. A repository visibility change is irreversible in practice once copies have been made. Pages is not yet enabled by this change.

After the authorized owner approves the review and switches the repository to public:
1. Open GitHub Settings > Pages > Build and deployment. Choose **GitHub Actions** as Source. Do not publish the entire docs/ directory or repository root.
2. Go to Actions > Website > Run workflow, select main. The workflow checks public visibility, builds from main, and deploys the allowlisted artifact. No additional repository variable is needed.
3. Check the environment deployment URL (expected https://ganfer.github.io/dynamics-demo-studio/). Verify desktop/mobile, copy buttons, all download links without GitHub login, example ZIP, accessibility and notices. Check that the displayed release matches the published assets.
4. After a successful main Release workflow, Website rebuilds from main and refreshes its release selection. Only trusted same-repository main push/manual Release runs trigger deployment; no PR artifacts are consumed. Manual dispatch can refresh the website independently. If visibility becomes private, new deploys are blocked; existing public copies or deployments are not automatically erased. Disable Pages or the Website workflow to stop future publication.

Keep the manifest's existing application ID. Do not switch its privacy/terms URLs to Pages until the approved notices exist at stable accessible URLs and the site is live. Link the [MIT software license](../LICENSE) accurately; do not imply Microsoft certification or approval of professional deployment. See [Repository settings](REPOSITORY-SETUP.md).

## Diagnose a blocked deployment
The preflight job checks the current repository visibility using the GitHub API, main branch and trusted trigger. Open its job summary for the blocked condition. Manual dispatch fails visibly when prerequisites are not met; automatic runs remain non-deploying when blocked. No custom approval variable is required. GitHub Pages must be enabled with GitHub Actions as the source. The preflight does not replace the public release review.

## GitHub Copilot download
Both Copilot Chat and GitHub Copilot cards link to the same verified versioned Skill ZIP. GitHub Copilot uses directory-based installation instead of the Copilot Chat upload UI. The page explains both project and supported local personal paths; see [GitHub Copilot setup](GITHUB-COPILOT.md).
