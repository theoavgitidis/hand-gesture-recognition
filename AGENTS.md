# Arbeitsregeln für dieses Repository

## Auftrag und Umfang

- Dieses Repository ist die verbindliche Ablage für das Abschlussprojekt.
- Lies vor Änderungen README.md, docs/planung.md und docs/entscheidungen.md.
- Die tatsächlich ausgeführte Umsetzung und Reproduktion sind in docs/implementierung.md beschrieben; Ergebnisse stehen in docs/ergebnisse.md.
- Dokumentiere bestätigte Entscheidungen und ihre Begründung zeitnah.
- Trenne bestätigte Festlegungen, Vorschläge und offene Fragen. Behaupte keine Zustimmung zu Vorschlägen.
- Berücksichtige insgesamt 8 Stunden aktive Arbeit, höchstens 16 Stunden zusätzliche Trainingslaufzeit und ein Paper mit maximal vier Seiten.
- Ziel ist die Erkennung fester HaGRID-Gesten: fist, one, peace, three, four und palm, ergänzt um no_gesture. Die Posen sind in docs/gesten.md mit Originalbildern definiert.
- Die Zahlen 0–5 sind Anzeigenamen für diese festen Posen. Beliebige Fingerkombinationen zu zählen ist kein aktuelles Projektziel; Daumen-hoch ist ein Negativbeispiel.
- Die Implementierung wurde vom Nutzer freigegeben. Der erste Prototyp, beide Trainingsvarianten und die Auswertung sind umgesetzt; das Paper ist noch offen.
- Der finale Test wurde bereits ausgewertet. Neue Modelländerungen als explorative Weiterentwicklung kennzeichnen oder zusätzlich unabhängig prüfen; vorhandene Ergebnisnachweise erhalten.

## Git und Pflege

- Der Nutzer hat Commit und Push projektbezogener Dokumentation und Implementierung in dieses Repository autorisiert.
- Pushe zusammengehörige, geprüfte Änderungen mit verständlichen Commit-Nachrichten.
- Entferne nicht mehr verwendeten Projektcode und veraltete Dokumentation im selben Änderungsschritt wie den Ersatz; korrigiere dabei Links und Beispiele.
- Halte die Dokumentation aktuell, ohne zusätzliche Kopien überholter Pläne anzulegen. Gründe für geänderte Entscheidungen gehören knapp in die aktuelle Dokumentation bzw. den Git-Verlauf.
- Skripte und Konfigurationen für im Paper berichtete Experimente gelten weiterhin als verwendet und bleiben zur Reproduktion erhalten.
- Verändere keine unbeteiligten Dateien oder Nutzeränderungen. Kein Force-Push und kein Umschreiben veröffentlichter Historie.

## Wissenschaftliche Nachvollziehbarkeit

- Pflege docs/ki-nutzung.md für tatsächlich geleistete KI-Unterstützung; das Protokoll ersetzt nicht die vorgeschriebene Erklärung.
- Keine erfundenen Ergebnisse, Trainingsläufe, Quellen, Modellversionen oder Prüfungen.
- Halte Datenquelle, Klassenmapping, Splits, Vorverarbeitung, Konfigurationen und gemessene Ergebnisse aktuell und nachvollziehbar.
- Beachte docs/datenbewertung.md: Die sechs positiven HaGRID-Labels werden direkt übernommen. Die Auffangklasse muss passende andere Handhaltungen und Bilder ohne Hand enthalten.
- Verhindere Überschneidungen von Personen und Aufnahmeserien zwischen Training, Validierung und Test.
- Versioniere keine vollständigen Datensätze, eigenen Kameraaufnahmeserien, Modellgewichte oder Zugangsdaten als gewöhnliche Git-Dateien. Kleine gewünschte Dokumentations- und Datenbeispiele mit Quellen sowie Auswertungstabellen und Abbildungen dürfen ins Repository.
