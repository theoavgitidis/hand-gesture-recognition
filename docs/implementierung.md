# Implementierung und Reproduktion

Stand: 22.12.2026. **Gemeinsame Aufnahme, Videoimport, Modellwahl und Auswertung implementiert.** Die Umsetzung wurde vom Nutzer auf Grundlage des vorangehenden Entwurfs freigegeben.

## Videoaufnahme für den Vergleich

[Aufnahme](../gesture/record.py) und [MobileNet-Kamera](../gesture/predict.py) nutzen dieselbe [Berechnung und Darstellung des Quadrats](../gesture/roi.py). Die Seitenlänge ist der abgerundete Anteil der kürzeren Bildseite, standardmäßig 65 % (`--roi-fraction 0.65`). Bei 1280 × 720 Pixeln ergibt das 468 × 468 Pixel ab (406, 126). Das grüne Quadrat und die Bedienhinweise erscheinen nur auf einer Kopie für die Vorschau. Die Kamera liefert das ungespiegelte Vollbild für die MP4-Kodierung mit `mp4v`. Es läuft keine Erkennung während der Aufnahme.

Die [Bedienung](../README.md#videos-mit-dem-mobilenet-quadrat-aufnehmen) erlaubt mehrere Clips pro Sitzung. Zu jeder MP4 gehört eine JSON-Datei mit demselben Basisnamen. Vor dem Schreiben dieser Datei prüft der Rekorder die Bildzahl und Bildgröße im MP4-Container.

- `expected` enthält die gewählte Vorgabe (`fist` bis `palm`, `empty` oder `null` für freie Aufnahmen). Sie muss vor der Auswertung anhand der Aufnahme kontrolliert werden. `interrupted` kennzeichnet einen vorzeitigen Abbruch, etwa bei Kameraausfall.
- `width`, `height` und `roi` dokumentieren das Vollbild und die Pixelkoordinaten. Der entsprechende Ausschnitt in jedem dekodierten Frame ist `frame[y:y+side, x:x+side]`.
- `fps` ist die nominelle Rate der MP4-Datei laut Kamera, ersatzweise 30. `frame_times_ms` enthält für jedes Bild die Zeit beim Auslesen relativ zum ersten Bild, gemessen mit einer monotonen Uhr. Die gemeinsame Videoauswertung verwendet diese Zeitwerte für die Messzeitpunkte. Bildabstände können schwanken.

## Finger zählen mit MediaPipe

Der [Zählmodus](../gesture/finger_count.py) verarbeitet Einzelbilder und Webcam-Videos mit dem MediaPipe Hand Landmarker. Er erkennt bis zu zwei Hände und zählt bei genau einer Hand. Der Detektor gibt 21 Punkte in 3D aus. Die Regeln setzen den Ursprung auf das Handgelenk und verwenden die Handbreite als Maßstab. Bei den vier langen Fingern prüfen sie Gelenkwinkel und die Entfernung der Spitze vom Handgelenk. Beim Daumen prüfen sie Winkel und Position seitlich der Handfläche. Nahe Daumen- und Zeigefingerspitzen bei gebeugtem Zeigefinger werden zusätzlich in 2D als Pinzettengriff erkannt.

Die Ausgabe enthält die erkannten ausgestreckten Finger und ihre Anzahl. Null erkannte Hände und ungültige Handpunkte haben eigene Zustände. Ein Detektionsfehler bei einer vorgegebenen Pose zählt im geführten Test als Fehler. Der [Versuchsmodus](../gesture/count_trials.py) bietet 32 Kombinationen und ein leeres Bild an. Pro Kombination wird ein Bildmoment eine Sekunde nach dem Tastendruck ausgewertet. Während der Aufnahme werden die vorhergesagte Anzahl und die Zuordnung der Finger ausgeblendet. Schwer auszuführende Posen können übersprungen werden. Das lokale Ergebnis enthält die erwarteten und vorhergesagten Finger sowie getrennte Zählungen für die richtige Anzahl und die exakte Kombination. Es speichert keine Kamerabilder.

Der getrennte Python-Umgebungsaufbau steht in der [README](../README.md#finger-z%C3%A4hlen-mit-mediapipe). Getestet wurden Python 3.13 sowie MediaPipe 1.2.3 auf dem Apple M3. Das Modell `hand_landmarker.task` verwendet die gepinnte FP16-Version 1 und wird per SHA-256 geprüft. [Offizielle Modelldokumentation](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker)

Bei einem synchronisierten macOS-Desktop kann eine ausgelagerte OpenCV-Bibliothek den Kamerastart verzögern. Die README legt die Python-Umgebung lokal im Benutzerverzeichnis an. Über `--model-path` lässt sich das Modell ebenfalls dort speichern.

## Architektur

Eine lokale Python-Anwendung erkennt die [sechs festen HaGRID-Gesten](gesten.md) und no_gesture. Ein Handausschnitt durchläuft RGB-Konvertierung, quadratische Auffüllung mit neutralem Rand, bilineare Skalierung auf 224 × 224 und ImageNet-Normalisierung.

MobileNetV3-Small mit IMAGENET1K_V1-Gewichten lieferte in den ersten Versuchen eingefrorene Merkmale. Globales Average Pooling liefert 576 Merkmale für einen Kopf mit sieben Ausgaben. Der ursprüngliche lineare Kopf hat 4.039 trainierbare Parameter. Der zusätzlich geprüfte Kopf hat eine verborgene Schicht mit 128 Einheiten, ReLU und Dropout von 0,2. Der Merkmalsextraktor bleibt auch während des Trainings im eval-Modus, sodass die laufenden BatchNorm-Statistiken unverändert bleiben. Die letzten Blöcke können für Fine-Tuning freigegeben werden.

Bilddateien und Kamerabilder verwenden dieselbe Vorverarbeitung. Der Kameramodus wandelt OpenCV-BGR in RGB um und verarbeitet einen festen quadratischen Bereich. Das Modell lokalisiert Hände nicht selbst. Kamerabilder werden nicht gespeichert.

Getestete Umgebung: Python 3.13.12, PyTorch 2.15.0, TorchVision 0.29.2, OpenCV 5.1.0, Apple M3, 16 GiB RAM. MPS-Verfügbarkeit und tatsächliche Berechnungen wurden geprüft; CPU ist über --device cpu möglich. Alle verwendeten Paketversionen einschließlich Abhängigkeiten stehen in requirements.txt.

Die Downloads erfolgen über curl mit verifizierter TLS-Verbindung, Wiederaufnahme und Prüfsummen. Dies vermeidet einen zusätzlichen Downloadcache für das große Archiv. Eine huggingface_hub-Abhängigkeit ist für die Umsetzung nicht erforderlich.

## Datenpipeline

- Gepinnte Datenquelle: cj-mills/hagrid-sample-30k-384p, Revision 40b00da827c57b98efb5bc73f5abf49307c713d4. Der vollständige Archiv-SHA-256 wird gegen die Quelldatei geprüft.
- Im ZIP vorhandene Bilder mit Originalannotation und user_id verknüpfen; keine vollständige Entpackung.
- Feste positive Labels übernehmen; Handboxen mit kürzerer Seite unter 48 Pixeln ausschließen, ungültige oder unvollständige Annotationen überspringen.
- Handbox pro Seite um 20 % erweitern. Ausschnitte als RGB-PNG lokal speichern.
- no_gesture: 300 andere Handposen aus like/dislike/call/rock und 200 Hintergrundbereiche ohne Überschneidung mit gepufferten Handboxen. Die ursprünglichen HaGRID-no_gesture-Hände werden in diesem ersten Versuch nicht zusätzlich verwendet.
- Personen anhand von Seed 42 und ihrer Kennung deterministisch ungefähr 70/15/15 aufteilen; dann je Klasse 350/75/75 Beispiele auswählen. Dokumentationspersonen kommen nicht in den finalen Test.
- Kein Ursprungsbild, Benutzer oder identischer Quelldatei-Hash darf mehreren Splits angehören.

Das Ergebnis sind 3.500 Beispiele mit 1.413 Personen im Training, 311 in der Validierung und 320 im Test. Negative Testbeispiele bestehen aus 45 anderen Handposen und 30 Hintergründen. Die vollständigen Filterzahlen, Einstellungen und Prüfwerte stehen in [dataset_summary.json](../metadata/dataset_summary.json).

Das versionierte [Manifest](../metadata/manifest.csv) speichert Quellbild, SHA-256, Person, Label, Negativtyp, Split und Pixel-Ausschnitt. Ein neuer Checkout kann die lokalen Bilddateien daraus rekonstruieren, ohne Daten neu auszuwählen oder das Manifest zu ändern. --overwrite ist ausdrücklich eine Neuauswahl für neue Versuche.

## Trainingsvergleich

| Einstellung | Tatsächlich verwendet |
| --- | --- |
| Optimierer | AdamW, nur Ausgabeschicht |
| Lernrate / Weight Decay | 0,001 / 0,0001 |
| Batchgröße | 32 |
| Epochen | 10 je Variante |
| Seed | 42 |
| Varianten | baseline und augmentation |
| Augmentation | Rotation bis ±10°, Helligkeit/Kontrast jeweils 0,15, nur im Training |
| Validierung und Test | Deterministische Vorverarbeitung ohne zufällige Augmentation |
| Checkpoint-Wahl | Validierungs-Macro-F1; bei Gleichstand Validierungsverlust |

Beide Hauptläufe begannen mit identischen Kopfgewichten; der gespeicherte Initialisierungs-Hash stimmt überein. Beide verwenden dasselbe Manifest. Der Vergleich verweigert unterschiedliche Manifeste oder Kopfinitialisierungen.

Ein kleiner separater Funktionslauf ging den Hauptläufen voraus. Danach wurden beide Varianten ohne Anpassung anhand von Testergebnissen auf dem eingefrorenen Test bewertet. Das Demo-Modell wurde anhand der Validierung ausgewählt. [Ergebnisse](ergebnisse.md)

Die anschließende Accuracy-Runde verwendet dieselben Trainings- und Validierungsausschnitte, denselben Seed und den unveränderten Merkmalsextraktor. Sie vergleicht den linearen Kopf über 30 Epochen mit der zusätzlichen verborgenen Schicht bei gleicher Epochenzahl und 74.759 trainierbaren Parametern. Beide Läufe nutzen die deterministische Vorverarbeitung ohne Augmentation. Dadurch lassen sich die einmal berechneten Merkmale im Arbeitsspeicher für alle Epochen wiederverwenden. Der beste Checkpoint wird anhand der Validierungs-Accuracy und bei Gleichstand anhand des Validierungsverlusts gewählt.

Die Variante `camera-context` ergänzt pro Trainings- und Validierungsbeispiel zwei zentrierte Quadrate aus dem Originalbild, wo Bildgrenzen und zusätzliche Handannotationen es erlauben. Sonst wird für diese Ansicht der bestehende Ausschnitt wiederverwendet. Bei Hintergründen ohne Hand bleibt derselbe Ausschnitt für alle Ansichten erhalten. So behalten alle sieben Klassen dasselbe Gewicht. Die Auswahl erfolgt nach Accuracy über die gemischten Validierungsausschnitte. Die Trainingszeit nach der Vorbereitung der Kontextausschnitte betrug 27,8 Sekunden auf MPS. [Ausschnittvergleich](ergebnisse.md#einfluss-des-bildausschnitts)

`camera-position` ergänzt vier Ausschnitte mit Faktor 1,35 und jeweils 10 % Versatz nach links, rechts, oben oder unten. Der Positionsvergleich verwendet diagonale Ausschnitte, die im Training nicht vorkommen, auf denselben Validierungspersonen. Dieser Lauf dauerte 62,3 Sekunden auf MPS nach Vorbereitung der Ausschnitte. [Positionsvergleich](ergebnisse.md#einfluss-der-handposition)

### Mehr HaGRID-Trainingsdaten

Der Zusatzindex enthält 2.062 Ausschnitte aus dem vorhandenen ZIP und führt zu einem Trainingspool von 4.512 Ausschnitten. Die vorhandenen Personen behalten ihren Split. Bisher ungenutzte Personen kommen nur hinzu, wenn ihr deterministischer Split `train` ergibt. Jeder zusätzliche Handausschnitt ist eindeutig einem neuen, per SHA-256 deduplizierten Quellbild zugeordnet. 140 Hintergrundbeispiele stammen aus weiteren Bereichen der neuen Trainingsbilder, die keine annotierte Hand überschneiden.

Mit `--extra-train-manifest metadata/training_expansion.csv` zieht der Sampler pro Epoche 17.150 Ansichten aus dem zusätzlichen und dem ursprünglichen Pool. Er zieht innerhalb jeder Klasse und jedes Negativtyps ohne Zurücklegen und mischt alle ausgewählten Ansichten. Die Klasse `no_gesture` behält ihre Verteilung von 60 % anderen Handposen und 40 % Hintergründen. Batchgröße 32, 536 Updates pro Epoche, 30 Epochen, Seed, Initialisierung, Ausschnittvarianten und die Validierung auf 525 Bildern entsprechen `camera-position-30`. Der Ausgangsindex bleibt Grundlage jeder Auswertung. [Ergebnisse](ergebnisse.md#vergleich-mit-mehr-hagrid-trainingsdaten)

Der Gegenversuch mit `--exclude-extra-class three` entfernt eine Klasse ausschließlich aus dem Zusatzindex und behält ihre ursprünglichen Trainingsbilder und Quoten bei. Die Option und die Prüfsumme des eingelesenen Zusatzindex stehen in der Laufkonfiguration. [Zusatzdaten ohne neue Dreierbeispiele](ergebnisse.md#zusatzdaten-ohne-neue-dreierbeispiele)

## Abschließender Vergleich

### Gemeinsame Daten und Modellwahl

Die [Auswahldaten und zusätzlichen Testdaten](../metadata/README.md#eingefrorene-indizes-für-den-abschließenden-vergleich) werden mit `python -m gesture.benchmark_data` aus dem gepinnten HaGRID-Archiv reproduziert. Das Skript überprüft die alten Splits und schreibt dieselben Auswahlindizes. Die finale Auswahl und die Bewertungskriterien stehen im [Versuchsaufbau](planung.md#versuchsaufbau-des-quantitativen-vergleichs).

Beide Fine-Tuning-Versuche starten vom gespeicherten Kopf und Backbone des Laufes `camera-position-30` (IMAGENET1K_V1). Eingesetzt werden die 4.512 Trainingsbeispiele einschließlich des bisherigen Zusatzindex. Sie bieten je sieben Varianten, insgesamt 31.584 Ansichten mit Rückfall auf den ursprünglichen Ausschnitt, falls ein Quadrat die Kriterien nicht erfüllt. Pro Epoche werden entsprechend der ursprünglichen Klassen- und Negativtypquoten 4.900 Ansichten ohne Zurücklegen gezogen (154 Batches à höchstens 32). Die Transformationen bestehen aus Rotation bis ±10°, Helligkeits- und Kontrastvariation (je 0,15) und horizontalem Spiegeln. AdamW aktualisiert Kopf und freigegebene Backbone-Blöcke mit getrennten Lernraten. Die BatchNorm-Laufstatistiken bleiben eingefroren. Beide Läufe nutzen die 478 festgelegten Validierungsquadrate, Seed 42 und 12 Epochen. Die Checkpoints werden nach Validierungs-Macro-F1 und danach Validierungsverlust gespeichert.

```sh
python -m gesture.benchmark_data
python -m gesture.train --variant camera-position --run-name comparison-finetune-last6 \
  --epochs 12 --hidden-size 128 --selection-metric macro_f1 \
  --initial-checkpoint runs/camera-position-30/best.pt --unfreeze-last 6 \
  --learning-rate 0.0003 --backbone-lr 0.0001 --train-views-per-row 2 --augment-context \
  --extra-train-manifest metadata/training_expansion.csv \
  --square-validation-manifest metadata/comparison_validation.csv
python -m gesture.train --variant camera-position --run-name comparison-finetune-all \
  --epochs 12 --hidden-size 128 --selection-metric macro_f1 \
  --initial-checkpoint runs/camera-position-30/best.pt --unfreeze-last 13 \
  --learning-rate 0.0003 --backbone-lr 0.0001 --train-views-per-row 2 --augment-context \
  --extra-train-manifest metadata/training_expansion.csv \
  --square-validation-manifest metadata/comparison_validation.csv
```

Der Ausgangscheckpoint lässt sich mit dem `camera-position-30`-Befehl der [README](../README.md#bilder-und-kamera) erzeugen. Die übrigen acht historischen Checkpoints sind in der README und dem bisherigen [Ergebnisbericht](ergebnisse.md) beschrieben. Die Auswahl der endgültigen Vergleichsmodelle nutzt die gemeinsame Validierung. Die folgende Reproduktion schreibt eine separate Auswahl, damit die publizierte Auswahl mit den gemessenen Checkpoint-Prüfsummen erhalten bleibt.

```sh
python -m gesture.select_comparison \
  --checkpoint runs/baseline/best.pt --checkpoint runs/augmentation/best.pt \
  --checkpoint runs/linear-30/best.pt --checkpoint runs/mlp-30/best.pt \
  --checkpoint runs/camera-context-30/best.pt --checkpoint runs/camera-position-30/best.pt \
  --checkpoint runs/camera-position-expanded-30/best.pt \
  --checkpoint runs/camera-position-expanded-without-extra-three-30/best.pt \
  --checkpoint runs/comparison-finetune-last6/best.pt \
  --checkpoint runs/comparison-finetune-all/best.pt \
  --output runs/reproduced-selection.json
```

MediaPipe verwendet den gepinnten Hand Landmarker (FP16, Version 1) mit bis zu zwei Händen, CPU-Delegate und Detektions-, Handpräsenz- und Tracking-Konfidenz jeweils 0,5. Die vier langen Finger werden mechanisch über zwei Gelenkwinkel und die relative Distanz der Spitze zum Handgelenk klassifiziert. Der Daumen besitzt separate Winkel-, Abstands- und Seitenregeln. Der Regelvergleich testet drei vorab definierte Stufen der langen Finger (original/lockerer/strenger) und drei Stufen des Daumens, insgesamt neun Kombinationen. Die Geometrie, Schwellenwerte und Auswahlergebnisse sind in [finger_count.py](../gesture/finger_count.py), [select_comparison.py](../gesture/select_comparison.py) und [comparison_selection.json](../results/comparison_selection.json) dokumentiert. Die ausgewählte Regelvariante gilt für die gemeinsame Vergleichsaufgabe, der allgemeine 32-Kombinationen-Modus behält seine eigenen Standardeinstellungen.

### Videos und Auswertung

`gesture.compare_video` öffnet Dateien in einem gemeinsamen Fenster und verwendet automatisch die gespeicherte ROI und tatsächlichen Zeitstempel eigener Aufnahmen. `--roi x,y,side` legt für andere Videos ein festes Quadrat fest. Der Matrix- und Metrikvergleich `gesture.benchmark` prüft die Video-Prüfsummen und verarbeitet die inklusiven Frameintervalle sequenziell. Ein Manifest enthält `sample_id`, `source`, `group`, `person`, `file` (relativ zur Manifestdatei oder absolut), `expected`, `start_frame`, `end_frame`, `roi_x`, `roi_y`, `roi_side` und `sha256`. Weitere Metadaten wie `source_url` sind optional. Öffentliche Dateien können bei Bedarf anhand des festgelegten Links und Hashs geladen werden. Die Messung verarbeitet die ausgewählten Bilder und Videointervalle ohne die Quellvideos zu verändern.

Vollständiger Lauf auf dem Projekt-Mac, mit den lokal vorhandenen und lizenzierten Aufnahmen:

```sh
"$HOME/.local/share/hand-gesture-recognition/venv-comparison/bin/python" -m gesture.benchmark \
  --device cpu --video-manifest metadata/comparison_videos.csv \
  --video-manifest "$HOME/.local/share/hand-gesture-recognition/external-videos/asl-citizen-four/comparison_segments.csv" \
  --video-manifest captures/20261222-145917-d0wy2198/comparison_segments.csv \
  --output runs/reproduced-comparison
```

Mit einer neu trainierten Auswahl `--selection runs/reproduced-selection.json` angeben. Andere Geräte können geringfügig andere Gewichte, Ausgaben und Zeitmessungen ergeben. Die öffentlichen WLASL- und HaGRID-Daten lassen sich unabhängig beziehen. Die privaten Webcam- und ASL-Citizen-Aufnahmen benötigen die lokal verfügbaren Originale und jeweiligen Nutzungsrechte. Die CSVs der Auswertung speichern Versuchskennungen, Soll- und Ist-Zahlen, Laufzeiten und Status. Die Bildtest- und Videostichproben werden im Bericht einzeln ausgewiesen. Die veröffentlichten Ergebnisse liegen in `results/final_comparison/`. Mit `python -m gesture.benchmark_figures --results results/final_comparison` werden Tabellen und PDF-/PNG-Abbildungen aus den gespeicherten Metriken neu erzeugt.

## Dateien und Bedienung

| Datei | Aufgabe |
| --- | --- |
| [Konfiguration](../configs/experiment.json) | Datenquelle, Klassenreihenfolge, Vorverarbeitung und Startparameter |
| [common.py](../gesture/common.py) | Konfiguration, Prüfsummen, Downloads und Gerätewahl |
| [prepare.py](../gesture/prepare.py) | Index, Gruppenaufteilung, Auswahl und Wiederherstellung |
| [expand.py](../gesture/expand.py) | Trainingsbilder aus dem vorhandenen Archiv ergänzen |
| [data.py](../gesture/data.py) | Bildvertrag, Manifestprüfung und Dataset |
| [context.py](../gesture/context.py), [check_roi.py](../gesture/check_roi.py) | Zusätzliche quadratische Ausschnitte und Vergleich auf denselben Bildern |
| [model.py](../gesture/model.py) | MobileNet-Merkmale, Fine-Tuning, eigener Kopf und Checkpoint-Laden |
| [train.py](../gesture/train.py) | Training, Protokolle, Checkpoints und Laufzeitbudget |
| [evaluate.py](../gesture/evaluate.py) | Metriken, Vorhersagetabellen, Abbildungen und Validierungsauswahl |
| [predict.py](../gesture/predict.py) | Handausschnitt, Dokumentationsbeispiel und Kamera |
| [record.py](../gesture/record.py), [roi.py](../gesture/roi.py) | Aufnahme ohne Einblendungen und gemeinsames Quadrat |
| [benchmark_data.py](../gesture/benchmark_data.py), [select_comparison.py](../gesture/select_comparison.py) | Personengetrennte neue Quadrate, gemeinsame Validierung und Modellwahl |
| [compare_video.py](../gesture/compare_video.py), [video.py](../gesture/video.py) | Videoimport und gemeinsame Vorschau |
| [benchmark.py](../gesture/benchmark.py), [benchmark_metrics.py](../gesture/benchmark_metrics.py), [benchmark_figures.py](../gesture/benchmark_figures.py) | Gepaarte Bild-/Videomessung und Paper-Abbildungen |
| [Tests zur Aufnahme](../tests/test_record.py) | MP4 mit synthetischen Kamerabildern, Ausschnitt, Bedienung und Abbruch |
| [Tests](../tests/test_pipeline.py) | Daten- und Modellprüfungen, einschließlich Checkpoints beider Kopftypen |

Installation und funktionierende Befehle stehen zentral in der [README](../README.md). Rohdaten/Ausschnitte und Gewichte liegen lokal in data/ und runs/. Kleine Metadaten und Ergebnisse werden versioniert.

Die beiden ursprünglichen Hauptläufe benötigen insgesamt etwa 115 Sekunden Trainingszeit, der separate Kurzlauf etwa 2,5 Sekunden. Für den anschließenden Vergleich der Klassifikationsköpfe kommen rund 30 Sekunden hinzu. Diese Zeiten enthalten Berechnung der Merkmale, Kopftraining und Validierung. runs/training_budget.json führt die kumulierte Trainingszeit gegen das Limit von 16 Stunden.

## Prüfungen und Grenzen

31 automatisierte Tests bestanden. Die Aufnahme wurde mit synthetischen Kamerabildern und echtem MP4-Encoder und -Decoder geprüft. Eine eigene Webcam-Aufnahme mit neun Darstellungen der 4 liegt vor. Die Vergleichstests prüfen die Bildzeitpunkte, ROI, Auswertungslogik, Datentrennung und gezielt freigegebenen Modellblöcke. Der gemeinsame Videoimport wurde an der eigenen Aufnahme im Headless-Modus mit CSV-Export sowie an einem externen Clip im OpenCV-Fenster auf MPS geprüft. Zusätzlich wurden 24 Trainingsausschnitte visuell geprüft, die bisherigen HaGRID-Vergleichsläufe ausgeführt und das Kamerafenster vom Nutzer mit der ursprünglichen Baseline, `mlp-30`, `camera-context-30` und `camera-position-30` getestet.

Die früheren Live-Eindrücke waren qualitative Nutzereinschätzungen. Der abschließende Test nutzt 490 zuvor unbenutzte Personen, 41 externe Referenzvideos, drei zusätzliche Varianten und die eigene Kameraaufnahme. Die gemessenen Fehler und ihre Grenzen stehen im [Ergebnisbericht](ergebnisse.md#abschließender-gemeinsamer-vergleich-22122026).

Für die Abgabe stehen Skripte, Konfiguration, Datenbeispiele und Ergebnisse bereit. Das vierseitige Paper, Teamdaten und das verbindliche Moodle-Datum bleiben offen. Vom ursprünglichen Gesamtbudget von acht aktiven Stunden sind drei Stunden für das Paper vorgesehen; bereits verbrauchte Planung/Implementierung ist darin enthalten.

Technische Quellen: [TorchVision MobileNetV3-Small](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.mobilenet_v3_small.html), [PyTorch Transfer Learning](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html), [MPS](https://docs.pytorch.org/docs/stable/notes/mps.html), [OpenCV-Kamera](https://docs.opencv.org/4.x/dd/d43/tutorial_py_video_display.html).
