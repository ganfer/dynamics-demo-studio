# Repository governance setup (owner settings)

Repository files cannot activate these account-level settings. Configure in GitHub Settings after CI has reported a successful check.

## main branch rules
Settings > Rules > Rulesets > New branch ruleset (or Settings > Branches > Add branch protection rule).
- Target main, enforce active.
- Require a pull request before merging; require both CI checks named "Quality checks" and "Artifact roundtrip" (select GitHub Actions as its source if available).
- Require branches to be up to date and review conversations resolved.
- Block force pushes and deletions; require linear history if squash/rebase merging is enabled.
- For a solo maintainer, zero required approvals avoids locking the owner out; for team maintenance require one independent human approval and dismiss stale reviews. Avoid broad bypass permissions.
- Restrict merge methods to squash where available; automatically delete merged head branches.
- Consider a separate v* tag ruleset restricting tag updates/deletions, without blocking authorized release creation.

Private repositories require an eligible GitHub plan for protected branches/rulesets. Check the plan and actual available settings.

## Security and Actions
- Enable Dependabot alerts and security updates where offered; version update config is committed.
- Enable dependency graph, secret scanning/push protection and private vulnerability reporting where available for the repository's plan.
- Set default workflow permissions to read-only; release workflow requests contents: write only for publishing. Do not grant Actions permission to approve pull requests.
- Consider immutable releases and an independent release approver where supported.
- Verify repository access and avoid storing customer assets or secrets.
- Configure labels bug, enhancement, documentation, security and dependencies if missing; apply them to PRs for categorized generated release notes.

No administrative setting should be described as active until verified in GitHub.

## Audit snapshot (2026-11-28)
The main branch is unprotected. The rulesets endpoint returned a plan restriction for this private repository. Keep the repository private; use an eligible plan if enforcement is required. Until then follow the PR/CI convention voluntarily. Review the current settings again before claiming enforcement.

## Private repository without paid protection
The owner has chosen to keep the repository private without a paid plan. Use PRs and successful CI voluntarily; the shared quality gate also runs before publishing from main, even for direct pushes. This is not branch protection: someone with write access can alter the workflow itself. Review workflow changes especially carefully. Immutable releases and native secret scanning are optional only if available at no additional cost; no paid service is required by the committed workflows.

## Possible public distribution
The owner is considering a public repository and consultant website, but visibility and license remain unchanged pending [Public release review](PUBLIC-RELEASE.md). After approval, revisit main protection and security features available for public repositories. The Pages workflow is gated by public visibility and PAGES_PUBLIC_APPROVED; no deployment is authorized by this document. See [Website](WEBSITE.md).
