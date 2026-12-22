# Datensatzbewertung: HaGRID für feste Gesten

Stand: 22.12.2026. Diese Bewertung bezieht sich auf das Training von MobileNet.

## Eignung und Auswahl

**HaGRID passt zum Training für feste Posen.** Die Zielklassen fist, one, peace, three, four und palm sind bereits vorhanden; hinzu kommt unsere Auffangklasse no_gesture.
Der MediaPipe-Modus zählt auch beliebige Fingerkombinationen. Für den [gemeinsamen Videovergleich](planung.md#versuchsaufbau-des-quantitativen-vergleichs) werden die sechs festen Posen und leere Bildausschnitte verwendet.
Die [Gestenübersicht mit Originalbildern](gesten.md) definiert die Zielposen.

Als Datenbasis ist der geprüfte Ausschnitt [cj-mills/hagrid-sample-30k-384p](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p) ausgewählt, Revision `40b00da827c57b98efb5bc73f5abf49307c713d4`.
Das ZIP-Archiv ist 1.009.688.861 Byte groß und enthält 31.833 Bilddateien. Es enthält JSON-Annotationen mit Handboxen und user_id.
Die automatische Hugging-Face-Ansicht zeigt nur Bild und Ordnerlabel; für Handausschnitte und Personensplits muss das Archiv ausgewertet werden. [Dateien bei geprüfter Revision](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p/tree/40b00da827c57b98efb5bc73f5abf49307c713d4), [öffentliches Datenschema](https://datasets-server.huggingface.co/info?dataset=cj-mills%2Fhagrid-sample-30k-384p).

Die offiziellen Vollversionen sind für unser Zeitbudget unnötig groß. Die aktuelle HaGRIDv2-Version ist etwa 1,5 TB groß; die verlinkte 512px-Version umfasst 119,4 GB. [Offizielle Downloads](https://github.com/hukenovs/hagrid#downloads)

## Eigene Prüfung des Ausschnitts

ZIP-Verzeichnis per HTTP-Teilabruf gelesen und vorhandene Bildnamen mit den Annotationen von sechs Ordnern abgeglichen. Die Annotationen umfassen auch Bilder außerhalb des Ausschnitts, deshalb wurden ausschließlich vorhandene Bilddateien gezählt.

| Ordner | Vorhandene Bilder | Mit Annotation | Verschiedene user_id im Ordner | no_gesture-Handboxen |
| --- | ---: | ---: | ---: | ---: |
| fist | 1.735 | 1.735 | 1.250 | 371 |
| one | 1.778 | 1.778 | 1.174 | 466 |
| peace | 1.769 | 1.769 | 1.284 | 366 |
| three | 1.751 | 1.751 | 1.145 | 445 |
| four | 1.805 | 1.805 | 1.159 | 419 |
| palm | 1.770 | 1.770 | 1.216 | 399 |
| **Summe** | **10.608** | **10.608** | **Nicht addieren: Personen können mehrfach vorkommen** | **2.466** |

Für alle 10.608 abgeglichenen Bilder war eine user_id vorhanden. Das ermöglicht eine Trennung nach Personen.
Bei einem Bild im fist-Ordner fehlt das fist-Label in der Annotation. Deshalb Ordnerlabels nicht ungeprüft als Wahrheit verwenden.
Die 2.466 no_gesture-Boxen sind andere Hände innerhalb der Bilder; sie sind keine Hintergrundbilder ohne Hand und müssen vor Verwendung auf Eignung geprüft werden.

Zunächst wurden die ersten zwei Dateien jedes der sechs Ordner visuell geprüft, insgesamt zwölf Bilder. Anschließend wurden sieben gut erkennbare Originalbilder für die Dokumentation ausgewählt, eines pro Projektklasse.
Die ursprüngliche Sichtprüfung war begrenzt und nicht zufällig. Inzwischen wurden 24 ausgewählte Trainingsausschnitte visuell geprüft, Split-Überschneidungen nach Person/Quellbild/Datei-Hash verhindert und beide Modellvarianten trainiert und ausgewertet. Eine vollständige manuelle Labelprüfung aller Bilder wurde nicht durchgeführt.
Die weiteren zwölf Ordner wurden im Archiv gezählt, aber nicht vollständig anhand ihrer Bilder und Annotationen geprüft.

## Behandlung der Datenrisiken

1. **Auffangklasse.** no_gesture enthält im ausgeführten Versuch 300 klare andere Handposen aus like/dislike/call/rock und 200 Hintergrundbereiche ohne Überschneidung mit gepufferten Handboxen. Die ursprünglichen HaGRID-no_gesture-Hände wurden nicht pauschal übernommen. [HaGRID-Annotationen](https://github.com/hukenovs/hagrid#annotations)
2. **Ähnliche Posen konsistent behandeln.** Die sechs positiven Quelllabels wurden direkt übernommen; nur die vier klar anderen Posen als zusätzliche negative Handklassen verwendet. Bei späterer Erweiterung dürfen ähnliche Zielposen nicht durch pauschale Zuordnung sämtlicher anderer Ordner widersprüchlich negativ werden.
3. **Aufnahmeunterschiede beachten.** In der Sichtprobe waren teils kleine Hände in großen Personenaufnahmen zu sehen. Für die Webcam-Anwendung Handboxen mit Kontext verwenden, unklare Bilder filtern und vergleichbare Kameraregionen auswerten. Das ist eine Folgerung aus der Sichtprobe, keine gemessene Modellleistung.
4. **Datenquelle nicht als Klassenmerkmal anbieten.** Falls eigene Aufnahmen ergänzt werden, auch positive Gesten mit derselben Kamera aufnehmen. Eigene Hintergründe nur als negative Klasse würden Quelle und Klasse unnötig verknüpfen.
5. **Nach Personen trennen.** Erst Personen und Aufnahmeserien auf Training, Validierung und Test verteilen, dann Ausschnitte erzeugen. Dokumentationsbilder und ihre bereits betrachteten Personen nicht zum unabhängigen finalen Test rechnen.

## Ergebnis des Alternativenvergleichs

Fingers bietet Zahlenlabels, ist aber für unsere gewählten RGB-Gesten wegen standardisierter Graustufenaufnahmen weniger passend. Die geringe Nähe zu realen Kameraaufnahmen wird auch in der [FINNger-Studie](https://arxiv.org/html/2105.12281#S3) diskutiert.
Der [Human–Robot-Finger-Counting-Datensatz](https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2021.619504/full) richtet sich stärker an Zahlen 1–5 und bietet für unseren festen Gestensatz keinen erkennbaren Vorteil.
Unter den geprüften Angeboten ist der kleine HaGRID-Ausschnitt der passendste Kompromiss aus Zielklassen, RGB-Aufnahmen, Downloadaufwand und vorhandenen Personenkennungen.

Tatsächlich verwendet wurden 3.500 Beispiele mit 500 Beispielen je Klasse, einschließlich 300 anderen Handposen und 200 Hintergründen. Die ursprüngliche Ordnerstatistik oben beschreibt die Vorprüfung, nicht den Trainingsumfang. Die praktische Bild- und Kamerabewertung steht im [Ergebnisbericht](ergebnisse.md).
