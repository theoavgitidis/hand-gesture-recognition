# Festgelegte Gesten mit HaGRID-Beispielen

Stand: 01.12.2026. Diese sieben Klassen gelten für den ursprünglichen MobileNet-Vergleich. Im MediaPipe-Zählmodus sind beliebige Fingerkombinationen möglich und Daumen-hoch zählt als 1.
Die Anzeigen 0–5 bezeichnen die jeweils gezeigte feste Pose. Die Hand darf ihre Position und Größe ändern; andere Fingerkombinationen derselben Anzahl werden nicht automatisch gleichgesetzt.

| Anzeige / Projektklasse | HaGRID-Label und Pose | Unverändertes Originalbild |
| --- | --- | --- |
| **Faust / 0** · fist | fist: geschlossene Faust | <img src="assets/hagrid/fist.jpg" alt="HaGRID fist: geschlossene Faust" width="240"> |
| **1** · one | one: Zeigefinger ausgestreckt, übrige Finger gebeugt | <img src="assets/hagrid/one.jpg" alt="HaGRID one: ausgestreckter Zeigefinger" width="240"> |
| **2** · peace | peace: Zeige- und Mittelfinger als V ausgestreckt | <img src="assets/hagrid/peace.jpg" alt="HaGRID peace: V mit Zeige- und Mittelfinger" width="240"> |
| **3** · three | three: Zeige-, Mittel- und Ringfinger ausgestreckt; Daumen und kleiner Finger gebeugt | <img src="assets/hagrid/three.jpg" alt="HaGRID three: Zeige-, Mittel- und Ringfinger ausgestreckt" width="240"> |
| **4** · four | four: vier lange Finger ausgestreckt, Daumen gebeugt | <img src="assets/hagrid/four.jpg" alt="HaGRID four: vier ausgestreckte Finger mit gebeugtem Daumen" width="240"> |
| **5** · palm | palm: offene Handfläche mit fünf gespreizten Fingern | <img src="assets/hagrid/palm.jpg" alt="HaGRID palm: offene Hand mit fünf gespreizten Fingern" width="240"> |
| **Keine Zielgeste** · no_gesture | Beispiel aus HaGRID like: Daumen hoch. Diese andere Pose ordnen wir unserer Auffangklasse zu. | <img src="assets/hagrid/no_gesture.jpg" alt="HaGRID like: Daumen hoch als Negativbeispiel unserer Klasse no_gesture" width="240"> |

Die letzte Zeile ist ausdrücklich ein Negativbeispiel für unser Projekt: Das ursprüngliche HaGRID-Label lautet like, nicht no_gesture.
Die Auffangklasse des MobileNet-Vergleichs umfasst außerdem Hintergrundausschnitte ohne Hand.
Ähnliche Varianten der Zielposen müssen bei der Auswahl der Trainingsdaten konsistent behandelt werden.

## Herkunft und Verwendung

Alle sieben JPEG-Dateien stammen aus [cj-mills/hagrid-sample-30k-384p](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p), Revision `40b00da827c57b98efb5bc73f5abf49307c713d4`, einer von Christian J. Mills bereitgestellten, auf 384p heruntergerechneten Auswahl aus [HaGRID](https://github.com/hukenovs/hagrid).
Die Bilddateien wurden unverändert aus dem ZIP übernommen. Nur der lokale Dateiname und beim Negativbeispiel die Zuordnung zur Projektklasse wurden angepasst.
Die Anzeigegröße in dieser Dokumentation verändert die gespeicherten Dateien nicht.

[Quellenmanifest mit Originaldateinamen, Annotationen und SHA-256-Prüfsummen](assets/hagrid/sources.json) · [Bildnachweis und Lizenzhinweise](assets/hagrid/NOTICE.md) · [Original-Lizenztext](assets/hagrid/LICENSE-HaGRID.pdf)

Diese Bilder dienen der Definition und Dokumentation. Ihre Bild- und Personenkennungen sind für einen späteren unabhängigen finalen Test auszuschließen, da sie bereits bei der Entwicklung betrachtet wurden.
