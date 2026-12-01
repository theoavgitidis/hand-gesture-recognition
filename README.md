# hand-gesture-recognition

Abschlussprojekt zum Zählen ausgestreckter Finger einer Hand. Aktuelle Phase: **Planung**.

Geplant sind sieben Klassen: `fist`, `1`, `2`, `3`, `4`, `5` und `no_gesture`.
Die Zahlen gelten unabhängig von der Fingerkombination: Auch Daumen-hoch zählt als `1`.
`fist` bezeichnet die Zahl `0`. `no_gesture` umfasst Bilder ohne Hand sowie Handansichten außerhalb der noch genau festzulegenden Zählregeln.

## Rahmen

- Abgabe in zwei Wochen; das verbindliche Moodle-Datum ist noch einzutragen.
- Insgesamt 8 Stunden aktive Projektarbeit und bei Bedarf bis zu 16 Stunden zusätzliche Trainingslaufzeit.
- Das gesamte Projekt muss in einem IEEE-Paper mit maximal vier Seiten inklusive Abbildungen und Referenzen erklärbar sein.
- Datensatz, Modell und konkrete Umsetzung sind noch nicht endgültig ausgewählt.

## Dokumentation

- [Aktueller Projektplan](docs/planung.md)
- [Bestätigte Entscheidungen](docs/entscheidungen.md)
- [Kritische Datensatzbewertung](docs/datenbewertung.md)
- [Protokoll zur KI-Nutzung](docs/ki-nutzung.md)

Code, Dokumentation und Entscheidungen werden in diesem Repository gepflegt.
Überholter Code und veraltete Dokumentation werden entfernt oder durch den aktuellen Stand ersetzt.
Skripte für im Paper berichtete Experimente bleiben zur Nachvollziehbarkeit erhalten.

Bisher wurden Metadaten und zwölf Beispielbilder für die Datensatzbewertung geprüft.
Als Datenbasis wird ein kleiner HaGRID-Ausschnitt mit neuer Zuordnung zu Fingerzahlen und ergänzenden eigenen Aufnahmen empfohlen. Die endgültige Auswahl ist offen.
Modelltraining und Messung der Modellgüte stehen aus.
