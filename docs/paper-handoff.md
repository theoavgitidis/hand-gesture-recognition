# Paper-Übergabe

Stand 22.12.2026 • Der quantitative Bild- und Videovergleich ist abgeschlossen. Die Skripte und Messdaten sind im [Projekt-Repository](https://github.com/theoavgitidis/hand-gesture-recognition) versioniert. Diese Übersicht dient als Arbeitsgrundlage für das maximal vierseitige IEEE-Paper.

## Forschungsfrage und Aussage

**Vorgeschlagener englischer Titel** *A Quantitative Comparison of Landmark-Based and CNN-Based Hand Gesture Recognition on Images and Videos*

Wie unterscheiden sich die Genauigkeit, zeitliche Stabilität und Verarbeitungszeit von MediaPipe mit geometrischen Regeln und einem trainierten MobileNetV3-Small, wenn beide dieselben sechs Handposen im identischen Bildausschnitt erkennen sollen?

Die Antwort aus den Experimenten ist abhängig von der Eingabeverteilung. Das feinabgestimmte MobileNet schneidet auf 420 neuen positiven HaGRID-Bildern deutlich besser ab (94,52 % gegenüber 78,57 %). Auf 41 ausgewählten Videos aus zwei weiteren Datensätzen erzielt MediaPipe eine höhere Accuracy (87,80 % gegenüber 78,05 %) und eine niedrigere mediane Verarbeitungslatenz. Beide erkennen alle neun Vierer-Wiederholungen in der eigenen Aufnahme am Hauptmesspunkt.

## Empirischer Aufbau

| Material | Tatsächlicher Umfang | Verwendung |
| --- | ---: | --- |
| HaGRID (reduzierter, gepinnter 384p-Ausschnitt) | 2.450 Trainingssamples + 2.062 Zusatzsamples = 4.512 | Training und kamerabezogene Kontextansichten |
| HaGRID, gemeinsame Validierungsquadrate | 478 Samples (448 Posen, 30 leer) | Auswahl von Checkpoint und MediaPipe-Regelvariante |
| HaGRID, neuer Bildtest | 490 Bilder, 490 zusätzliche Personen (70 je Zahl, 70 leer) | Quantitativer, personengetrennter Test |
| WLASL + ASL Citizen | 31 + 10 Videos (27 datensatzinterne Personenkennungen) | Externer Test mit 41 Referenzposen |
| WLASL B-Handform | 3 zusätzliche Videos | Robustheit bei vier eng zusammenliegenden Fingern |
| Eigene Webcam | 9 Darstellungen der 4, 6 leere Abschnitte einer Person | Praxis- und Stabilitätstest |

Die sechs Zahlen stehen für die festen HaGRID-Posen `fist`, `one`, `peace`, `three`, `four`, `palm`. Die 0 ist eine sichtbare geschlossene Faust. Ein leeres Quadrat bildet den siebten gemeinsamen Zustand. Der Bildtest verwendet die annotierte Handbox für ein möglichst 1,5-fach so großes quadratisches Originalbild (mindestens 24 × 48 Pixel entlang der kürzeren bzw. längeren Handboxseite und keine weitere annotierte Hand im Quadrat). Jedes Bild trägt eine einmalig gelabelte Erwartung. Die externen Videoquadrate und Poseintervalle wurden unabhängig von den Vorhersagen visuell annotiert. Eigene Videos verwenden das gespeicherte Aufnahmequadrat (65 % der kürzeren Bildseite, 702 × 702 Pixel bei der eigenen Aufnahme).

Für externe Videos zählt der Frame am nächsten zum zeitlichen Mittelpunkt des vorab gelabelten Intervalls als Hauptentscheidung. Die übrigen Frames liefern die sekundären Genauigkeits- und Stabilitätsmessungen. Die Modelle erhalten dieselben dekodierten Ausschnitte. MediaPipe nutzt den IMAGE-Modus bei Einzelbildern und VIDEO-Modus mit neuem Tracker je Poseintervall. Die 1.798 ausgewerteten Einzelbilder und Videoframes ergeben insgesamt 549 Hauptentscheidungen, darunter 490 Bilder und 59 Videoabschnitte. [Methodik und Datenindizes](planung.md#versuchsaufbau-des-quantitativen-vergleichs)

### Methoden und systematische Entwicklung

**MediaPipe.** Vortrainiertes Hand-Landmarker-Modell (FP16, Version 1) mit Handflächendetektion und 21 dreidimensionalen Handpunkten. Die eigene geometrische Fingerregel normalisiert auf die Handbreite und verwendet Gelenkwinkel sowie relative Distanzen zur Zählung. Bei den langen Fingern wurden die Schwellen PIP ≥135°, DIP ≥120° und Spitze/Wrist-Distanz ≥1,05-mal PIP/Wrist-Distanz ausgewählt. Der Daumen benötigt einen Winkel ≥138°, einen normierten Mindestabstand 0,62 vom Zeigefingeransatz und die Projektionen ≥0,10 bzw. ≥0,15 auf die Handbreitenachse. Eine zusätzliche 2D-/3D-Prüfung behandelt den Pinzettengriff. Die ausgewählte Regel ergibt 0,8172 Validierungs-Macro-F1 (Originalregel 0,8098). Details stehen im [Regelcode](../gesture/finger_count.py) und der [Auswahl](../results/comparison_selection.json). [MediaPipe Hands, Zhang et al.](https://arxiv.org/abs/2006.10214), [Hand-Landmarker-Dokumentation](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker).

**MobileNetV3-Small.** ImageNet-vortrainierter Backbone, Global Average Pooling (576 Merkmale), trainierter Kopf `Linear(576,128) → ReLU → Dropout(0.2) → Linear(128,7)`. Eingabe 224 × 224 RGB, ImageNet-Normalisierung, Kreuzentropie und AdamW. Ausgangspunkt war ein eingefrorener Merkmalsextraktor. Danach wurden Kopftiefe, weitere Bildkontexte, versetzte Quadrate und zusätzliche HaGRID-Trainingsbeispiele untersucht. Das abschließende Fine-Tuning startet von `camera-position-30` und vergleicht sechs freigegebene Backbone-Blöcke mit allen 13 Blöcken unter gleichen Einstellungen. Es gewinnt der Teil-Fine-Tuning-Lauf (863.015 von 1.001.767 trainierbaren Parametern, Epoche 12). Kopf-Lernrate 3 × 10⁻⁴, Backbone-Lernrate 10⁻⁴, Weight Decay 10⁻⁴, Batchgröße 32, Seed 42, 4.900 zufällig gezogene Ansichten pro Epoche, Rotation ±10°, ColorJitter 0,15 und horizontale Spiegelung. BatchNorm-Laufstatistiken bleiben fest. [Howard et al., Searching for MobileNetV3](https://arxiv.org/abs/1905.02244).

Die Entwicklung auf derselben 478er-Validierung zeigt die Macro-F1-Werte Baseline 0,4577, MLP-Kopf 0,5183, Kamera-Kontext 0,7307, Kamera-Position 0,7324, mehr Trainingsdaten 0,7593, Fine-Tuning von sechs Blöcken 0,9597, aller 13 Blöcke 0,9569. Die endgültige Auswahl berücksichtigt ausschließlich die Validierung. [Alle Kandidaten](../results/comparison_selection.json), [Entwicklungsabbildung](../results/final_comparison/figures/validation_development.pdf).

## Ergebnistabelle für das Paper

| Metrik | MediaPipe | MobileNet |
| --- | ---: | ---: |
| HaGRID Accuracy (n=420 positive Bilder) | 78,57 % (330) | **94,52 % (397)** |
| HaGRID 95-%-Wilson-KI | 74,40–82,23 % | 91,92–96,32 % |
| Externe Video-Accuracy (n=41) | **87,80 % (36)** | 78,05 % (32) |
| Externe Video-Macro-Recall | **87,70 %** | 79,29 % |
| Externe Video-Frame-Accuracy, je Clip gemittelt | 88,69 % | 79,08 % |
| Externe Video-Wechsel/s (n=29 gültige Intervalle) | 0,48 | 1,56 |
| Externe Video-Latenz Median / P95 (CPU) | 20,11 / 28,74 ms | 31,94 / 34,83 ms |
| Falsche Zahlen in leeren HaGRID-Quadraten (n=70) | 1/70 | 0/70 |
| Eigene Webcam, 4 | 9/9 | 9/9 |
| Eigene Webcam, leer | 0/6 | 0/6 |
| Vierfinger-Variante | 3/3 | 1/3 |

Die positive HaGRID-Accuracy unterscheidet sich um **+15,95 Prozentpunkte zugunsten von MobileNet**. Gepaarter, nach Klasse stratifizierter Bootstrap, 95-%-KI +11,90 bis +20,00 Prozentpunkte, 10.000 Wiederholungen mit Seed 42. McNemar-Test, zweiseitig exakt, p = 1,37 × 10⁻¹³ (78 nur MobileNet, 11 nur MediaPipe richtig). Bei den externen Videos ergibt sich deskriptiv +9,76 Prozentpunkte zugunsten von MediaPipe (neun nur MediaPipe, fünf nur MobileNet). Latenz gemessen auf Apple M3, CPU, bei PyTorch mit vier Threads. Die Zeiten umfassen die Verarbeitung pro Frame, einschließlich Vor- und Nachverarbeitung. Modellinitialisierung, Dekodierung, ROI-Extraktion und Anzeige sind außerhalb des Timings.

Aus der [ausführlichen Fehleranalyse](ergebnisse.md#fehleranalyse-und-interpretation) lassen sich besonders gute Diskussionspunkte übernehmen:

- 62 der 90 positiven HaGRID-Fehler von MediaPipe entstanden durch eine ausbleibende Zahl. Ein Algorithmus, der auf gültige Landmarks angewiesen ist, hat also eine zusätzliche Fehlerquelle vor der Fingerzählung.
- Alle 14 HaGRID- und vier externe Verwechslungen 3 → 4 von MediaPipe entstanden durch die zusätzliche Zählung des kleinen Fingers.
- MobileNet verwechselt im HaGRID-Test hauptsächlich benachbarte Zahlen. In den externen Videos erkennt es die offene Hand lediglich in 4/8 Versuchen. Das ist ein beobachteter Transferverlust beim Wechsel der Bildquelle.
- Auf der eigenen Aufnahme beträgt die mittlere Frame-Accuracy pro Viererabschnitt 97,47 % (MediaPipe) und 100 % (MobileNet), obwohl beide am Mittelpunkt 9/9 erreichen.

## Grenzen für die Diskussion

Die Ergebnisse gelten für die festen Zielposen und die vorhandenen Ausschnitte. Der externe Test nutzt eine convenience sample mit ungleichen Klassenumfängen (5, 5, 6, 7, 10, 8), teilweise denselben Personen und verschiedenen Auflösungen. Die Referenzpose 4 stammt in diesem Test vollständig aus ASL Citizen, wodurch Datenquelle und Klasse teilweise gekoppelt sind. Manuelle Quadrate setzen bekannte Handpositionen voraus. Die Poseintervalle der externen Videos sind teilweise sehr kurz. Der eigene Webcam-Test umfasst nur eine Person und nur die 4 sowie leere Bilder. Ein vollständiger Nachweis für sechs Zahlen im Webcam-Einsatz erfordert eine größere eigene Studie. Der Bildtest trennt Personen aus allen Projekt-Splits. Die vortrainierten Modelle haben externe Trainingsquellen, deren vollständige Personenüberschneidungen sich nicht prüfen lassen. Die Fine-Tuning-Versuche verwenden einen Seed.

## Druckfertige Abbildungen und Dateien

- [Recall je Geste, Bild- und Videovergleich (PDF)](../results/final_comparison/figures/recall_by_pose.pdf) ist die kompakteste Hauptabbildung. Die Klammer unter jeder Zahl zeigt den Stichprobenumfang.
- [HaGRID-Verwechslungsmatrizen (PDF)](../results/final_comparison/figures/confusion_hagrid_holdout.pdf) zeigt die Fehler inklusive fehlender Zahl und leerem Bild.
- [Externe Video-Verwechslungsmatrizen (PDF)](../results/final_comparison/figures/confusion_external_standard.pdf) zeigt die absoluten Versuchszahlen.
- [Validierungsentwicklung (PDF)](../results/final_comparison/figures/validation_development.pdf) und [Fine-Tuning-Lernkurven (PDF)](../results/final_comparison/figures/fine_tuning_curves.pdf) dokumentieren die Modellentwicklung. Sterne markieren die ausgewählten Epochen in den Lernkurven.
- [Alle finalen Metriken und Provenienz](../results/final_comparison/metrics.json), [Tabellen-CSV](../results/final_comparison/summary.csv), [Treffer je Pose (CSV)](../results/final_comparison/per_class.csv), [Entscheidungs-CSV](../results/final_comparison/decisions.csv) und [Frame-CSV](../results/final_comparison/frame_predictions.csv).

Die PDF-Abbildungen besitzen Vektorgrafiken mit eingebetteten Schriftarten. PNG-Versionen liegen im selben Ordner. Tabellen und Abbildungen können ohne erneutes Modelltraining erzeugt werden.

## Gliederung für vier IEEE-Seiten

1. Abstract und Einleitung (0,5 Seiten) mit Forschungsfrage, Motivation und zentralem Ergebnis.
2. Grundlagen und Methoden (1 Seite) mit Landmarks, eigener Zählregel, Transfer Learning, Kameraquadrat und Modellvarianten.
3. Daten und Versuchsaufbau (0,75 Seiten) mit Split, vollständigem Datenumfang, sechs Posen, gemeinsamen Frames, primärem Messpunkt und Metriken.
4. Ergebnisse und Diskussion (1,25 Seiten) mit Ergebnistabelle, Recall- oder Confusion-Abbildung, Validierungsentwicklung und Grenzen.
5. Fazit und Referenzen (0,5 Seiten).

Die Bewertung legt laut Aufgabenstellung besonderen Wert auf systematische Entwicklung und wissenschaftliches Arbeiten. Die Entwicklungsschritte und der unabhängige Videovergleich sind dafür wichtiger als ein bloßer Accuracy-Endwert.

## Quellen und Abgabe

Die [BibTeX-Datei](references.bib) enthält die Methoden- und Datensatzquellen (MobileNetV3, MediaPipe Hands, HaGRID, WLASL und ASL Citizen) sowie die konkret verwendeten Datenbereitstellungen. Die öffentlichen WLASL-Metadaten und der HaGRID-Split sind reproduzierbar. Die ASL-Citizen-Videos bleiben gemäß [Forschungslizenz](https://www.microsoft.com/en-us/research/project/asl-citizen/dataset-license/) lokal. Für das Paper nur deren aggregierte Resultate und keine Originalaufnahmen verwenden.

Für die Abgabe verbleiben das eigene Verfassen und die fachliche Prüfung des Papers im IEEE-Template, die vollständigen Teamdaten/Matrikelnummern, der Moodle-Abgabetermin und die vorgeschriebene KI-Erklärung. Das [KI-Nutzungsprotokoll](ki-nutzung.md) hält die delegierten Arbeiten, Modelländerungen und Messungen transparent fest. Der Dateiname nach Aufgabenstellung lautet `Paper_KI_<Nachname1>_<Nachname2>.pdf`.
