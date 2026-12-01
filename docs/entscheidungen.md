# Bestätigte Entscheidungen

Stand: 01.12.2026. Diese Datei enthält die aktuell gültigen Festlegungen.
Offene technische Vorschläge stehen im [Projektplan](planung.md).

| ID | Entscheidung | Grundlage / Begründung |
| --- | --- | --- |
| D01 | Projektname und Repository: hand-gesture-recognition, theoavgitidis/hand-gesture-recognition. | Vom Nutzer festgelegt. |
| D02 | Zunächst die Planungsphase durchführen. | Auftrag des Nutzers; Daten- und Modellwahl stehen noch aus. |
| D03 | Sieben Klassen: fist, one, peace, three, four, palm und no_gesture. Die sechs festen HaGRID-Posen werden als Faust/0 und 1–5 angezeigt. | Technische Konkretisierung des bestätigten Ziels fester, zum Datensatz passender Gesten. [Definitionen und Bilder](gesten.md) |
| D04 | no_gesture umfasst sonstige Handhaltungen außerhalb der sechs Zielposen sowie Bilder ohne Hand. Daumen-hoch ist ein Negativbeispiel. | Ursprüngliche Definition von „no fist“, angewendet auf die nun festgelegten Gesten. |
| D05 | Budget: 8 Stunden aktive Arbeit insgesamt; zusätzlich bei Bedarf bis zu 16 Stunden Trainingslaufzeit. Abgabe in zwei Wochen. | Zeitvorgabe des Nutzers; genaue Moodle-Frist ist noch offen. |
| D06 | Der Umfang muss in einem vierseitigen Paper erklärbar sein. | Explizite Nutzervorgabe und Prüfungsanforderung; maximal vier Seiten inklusive allem. |
| D07 | Entscheidungen, Planung und späterer Code werden hier dokumentiert, versioniert und gepusht. | Expliziter Auftrag des Nutzers. |
| D08 | Nicht mehr verwendeten Code und veraltete Dokumentation entfernen oder aktualisieren. | Expliziter Auftrag des Nutzers. Für berichtete Experimente benötigte Skripte bleiben verwendete Projektbestandteile. |
| D10 | HaGRID mit festen, zum Datensatz passenden Gesten verwenden. Als Datenbasis dient der bereits geprüfte kleine 30k-Ausschnitt. | Ausdrückliche Entscheidung des Nutzers am 01.12.2026; ersetzt D09 zum allgemeinen Fingerzählen. Der Ausschnitt konkretisiert die zuvor empfohlene kleine HaGRID-Version. |
| D11 | Für jede Klasse ein echtes HaGRID-Bild in die Dokumentation aufnehmen, mit Originalbezeichnung und Quelle. | Ausdrücklicher Auftrag des Nutzers. no_gesture wird durch die andere HaGRID-Pose like illustriert und als eigene Zuordnung gekennzeichnet. |

Ein konkretes Modell, ein Vergleichsexperiment, die genaue Datenauswahl und die Live-Demo sind bislang Vorschläge. Der [Implementierungsplan](implementierung.md) konkretisiert sie als Entwurf; eine Bestätigung der technischen Modellwahl wird damit nicht behauptet. Die aktuelle [Datensatzbewertung](datenbewertung.md) berücksichtigt die festen Zielgesten.
Die Mac-Kamera wurde als mögliche Testquelle besprochen; sie ist noch keine verbindlich festgelegte technische Lösung.
