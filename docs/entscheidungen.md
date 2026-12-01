# Bestätigte Entscheidungen

Stand: 01.12.2026. Diese Datei enthält die aktuell gültigen Festlegungen.
Offene technische Vorschläge stehen im [Projektplan](planung.md).

| ID | Entscheidung | Grundlage / Begründung |
| --- | --- | --- |
| D01 | Projektname und Repository: hand-gesture-recognition, theoavgitidis/hand-gesture-recognition. | Vom Nutzer festgelegt. |
| D02 | Zunächst die Planungsphase durchführen. | Auftrag des Nutzers; Daten- und Modellwahl stehen noch aus. |
| D03 | Sieben Klassen: fist/0, 1, 2, 3, 4, 5, no_gesture. Die Zahl bezeichnet die Anzahl ausgestreckter Finger. | Ursprüngliche Projektidee, präzisiert durch D09. |
| D04 | no_gesture umfasst Bilder ohne Hand und Handansichten außerhalb der definierten Zählaufgabe. Zählbare Fingerkombinationen gehören zu 0–5. Die Regeln für uneindeutige Ansichten sind noch offen. | Klarstellung zu „no fist“ und anschließende Präzisierung auf Fingerzählen. |
| D05 | Budget: 8 Stunden aktive Arbeit insgesamt; zusätzlich bei Bedarf bis zu 16 Stunden Trainingslaufzeit. Abgabe in zwei Wochen. | Zeitvorgabe des Nutzers; genaue Moodle-Frist ist noch offen. |
| D06 | Der Umfang muss in einem vierseitigen Paper erklärbar sein. | Explizite Nutzervorgabe und Prüfungsanforderung; maximal vier Seiten inklusive allem. |
| D07 | Entscheidungen, Planung und späterer Code werden hier dokumentiert, versioniert und gepusht. | Expliziter Auftrag des Nutzers. |
| D08 | Nicht mehr verwendeten Code und veraltete Dokumentation entfernen oder aktualisieren. | Expliziter Auftrag des Nutzers. Für berichtete Experimente benötigte Skripte bleiben verwendete Projektbestandteile. |
| D09 | Finger zählen unabhängig von der Kombination. Daumen-hoch gehört zu 1; weitere Kombinationen mit derselben Anzahl sollen zugelassen werden. | Ausdrückliche Antwort des Nutzers bei der Datensatzbewertung am 01.12.2026. Ersetzt die bisherige Planungsannahme fester Zielgesten. |

Eine ergänzte HaGRID-Teilmenge, ein konkretes Modell, ein Vergleichsexperiment und die Live-Demo sind bislang Vorschläge. Die aktuelle [Datensatzbewertung](datenbewertung.md) berücksichtigt D09.
Die Mac-Kamera wurde als mögliche Testquelle besprochen; sie ist noch keine verbindlich festgelegte technische Lösung.
