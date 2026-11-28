# Dynamics Demo Studio – Kurzanleitung

Dynamics Demo Studio verfolgt das Ziel, aus einer Kundenwebsite automatisch eine zusammenhängende native Dynamics-Demo in deiner ausgewählten Sandbox vorzubereiten und nach Freigabe zu befüllen. Die aktuelle Version ist ein interner Pilot. Die native Bereitstellung in echten Tenants ist noch nicht end-to-end validiert.

## 1. Einmalig hinzufügen
Erhalte das passende ZIP vom internen Verantwortlichen oder, sofern veröffentlicht und für dich zugänglich, aus [GitHub Releases](https://github.com/ganfer/dynamics-demo-studio/releases). Für die Installation kein Repository-ZIP verwenden.

- Cowork: Plugins > Hinzufügen > Hochladen; das Plugin-ZIP auswählen. Teilen erfolgt über die Plugin-Freigabe, sofern IT dies erlaubt.
- Copilot Chat: das persönliche Skill-ZIP über die Skill-Verwaltung hochladen, sofern diese Funktion verfügbar ist.
- GitHub Copilot: dasselbe Skill-ZIP in einen Ordner dynamics-demo entpacken und unter .github/skills/ im Projekt oder (bei unterstützten lokalen Hosts) ~/.copilot/skills/ ablegen. Siehe [GitHub-Copilot-Anleitung](GITHUB-COPILOT.md).

Du benötigst für einen kompatiblen Copilot-Host weder Python noch einen GitHub-Account. Die IT muss Installation und Freigabe erlauben.

## 2. Demo vorbereiten
Schreibe zum Beispiel:

> Erstelle mir eine Customer Insights Demo für https://example.com im Corporate Design des Kunden.

Ersetze die Beispieladresse durch die Kundenwebsite. In Cowork reicht nach einmaliger Einrichtung auch die URL allein; der Skill bereitet standardmäßig einen nativen Gesamtplan vor. Für Offline-Demos brauchst du keine Dynamics-Verbindung. Der Skill erstellt nach Möglichkeit ein ZIP mit synthetischen Daten, Marketingentwürfen, Demo-Leitfaden und vorbereiteten Konfigurationen. Öffne START-HERE.md im Paket und bei Kampagnen campaign/index.html. Fehlt die Codeausführung, bekommst du die tatsächlich verfügbaren Inhalte statt eines vorgetäuschten ZIPs.

## 3. Optional: in einer Sandbox bereitstellen
Schreibe zusätzlich:

> Lege die unterstützten Sales-Datensätze in meiner Sandbox https://example.crm.dynamics.com an. Marketing-Entwürfe nur offline vorbereiten. Nichts veröffentlichen.

Nutze die konkrete Sandbox-URL. Der Skill begleitet dich beim Verbinden von Microsoft Dataverse in Cowork. Für Journeys gibt es einen separaten experimentellen Vorlagen-zu-Entwurf-Pilot; native Marketing-E-Mails werden über den offiziellen Customer-Outreach-Skill automatisiert erstellt, wenn dieser die Entwurfserstellung unterstützt; andere Marketingobjekte und CI Data werden geführt eingerichtet. Er prüft die Zielumgebung, verfügbare Werkzeuge und Berechtigungen anhand vorhandener Informationen. Erst nach ausdrücklicher Bestätigung des konkreten Importplans und erforderlicher Freigabekarten sind unterstützte native Schreiboperationen vorgesehen.

Beim Tenantwechsel neu verbinden und prüfen. Keine Zugangsdaten im Chat eingeben. Ist ein Schritt nicht möglich, erhältst du Hilfe oder die Offline-Dateien.

## Hilfe und Grenzen
- „Hilf mir, Dynamics Demo Studio für meine Sandbox einzurichten.“ Der Skill zeigt erkannte Blocker, führt durch die Einrichtung und prüft anschließend erneut. Bei IT-Problemen formuliert er eine Supportanfrage.
- „Führe mich durch die native Einrichtung meiner Marketing Forms / Brand Profiles / Events / CI Data.“ Die Konfigurationsrezepte liegen bei einem entsprechend erzeugten Demo-Paket in native-setup/; es sind keine nativen Importdateien. Die Einrichtung bleibt geführt.
- „Plane das Aufräumen meiner Demo.“ Nur mit ursprünglichem Bereitstellungsprotokoll und überprüfbaren Datensätzen. Der Skill erstellt einen separaten Prüfplan; keine automatische Löschung.

Keine echten personenbezogenen Daten, kein Versand und keine Veröffentlichung. Halte Ergebnisse in freigegebener Arbeitsablage. Der Skill darf weder administrative Rechte vergeben noch eine andere Umgebung ungefragt auswählen.

Weitere Details: [Troubleshooting](../.github/skills/dynamics-demo/references/troubleshooting.md), [Native Deployment](../.github/skills/dynamics-demo/references/native-deployment.md), [Provisioning](../.github/skills/dynamics-demo/references/provisioning.md).

Die erzeugten Demo-Leitfäden enthalten kundenspezifische Szenarien und berechnete synthetische Kennzahlen. Die automatische Prüfung bewertet Datenkonsistenz und Paketstruktur, nicht die tatsächliche Website-Recherche oder Darstellung in Outlook. Für die interne Freigabe siehe [1.0-Abnahme](RELEASE-READINESS.md).

## Demo weiterverwenden
Öffne ein früheres, unverändertes Demo-Paket in der freigegebenen Arbeitsablage und bitte den Skill um eine neue Revision, etwa „Ergänze eine Webinar-Kampagne und 200 Kontakte“. Der Skill prüft das Dateiinventar und erzeugt eine neue Batch-ID; vorhandene Dynamics-Datensätze werden nicht verändert. Unter extended-data/ findest du ergänzende logische Sales-, Marketing- und CI-Data-Tabellen. Der separate Journeys-Pilot ist experimentell; automatische E-Mail-Entwurfserstellung ist experimentell; Veröffentlichung und Versand bleiben deaktiviert. Sales bleibt experimentell. Ein neues Cowork-Paket bei Bedarf erneut teilen und die Installation beim Kollegen prüfen.

## Optional: Native Journey und Live-Demo-Status

> Bereite eine Newsletter-Journey für https://example.com vor. Nutze den nativen Journeys-Pilot in meiner isolierten Sandbox und prüfe, ob ein passender dedizierter Journey-Entwurf aus einer geprüften Vorlage erstellt werden kann. Nichts versenden.

Der Skill prüft die offizielle Tool-Schnittstelle, vorhandene native Demo-Vorlage und den Ziel-Tenant. Er erstellt einen exakten Freigabeplan für die dokumentierte Draft-API; die tatsächliche Ausführung hängt vom verfügbaren Cowork-Werkzeug ab. E-Mails werden über den separaten Outreach-Workflow automatisiert als Entwürfe angelegt, sofern unterstützt; Statische Kontaktsegmente und segmentbasierte Journey-Entwürfe werden im separaten Native-First-Pilot koordiniert; Formulare und Events bleiben geführt. Für eine ausdrücklich gewünschte manuelle Aktivierung folgt eine separate Freigabe mit leerem statischem Segment, null berechtigten Empfängern, gesperrtem Versand, Zeitfenster und Stoppprozedur. Du klickst selbst auf Publish; das ist eine Lifecycle-Demo ohne Versand. [Details und Voraussetzungen](../.github/skills/dynamics-demo/references/journeys-pilot.md).

## Marketing-E-Mails direkt anlegen

> Erstelle drei Marketing-E-Mails im Corporate Design von https://example.com und lege sie direkt als Entwürfe in meiner Customer Insights – Journeys Sandbox an. Nicht veröffentlichen oder versenden.

Nach Zielprüfung und Freigabe übernimmt der offizielle Customer-Outreach-Skill in Cowork die Erstellung. Der Skill prüft die tatsächlichen Datensätze; bei fehlender Unterstützung gibt es die HTML-Dateien als Fallback. Kein manuelles Importieren als Standardschritt. [Native E-Mail-Erstellung](../.github/skills/dynamics-demo/references/native-emails.md).

## Standard: Website rein, native Demo vorbereiten

Verbinde den offiziellen Dataverse- und Customer-Insights-Plugin in Cowork mit derselben isolierten Sandbox. Gib die öffentliche Kundenwebsite ein. Der Skill recherchiert, erzeugt eine gemeinsame Demo-Batch und prüft die tatsächlich verfügbaren Schnittstellen. Nach Freigabe des Gesamtplans und erforderlicher Detail-/Hostfreigaben werden unterstützte Sales-Datensätze, E-Mail-Entwürfe, statische Kontaktsegmente und verknüpfte Journey-Entwürfe in Abhängigkeitsreihenfolge angelegt und geprüft. Kein Versand oder automatische Veröffentlichung. Nicht verfügbare Funktionen werden als Blocker ausgewiesen; CI Data, Forms und Events bleiben derzeit geführt. Die Integration ist noch nicht in echten Tenants abgenommen. [Native-First-Workflow](../.github/skills/dynamics-demo/references/native-first.md).

## Realistischere Demoinhalte
Branchenspezifische fiktive Firmennamen mit Batch-Kennung, Produkt-E-Mails mit genehmigten Bildern und Interaktionsverzweigungen sind Teil des neuen Workflows. Für CI Data kann eine einmalig eingerichtete Sandbox Kontakte aus Dataverse über ihren bestehenden Refresh übernehmen; der Skill prüft die tatsächlichen Unified Profiles. [CI Data-Voraussetzungen](../.github/skills/dynamics-demo/references/ci-data-adoption.md). Keine automatische Anlage der Unification-Konfiguration oder Bild-Uploads versprochen.
