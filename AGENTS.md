# Arbeitsregeln für dieses Repository

## Auftrag und Umfang

- Dieses Repository ist die verbindliche Ablage für das Abschlussprojekt.
- Lies vor Änderungen README.md, docs/planung.md und docs/entscheidungen.md.
- Dokumentiere bestätigte Entscheidungen und ihre Begründung zeitnah.
- Trenne bestätigte Festlegungen, Vorschläge und offene Fragen. Behaupte keine Zustimmung zu Vorschlägen.
- Berücksichtige insgesamt 8 Stunden aktive Arbeit, höchstens 16 Stunden zusätzliche Trainingslaufzeit und ein Paper mit maximal vier Seiten.
- Ziel ist das Zählen ausgestreckter Finger unabhängig von der Kombination. Daumen-hoch ist 1; zählbare andere Handgesten dürfen nicht pauschal no_gesture werden.
- Die aktuelle Phase ist Planung. Implementierung und Training folgen nach der Festlegung des Ansatzes.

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
- Dokumentiere später Datenquelle, Klassenmapping, Splits, Vorverarbeitung, Konfigurationen und gemessene Ergebnisse.
- Beachte docs/datenbewertung.md: HaGRID-Gestenlabels und no_gesture-Labels entsprechen nicht unmittelbar unseren Fingerzahlklassen.
- Verhindere Überschneidungen von Personen und Aufnahmeserien zwischen Training, Validierung und Test.
- Versioniere keine vollständigen Datensätze, Kameraaufnahmen, Modellgewichte oder Zugangsdaten als gewöhnliche Git-Dateien. Halte nötige kleine Auswertungstabellen und Abbildungen nachvollziehbar.
