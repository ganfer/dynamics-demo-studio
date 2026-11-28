# Privacy information — pilot, owner review pending

Dynamics Demo Studio is an independently maintained, MIT-licensed project. This notice describes the reviewed source behavior and the current pilot boundaries, not an approved organization-wide privacy assessment.

## Website and downloads

The project landing page is a static GitHub Pages site. The reviewed source contains no analytics integration, advertising, third-party scripts, cookies set by project JavaScript, or form submission. Its clipboard button copies an example prompt locally. GitHub hosts the website, repository and release downloads; GitHub documents that it logs and stores visitor IP addresses for security purposes, including visits by people who are not signed in. See [GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) for that behavior. GitHub also processes access and technical information under its own policies. See [GitHub's General Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). External links lead to their respective providers. This describes the project code, not a guarantee about GitHub infrastructure or browser behavior.

## Skill inputs and data flows

- Offline generation scripts build synthetic data, HTML and ZIPs in the host's working storage. They do not implement a remote service or acquire credentials.
- Website discovery can send public URLs and queries to approved host tools. The hosting Copilot platform and enabled tools process prompts, public website content and generated files according to their own service and organizational policies.
- Optional native deployment uses separately authorized Microsoft connectors and the user's work identity in an independently verified isolated Sandbox. Records and evidence may be retained in Dataverse, Customer Insights and approved work storage. The project does not receive these records through a project-operated backend.
- Customer Insights asset library uploads, when separately authorized, may make images publicly accessible and allow CDN caching outside the selected Azure region. See [Microsoft asset documentation](https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/upload-images-files). Do not upload confidential imagery or assets without appropriate rights and policy approval.

Use fictional contacts, no real contact data, secrets or actual consent. Keep customer-specific inputs and outputs out of this public repository. Tenant metadata, raw readback, approved plans and credentials must not be included in public bug reports.

## Storage, retention and removal

The project has no central user account or project-operated storage service for generated demos. Storage, retention, logging and deletion depend on the selected host, tools, organizational work storage and target environment. Do not assume automatic deletion or a universal retention period. Use approved storage and follow the responsible organization's retention and cleanup process. The current pilot does not automatically delete native records. Contact the relevant organizational administrator for work-environment data requests; use the relevant platform's privacy process for its own services.

## Support and outstanding review

For non-sensitive project questions use [GitHub Issues](https://github.com/ganfer/dynamics-demo-studio/issues). For vulnerabilities follow [SECURITY.md](../SECURITY.md). Do not post personal data, customer details or raw logs publicly. A general project issue is not a confidential privacy-rights channel.

Before professional deployment or finalizing this notice, confirm the actual responsible party/controller for each processing activity, appropriate private privacy contact, actual host/tool terms and data flows, storage and retention settings, lawful basis and any required disclosures. The project owner must review these facts and applicable law; the current notice is not a claim that legal requirements or organizational approvals have been satisfied.
