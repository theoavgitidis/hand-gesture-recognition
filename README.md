# hand-gesture-recognition

Abschlussprojekt zur Erkennung fester statischer Handgesten. Aktuelle Phase: **Planung**.

Die sieben Klassen sind `fist`, `one`, `peace`, `three`, `four`, `palm` und `no_gesture`.
Die sechs Zielposen werden als Faust/0 und 1–5 angezeigt. Ihre Definitionen und je ein echtes HaGRID-Beispiel stehen in der **[Gestenübersicht mit Bildern](docs/gesten.md)**.
`no_gesture` umfasst andere Handhaltungen außerhalb der Zielposen sowie Bilder ohne Hand. Daumen-hoch ist beispielsweise ein Negativbeispiel.

## Rahmen

- Abgabe in zwei Wochen; das verbindliche Moodle-Datum ist noch einzutragen.
- Insgesamt 8 Stunden aktive Projektarbeit und bei Bedarf bis zu 16 Stunden zusätzliche Trainingslaufzeit.
- Das gesamte Projekt muss in einem IEEE-Paper mit maximal vier Seiten inklusive Abbildungen und Referenzen erklärbar sein.
- Datenbasis: [HaGRID-Ausschnitt mit 31.833 Bildern](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p), rund 1 GB. Modell und konkrete Umsetzung sind noch offen.

## Dokumentation

- [Aktueller Projektplan](docs/planung.md)
- [Implementierungsplan](docs/implementierung.md)
- [Bestätigte Entscheidungen](docs/entscheidungen.md)
- [Gestenübersicht mit Originalbildern](docs/gesten.md)
- [Kritische Datensatzbewertung](docs/datenbewertung.md)
- [Protokoll zur KI-Nutzung](docs/ki-nutzung.md)

Code, Dokumentation und Entscheidungen werden in diesem Repository gepflegt.
Überholter Code und veraltete Dokumentation werden entfernt oder durch den aktuellen Stand ersetzt.
Skripte für im Paper berichtete Experimente bleiben zur Nachvollziehbarkeit erhalten.

Bisher wurden Metadaten und Beispielbilder geprüft; sieben unveränderte Originalbilder sind mit Quellen für die Dokumentation enthalten.
Die sechs positiven Gestenlabels werden direkt übernommen. Die Ergänzung der Auffangklasse und die konkrete Datenauswahl stehen noch aus.
Modelltraining und Messung der Modellgüte stehen aus.
Ein ausgearbeiteter Implementierungsvorschlag liegt vor: MobileNetV3-Small als eingefrorener Merkmalsextraktor, ein eigener Klassifikator für sieben Klassen und ein Vergleich mit/ohne Datenaugmentation. Die technische Umsetzung ist noch nicht begonnen.
