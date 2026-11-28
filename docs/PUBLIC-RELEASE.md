# Public release review — pending owner approval

**Status: public repository; full public release review not recorded as approved.** The owner has requested deployment of the static website. The checklist remains necessary for broader distribution; the owner should restrict visibility if confidentiality or publication rights cannot be established. The MIT software license is separate from this review. This document does not authorize disclosure of confidential material or assert that the project is free of secrets. Public visibility makes historical commits, branches, issues, pull requests, releases and Actions history/logs accessible; copies may persist even if visibility is later reversed. Review the actual GitHub visibility behavior before proceeding: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility.

| Check | Required evidence | Status |
|---|---|---|
| Git history secret scan | Successful Public release audit workflow for the current reviewed candidate, full fetched reachable refs | Pending |
| Manual history/content review | Review commits, branches/tags, author emails, customer identifiers, internal IP/URLs, employee/tenant details, proprietary code and binary assets; Gitleaks is not a privacy scanner | Pending |
| GitHub collaboration and logs | Review issues, PRs including comments/reviews/attachments, Actions logs/artifacts/caches, release assets and notes, wiki/discussions if present; delete or remediate sensitive content under approved process | Pending |
| Ownership | Rights holder and employer approval where applicable, third-party and generated-asset rights reviewed | Pending |
| License | [MIT License](../LICENSE), consistent notices in documentation and installation packages; third-party rights review remains part of ownership review | Added in licensing change; verify candidate |
| Privacy and terms | Approved accessible notices with actual responsible party/support contact, storage/retention and hosting/tool processing disclosures; replace draft status and review manifest links | Pending |
| Governance | Configure public main branch protection, secret scanning/push protection, vulnerability reporting, Dependabot and least-privilege Actions where available | Pending |
| Pilot distribution scope | Explicitly accept pre-release status and published limitations; no live tenant or host readiness claim | Pending |
| Website review | Preview, responsive rendering, keyboard/copy controls, release links and fictional example, no external tracker; after enablement test public download without account | Pending |

## Run the automated history check
Use Actions > Public release audit > Run workflow on main. The workflow checks out full branch/tag history and uses the same checksum-pinned Gitleaks release as CI with all fetched reachable commits. Only a pass/fail outcome and counts are emitted; detailed findings are not uploaded. If it fails, use an authorized local clone and approved remediation process. Rotate exposed credentials before rewriting/removing history. Never paste findings into a public issue or chat. Re-run on the final candidate before making it public.

This does not inspect unfetched/deleted refs, issue/PR bodies and comments, GitHub logs, assets, caches or other storage; it cannot guarantee absence of secrets or proprietary material. Existing CI's snapshot scanner remains separate. Review historical releases before exposure, not just the newest ZIP. If confidentiality cannot be established, keep the original private and consider a separately reviewed clean public repository with authorized source.

## Owner handoff
Record evidence and approver in approved work storage (not sensitive evidence in this repository). Once all pre-publication checks pass, align README/SECURITY/LICENSING/PRIVACY/TERMS with the authorized scope, verify MIT notices and third-party rights, and verify current settings. Only the owner changes visibility via Settings > General > Danger Zone. Activate Pages according to [Website](WEBSITE.md), then verify the public site and downloads. Public pre-release is distinct from the stable 1.0 acceptance gate in [Release readiness](RELEASE-READINESS.md).
