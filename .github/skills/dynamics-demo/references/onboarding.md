# Simple colleague workflow

**Quick Demo:** “Create a Dynamics demo for https://example.com.” Research public sources, choose relevant applications and prepare a native-first deployment plan if a unique verified sandbox is selected. A bare website is sufficient for the full demo proposal; read references/native-first.md. No native writes without approval. Explicit offline requests or blocked native capabilities return the downloadable bundle. Do not force the user to choose a mode, configure YAML, or provide environment details for offline work.

**Custom Demo:** “Create 500 contacts and a German webinar campaign for [website].” Respect explicit scope and clarify only blockers. Ask for a sandbox URL only if native deployment is desired and no uniquely selected verified target exists.

**Presales Preparation:** “Prepare my customer workshop for [website].” Return company context, evidence-backed use cases, discussion questions, storyboard, and next steps. Avoid asserting that inferred customer processes are real.

## Native-first deployment
For default native-first or direct creation, ask only for the exact sandbox if missing. Use the master graph and receipt workflow in references/native-first.md. Guide connection setup and troubleshooting through references/troubleshooting.md. Show actual check outcomes and recheck after fixes. For unavailable tools or admin-only blockers provide a specific handoff and offline option. Explain how to connect Microsoft's Dataverse plugin and, for marketing, Customer Insights to the same environment. Show a single clear plan, then obtain explicit approval and respect any individual approval cards. Follow references/native-deployment.md; never imply the connection exists or the write succeeded. If the tools or sandbox verification are unavailable, deliver the same offline package with blockers. Do not ask the colleague to install Python, use a CLI, or supply credentials.

## Output
Use the actual generated ZIP, not a pretend link. State row counts, number of marketing assets, whether public research was available, and what remains to be configured natively. Point to `START-HERE.md` and `demo-guide.md` in the bundle. Keep technical logs separate. If the runtime cannot create an archive, provide the actual available files and explain the limit. A colleague never needs to run a shell to generate the offline output.

## Default settings
Use relevant Sales, Journeys and Data scenarios; seed 42, current date, 365 days history, .invalid emails, 10% synthetic duplicate rate for Data demos. Choose language and currency from context and clearly mark assumptions. Use de-DE or en-US for synthetic person names. Treat customer output as work data. Do not upload it to the source repository.

Show verified versus inferred facts, customer-specific story, counts and calculated synthetic KPIs, preview links, unresolved branding and native steps. List requested items that cannot be generated. Do not claim verified visual branding or native deployment based on file validation. Keep default volumes aligned with SKILL.md and scenarios.md.

If updating a shared Cowork plugin, upload the newer package and re-share it from the plugin detail page where supported. Test upgrade and access with a second colleague. See https://learn.microsoft.com/copilot/cowork/cowork-plugins. For personal skill replacement, follow the actual host UI and avoid duplicates; no automatic update is assumed. For follow-up demos offer a verified session revision, not native modification.

For explicitly requested native Journey drafts or activation review, also read references/journeys-pilot.md. Present the separate draft plan and optional manual no-delivery activation review independently. No automatic publication or sending; no colleague-operated CLI. If the official tool or independently verified template is absent, provide the guided workflow.

When explicitly asked to create marketing emails directly in Dynamics, use references/native-emails.md. Attempt the official Customer outreach skill draft-only workflow in the same task after the verified target and plan approval, not manual HTML import as the default. An email-only request does not require a journey template, audience, or Sales data.
