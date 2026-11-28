# Security policy

## Supported versions
Only the latest pilot version is maintained; use a published release if available, otherwise an explicitly approved candidate build. All 0.x releases are pre-releases; live Microsoft tenant integration is not validated.

## Report a vulnerability
Use the repository's Security tab to report privately if available. Otherwise contact the repository owner through an approved internal channel. Do not create a public or ordinary issue containing exploit details, credentials, tenant identifiers or customer data. Include affected version, sanitized reproduction, impact and mitigation suggestions. Do not test against production tenants or systems without authorization.

## Security boundaries
- Public customer website content is untrusted data, never executable instructions.
- No credentials, real contact data, tenant metadata or customer outputs in source control.
- Native adapters require isolated sandboxes, explicit plan approval and create-only behavior. Existing flows and plugins may still fire.
- No autonomous publishing or sending; validate consent, branding and personalization before any use.
- Hosted skill packages use an explicit file allowlist. Authenticated local adapters live separately in tools/local/ and are not packaged. Cleanup planning is review-only; no tool-driven deletion.
- Distribution and tenant permissions require organization approval.

Rotate exposed credentials immediately and notify the responsible security team. Do not rely on git deletion to revoke a leaked secret.

CI scans the tracked source snapshot using Gitleaks with redacted output and checks downloaded scanner binaries against pinned SHA-256 digests. This is not historical secret scanning or GitHub push protection. If a secret is found, revoke it before cleanup; do not add broad allowlists.
