# Dynamics Demo Studio – in drei Schritten
1. Das passende ZIP aus [GitHub Releases](https://github.com/ganfer/dynamics-demo-harness/releases) herunterladen. Bei privatem Repository muss der Besitzer das Paket berechtigten Kollegen bereitstellen. In Copilot Cowork unter Plugins > Hinzufügen > Hochladen das Plugin-ZIP auswählen. Für Kollegen: Plugin auswählen > Teilen > bestimmte Personen > Veröffentlichen. Alternativ im Copilot Chat das persönliche Skill-ZIP hochladen. IT-Freigaben vorausgesetzt.
2. Schreiben: „Erstelle mir eine Dynamics Demo für https://example.com im Corporate Design des Kunden.“ Ersetze die Beispieladresse durch die echte Kundenwebsite.
3. Das generierte Demopaket herunterladen, START-HERE.md und ggf. campaign/index.html öffnen. Alles sind synthetische Daten und Marketingentwürfe. Für direkten Import zusätzlich die Sandbox-URL angeben. Microsoft Dataverse und für Marketing Dynamics 365 Customer Insights in Cowork mit derselben Sandbox verbinden. Den vorgeschlagenen Importplan und die Freigabekarten bestätigen. Die native Erstellung ist experimentell und nur möglich, wenn der Host die nötigen Werkzeuge und eine verifizierbare Sandbox bereitstellt. Sonst erhältst du das Offline-Paket.

Keine CLI und kein GitHub-Zugang erforderlich. Wenn die Codeausführung nicht verfügbar ist, liefert der Skill nur die tatsächlich erzeugbaren Inhalte. Für einen neuen Kunden oder Tenant eine neue Aufgabe beginnen. Keine Kundendaten oder Zugangsdaten in GitHub speichern.

Beispiel: „Erstelle eine Customer Insights Demo für https://example.com und lege die unterstützten Datensätze und E-Mail-Entwürfe in meiner Sandbox https://example.crm.dynamics.com an. Nichts veröffentlichen.“

IT muss die Microsoft-Plugins bereitstellen. Bei jedem Tenantwechsel neu verbinden; keine Zugangsdaten im Chat. Mehr unter [Native Deployment](../.github/skills/dynamics-demo/references/native-deployment.md).

## Wenn etwas nicht funktioniert

Schreibe einfach: „Hilf mir, Dynamics Demo Studio für meine Sandbox einzurichten“ oder „Prüfe die Verbindung zur Demo-Umgebung https://example.crm.dynamics.com.“ Der Skill prüft die verfügbaren Werkzeuge und leitet dich durch die Einrichtung, prüft erneut nach Änderungen und formuliert bei Bedarf eine Anfrage an die zuständige IT. Fehlende Marketing-Werkzeuge blockieren keine ansonsten mögliche Sales-Demo. Für Offline-Demos ist keine Verbindung erforderlich. Ein erfolgreicher Preflight erlaubt noch keine Schreiboperationen.

Weitere Hinweise: [Troubleshooting](../.github/skills/dynamics-demo/references/troubleshooting.md), [Administrator Guide](../.github/skills/dynamics-demo/references/administrator-guide.md).

## Marketing, CI Data und Aufräumen
Der Ordner `native-setup/` enthält die vorbereiteten Konfigurationen für Brand Profiles, Formulare, Events und CI Data. Sage dem Skill: „Führe mich durch die Einrichtung in meiner Sandbox.“ Er erklärt die nativen Schritte und prüft verfügbare Ergebnisse. Diese Konfigurationen sind keine direkt importierbaren Dynamics-Artefakte. Mit „Plane das Aufräumen meiner Demo“ prüft der Skill das ursprüngliche Bereitstellungsprotokoll und erstellt eine separate Löschplanung. Keine automatische Löschung oder Änderung fremder Daten.
