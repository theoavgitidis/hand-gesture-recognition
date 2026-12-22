# Projektbericht zur Paper-Übergabe

**Quantitativer Vergleich von MediaPipe und MobileNetV3-Small zur Erkennung von Handgesten**

Abschlussprojekt Künstliche Intelligenz, DHBW Stuttgart · Stand der Experimente 22.12.2026

Die Implementierung, Modellauswahl und quantitative Auswertung sind abgeschlossen. Dieser Bericht enthält die fachlichen Grundlagen, die Entwicklung der Modelle, den vollständigen Versuchsaufbau, die Resultate, Quellen und Abbildungen für das gemeinsame vierseitige IEEE-Paper. Alle Messwerte stammen aus den dokumentierten Projektläufen. Der Versuchsaufbau und die Modellauswahl wurden vor der finalen Testmessung in Commit [ab7b019](https://github.com/theoavgitidis/hand-gesture-recognition/commit/ab7b019) festgelegt. Die abgeschlossene Implementierung und die Messergebnisse sind im Stand [3019bda](https://github.com/theoavgitidis/hand-gesture-recognition/commit/3019bda) erhalten.

## Inhalt

- [Forschungsfrage und Kernergebnis](#1-forschungsfrage-und-kernergebnis)
- [Zielgesten und Vergleichsaufgabe](#2-zielgesten-und-vergleichsaufgabe)
- [Theoretische Grundlagen und Implementierung](#3-theoretische-grundlagen-und-implementierung)
- [Daten und Stichproben](#4-daten-und-stichproben)
- [Systematische Modellentwicklung und Modellwahl](#5-systematische-modellentwicklung-und-modellwahl)
- [Quantitative Bewertungsmethodik](#6-quantitative-bewertungsmethodik)
- [Ergebnisse](#7-ergebnisse)
- [Fehleranalyse und Diskussion](#8-fehleranalyse-und-diskussion)
- [Abbildungen und Ergebnisnachweise](#9-abbildungen-und-ergebnisnachweise)
- [Reproduktion und technische Abgabe](#10-reproduktion-und-technische-abgabe)
- [Schreibhilfe für vier IEEE-Seiten](#11-schreibhilfe-für-vier-ieee-seiten)
- [Quellen und Literaturverzeichnis](#12-quellen-und-literaturverzeichnis)

## 1. Forschungsfrage und Kernergebnis

**Vorgeschlagener englischer Titel**

*A Quantitative Comparison of Landmark-Based and CNN-Based Hand Gesture Recognition on Images and Videos*

**Forschungsfrage**

Wie unterscheiden sich die Erkennungsgenauigkeit, zeitliche Stabilität und Verarbeitungslatenz eines landmarkbasierten Verfahrens mit MediaPipe und geometrischer Fingerzählung sowie eines feinabgestimmten MobileNetV3-Small, wenn beide dieselben sechs Handposen im identischen Bildausschnitt erkennen sollen?

Die Motivation ist die zuverlässige und schnelle Eingabe von Zahlen mit einer einzelnen Hand, beispielsweise an einer gewöhnlichen Webcam. Beide Ansätze sind für die Verarbeitung von Bildern auf lokalen Geräten geeignet. MediaPipe ermittelt die Geometrie der Hand und unsere Regeln zählen die ausgestreckten Finger. MobileNet lernt die Zuordnung von Pixeln zu Gestenklassen anhand von Trainingsbeispielen. Die Gegenüberstellung prüft, wie sich diese unterschiedlichen Ansätze auf die vorhandenen Bilddaten und auf einen Wechsel zu realen Videoaufnahmen auswirken.

| Zentrales Ergebnis | MediaPipe | MobileNetV3-Small |
| --- | ---: | ---: |
| 420 positive HaGRID-Testbilder neuer Personen | 330/420 (78,57 %) | **397/420 (94,52 %)** |
| 41 externe Videos mit Referenzposen | **36/41 (87,80 %)** | 32/41 (78,05 %) |
| 9 Darstellungen der 4 in eigener Webcam-Aufnahme | 9/9 | 9/9 |
| Mediane Latenz pro Frame, externe Referenzvideos, CPU | **20,11 ms** | 31,94 ms |

Auf dem personengetrennten HaGRID-Test liegt MobileNet um 15,95 Prozentpunkte vorne (gepaartes 95-%-Bootstrap-Konfidenzintervall 11,90–20,00 Prozentpunkte, exakter McNemar-Test p = 1,37 × 10⁻¹³). Auf den ausgewählten externen Videos erreicht MediaPipe 9,76 Prozentpunkte mehr. Die Ergebnisse begründen einen Vorteil von MobileNet unter den HaGRID-Testbedingungen sowie einen beobachteten Vorteil von MediaPipe in der externen Videostichprobe. Die Unterschiede in Datenerfassung und Stichprobengröße sind zentral für die Interpretation.

[Finaler Ergebnisbericht](ergebnisse.md#abschließender-gemeinsamer-vergleich-22122026) · [Messdaten (JSON)](../results/final_comparison/metrics.json) · [Modellauswahl auf der Validierung (JSON)](../results/comparison_selection.json)

## 2. Zielgesten und Vergleichsaufgabe

Die Zielgesten entsprechen sechs bestehenden HaGRID-Labels. Für das Live-Szenario soll die Hand vollständig innerhalb einer vorgegebenen quadratischen Region of Interest (ROI) liegen. Die Handinnenseite ist die Referenzansicht der Pose. Für beide Verfahren wird die Ausgabe auf die Zahlen 0 bis 5 und den Zustand „keine Zahl“ abgebildet.

| Soll-Ausgabe | HaGRID-/MobileNet-Klasse | Vorgegebene Pose |
| --- | --- | --- |
| 0 | `fist` | Sichtbare geschlossene Faust |
| 1 | `one` | Zeigefinger ausgestreckt, übrige Finger gebeugt |
| 2 | `peace` | Zeige- und Mittelfinger ausgestreckt, V-Form |
| 3 | `three` | Zeige-, Mittel- und Ringfinger ausgestreckt, Daumen und kleiner Finger gebeugt |
| 4 | `four` | Vier lange Finger ausgestreckt, typischerweise gespreizt, Daumen gebeugt |
| 5 | `palm` | Offene Hand mit fünf ausgestreckten Fingern |
| Keine Zahl | `no_gesture` / leer | Keine sichtbare Hand im ausgewerteten Quadrat |

Die 0 ist eine sichtbare Hand mit null ausgestreckten Fingern. Das leere Bild ist ein eigener Zielzustand. Für das MobileNet-Training umfasst `no_gesture` zusätzlich andere Handhaltungen aus `like`, `dislike`, `call` und `rock`. Die gemeinsame Evaluation verwendet die sechs festen Posen und leere Quadrate, da MediaPipe durch seine Zählregel auch anderen Fingerkombinationen Zahlen zuordnet. Eine beliebige Kombination von Fingern kann im separaten MediaPipe-Modus ausgewertet werden. Der gemeinsame Benchmark prüft die statischen Handformen in vorgegebenen Bildregionen und Zeitabschnitten.

[Gestenübersicht mit HaGRID-Originalbildern](gesten.md) · [Bildquelle und Lizenz](assets/hagrid/NOTICE.md) · [Projektentscheidungen](entscheidungen.md)

## 3. Theoretische Grundlagen und Implementierung

### 3.1 Landmarkbasierter Ansatz mit MediaPipe

MediaPipe Hands ist eine für lokale Echtzeitverarbeitung entwickelte Hand-Tracking-Pipeline. Die veröffentlichte Architektur besteht aus einem Handflächendetektor zur Lokalisierung eines Handbereichs und einem Netz zur Schätzung von 21 dreidimensionalen Hand-Landmarks. Im Videomodus kann MediaPipe die Lokalisierung aus dem vorherigen Frame nutzen und bei Bedarf erneut detektieren. Die Hand-Landmarker-API stellt Bildkoordinaten, 3D-Weltkoordinaten und Informationen zur erkannten Hand bereit. [Zhang et al., 2020, Quelle 1](https://arxiv.org/abs/2006.10214), [Google AI Edge, Quelle 2](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker).

Wir verwenden den vortrainierten MediaPipe Tasks Hand Landmarker, Modellvariante FP16, Version 1. Die eigentliche Fingerzählung haben wir projektspezifisch als deterministische geometrische Regel umgesetzt. Die Modellkonfiguration nutzt den CPU-Delegate, bis zu zwei erkannte Hände und jeweils 0,5 als Mindestkonfidenz für Erkennung, Handpräsenz und Tracking. Eine einzelne Hand mit gültigen Landmarks liefert eine Zahl. Die Ausgabezustände `no_hand`, `multiple_hands` und `uncertain` werden bei der gemeinsamen Bewertung als „keine Zahl“ behandelt.

Die Fingerregel arbeitet in normalisierten 3D-Weltkoordinaten. Sei `p_i` der Weltkoordinatenvektor des Landmarks i. Punkt 0 ist das Handgelenk. Die Punkte 5 und 17 liegen am Ansatz des Zeige- bzw. kleinen Fingers (MCP-Gelenke). Mit `w = ||p_5 - p_17||` wird die Handbreite als Bezugsgröße verwendet. Alle Punkte werden durch die Abbildung `q_i = (p_i - p_0) / w` größen- und translationsnormalisiert. Ein Gelenkwinkel wird über das normierte Skalarprodukt der beiden angrenzenden Segmente berechnet. Die Winkel und relativen Distanzen sind invariant gegenüber einer gemeinsamen starren Drehung und Skalierung der 3D-Punkte.

**Vier lange Finger.** Für jeden Finger werden die Punkte MCP (Fingeransatz), PIP (mittleres Gelenk), DIP (äußeres Gelenk) und Fingerspitze ausgewertet.

| Geometrische Bedingung | Grenzwert |
| --- | ---: |
| Winkel MCP–PIP–DIP | ≥ 135° |
| Winkel PIP–DIP–Fingerspitze | ≥ 120° |
| Abstand Spitze zum Handgelenk / Abstand PIP zum Handgelenk | ≥ 1,05 |

Ein langer Finger wird als ausgestreckt gezählt, wenn alle drei Bedingungen erfüllt sind.

**Daumen.** Zur Berücksichtigung seiner anderen Anatomie verwendet die Regel den Winkel an den Punkten 2–3–4, die Entfernung der Daumenspitze zum Zeigefingeransatz und zwei gerichtete Projektionen. Die normierte Achse `u = q_5 - q_17` zeigt zur Daumenseite der Hand.

| Geometrische Bedingung | Grenzwert |
| --- | ---: |
| Winkel 2–3–4 | ≥ 138° |
| Abstand Daumenspitze zum Zeigefingeransatz, `‖q_4 - q_5‖` | ≥ 0,62 |
| Projektion `(q_4 - q_5) · u` | ≥ 0,10 |
| Projektion `(q_4 - q_2) · u` | ≥ 0,15 |

Eine zusätzliche Pinzettengriffregel verhindert das Zählen eines an den Zeigefinger angelegten Daumens. Sie greift bei gebeugtem Zeigefinger, normiertem 3D-Abstand zwischen Daumen- und Zeigefingerspitze < 0,76 und einem 2D-Pixelabstand der Spitzen von höchstens 0,24-mal dem größeren Wert aus projizierter Handbreite und Handgelenk-Mittelfingeransatz-Distanz. Die ausgegebene Zahl ist die Summe der fünf binären Fingerentscheidungen. Die Regel kann mit linken und rechten Händen arbeiten, da die Achse durch die Handpunkte selbst festgelegt wird.

Die Grenzen sind empirisch ausgewählte Projektparameter. Die Modellgewichte des Landmarkers bleiben vortrainiert, die neun Regelkombinationen werden auf gemeinsamen HaGRID-Validierungsquadraten bewertet. Die Geometrie und die Kandidatenauswahl sind in [gesture/finger_count.py](../gesture/finger_count.py), [gesture/select_comparison.py](../gesture/select_comparison.py) und [gesture/comparison_models.py](../gesture/comparison_models.py) implementiert. Die genaue Datei des Landmarkers und ihre Prüfsumme stehen in Abschnitt 10.

### 3.2 CNN-basierter Ansatz mit MobileNetV3-Small

MobileNetV3 ist eine für effiziente Bildverarbeitung konzipierte Familie von Convolutional Neural Networks. Die Architektur kombiniert unter anderem Depthwise-Separable Convolutions (eine räumliche Faltung pro Kanal, gefolgt von einer 1×1-Faltung zur Kanalkombination), Inverted-Residual-Blöcke, Squeeze-and-Excitation zur kanalspezifischen Gewichtung und die effiziente h-swish-Aktivierung. Diese Bausteine reduzieren den Rechenaufwand bei der Merkmalsextraktion. Die Small-Variante ist für ein begrenztes Rechenbudget ausgelegt und eignet sich für den Vergleich auf einem Laptop. [Howard et al., ICCV 2019, Quelle 3](https://arxiv.org/abs/1905.02244).

Wir verwenden die TorchVision-Implementierung `mobilenet_v3_small` mit `MobileNet_V3_Small_Weights.IMAGENET1K_V1`. Die Gewichte wurden bereits für die Bildklassifikation auf ImageNet gelernt. Transfer Learning ermöglicht, den vortrainierten Merkmalsextraktor für die sieben Projektklassen weiterzuverwenden und schrittweise an Handgesten anzupassen. [TorchVision-Modellreferenz, Quelle 4](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.mobilenet_v3_small.html), [ImageNet, Deng et al., Quelle 12](https://doi.org/10.1109/CVPR.2009.5206848).

Unser Klassifikator ersetzt den ursprünglichen ImageNet-Kopf. Das folgende Schema zeigt die finale Architektur von der Vorverarbeitung bis zur Klassifikation.

```text
RGB-Quadrat → 224 × 224 → ImageNet-Normalisierung
  → MobileNetV3-Small features (13 Blöcke/Module)
  → Global Average Pooling → 576 Merkmale
  → Linear(576, 128) → ReLU → Dropout(0.2)
  → Linear(128, 7) → Softmax → Klasse mit höchster Wahrscheinlichkeit
```

Der ursprüngliche Projektkopf war eine lineare Schicht `Linear(576,7)` mit 4.039 Parametern. Der finale Kopf hat 74.759 Parameter, das gesamte angepasste Netz 1.001.767 Parameter. Während des finalen Fine-Tunings werden der Kopf und die letzten sechs Einträge der Feature-Schichtfolge freigegeben (863.015 trainierbare Parameter, rund 86 % des angepassten Netzes). Der Vergleichslauf mit vollständigem Fine-Tuning optimiert alle 1.001.767 Parameter. Die Auswahl der sieben Klassen erfolgt per Argmax über die Softmax-Wahrscheinlichkeiten. `no_gesture` ist eine gelernte Klasse. Der Parameter `score` im Export ist ihre bzw. die Wahrscheinlichkeit der jeweils ausgewählten Klasse. Die Messung verwendet die unveränderte Argmax-Ausgabe.

**Vorverarbeitung.** OpenCV-Daten werden von BGR nach RGB konvertiert. Rechteckige Trainingsausschnitte werden unter Erhaltung des Seitenverhältnisses mit dem neutralen RGB-Wert (127, 127, 127) quadratisch ergänzt. Die Bilder werden mit bilinearer Interpolation auf 224 × 224 Pixel skaliert und in Tensoren im Wertebereich [0, 1] umgewandelt. Es folgt die ImageNet-Normalisierung pro Kanal mit Mittelwert (0,485, 0,456, 0,406) und Standardabweichung (0,229, 0,224, 0,225). Die Vergleichsquadrate sind bereits quadratisch. Beide Systeme erhalten den gleichen geometrischen Bildinhalt, die anschließende Verarbeitung erfolgt modellspezifisch.

**Lernen.** Für die sieben Klassen verwenden wir die kategorielle Kreuzentropie `L = -log(p_y)`, wobei `p_y` die Softmax-Wahrscheinlichkeit der wahren Klasse ist. Optimiert wird mit AdamW, einem Adam-Optimierer mit entkoppeltem Weight Decay. Zunächst werden nur Kopfschichten trainiert. Später passen wir ausgewählte Backbone-Gewichte bei kleinerer Lernrate an. [Loshchilov und Hutter, ICLR 2019, Quelle 13](https://arxiv.org/abs/1711.05101).

Die Umsetzung steht in [gesture/model.py](../gesture/model.py), [gesture/data.py](../gesture/data.py) und [gesture/train.py](../gesture/train.py). Die tatsächliche Entwicklung und alle Hyperparameter des finalen Trainings sind in Abschnitt 5 angegeben.

## 4. Daten und Stichproben

### 4.1 HaGRID als Trainingsgrundlage

HaGRID (HAnd Gesture Recognition Image Dataset) besteht aus RGB-Aufnahmen von Handgesten und stellt unter anderem Handboxen, Gestenlabels und Personenkennungen zur Verfügung. Die sechs benötigten positiven Labels existieren direkt im Datensatz. Für unser Zeitbudget haben wir den heruntergerechneten 384p-Ausschnitt `cj-mills/hagrid-sample-30k-384p` gewählt. Das ZIP enthält 31.833 Bilddateien sowie JSON-Annotationen. Seine Größe beträgt 1.009.688.861 Byte. Die Revision ist `40b00da827c57b98efb5bc73f5abf49307c713d4`. Die projektinternen Labels werden aus den tatsächlichen Handannotationen abgeleitet. [Kapitanov et al., WACV 2024, Quelle 5](https://arxiv.org/abs/2206.08219), [konkret verwendeter Datenstand, Quelle 6](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p/tree/40b00da827c57b98efb5bc73f5abf49307c713d4).

Für die ursprünglichen Versuche wurden 3.500 Ausschnitte mit jeweils 500 Beispielen pro Klasse gewählt. Die Personen werden anhand eines deterministischen Hashs aus Seed 42 und der anonymen Datensatz-Personenkennung `user_id` den Splits zugeordnet. Die Auswahl der Ausschnitte folgt den Quoten 70/15/15 %. Alle Ausschnitte einer Person oder eines Quellbilds gehören demselben Split. Zusätzlich wird die SHA-256-Prüfsumme der Quelldatei auf Überschneidungen geprüft. Für die positiven Trainingsbeispiele muss die kürzere Handboxseite mindestens 48 Pixel umfassen. Die Handbox wird um 20 % ihrer Breite bzw. Höhe an jedem Rand erweitert und an den Quellbildgrenzen begrenzt. Die Auffangklasse wurde aus 300 deutlich anderen Handposen und 200 Hintergrundbereichen ohne Überschneidung mit gepufferten Handboxen gebildet.

| Ursprünglicher Split | Ausschnitte je Klasse | Gesamt | Verschiedene Personenkennungen |
| --- | ---: | ---: | ---: |
| Training | 350 | 2.450 | 1.413 |
| Validierung | 75 | 525 | 311 |
| Historischer Test | 75 | 525 | 320 |
| Gesamt | 500 | 3.500 | 2.044 |

Der historische Test umfasst alle sieben MobileNet-Trainingsklassen, einschließlich 45 anderer Handhaltungen und 30 leerer Quadrate. Er gehört zu den früheren MobileNet-Versuchen. Für den abschließenden Vergleich wurde eine neue Stichprobe verwendet (Abschnitt 4.3).

Im Verlauf der Entwicklung wurde der Trainingspool um 2.062 Beispiele aus 1.922 weiteren Quellbildern und 688 zusätzlichen Personen erweitert. Die Erweiterung ist auf den Trainingssplit begrenzt und überschneidet sich weder mit den Validierungs- und Testpersonen noch mit deren Quelldateien. Der finale Fine-Tuning-Pool umfasst insgesamt 4.512 Beispiele von 2.101 Personenkennungen.

| Klasse | Ursprüngliches Training | Ergänzung | Finaler Trainingspool |
| --- | ---: | ---: | ---: |
| fist | 350 | 211 | 561 |
| one | 350 | 47 | 397 |
| peace | 350 | 206 | 556 |
| three | 350 | 164 | 514 |
| four | 350 | 407 | 757 |
| palm | 350 | 677 | 1.027 |
| no_gesture | 350 | 350 | 700 |
| Gesamt | 2.450 | 2.062 | 4.512 |

Die 700 negativen Trainingsbeispiele enthalten 420 andere Handposen und 280 Hintergründe. Die Klassenquoten des Samplers sorgen im späteren Fine-Tuning für ausgeglichene Ziehungen pro Epoche trotz unterschiedlich großer Klassenpools.

[Datensatzbewertung](datenbewertung.md) · [Basisindex und Personenaufteilung](../metadata/manifest.csv) · [Datenstatistik](../metadata/dataset_summary.json) · [Zusatzindex](../metadata/training_expansion.csv) · [Zusatzstatistik](../metadata/training_expansion.json)

### 4.2 Gemeinsame Validierung

Bei den ersten Versuchen lagen die Hände häufig sehr groß in den ausgeschnittenen Bildern. Die Webcam verwendet ein festes Quadrat mit zusätzlichem Hintergrund. Daher wurde für die finale Modellwahl aus der ursprünglichen HaGRID-Validierung eine gemeinsame, kameraähnliche Quadratstichprobe erstellt.

Die sechs Zielposen werden jeweils mit einem möglichst 1,5-mal so großen Quadrat wie der längeren Seite der annotierten Handbox ausgeschnitten. Das Quadrat wird innerhalb des Bilds platziert, soweit dies geometrisch möglich ist. Die kürzere Seite der annotierten Hand muss mindestens 24 Pixel, die längere mindestens 48 Pixel umfassen. Weitere annotierte Hände dürfen die ROI nicht schneiden. Hintergrundquadrate sind handfrei gemäß den vorhandenen Handboxen. Die Crop-Routine unterstützt neutrale Ergänzung bei über den Bildrand reichenden Quadraten, bei den tatsächlich ausgewählten Test- und Validierungsbeispielen wurde keine solche Ergänzung benötigt.

Der gemeinsame Validierungsindex enthält 478 Bilder von 288 Personenkennungen, davon 448 positive Posen und 30 Hintergründe. Die Klassenzahlen für 0, 1, 2 und 3 sind jeweils 75, für 4 und 5 jeweils 74. Aus der 525er-Validierung entfielen 45 andere Handposen aufgrund der Definition der gemeinsamen Aufgabe und zwei positive Bilder wegen der neuen Geometriekriterien.

Alle zehn gespeicherten MobileNet-Kandidaten und neun MediaPipe-Regelvarianten werden auf denselben 478 Quadraten ausgewertet. Der gemeinsame Auswahlwert ist der Macro-F1 über alle sieben Zustände, bei Gleichstand die Accuracy und anschließend die Reihenfolge der Kandidaten.

### 4.3 Neuer personengetrennter HaGRID-Test

Der unabhängige Bildtest umfasst **490 Beispiele aus 490 vorher unbenutzten HaGRID-Personenkennungen**, je 70 Beispiele für die sechs Zahlen und 70 Hintergründe. Jedes Bild liefert eine Hauptentscheidung. Die Auswahl folgt denselben geometrischen Kriterien wie die gemeinsame Validierung. Personenkennungen, Quellbildkennungen und Quelldatei-Prüfsummen wurden gegen den historischen Trainings-, Validierungs-, Test- und Zusatzindex sowie die verwendeten Dokumentationsbilder geprüft.

Die kleinste verfügbare Klasse (Faust) enthielt 72 noch geeignete Personen. Deshalb wurde eine Quote von 70 pro Zustand gewählt. Die Zuordnung von Personen zu Klassen erfolgte mit Seed 42 über einen Maximalfluss im bipartiten Zuordnungsgraphen, damit alle sieben Quoten gleichzeitig erfüllt werden und pro Person höchstens ein Beispiel eingeht. Die Indizes sind fixiert und wurden bytegenau reproduziert.

[Gemeinsame Validierung (CSV)](../metadata/comparison_validation.csv) · [Neuer Holdout (CSV)](../metadata/comparison_holdout.csv) · [Auswahlparameter und Prüfsummen](../metadata/comparison_squares.json) · [gesture/benchmark_data.py](../gesture/benchmark_data.py)

### 4.4 Externe Videos

Für den Transfer auf tatsächliche Videoaufnahmen wurden zwei weitere Datensätze benutzt. WLASL (Word-Level American Sign Language) enthält RGB-Videos einzelner Gebärden mit Metadaten zu Gebärde und Person. ASL Citizen ist ein mit Einwilligung der Teilnehmenden erhobener Videodatensatz für isolierte Gebärdenerkennung. Für unsere Aufgabe wurden aus den Gebärden ausschließlich Zeitintervalle gewählt, in denen eine einzelne Hand eine zur Projektdefinition passende statische Fingerstellung zeigt. Beispielsweise liefern die ASL-Buchstaben S, V und W passende Formen für 0, 2 und 3. Die Originalbezeichnung der Gebärde ist bei WLASL im Quellenindex vermerkt. [Li et al., WACV 2020, Quelle 7](https://arxiv.org/abs/1910.11006), [Desai et al., NeurIPS 2023, Quelle 9](https://proceedings.neurips.cc/paper_files/paper/2023/hash/f29cf8f8b4996a4a453ef366cf496354-Abstract-Datasets_and_Benchmarks.html).

WLASL wurde über den gepinnten Hugging-Face-Mirror von Voxel51 bezogen (Revision `3cf8daaac08088798f539d62fa511028bf5e6fd0`, Quelle 8). Die Dateien aus ASL Citizen stammen aus der offiziellen Bereitstellung. Alle verwendeten externen Aufnahmen und Intervalle wurden **visuell vor dem Ausführen der Modelle** ausgewählt. Kriterien waren die passende Fingerstellung, sichtbare Handinnenseite, vollständige Hand innerhalb eines festen Quadrats, Dekodierbarkeit und tatsächlich unterschiedliche aufeinanderfolgende Videoframes. Die Anfangs- und Endframes sind inklusive Framegrenzen mit nullbasiertem Index. Die Bounding Region wird pro Video einmalig als `x,y,side` in Pixeln gespeichert.

| Quelle und Auswahl | 0 | 1 | 2 | 3 | 4 | 5 | Gesamt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| WLASL, Standardpose | 5 | 5 | 6 | 7 | 0 | 8 | 31 |
| ASL Citizen, Standardpose | 0 | 0 | 0 | 0 | 10 | 0 | 10 |
| **Externe Referenzvideos** | **5** | **5** | **6** | **7** | **10** | **8** | **41** |
| WLASL, B-Handform als Vierervariante | 0 | 0 | 0 | 0 | 3 | 0 | 3 |

Die 31 WLASL-Referenzvideos stammen von 17 WLASL-Personenkennungen, die zehn ASL-Citizen-Videos von zehn dortigen Personenkennungen. Damit ergeben sich 27 datensatzinterne Personenkennungen. Die tatsächliche Identität über die beiden Datensätze hinweg ist unbekannt. Die ASL-Citizen-Videos zur 4 umfassen zwei aus der Gebärde `FOUR` und acht aus `FOURTH`.

Bei der Auswahl wurde festgestellt, dass die ASL-B-Handform die vier langen Finger dicht zusammenführt. In einer Sichtprobe von 42 zufällig ausgewählten HaGRID-Trainingsausschnitten zur Klasse `four` (Seed 42) waren die Finger dagegen überwiegend gespreizt. Die drei WLASL-B-Videos dienen deshalb als zusätzliche Robustheitsstichprobe. Die 41 Standardposen bilden den primären externen Videotest. Insgesamt wurden in der anfänglichen und ergänzenden Recherche 100 + 172 WLASL-Kandidaten sowie 32 ASL-Citizen-FOUR- und 31 FOURTH-Kandidaten betrachtet. Die Auswahl erfolgte nach der definierten Pose und der Sichtbarkeit der Hand.

[Veröffentlichter WLASL-Index](../metadata/comparison_videos.csv) · [Datenbeschaffung, Posenwahl und Metadaten](../metadata/README.md#eingefrorene-indizes-für-den-abschließenden-vergleich) · [WLASL-Originalprojekt](https://github.com/dxli94/WLASL) · [ASL Citizen, Projektseite](https://www.microsoft.com/en-us/research/project/asl-citizen/)

### 4.5 Eigene Webcam-Aufnahme

Für eine praxisnahe Prüfung wurde zusätzlich eine Aufnahme durch ein Teammitglied erstellt. Unser Aufnahmeprogramm `gesture.record` und die Live-Erkennung verwenden dieselbe ROI-Berechnung. Das zentrierte Quadrat besitzt eine Seitenlänge von 65 % der kürzeren Bildseite. Das Programm zeigt das Quadrat in der Vorschau, speichert das vollständige Kamerabild als MP4 und dokumentiert ROI, Pose und tatsächliche Frame-Zeitpunkte in einer JSON-Begleitdatei. Dadurch kann das aufgenommene Material mit beiden Modellen unter identischen Ausschnittbedingungen ausgewertet werden.

Die tatsächlich verwendete Aufnahme enthält 1.560 Frames bei 1.920 × 1.080 Pixeln und dauert ungefähr 54 Sekunden. Ihre ROI liegt bei `x=609, y=189, side=702` Pixeln. Visuell wurden neun klar erkennbare Darstellungen der 4 sowie sechs Abschnitte mit leerem Quadrat markiert. Alle Abschnitte stammen von derselben Person und derselben Aufnahme. 425 Frames der positiven Intervalle und 304 Frames der leeren Intervalle werden ausgewertet.

Der Videoimport `gesture.compare_video` kann eigene Aufnahmen automatisch mit den gespeicherten ROI-Koordinaten öffnen. Bei externen Dateien können die Koordinaten explizit angegeben werden. Beide Methoden erscheinen gemeinsam in einem Fenster oder können ihre Vorhersagen in eine CSV exportieren. Das ist die programmierte Grundlage der quantitativen Videoevaluation. [Aufnahme](../gesture/record.py) · [ROI-Berechnung](../gesture/roi.py) · [Videoimport](../gesture/compare_video.py) · [OpenCV-Video-Dokumentation, Quelle 11](https://docs.opencv.org/4.x/dd/d43/tutorial_py_video_display.html).

### 4.6 Gesamtumfang des finalen Tests

| Teilstichprobe | Hauptentscheidungen | Positiv | Leer | Ausgewertete Frames/Bilder |
| --- | ---: | ---: | ---: | ---: |
| HaGRID, neuer Bildholdout | 490 | 420 | 70 | 490 |
| Externe Standardvideos | 41 | 41 | 0 | 533 |
| Externe Vierervariante | 3 | 3 | 0 | 46 |
| Eigene Webcam | 15 | 9 | 6 | 729 |
| Gesamt | **549** | **473** | **76** | **1.798** |

Die 59 Videoabschnitte setzen sich aus 41 Standardvideos, drei Robustheitsvideos und 15 Intervallen einer eigenen Aufnahme zusammen. Das Paper sollte die vier Stichproben mit ihrem jeweiligen Umfang angeben. Die HaGRID-Bildstichprobe bildet den großen personengetrennten Test, externe Videos prüfen den Wechsel der Datenquelle und die eigene Aufnahme prüft das konkrete Aufnahmeszenario für die 4. Die Frames innerhalb eines Poseintervalls stellen zeitlich abhängige Beobachtungen dar.

## 5. Systematische Modellentwicklung und Modellwahl

Die Vorversuche sind relevant für das Paper, weil die Aufgabenstellung die systematische Modellentwicklung besonders stark gewichtet. Die Entwicklung verlief von einem eingefrorenen Merkmalsextraktor über die Anpassung des Klassifikationskopfs hin zu kamerabezogenem Training und Fine-Tuning. Geometrische Schwellen wurden für den finalen MediaPipe-Vergleich abgestimmt.

### 5.1 MobileNet-Vorversuche

| Entwicklungsschritt und Motivation | Beobachtung auf den damaligen Auswertungsdaten |
| --- | --- |
| Baseline, linearer Kopf, zehn Epochen | Validierung 0,7666 Macro-F1 und 76,95 % Accuracy, historischer 525er-Test 81,33 % Accuracy |
| Gleiches Modell mit Rotation ±10° und Helligkeits-/Kontrastvariation 0,15 | Validierung 0,7398 Macro-F1, historischer Test 79,43 %. Die milde Augmentation verbesserte diesen ersten Lauf nicht. |
| Linearer Kopf, 30 Epochen | 80,76 % Accuracy auf den ursprünglichen 525 Validierungsbildern |
| Zusätzliche verborgene Schicht (128 Einheiten), 30 Epochen | 83,24 % auf den ursprünglichen 525 Validierungsbildern |
| Training mit unterschiedlichen echten Quadratkontexten | Bei derselben Stichprobe von 178 Validierungsbildern stieg die Accuracy auf weiten Quadraten von 18,0 % (MLP) auf 59,0 % (Kontextmodell). |
| Zusätzliche Achsenversätze von ±10 % der Quadratseite | Bei 204 Validierungsbildern und vier diagonalen Testpositionen pro Bild stieg die Accuracy von 64,6 % auf 68,9 %. |
| Erweiterung von 2.450 auf 4.512 Trainingsexemplare | Die Accuracy auf den normalen 525 Validierungsbildern stieg von 81,71 % auf 83,24 %. Die korrekte Erkennung der 3 sank dabei von 56/75 auf 45/75. |
| Kontrollversuch mit 1.898 Zusatzbeispielen, nach Entfernen der 164 neuen Dreierbeispiele | 83,81 % Accuracy auf den normalen Validierungsbildern, 51/75 korrekte Dreier. Auf den diagonal versetzten Dreieransichten 39/80 gegenüber 29/80 im vollständig erweiterten Lauf. |
| Teilweises und vollständiges Fine-Tuning mit neuer gemeinsamer Validierung | Finale Verbesserung auf den gemeinsamen kameraähnlichen Quadraten, siehe Abschnitt 5.3. |

Die ursprüngliche Baseline und Augmentationsvariante nutzen identische Splits und Kopfinitialisierung, einen eingefrorenen Backbone und AdamW mit Lernrate 0,001, Weight Decay 0,0001, Batchgröße 32 sowie Seed 42. Die ersten beiden Trainingsläufe dauerten 51,34 bzw. 63,73 Sekunden auf MPS. Die längeren Läufe behalten den Backbone zunächst eingefroren und verwenden die Zwischenspeicherung der Features. Die Auswahl des jeweils besten Checkpoints beruht bei den ersten beiden Läufen auf Validierungs-Macro-F1, bei den längeren Kopf- und Kontextläufen auf Validierungs-Accuracy, jeweils gefolgt vom niedrigeren Validierungsverlust. Alle damaligen Experimente und bedingten Stichproben sind in [ergebnisse.md](ergebnisse.md#bildklassifikation) dokumentiert.

Die ROI-Versuche wurden durch die qualitativ beobachteten Erkennungsprobleme in der Webcam motiviert. Ein gut klassifizierter enger Handausschnitt garantiert noch keine gleich gute Erkennung bei großem Hintergrund und wechselnder Handposition. Die subjektiven Live-Eindrücke dienten zur Entwicklung. Die quantitativ gelabelte Webcam-Auswertung steht in Abschnitt 7.

### 5.2 Training mit kameraähnlichen Bildansichten

Um die Abweichung zwischen den ursprünglichen Handausschnitten und dem festen Webcam-Quadrat zu verkleinern, werden aus dem HaGRID-Originalbild mehrere Ansichten erzeugt. Die Faktoren beziehen sich auf die längere Seite des ursprünglichen gepufferten Trainingsausschnitts.

- Die ursprüngliche Ansicht bleibt im Trainingspool.
- Zwei zentrierte Quadrate mit Seitenfaktoren 1,0 und 1,7 variieren den Hintergrundanteil.
- Vier weitere Quadrate mit Seitenfaktor 1,35 und jeweils 10 % Versatz auf einer Achse variieren die Position der Hand im Quadrat.
- Ein Quadrat ist zulässig, wenn es vollständig im Originalbild liegt, den ursprünglichen Ausschnitt enthält und keine zweite annotierte Hand schneidet. Bei ungültiger Geometrie wird die ursprüngliche Ansicht eingesetzt. Für handfreie Hintergrundbeispiele dient der ursprüngliche Ausschnitt ebenfalls als Rückfallansicht.

Das Kontext- und Positionstraining verwendet so echten Hintergrund aus dem jeweiligen Originalbild. Sieben mögliche Ansichten pro Trainingsbeispiel ergeben beim erweiterten Pool 31.584 Ansichten. Diese stammen aus 4.512 Beispielen und werden entsprechend der Klassenquoten gezogen. [gesture/context.py](../gesture/context.py) · [Training und Sampling](../gesture/train.py) · [Entwicklung der ROI-Experimente](ergebnisse.md#einfluss-des-bildausschnitts)

### 5.3 Abschließendes Fine-Tuning

Beide Fine-Tuning-Läufe starten vom selben Checkpoint `camera-position-30` mit dem 128er-MLP-Kopf. Sie erhalten denselben erweiterten Trainingspool, dieselbe Validierung, dieselbe Zahl an Optimierungsschritten und denselben Seed. Dadurch ist der Umfang der freigegebenen Backbone-Module die zentrale Variation zwischen diesen beiden Läufen.

| Hyperparameter / Einstellung | Beide finalen Fine-Tuning-Läufe |
| --- | --- |
| Backbone / Gewichte | MobileNetV3-Small, ImageNet IMAGENET1K_V1, aus `camera-position-30` |
| Trainingspool | 4.512 Ausschnitte, 31.584 mögliche Ansichten |
| Sampling pro Epoche | 4.900 Ansichten ohne Zurücklegen innerhalb der Klassen-/Negativtypquoten, 700 je Klasse |
| Validierung | 478 gemeinsame Quadrate |
| Epochendauer | 12 Epochen je Lauf |
| Batchgröße | 32 (letzter Batch ggf. kleiner) |
| Optimiererschritte | 154 pro Epoche, 1.848 insgesamt je Lauf |
| Loss / Optimierer | Cross-Entropy / AdamW |
| Lernrate Kopf | 0,0003 (3 × 10⁻⁴) |
| Lernrate freigegebener Backbone | 0,0001 (10⁻⁴) |
| Weight Decay | 0,0001 (10⁻⁴) |
| Trainingsaugmentation | Rotation ±10°, ColorJitter Helligkeit und Kontrast je 0,15, horizontale Spiegelung |
| Batch Normalization | Laufstatistiken eingefroren |
| Seed / DataLoader-Worker | 42 / 0 |
| Beschleunigung | Apple M3, PyTorch MPS |
| Bester Checkpoint je Lauf | Höchster Validierungs-Macro-F1, bei Gleichstand niedrigster Validierungsverlust |

| Fine-Tuning-Variante | Trainierbare Parameter | Beste Epoche | Zeit auf MPS |
| --- | ---: | ---: | ---: |
| Letzte 6 Feature-Module und Kopf | 863.015 | 12 | 228,5 s |
| Alle 13 Feature-Module und Kopf | 1.001.767 | 10 | 247,1 s |

Die beiden zusätzlichen Fine-Tuning-Läufe benötigten zusammen rund 7 Minuten 56 Sekunden. Die nachfolgenden Vergleichsmessungen wurden auf der CPU ausgeführt.

[Trainingsprotokoll Teil-Fine-Tuning](../results/comparison-finetune-last6/training.json) · [Trainingsprotokoll vollständiges Fine-Tuning](../results/comparison-finetune-all/training.json) · [Epochenmetriken Teil-Fine-Tuning](../results/comparison-finetune-last6/history.csv) · [Epochenmetriken vollständiges Fine-Tuning](../results/comparison-finetune-all/history.csv)

### 5.4 Auswahl auf derselben 478er-Validierung

Um die über die gesamte Entwicklung entstandenen Checkpoints quantitativ vergleichbar zu machen, wurden alle zehn Kandidaten erneut auf der gemeinsamen Validierung gemessen.

| MobileNet-Kandidat | Accuracy | Macro-F1 |
| --- | ---: | ---: |
| Baseline | 47,70 % | 0,4577 |
| Augmentation | 43,51 % | 0,4044 |
| Linear 30 | 50,42 % | 0,4833 |
| MLP 30 | 53,35 % | 0,5183 |
| Kamera-Kontext | 72,80 % | 0,7307 |
| Kamera-Position | 72,80 % | 0,7324 |
| Kamera-Position, mehr Daten | 75,73 % | 0,7593 |
| Kamera-Position, mehr Daten ohne neue Dreier | 73,64 % | 0,7375 |
| **Fine-Tuning der letzten sechs Module (`comparison-finetune-last6`)** | **96,03 %** | **0,9597** |
| Fine-Tuning des gesamten Backbones | 95,61 % | 0,9569 |

Das Teil-Fine-Tuning gewinnt anhand des gemeinsamen Macro-F1. Der geringe Abstand zwischen den beiden Fine-Tuning-Läufen von rund 0,42 Prozentpunkten Accuracy ist ein Auswahlbefund mit einem Seed. Die historische Accuracy von 81,33 % und die gemeinsame Validierungs-Accuracy von 47,70 % der Baseline stammen aus unterschiedlich vorbereiteten Stichproben. Der Vergleich innerhalb dieser Tabelle ist durch identische Validierungsquadrate aussagekräftig.

### 5.5 Auswahl der MediaPipe-Regelvariante

Die ursprüngliche Daumen- und Fingergeometrie war zuvor auf einer kleinen Sichtprobe sowie in einem geführten Kameraversuch mit beliebigen Fingerkombinationen entwickelt worden. Im geführten Versuch am 01.12.2026 stimmten 28 von 31 erfassten Zählungen (90,3 %). Eine Pose wurde übersprungen und das leere Bild nur bei einem separaten technischen Test geprüft. Die tatsächlich gehaltenen Posen lassen sich ohne gespeicherte Bilder im Nachhinein nicht überprüfen. Dieser Versuch dokumentiert die frühe Entwicklung der Regeln.

Für den abschließenden Vergleich werden je drei Varianten der vier langen Finger und des Daumens kombiniert, insgesamt neun Varianten.

| Lange Finger | PIP-Winkel | DIP-Winkel | Spitze/PIP-Abstandsverhältnis |
| --- | ---: | ---: | ---: |
| Original | 145° | 128° | 1,10 |
| Lockerer (ausgewählt) | 135° | 120° | 1,05 |
| Strenger | 155° | 140° | 1,15 |

| Daumen | Winkel | Abstand | Seitengrenze | Richtungsgrenze |
| --- | ---: | ---: | ---: | ---: |
| Original (ausgewählt) | 138° | 0,62 | 0,10 | 0,15 |
| Lockerer | 130° | 0,56 | 0,05 | 0,10 |
| Strenger | 145° | 0,68 | 0,18 | 0,20 |

Das vortrainierte Landmark-Modell ist bei allen neun Kombinationen dasselbe. Die ursprüngliche Regel erreicht auf den 478 Quadraten 81,59 % Accuracy und 0,8098 Macro-F1. Die ausgewählte Kombination `fingers_relaxed_thumb_original` verbessert die Werte auf 82,43 % und 0,8172. Die finale Auswahl sowohl bei MediaPipe als auch bei MobileNet erfolgte ausschließlich anhand dieser Validierung und wurde vor der Testausführung fixiert.

[Modellauswahl mit sämtlichen Kandidaten und Parametern](../results/comparison_selection.json) · [Früher MediaPipe-Versuch](ergebnisse.md#fingerzählen-mit-mediapipe) · [Validierungsentwicklung (Vektor-PDF)](../results/final_comparison/figures/validation_development.pdf) · [Fine-Tuning-Lernkurven (Vektor-PDF)](../results/final_comparison/figures/fine_tuning_curves.pdf)

## 6. Quantitative Bewertungsmethodik

### 6.1 Gemeinsames Messprotokoll

Die beiden Verfahren bekommen pro Versuch exakt dieselben RGB-Bildinhalte innerhalb der ROI. Bei den Einzelbildern wird MediaPipe im IMAGE-Modus verwendet. Bei Videos wird das statische Poseintervall vom Anfang bis zum Ende in zeitlicher Reihenfolge dekodiert. MediaPipe läuft dabei im VIDEO-Modus mit einem neu initialisierten Tracker pro Intervall. MobileNet klassifiziert jeden Frame einzeln. Der Tracker kann innerhalb eines Intervalls Informationen vorangegangener Frames nutzen. Dieses Verhalten entspricht den beiden jeweiligen Verarbeitungspipelines.

Für beide Verfahren wird je Bild bzw. Poseintervall eine Hauptentscheidung exportiert. Bei Videos wird hierfür der Frame gewählt, dessen Zeitstempel dem zeitlichen Mittelpunkt zwischen erstem und letztem Frame am nächsten ist. Bei Gleichstand wird der frühere Frame verwendet. Die Zeitstempel stammen aus der JSON-Datei der eigenen Aufnahme bzw. werden aus der Frame-Nummer und der nominalen Bildrate externer Videos berechnet. Jeder Clip trägt dadurch genau eine Hauptentscheidung unabhängig von seiner Länge. Die Vorhersagen sämtlicher Intervallframes erlauben zusätzlich die Messung der Frame-Accuracy und zeitlichen Stabilität.

### 6.2 Definition der Metriken

| Messgröße | Umsetzung und Bedeutung |
| --- | --- |
| Positive Accuracy | Anzahl der korrekt vorhergesagten Zahlen geteilt durch Anzahl der positiven Hauptversuche (Gesten 0–5). Eine ausbleibende Zahl zählt bei einer erwarteten Zahl als Fehler. |
| Recall je Geste | Korrekte Vorhersagen der jeweiligen Zahl geteilt durch die Anzahl der Soll-Beispiele dieser Zahl. |
| Macro-Recall | Arithmetischer Mittelwert der Recalls der vorhandenen positiven Klassen. Bei ungleichen Klassenumfängen erhält jede Klasse dasselbe Gewicht. |
| Macro-F1 | Arithmetischer Mittelwert der klassenspezifischen F1-Werte, mit `F1 = 2TP / (2TP + FP + FN)`. Die Klassen mit vorhandenen Soll-Beispielen gehen in den Mittelwert ein. Beim HaGRID-Test sind dies sieben Zustände inklusive leer. |
| Falsche Zahlen in leeren ROIs (False Positive Rate) | Anzahl der leeren Hauptversuche mit ausgegebener Zahl geteilt durch die Anzahl der leeren Hauptversuche. |
| Confusion Matrix | Zeilen sind erwartete Zahlen/Zustände, Spalten die Vorhersagen. Die Diagonale enthält die korrekten Vorhersagen. Der siebte Zustand steht für „keine Zahl“. |
| Mittlere Frame-Accuracy je positivem Clip | Pro Intervall Anteil korrekt erkannter Frames, anschließend Mittelwert über die positiven Intervalle. Jeder Clip erhält dasselbe Gewicht. |
| Wechselrate pro Sekunde | Anzahl der Wechsel zwischen zwei aufeinanderfolgenden vorhergesagten Zahlen bzw. „keine Zahl“ geteilt durch die Intervallzeit in Sekunden. |
| Latenz | Median und 95. Perzentil der gemeinsam gemessenen Verarbeitungszeit pro Frame in Millisekunden. |

Die Stabilitätsmessung berücksichtigt nur positive Intervalle mit mindestens fünf Frames und mindestens 0,25 Sekunden zwischen dem ersten und letzten Frame. Die Wechselrate erfasst auch Wechsel zu bzw. von „keine Zahl“. Eine konstant falsche Vorhersage kann eine niedrige Wechselrate erzeugen. Deshalb wird Stabilität gemeinsam mit der Genauigkeit interpretiert. Der Median kennzeichnet den typischen Latenzwert, das 95. Perzentil die obere Verarbeitungslatenz für rund 95 % der gemessenen Frames. [Metrikimplementierung](../gesture/benchmark_metrics.py) · [scikit-learn F1-Dokumentation, Quelle 17](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html)

### 6.3 Statistische Auswertung

Für die 420 positiven HaGRID-Bilder liegt je eine gepaarte Erfolgsbeobachtung beider Systeme vor. Jedes Bild gehört zu einer anderen vorher unbenutzten Person. Drei statistische Größen ergänzen die Punktwerte.

- 95-%-Wilson-Konfidenzintervall für jede einzelne positive Accuracy. Es verwendet den Binomialanteil mit z ≈ 1,96. [Wilson, 1927, Quelle 14](https://doi.org/10.1080/01621459.1927.10502953)
- Gepaarter, nach den sechs Zahlen stratifizierter Bootstrap zur Schätzung des 95-%-Konfidenzintervalls der Accuracy-Differenz. Pro Wiederholung werden innerhalb jeder Klasse 70 gepaarte Entscheidungszeilen mit Zurücklegen gezogen. Dadurch bleibt die Klassenverteilung erhalten und beide Modellresultate eines Bildes bleiben gekoppelt. Das Intervall sind das 2,5. und 97,5. Perzentil von 10.000 Wiederholungen mit Seed 42. [Efron, 1979, Quelle 15](https://doi.org/10.1214/aos/1176344552)
- Zweiseitiger exakter McNemar-Test für gepaarte Bernoulli-Entscheidungen. Nur die discordanten Fälle (MediaPipe korrekt/MobileNet falsch bzw. umgekehrt) gehen in den Binomialtest mit Nullhypothese p = 0,5 ein. [McNemar, 1947, Quelle 16](https://doi.org/10.1007/BF02295996), [SciPy-Binomialtest, Quelle 18](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html).

Die Konfidenzintervalle beziehen sich auf die Teststichprobe unter den Annahmen unabhängiger Personenbeobachtungen und auf die fixierten Checkpoints. Die 41 externen Videos stammen teilweise von denselben Personen, die eigene Aufnahme vollständig von einer Person. Ihre Ergebnisse werden deskriptiv mit Trefferzahlen, Anteilen und Stabilität berichtet. Frames innerhalb eines Videos sind korreliert.

### 6.4 Latenzmessung und technische Vergleichsbedingungen

Die finalen Inferenzmessungen erfolgten auf einem Apple M3 mit 16 GB Arbeitsspeicher (macOS 15.6.1, arm64). Beide Verfahren laufen auf der CPU. PyTorch nutzt vier Threads, MediaPipe verwendet den CPU-Delegate (XNNPACK). Die Zeitmessung beginnt beim Aufruf der jeweiligen Verarbeitung eines bereits extrahierten ROI-Frames und endet mit der fertigen Vorhersage. Sie umfasst Farbkonvertierung, modellspezifische Eingabevorbereitung, Netzverarbeitung, Ausgabeklassifikation bzw. Fingergeometrie. Video-Decoding, ROI-Extraktion, Modellinitialisierung und Bildschirmrendering liegen außerhalb des Zeitfensters. Vor der Messung werden beide Pipelines fünfmal mit einem neutralen Bild aufgewärmt. Die Reihenfolge der Messung wechselt zwischen den Bildfällen bzw. Videoabschnitten. Die Latenzen sind Wall-Clock-Zeiten (`perf_counter_ns`). Die End-to-End-Bildrate einer interaktiven Anwendung hängt zusätzlich von Kamera, Dekodierung und Darstellung ab.

[Benchmark-Implementierung](../gesture/benchmark.py) · [Gemessene Umgebung und Provenienz](../results/final_comparison/metrics.json)

## 7. Ergebnisse

### 7.1 Hauptentscheidungen und Fehler in leeren Quadraten

| Teststichprobe / Metrik | MediaPipe | MobileNetV3-Small |
| --- | ---: | ---: |
| HaGRID, positive Accuracy (n=420) | 78,57 % (330/420) | **94,52 % (397/420)** |
| HaGRID, 95-%-Wilson-KI | 74,40–82,23 % | 91,92–96,32 % |
| HaGRID, Macro-F1 (7 Zustände) | 0,8214 | **0,9530** |
| HaGRID, falsche Zahl bei leer (n=70) | 1/70 (1,43 %) | 0/70 (0 %) |
| Externe Referenzvideo-Accuracy (n=41) | **87,80 % (36/41)** | 78,05 % (32/41) |
| Externe Referenzvideos, Macro-Recall (6 Posen) | **87,70 %** | 79,29 % |
| Externe Referenzvideos, Macro-F1 (6 Posen) | 0,8813 | 0,7793 |
| WLASL-Teil der Referenzvideos (n=31) | 26/31 (83,87 %) | 24/31 (77,42 %) |
| ASL-Citizen-Teil der Referenzvideos, nur 4 (n=10) | 10/10 | 8/10 |
| WLASL, enge Vierervariante (n=3) | 3/3 | 1/3 |
| Eigene Aufnahme, 4 (n=9) | 9/9 | 9/9 |
| Eigene Aufnahme, falsche Zahl bei leer (n=6) | 0/6 | 0/6 |

Zusätzlich ließen sich aus den exportierten Trefferzahlen die Accuracy über alle 490 HaGRID-Quadrate inklusive leer ableiten. MediaPipe erreicht 399/490 = 81,43 %, MobileNet 467/490 = 95,31 %. Für die Hauptaussage verwenden wir die definierte positive Accuracy und geben die False Positive Rate separat an. Auf dem balancierten positiven HaGRID-Test ist der Macro-Recall der sechs Zahlen identisch zur positiven Accuracy.

Die gepaarte Auswertung auf den 420 HaGRID-Bildern und 41 externen Hauptentscheidungen liefert die folgenden Trefferzahlen.

| Paarweises Ergebnis | HaGRID (n=420) | Externe Referenzvideos (n=41) |
| --- | ---: | ---: |
| Beide korrekt | 319 | 27 |
| Nur MediaPipe korrekt | 11 | 9 |
| Nur MobileNet korrekt | 78 | 5 |
| Beide falsch | 12 | 0 |

Für HaGRID ergibt sich der Unterschied MobileNet minus MediaPipe zu (78 − 11)/420 = **+15,95 Prozentpunkten**, gepaartes 95-%-Bootstrap-KI **+11,90 bis +20,00 Prozentpunkte**. Der exakte McNemar-Test auf den 89 discordanten Fällen ergibt **p = 1,37 × 10⁻¹³**. Damit zeigen die beiden eingefrorenen Pipelines auf diesem neuen HaGRID-Holdout einen statistisch abgesicherten Unterschied. Bei den externen Videos liegt MediaPipe deskriptiv um (9 − 5)/41 = 9,76 Prozentpunkte vorne.

### 7.2 Recall nach Handpose

| Zahl | HaGRID MediaPipe | HaGRID MobileNet | Externe Videos MediaPipe | Externe Videos MobileNet |
| --- | ---: | ---: | ---: | ---: |
| 0 | 52/70 (74,29 %) | 70/70 (100 %) | 5/5 | 5/5 |
| 1 | 50/70 (71,43 %) | 67/70 (95,71 %) | 5/5 | 3/5 |
| 2 | 54/70 (77,14 %) | 65/70 (92,86 %) | 5/6 | 6/6 |
| 3 | 44/70 (62,86 %) | 61/70 (87,14 %) | 3/7 | 6/7 |
| 4 | 63/70 (90,00 %) | 66/70 (94,29 %) | 10/10 | 8/10 |
| 5 | 67/70 (95,71 %) | 68/70 (97,14 %) | 8/8 | 4/8 |

![Recall beider Verfahren pro Geste auf dem HaGRID-Holdout und externen Videos](../results/final_comparison/figures/recall_by_pose.png)

Die Klassenstichproben sind im HaGRID-Test gleich groß. Die sechs externen Klassen besitzen unterschiedliche Stichprobengrößen (5, 5, 6, 7, 10, 8). Deshalb sind dort die absoluten Trefferzahlen zusammen mit dem Macro-Recall besonders wichtig. Die vollständigen Konfusionsmatrizen einschließlich Zustand „keine Zahl“ befinden sich in den [HaGRID-Verwechslungsmatrizen](../results/final_comparison/figures/confusion_hagrid_holdout.pdf) und den [Video-Verwechslungsmatrizen](../results/final_comparison/figures/confusion_external_standard.pdf).

### 7.3 Stabilität und Latenz

| Metrik | MediaPipe | MobileNetV3-Small |
| --- | ---: | ---: |
| Externe Referenzvideos, mittlere Frame-Accuracy je Clip | 88,69 % | 79,08 % |
| Externe Referenzvideos, mittlere Wechsel/s (29 Abschnitte) | 0,48 | 1,56 |
| Externe Referenzvideos, Median Wechsel/s | 0,00 | 0,00 |
| Eigene Webcam, mittlere Frame-Accuracy je Viererabschnitt | 97,47 % | 100 % |
| Eigene Webcam, mittlere Wechsel/s (8 Abschnitte) | 0,62 | 0,00 |
| HaGRID, Latenz Median / P95 | 19,93 / 20,23 ms | 30,76 / 31,74 ms |
| Externe Referenzvideos, Latenz Median / P95 | 20,11 / 28,74 ms | 31,94 / 34,83 ms |
| Eigene Webcam, Latenz Median / P95 | 20,39 / 20,87 ms | 39,62 / 40,33 ms |

Bei den 29 für die Stabilitätsrate hinreichend langen externen Posesequenzen ist der Median der Wechselrate bei beiden Systemen null. Der höhere mittlere Wert von MobileNet zeigt, dass einzelne Abschnitte stärker schwanken. Beide Verfahren liefern auf allen neun eigenen Vierer-Intervallen die richtige Hauptentscheidung. MediaPipe gab in vier der 425 positiven Webcam-Frames `multiple_hands` aus und zählte zweimal 3. MobileNet erkannte die 4 in sämtlichen 425 Frames. In allen 304 leeren Webcam-Frames lieferten beide Systeme keine Zahl.

Bei den drei zusätzlich getesteten eng zusammenliegenden Viererposen erreichte MediaPipe 3/3 Hauptentscheidungen und 100 % mittlere Frame-Accuracy. MobileNet erreichte 1/3 und 10,42 % mittlere Frame-Accuracy. Die mittlere Wechselrate liegt hier bei 0,00 vs. 7,20 Wechseln/s (n=3). Das Ergebnis ist ein kleiner ergänzender Robustheitsbefund.

Die vollständigen Zahlen einschließlich Mittelwerten, Klassenzahlen, Zuständen, Konfusionsmatrizen und Messumgebung sind als [metrics.json](../results/final_comparison/metrics.json) und [summary.csv](../results/final_comparison/summary.csv) verfügbar.

## 8. Fehleranalyse und Diskussion

### 8.1 Beobachtete Fehler und mögliche Ursachen

| Befund | Interpretation für das Paper |
| --- | --- |
| Von 90 positiven HaGRID-Fehlern bei MediaPipe lieferten 62 keine Zahl (61-mal keine Hand, einmal mehrere Hände). | Bei einem Verfahren mit vorgeschalteter Landmark-Erkennung ist die Verfügbarkeit gültiger Handpunkte eine zusätzliche Fehlerquelle. Erst nach erfolgreicher Landmark-Schätzung kann die geometrische Auswertung korrekt zählen. |
| Median der Quadratseitenlänge 96 Pixel bei MediaPipe-`no_hand`, 105 Pixel bei erkannter Hand. Sichtprobe von acht Detektionsfehlern zeigt u.a. kleine, unscharfe, kontrastarme und hinterleuchtete Hände. | Geringe Detailauflösung und schwierige Lichtbedingungen sind plausible Einflussfaktoren. Der Größenbefund ist eine deskriptive Beobachtung, ohne isolierte Kausalprüfung. |
| Alle 14 HaGRID-Verwechslungen 3 → 4 von MediaPipe und alle vier entsprechenden externen Verwechslungen zählen zusätzlich den kleinen Finger. | Die geschätzten Gelenkpunkte bzw. Grenzwerte für diesen Finger sind eine konkrete Schwachstelle. Die Sichtprüfung einer Teilmenge von acht HaGRID-Fällen bestätigte die beabsichtigte Dreierpose. |
| MobileNet verwechselt im HaGRID-Test vor allem benachbarte Zahlen. Bei der offenen Hand sind im externen Test nur 4/8 Versuche korrekt. | Bei ähnlichen Fingerstellungen können differenzierende Bildmerkmale unklar sein. Der Leistungsrückgang bei externen Posen belegt einen beobachteten Transferverlust zwischen den ausgewerteten Quellen. |
| Bei der engen Vierervariante ist MediaPipe in 3/3 und MobileNet in 1/3 Versuchen korrekt. | Die Zählregel nutzt einzelne Fingergeometrien, während MobileNet aus den Erscheinungsbildern des HaGRID-Trainingspools gelernt hat. Die geringe Stichprobe liefert einen Hinweis auf die Flexibilität des landmarkbasierten Ansatzes bei dieser Pose. |
| MediaPipe lieferte einmal eine 4 in einem HaGRID-Hintergrund. | Die Sichtprüfung zeigte einen Arm und Kleidung ohne sichtbare Hand. Der Detektionsfehler kann eine falsche Zahl auslösen. |
| Eigene Webcam-Serie der 4 ist für beide am Mittelpunkt korrekt, mit höherer Frame-Stabilität bei MobileNet. | Beide Verfahren funktionieren in der getesteten Aufnahmesituation zuverlässig am Hauptmesspunkt. Die Stabilitätsmetrik macht kurzfristige Fehler von MediaPipe sichtbar. |

Die gemeinsame Validierung zeigt den Nutzen der Anpassung des MobileNet-Trainings an größere Kamerakontexte und Handpositionsänderungen sowie des anschließenden Fine-Tunings. Der vorab fixierte neue HaGRID-Test bestätigt dort den Genauigkeitsvorteil. MediaPipe erzielt unter den ausgewählten externen Videoaufnahmen die höhere positive Accuracy und läuft bei den gemessenen CPU-Bedingungen schneller. Diese Ergebnisse lassen sich als empirischer Trade-off zwischen domänenspezifischer Klassifikation, Übertragung auf andere Bildquellen und Rechenzeit diskutieren.

### 8.2 Grenzen der Aussagekraft

- **Geltungsbereich der Gesten.** Die gemeinsame Aufgabe umfasst sechs feste Posen sowie leere Bildbereiche. Andere Kombinationen, teilweise verdeckte Hände, Übergänge zwischen Gesten, mehrere Hände und freie automatische Handlokalisierung wären weitere Untersuchungsaufgaben.
- **Bildtest und Personen.** Der HaGRID-Holdout ist auf Projektebene personen- und quellbildgetrennt, stammt aber aus derselben heruntergerechneten Datensatzdistribution wie die Trainingsbilder. Zur tatsächlichen Überschneidung mit den externen Trainingsdaten der vortrainierten Netze fehlen vollständige Herkunftsangaben.
- **Externe Videos.** Die 41 Videos bilden eine gezielte, visuell ausgewählte Stichprobe (convenience sample) mit unterschiedlichen Klassenumfängen, 27 datensatzinternen Personenkennungen und teilweise wiederkehrenden Personen. Die 4 stammt im Referenztest vollständig aus ASL Citizen. Klasse, Aufnahmequelle und Aufnahmesituation sind somit teilweise gekoppelt.
- **Handposition und Zeitpunkt.** Die manuell definierten ROIs stellen beiden Systemen die Handposition bereit, und die Poseintervalle setzen bekannte Zeitabschnitte voraus. Die teils kurzen externen Intervalle ermöglichen nur begrenzte Aussagen zur langfristigen Stabilität.
- **Eigene Kamera.** Die 15 Hauptentscheidungen entstammen nur einer Aufnahmeserie einer Person (neun Vierer und sechs leer). Ein vollständiger quantitativer Nachweis für alle sechs Gesten in einer Webcam-Nutzung würde zusätzliche Personen, Sitzungen und andere Beleuchtungen erfordern.
- **Labels und Auswahl.** Die HaGRID-Labels und Boxen wurden anhand ihrer Annotationen und mit dokumentierten Sichtproben geprüft. Die externe Poseannotation beruht auf einer visuellen Auswahl. Eine unabhängige Mehrfachannotation aller Stichproben und Messung der Übereinstimmung liegt nicht vor.
- **Modellentwicklung.** Alle Fine-Tuning- und Auswahlversuche basieren auf Seed 42; zusätzliche Seeds wären erforderlich, um die Streuung des Trainingsergebnisses einzuschätzen. Das 95-%-Konfidenzintervall erfasst die Unsicherheit der Teststichprobe für die ausgewählten Modelle.
- **Laufzeit.** Die Zeitmessungen gelten für die angegebenen Softwarestände und CPU-Einstellungen auf Apple M3. Andere Hardware, Threadzahlen, Modell-Delegates oder eine GPU-Ausführung können die relative Laufzeit verändern.

Die abschließenden Modelle wurden nach der Testmessung beibehalten. Die anschließende Fehleranalyse dient zur Erklärung der gemessenen Ergebnisse. Für einen späteren Verbesserungsversuch wäre ein neuer, unabhängiger Test erforderlich.

[Ausführliche Fehleranalyse im Ergebnisbericht](ergebnisse.md#fehleranalyse-und-interpretation)

## 9. Abbildungen und Ergebnisnachweise

Die Abbildungen wurden aus den tatsächlichen Messdaten erzeugt und liegen als Vektor-PDFs mit eingebetteten Schriftarten sowie als PNG vor. Für das IEEE-Paper eignet sich die Recall-Abbildung besonders gut, weil sie beide Testquellen und alle Klassen direkt vergleichbar zeigt.

| Abbildung | Inhalt und Dateilink | Mögliche englische Bildunterschrift |
| --- | --- | --- |
| Recall je Pose | [PDF](../results/final_comparison/figures/recall_by_pose.pdf) · [PNG](../results/final_comparison/figures/recall_by_pose.png) | *Per-pose recall of MediaPipe and MobileNetV3-Small on the subject-disjoint HaGRID holdout and external video clips. Numbers in brackets denote sample sizes.* |
| HaGRID Confusion Matrices | [PDF](../results/final_comparison/figures/confusion_hagrid_holdout.pdf) · [PNG](../results/final_comparison/figures/confusion_hagrid_holdout.png) | *Confusion matrices for the 490 HaGRID holdout samples, including 70 empty regions.* |
| Externe Video Confusion Matrices | [PDF](../results/final_comparison/figures/confusion_external_standard.pdf) · [PNG](../results/final_comparison/figures/confusion_external_standard.png) | *Confusion matrices for one primary decision per external reference video (n = 41).* |
| Validierungsentwicklung | [PDF](../results/final_comparison/figures/validation_development.pdf) · [PNG](../results/final_comparison/figures/validation_development.png) | *Macro-F1 scores of the MobileNet model variants and selected MediaPipe rule on 478 shared validation samples.* |
| Fine-Tuning-Lernkurven | [PDF](../results/final_comparison/figures/fine_tuning_curves.pdf) · [PNG](../results/final_comparison/figures/fine_tuning_curves.png) | *Validation performance during partial and full backbone fine-tuning. Stars indicate the selected checkpoint epochs.* |

### Ergebnisdateien für Tabellen und überprüfbare Resultate

| Datei | Enthaltener Nachweis |
| --- | --- |
| [metrics.json](../results/final_comparison/metrics.json) | Vollständige finale Ergebnisse, Konfusionsmatrizen, Statistik, Gruppen, Quellen, Modell- und Datenprüfsummen, Umgebung |
| [summary.csv](../results/final_comparison/summary.csv) | Kompakte aggregierte Tabelle aller vier Stichproben und beiden Verfahren |
| [per_class.csv](../results/final_comparison/per_class.csv) | Treffer und Recall je Pose |
| [decisions.csv](../results/final_comparison/decisions.csv) | Alle 549 gepaarten Hauptentscheidungen mit Soll-/Ist-Ausgaben, Mittelpunktframe und Stabilitätswerten |
| [frame_predictions.csv](../results/final_comparison/frame_predictions.csv) | Alle 1.798 ausgewerteten Bilder einschließlich Videoframes mit Modellstatus, Fingerzuordnung (MediaPipe), Score (MobileNet) und Latenz |
| [comparison_selection.json](../results/comparison_selection.json) | Vor der Testmessung fixierte Auswahl aller zehn MobileNet-Kandidaten und neun MediaPipe-Regelvarianten |
| [ergebnisse.md](ergebnisse.md) | Detaillierte historische Versuche, Fehlerbeobachtungen und vollständige Ergebnisinterpretation |

Die Summen der 549 Entscheidungen, Framezahlen, zeitlichen Mittelpunkte, korrekten und fehlerhaften Vorhersagen wurden bereits aus den exportierten CSVs unabhängig nachgerechnet. Die privaten Videoresultate werden unter anonymen Versuchskennungen gespeichert.

## 10. Reproduktion und technische Abgabe

Das [Projekt-Repository](https://github.com/theoavgitidis/hand-gesture-recognition) enthält den Quellcode, die vollständigen öffentlichen Datenmanifeste, alle Trainingskonfigurationen, Messresultate, Dokumentationen und Abbildungen. Die genauen Modell- und Datenstände sind nachfolgend festgehalten. Der bisherige Projektstand vor der abschließenden Umsetzung ist durch den Commit `2fbd6d2` und einen lokalen Sicherungstag wiederherstellbar. Die Prüfsummen der ursprünglich vorhandenen Gewichte wurden beim Abschluss erneut geprüft.

| Komponente | Verwendeter Stand |
| --- | --- |
| Python | 3.13.12 |
| PyTorch / TorchVision | 2.15.0 / 0.29.2 |
| MediaPipe | 1.2.3 |
| OpenCV | 5.1.0 (Paket `opencv-contrib-python==5.1.0.95`) |
| NumPy, scikit-learn, SciPy | 2.5.5, 1.9.1, 1.18.1 |
| Training / Inferenzgerät | Apple M3 MPS / Apple M3 CPU (PyTorch vier Threads) |
| MobileNet-Originalgewichte | TorchVision IMAGENET1K_V1, `mobilenet_v3_small-047dcff4.pth` |
| Vergleichscheckpoint | `runs/comparison-finetune-last6/best.pt`, Epoche 12 |
| MediaPipe-Modell | Hand Landmarker FP16, Version 1, 7.819.105 Byte, CPU |
| HaGRID-Daten | Hash-geprüfter Hugging-Face-Ausschnitt, Revision `40b00da827c57b98efb5bc73f5abf49307c713d4` |
| WLASL-Mirror | Revision `3cf8daaac08088798f539d62fa511028bf5e6fd0` |

**Wesentliche SHA-256-Prüfsummen**

| Datei oder Index | SHA-256 |
| --- | --- |
| HaGRID-Archiv | `575efb79315ee0de1415bbbacb0ded975ad156cb7c43b1538f27a91c29134861` |
| Basismanifest | `abb5bd15fa1e05d300b0f61e1177f68d6e01da2052f6938f0ba64789faef1ad2` |
| Trainingszusatzindex | `49aa38a977ada2f208ed19a4fc09212a0e8a286c9a39f385ed11db6000f135f1` |
| Gemeinsame Validierung | `41f0211c97d47b39c5d9f0bfda534a408ff19c864ff747a12743ec87e0aedae8` |
| Neuer HaGRID-Test | `1d062f0e30143b08433f6d2636c960d4ad899948a385960f84bde2f3164fc074` |
| Gewählter MobileNet-Checkpoint | `f4069e8916852d8d4da06a495bd09861db62f809754be500fe3d09734dafcb08` |
| MediaPipe Hand Landmarker | `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1` |

[Paket-Pins](../requirements.txt) · [Experimentkonfiguration](../configs/experiment.json) · [Offizielle, gepinnte MediaPipe-Modelldatei](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task)

### Ausführungsanleitung

Die gespeicherten Messdaten genügen für die Erstellung des Papers und die erneute Erzeugung der Ergebnisabbildungen. Die vollständige Reproduktion aus einem neuen Checkout ist in der [README](../README.md) und unter [Abschließender Vergleich](implementierung.md#abschließender-vergleich) mit allen zehn Trainingsvarianten und der finalen Regelauswahl dokumentiert.

Auf einem neuen macOS-Checkout wird die Vergleichsumgebung im Repositoryverzeichnis eingerichtet und der Datenstand rekonstruiert.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m gesture.prepare
python -m gesture.expand
python -m gesture.benchmark_data
```

Danach die historischen Checkpoints gemäß README und die beiden Fine-Tuning-Checkpoints gemäß Implementierungsdokumentation trainieren. Die Auswahl mit `gesture.select_comparison` in `runs/reproduced-selection.json` speichern. Anschließend den öffentlichen Teil des Benchmarks ausführen.

```sh
python -m gesture.benchmark --device cpu --selection runs/reproduced-selection.json --video-manifest metadata/comparison_videos.csv --download-missing --output runs/reproduced-comparison
```

Dieser öffentliche Reproduktionslauf enthält den neuen HaGRID-Holdout sowie 31 WLASL-Referenzvideos und drei WLASL-Varianten der 4. Für den vollständigen Test auf dem Projekt-Mac werden die lokalen ASL-Citizen- und Webcam-Manifeste zusätzlich als `--video-manifest` übergeben. Die genauen lokalen Pfade und Aufrufe stehen in der Implementierungsdokumentation. Ein erneutes Training auf anderer Hardware kann trotz gepinnter Daten und Seeds geringfügig andere Gewichte und Resultate erzeugen. Die publizierten Daten bleiben über ihre Prüfsummen nachweisbar.

Die vorhandenen Diagramme lassen sich direkt aus den gespeicherten Ergebnissen erneut generieren. Die Tests können anschließend ausgeführt werden.

```sh
python -m gesture.benchmark_figures --results results/final_comparison
python -m pytest -q
```

Die 31 automatisierten Tests bestanden beim Projektabschluss. Geprüft wurden unter anderem Personentrennung, Gestenmodell und Checkpoint-Kompatibilität, Fingergeometrie, Aufnahmequadrate, Videointervalle und Metriken. Die vorhandenen Auswertungsdateien ermöglichen eine unabhängige Nachrechnung der Ergebnisse.

### Datenherkunft und Veröffentlichungsrechte

- HaGRID wurde über den in Abschnitt 4 angegebenen Ausschnitt bezogen. Maßgeblich für die enthaltenen HaGRID-Bilder ist der [Lizenztext des Originalprojekts](assets/hagrid/LICENSE-HaGRID.pdf) („Public license with attribution and conditions reserved“). Die sieben öffentlich abgelegten Dokumentationsbilder haben einen [Bildnachweis](assets/hagrid/NOTICE.md) und ein [Quellenmanifest](assets/hagrid/sources.json).
- Bei WLASL gelten die Datensatz-Nutzungsbedingungen des [Originalprojekts](https://github.com/dxli94/WLASL) (C-UDA, Nutzung für Forschung). Die öffentlichen Metadaten geben Quelle, Revision, Video-Hash, Gestenlabel, Ausschnitt und Intervalle an.
- ASL Citizen ist für nichtkommerzielle Forschung unter der [offiziellen Forschungslizenz](https://www.microsoft.com/en-us/research/project/asl-citizen/dataset-license/) bereitgestellt. Die Rohvideos und privaten Zuordnungsdaten liegen lokal. Die publizierten numerischen Ergebnisse sind für das Paper unter anonymen Versuchskennungen verfügbar.
- Eigene Kameraaufnahmen, die vollständigen Datensätze und große Modellgewichte werden lokal gehalten. Die zahlenbasierten Tabellen und durch Auswertung erzeugten Grafiken stehen im Repository für die Abgabe zur Verfügung.

## 11. Schreibhilfe für vier IEEE-Seiten

### 11.1 Anforderungen laut Aufgabenstellung

Quelle ist die lokal vorliegende Aufgabenstellung „Abschlussprojekt: Künstliche Intelligenz“, DHBW Stuttgart, 2026, Prof. Dr. Matthias Drüppel (Datei `Abschluss_Projekt.pdf`, Seiten 1–2). Die relevanten Anforderungen sind im [Projektplan](planung.md#prüfungsanforderungen) dokumentiert.

- Vier Seiten im IEEE-Template, zweispaltig, einschließlich Abstract, Abbildungen und Referenzen. Englisch ist empfohlen, Deutsch ist möglich.
- Problemstellung, Theorie und Modellansatz, Daten, Hyperparameter, systematische Entwicklung und Ergebnisse darstellen.
- Umfang des Teams zwei Studierende, Matrikelnummern auf der ersten Seite.
- Abgabe des Papers über Moodle unter `Paper_KI_<Nachname1>_<Nachname2>.pdf`.
- Entwicklungsskripte und Datenbeispiele als ZIP oder durch ein im Paper verlinktes öffentliches GitHub-Repository abgeben.
- Vorgeschriebene Erklärung zur KI-Nutzung ausfüllen. Die Bewertungsgewichtung beträgt 60 Punkte Inhalt, 30 Punkte wissenschaftliches Arbeiten und 10 Punkte Dokumentation. Systematische Entwicklung wird besonders gewichtet.

Das verbindliche Abgabedatum ist in Moodle nachzusehen. Der Projektplan sieht insgesamt acht Stunden aktive Arbeit inklusive Paper und bei Bedarf bis zu 16 Stunden zusätzliche Trainingslaufzeit vor.

### 11.2 Empfohlene Gliederung und Seitenbudget

| Abschnitt | Ungefährer Umfang | Inhalt |
| --- | ---: | --- |
| Abstract und I. Introduction | 0,50 Seiten | Anwendung, Forschungsfrage, Vergleich zweier Verfahren, wichtigste Testergebnisse |
| II. Methods | 0,90 Seiten | MediaPipe-Pipeline und eigene Geometrie, MobileNet-Architektur und Transfer Learning, systematische Modellentwicklung, finale Hyperparameter |
| III. Data and Experimental Setup | 0,85 Seiten | Sechs Gesten, 4.512 Trainingsbeispiele, 478 Validierungsquadrate, 490 neue HaGRID-Bilder, 41 externe Videos, eigene Webcam und ergänzende Variante, identische ROI, Mittelpunkt, Metriken, Testtrennung |
| IV. Results and Discussion | 1,20 Seiten | Haupttabelle (Accuracy, FPR, Latenz, Stabilität), Recall-Abbildung, Validierungseffekt, gepaarte Statistik und Fehleranalyse, Grenzen |
| V. Conclusion und References | 0,55 Seiten | Differenziertes Fazit nach Datenquelle und die wesentlichen Referenzen |
| Gesamt | **4,00 Seiten** | |

Für die Haupttabelle bietet sich Abschnitt 7.1 in kompakter Form zusammen mit den externen Frame-Accuracy-, Wechselraten- und Latenzwerten aus Abschnitt 7.3 an. Die Recall-Abbildung kann die Unterschiede je Pose veranschaulichen. Die wichtigsten Entwicklungsschritte lassen sich mit der gemeinsamen Validierungstabelle aus Abschnitt 5.4 oder einem kurzen Absatz darüber darstellen. Die umfangreichen Protokolle und weiteren Abbildungen können über das verlinkte Repository zugänglich bleiben.

### 11.3 Möglicher Abstract als Formulierungshilfe

> We compare a landmark-based hand gesture recognition pipeline using MediaPipe and geometric finger-counting rules with an ImageNet-pretrained MobileNetV3-Small adapted to six predefined hand poses. Both approaches receive identical square image regions. MobileNet is developed through classifier-head adaptation, camera-oriented training crops, and partial backbone fine-tuning. Model selection uses 478 shared validation images. On a subject-disjoint HaGRID holdout of 420 positive gestures and 70 empty regions, MobileNet achieves 94.52% positive accuracy compared with 78.57% for MediaPipe. The paired accuracy difference is 15.95 percentage points (95% bootstrap confidence interval: 11.90–20.00). On 41 visually selected external video clips, MediaPipe achieves 87.80% accuracy compared with 78.05% for MobileNet and has lower median CPU latency (20.11 versus 31.94 ms). Both methods correctly classify all nine repeated four-finger poses in a single webcam recording. These results indicate different strengths across the evaluated input distributions and illustrate the importance of independent video testing in addition to image-based evaluation.

Dieser Entwurf ist eine Formulierungshilfe auf Basis unserer tatsächlichen Ergebnisse. Für das Fazit sollte die Arbeit die Forschungsfrage beantworten, den Zusammenhang zwischen der jeweiligen Datenquelle und der beobachteten Leistung ausdrücken und die begrenzte externe Stichprobe berücksichtigen.

**Mögliche Keywords**

hand gesture recognition, MediaPipe, MobileNetV3, transfer learning, hand landmarks, quantitative evaluation.

### 11.4 Zitieren und abschließende Abgabearbeit

Für die Grundlagen sind Quellen 1–4 (MediaPipe und MobileNet) zentral. Die drei verwendeten Datensätze werden durch Quellen 5–10 abgedeckt, einschließlich der konkret verwendeten Datenbereitstellungen. AdamW und die inferenzstatistischen Methoden lassen sich über Quellen 13–16 belegen. Die eigenen Messzahlen werden methodisch anhand der Versuchsprotokolle und des verlinkten Projekt-Repositorys dokumentiert. Die Referenznummern werden im finalen IEEE-Paper nach der Reihenfolge ihrer ersten Verwendung vergeben. Die [BibTeX-Datei](references.bib) enthält die hierfür benötigten Literatureinträge.

Vor Abgabe stehen noch das Verfassen und die fachliche Prüfung des vierseitigen Papers durch die beiden Studierenden, die Ergänzung der Namen und Matrikelnummern, der Abgleich der Moodle-Frist und die KI-Erklärung aus. Die [Dokumentation der KI-Nutzung](ki-nutzung.md) führt die tatsächlich delegierten Schritte, Entwurfsarbeiten, Modelländerungen und Messungen auf. Sie dient als Grundlage für die vom Kurs vorgeschriebene Erklärung.

## 12. Quellen und Literaturverzeichnis

Die ersten elf Quellen umfassen die tatsächlich herangezogenen methodischen Grundlagen, die verwendeten Datensätze und ihre Bereitstellungen sowie zentrale technische Dokumentation. Die ergänzenden Literatureinträge 12–18 wurden bei der Erstellung dieses Berichts zur wissenschaftlichen Referenzierung der implementierten Vortrainings-, Optimierungs- und Bewertungsmethoden geprüft. Für LaTeX stehen die Einträge unter den angegebenen Schlüsseln in [references.bib](references.bib) bereit.

### 12.1 Primärquellen, Methoden und Daten

**[1] MediaPipe Hands.** F. Zhang, V. Bazarevsky, A. Vakunov, A. Tkachenka, G. Sung, C.-L. Chang und M. Grundmann, „MediaPipe Hands: On-device Real-time Hand Tracking“, arXiv:2006.10214, 2020. DOI 10.48550/arXiv.2006.10214. Grundlage für die Handflächendetektion, 21 Landmarks und Videotracking. BibTeX `zhang2020mediapipehands`. [Paper](https://arxiv.org/abs/2006.10214)

**[2] Hand Landmarker.** Google AI Edge / MediaPipe, „Hand Landmarker“, offizielle API- und Modellbeschreibung. Grundlage für die tatsächlich genutzte Tasks-API, Weltkoordinaten, IMAGE- und VIDEO-Modus, Detektionskonfidenz und Modellvariante. BibTeX `googlehandlandmarker`. [Dokumentation](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker) · [verwendete FP16-Modelldatei, Version 1](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task)

**[3] MobileNetV3.** A. Howard et al., „Searching for MobileNetV3“, Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV), 2019, S. 1314–1324. DOI 10.1109/ICCV.2019.00140. Grundlage des CNN-Merkmalsextraktors. BibTeX `howard2019mobilenetv3`. [Paper](https://arxiv.org/abs/1905.02244) · [Konferenzveröffentlichung](https://openaccess.thecvf.com/content_ICCV_2019/papers/Howard_Searching_for_MobileNetV3_ICCV_2019_paper.pdf)

**[4] TorchVision MobileNetV3-Small.** PyTorch / TorchVision, „mobilenet_v3_small“, offizielle technische Dokumentation der verwendeten Implementierung und IMAGENET1K_V1-Gewichte. BibTeX `torchvisionmobilenetv3small`. [Dokumentation](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.mobilenet_v3_small.html)

**[5] HaGRID.** A. Kapitanov, K. Kvanchiani, A. Nagaev, R. Kraynov und A. Makhliarchuk, „HaGRID -- HAnd Gesture Recognition Image Dataset“, Proceedings of the IEEE/CVF Winter Conference on Applications of Computer Vision (WACV), 2024, S. 4572–4581. DOI 10.1109/WACV57701.2024.00451. Originaldatensatz der positiven Gesten, der Annotationen und Personenkennungen. BibTeX `kapitanov2024hagrid`. [Paper](https://arxiv.org/abs/2206.08219) · [Konferenzveröffentlichung](https://openaccess.thecvf.com/content/WACV2024/papers/Kapitanov_HaGRID_--_HAnd_Gesture_Recognition_Image_Dataset_WACV_2024_paper.pdf) · [Datensatzrepository und Annotationen](https://github.com/hukenovs/hagrid) · [Original-Lizenz](https://github.com/hukenovs/hagrid/blob/master/license/en_us.pdf)

**[6] Konkret genutzte HaGRID-Teilmenge.** Christian J. Mills, „HaGRID Sample 30k 384p“, Hugging Face, Revision `40b00da827c57b98efb5bc73f5abf49307c713d4`. Direkte Datenquelle für Training, Validierung und Bildtest. BibTeX `hagrid384p`. [Gepinnter Datensatz](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p/tree/40b00da827c57b98efb5bc73f5abf49307c713d4) · [öffentliches Datenschema](https://datasets-server.huggingface.co/info?dataset=cj-mills%2Fhagrid-sample-30k-384p)

**[7] WLASL.** D. Li, C. Rodriguez Opazo, X. Yu und H. Li, „Word-level Deep Sign Language Recognition from Video: A New Large-scale Dataset and Methods Comparison“, Proceedings of the IEEE/CVF Winter Conference on Applications of Computer Vision (WACV), 2020. DOI 10.1109/WACV45572.2020.9093512. Quelle für einen Teil der externen RGB-Videos. BibTeX `li2020wlasl`. [Paper](https://arxiv.org/abs/1910.11006) · [Originalprojekt und Nutzungsbedingungen](https://github.com/dxli94/WLASL)

**[8] WLASL-Spiegelung.** Voxel51, „WLASL“, Hugging Face, Revision `3cf8daaac08088798f539d62fa511028bf5e6fd0`. Konkret verwendete Videoquelle und Metadaten. BibTeX `wlaslmirror`. [Gepinnte Bereitstellung](https://huggingface.co/datasets/Voxel51/WLASL/tree/3cf8daaac08088798f539d62fa511028bf5e6fd0) · [projektinterner Videoindex](../metadata/comparison_videos.csv)

**[9] ASL Citizen.** A. Desai, L. Berger, F. Minakov, N. Milano, C. Singh, K. Pumphrey, R. E. Ladner, H. Daumé III, A. X Lu, N. Caselli und D. Bragg, „ASL Citizen: A Community-Sourced Dataset for Advancing Isolated Sign Language Recognition“, Advances in Neural Information Processing Systems 36, Datasets and Benchmarks Track, 2023. DOI 10.52202/075280-3360. Quelle für die zehn externen Standardposen der 4. BibTeX `desai2023aslcitizen`. [Paper](https://proceedings.neurips.cc/paper_files/paper/2023/hash/f29cf8f8b4996a4a453ef366cf496354-Abstract-Datasets_and_Benchmarks.html)

**[10] ASL-Citizen-Datenbereitstellung und Forschungslizenz.** Microsoft Research. Offizieller Zugang zu den Videos der Gebärden FOUR und FOURTH sowie Nutzungsbedingungen. BibTeX `aslcitizenproject` und `aslcitizenlicense`. [Projektseite](https://www.microsoft.com/en-us/research/project/asl-citizen/) · [Dataset License](https://www.microsoft.com/en-us/research/project/asl-citizen/dataset-license/)

**[11] OpenCV Video.** OpenCV, „Getting Started with Videos“, offizielle Dokumentation zur Aufnahme, Dekodierung und Verarbeitung von Videobildern. BibTeX `opencvvideo`. [Tutorial](https://docs.opencv.org/4.x/dd/d43/tutorial_py_video_display.html)

### 12.2 Ergänzende Quellen für Theorie und Statistik

**[12] ImageNet.** J. Deng, W. Dong, R. Socher, L.-J. Li, K. Li und L. Fei-Fei, „ImageNet: A Large-Scale Hierarchical Image Database“, CVPR, 2009, S. 248–255. DOI 10.1109/CVPR.2009.5206848. Herkunft des Vortrainingsdatensatzes des MobileNet-Backbones. BibTeX `deng2009imagenet`. [Veröffentlichung](https://doi.org/10.1109/CVPR.2009.5206848)

**[13] AdamW.** I. Loshchilov und F. Hutter, „Decoupled Weight Decay Regularization“, International Conference on Learning Representations (ICLR), 2019. Grundlage des verwendeten Optimierers. BibTeX `loshchilov2019adamw`. [Paper](https://arxiv.org/abs/1711.05101)

**[14] Wilson-Konfidenzintervall.** E. B. Wilson, „Probable Inference, the Law of Succession, and Statistical Inference“, Journal of the American Statistical Association, Band 22, Nr. 158, 1927, S. 209–212. DOI 10.1080/01621459.1927.10502953. BibTeX `wilson1927inference`. [Veröffentlichung](https://doi.org/10.1080/01621459.1927.10502953)

**[15] Bootstrap.** B. Efron, „Bootstrap Methods: Another Look at the Jackknife“, The Annals of Statistics, Band 7, Nr. 1, 1979, S. 1–26. DOI 10.1214/aos/1176344552. Grundlage des Wiederholungsstichprobenverfahrens für die gepaarte Accuracy-Differenz. BibTeX `efron1979bootstrap`. [Veröffentlichung](https://doi.org/10.1214/aos/1176344552)

**[16] McNemar-Test.** Q. McNemar, „Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages“, Psychometrika, Band 12, Nr. 2, 1947, S. 153–157. DOI 10.1007/BF02295996. Grundlage des Tests von gepaarten Erfolgsentscheidungen. BibTeX `mcnemar1947paired`. [Veröffentlichung](https://doi.org/10.1007/BF02295996)

**[17] F1-Metrik.** scikit-learn, Dokumentation zu `sklearn.metrics.f1_score`. Definition der Macro-Mittelung und Behandlung fehlender Klassen. BibTeX `sklearnf1`. [API-Referenz](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html)

**[18] Exakter Binomialtest.** SciPy, Dokumentation zu `scipy.stats.binomtest`. Grundlage der softwaretechnischen Umsetzung des zweiseitigen exakten McNemar-Tests. BibTeX `scipybinomtest`. [API-Referenz](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html)

### 12.3 Weitere im Projekt konsultierte technische Quellen

- PyTorch, [Transfer Learning for Computer Vision Tutorial](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html). Vorgehen bei eingefrorenem Merkmalsextraktor und Fine-Tuning. BibTeX `pytorchtransferlearning`.
- PyTorch, [MPS Backend](https://docs.pytorch.org/docs/stable/notes/mps.html). Training auf Apple Silicon mittels Metal Performance Shaders. BibTeX `pytorchmps`.
- Interne Aufgabenstellung „Abschlussprojekt: Künstliche Intelligenz“, DHBW Stuttgart, Prof. Dr. Matthias Drüppel, 2026, S. 1–2. Sie legt Umfang, Format, Bewertungsmaßstab und Abgabe fest. [Dokumentierter Abgleich der Aufgabenstellung](planung.md#prüfungsanforderungen).
- Eigener Quellcode, erzeugte Datenindizes, Trainingsprotokolle und Messergebnisse im [Projekt-Repository](https://github.com/theoavgitidis/hand-gesture-recognition) (Experimentstand [3019bda](https://github.com/theoavgitidis/hand-gesture-recognition/commit/3019bda)).

### 12.4 Dokumentierte Datensatz-Vorrecherche

Diese Quellen wurden bei der Suche nach geeigneten Zahlenposen, RGB-Bildern und ergänzenden Videos betrachtet. Die experimentellen Daten der finalen Untersuchung stammen aus HaGRID, WLASL, ASL Citizen und der eigenen Webcam-Aufnahme. Die nachfolgenden Quellen sind für eine Begründung der Datenwahl relevant.

| Geprüfte Alternative | Befund bei der Auswahl | Quelle |
| --- | --- | --- |
| Fingers / FINNger | Standardisierte Graustufenaufnahmen und Zahlenlabels, vergleichsweise große Abweichung von unserem RGB-Webcam-Szenario | [Datensatz](https://www.kaggle.com/datasets/koryakinp/fingers) · [FINNger-Studie](https://arxiv.org/html/2105.12281#S3) (`audibert2021finnger`) |
| Human–Robot Finger Counting | Fokus auf Fingerzahlen 1–5, deshalb geringere Abdeckung der gewählten sechs Posen plus Hintergrund | [Datenrepository](https://github.com/EPSRC-NUMBERS/Human-Robot_Finger-Counting_Dataset) · [Autorenpaper](https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2021.619504/full) (`davies2021fingercounting`) |
| NUS Hand Posture II | RGB-Daten und Hintergrundbilder, andere Poseklassen und geringe Auflösung im Angebot | [Datensatzbeschreibung](https://www.ece.nus.edu.sg/stfpage/elepv/NUS-HandSet/) |
| OUHANDS | Handboxen und Hintergrundbilder, zehn andere Poseklassen. Datenzugriff war zum Zeitpunkt der Auswahl nicht vollständig verifiziert. | [Universitätsrepository](https://oulurepo.oulu.fi/handle/10024/25310) · [Autorenpaper](https://oulurepo.oulu.fi/bitstream/handle/10024/25310/nbnfi-fe2019091628291.pdf?sequence=1) |
| UPM Multi-Modal Hand Gesture | Infrarotbilder und Leap-Motion-Skelettdaten, abweichende Bildmodalität | [Datensatzbeschreibung](https://www.gti.ssr.upm.es/data/multimodalhandgesture_dataset.html) |
| Weitere HaGRID-Aufbereitungen | Bei der 512p-Klassifikationsvariante fehlten Personenkennungen im veröffentlichten Schema. Beim zweiten Subset waren Größen- und Lizenzangaben widersprüchlich. | [512p-Variante](https://huggingface.co/datasets/cj-mills/hagrid-classification-512p-no-gesture-150k) · [Schema](https://datasets-server.huggingface.co/info?dataset=cj-mills%2Fhagrid-classification-512p-no-gesture-150k) · [HaGRID-Subset](https://huggingface.co/datasets/ntsrigaud/hagrid-subset) · [offizielle Vollversionen](https://github.com/hukenovs/hagrid#downloads) |
| EgoGesture | RGB-D-Videos einschließlich Zahlenposen und Faust, Zugriff auf das umfangreiche Archiv über Zugangsvereinbarung. Ein Antragsentwurf wurde erstellt. | [Offizielle Datensatzseite](https://nlpr.ia.ac.cn/iva/yfzhang/datasets/egogesture.html) · [Paper, Tabelle II](https://www.nlpr.ia.ac.cn/iva/yfzhang/datasets/EgoGesture.pdf) (`zhang2018egogesture`) · [Zugangsvereinbarung](https://nlpr.ia.ac.cn/iva/yfzhang/datasets/agreement.txt) |
| UniDataPro Gesture Recognition | Die Vorschau enthält MP4-Dateien zu ausgewählten Gesten, die endgültige Referenzstichprobe konnte mit den passenden WLASL- und ASL-Citizen-Videos aufgebaut werden. | [Öffentliche Vorschau-CSV](https://huggingface.co/datasets/UniDataPro/gesture-recognition/blob/main/Gesture%20Recognition.csv) |
| Finger-Count-Detection-Using-Deep-Learning | Projektbeschreibung mit Zahlenvideos 1–5, verlinkter Datenordner war bei der Recherche nicht prüfbar | [Projektbeschreibung](https://github.com/Paradiddle131/Finger-Count-Detection-Using-Deep-Learning) |

[Details der Datensatzauswahl](datenbewertung.md) · [Historische Alternativenbewertung im Git-Verlauf](https://github.com/theoavgitidis/hand-gesture-recognition/blob/8904873/docs/datenbewertung.md) · [Chronologisches Recherche- und KI-Nutzungsprotokoll](ki-nutzung.md)
