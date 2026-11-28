# Scenario planning
Use the business model and actual observable channels to choose relevant scenarios. Describe the audience, business problem, demo story, necessary logical entities, KPIs, and evidence versus assumptions.

- Sales B2B: accounts, buying committee contacts, products, opportunities, opportunity outcomes and pipeline; match buying roles and products to the sector. For B2C use contact-based opportunities.
- Journeys: contacts, events and registrations; suggest customer journeys (welcome, event follow-up, nurture) as designs only. All contact points must be non-routable, no real consent, no live activation. Event registration dates must precede events.
- Data: canonical customer profiles, two source systems, transactions and deliberately duplicated source rows; use truth IDs separately for evaluating unification. Source data should not expose those truth IDs in the actual matching inputs. Propose matching and reconciliation rules and KPIs (e.g. frequency, monetary value, recency). No fabricated claims about actual customer behavior.
- Custom Dataverse: propose tables and relationships from metadata or supplied schema. The current logical generator supports only the logical tables it implements; do not claim arbitrary table generation is implemented.

Default when no volumes provided: up to 20 accounts (B2B/mixed), 100 contacts, 40 opportunities, 3 events, 30 registrations, 200 transactions; choose a small relevant product catalog, 10% extra CRM duplicate rows; B2C zero accounts, contact-based opportunities. Mixed includes both. Set output locale and currency explicitly; generator supports de-DE and en-US name pools and a single configured currency. Choose a 365-day history ending on the supplied as-of date unless another period is requested. Provide a scenario summary, not a claim that a real customer's actual processes or systems are known.

For each scenario populate context.scenarios with title, objective, audience, steps (text array), kpis (text array) and questions (text array). Use concrete sector-specific activities. The guide calculates synthetic pipeline/transaction totals and expected profile count; suggested KPIs are not measured customer performance. Historical event rows are not future schedules.

For richer scenarios read references/demo-session.md. Use `extended-data/` for related Sales and CI Data examples and event timelines; do not claim native import. Select the relevant tables and explain generated RFM, CLV and loyalty assumptions. Set future_events for upcoming webinars rather than using historical event rows.
