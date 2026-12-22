# hand-gesture-recognition

Wir vergleichen MediaPipe Hand Landmarker mit eigenen Zählregeln und MobileNetV3-Small quantitativ anhand derselben Webcam-Aufnahmen. Die Aufnahme ist implementiert. Videoimport und gemeinsame Auswertung stehen noch aus. Die bisherigen getrennten Tests beantworten die neue Forschungsfrage noch nicht. [Versuchsplan und vorgeschlagene Kriterien](docs/planung.md#vorschlag-für-den-videovergleich)

## Videos mit dem MobileNet-Quadrat aufnehmen

Im Repositoryverzeichnis mit einer der beiden unten beschriebenen Python-Umgebungen starten. Für die Aufnahme genügt OpenCV. Auf dem eingerichteten Mac funktioniert folgender Aufruf.

```sh
"$HOME/.local/share/hand-gesture-recognition/venv/bin/python" -m gesture.record --camera 0
```

1. Im Vorschaufenster die ganze Hand mittig ins grüne Quadrat halten, ungefähr zwei Drittel der Quadrathöhe ausfüllen. Vor dem Start wird nichts gespeichert.
2. Optional mit **0–5** die [vorgegebene Pose](docs/gesten.md) wählen oder mit **n** ein leeres Bild markieren. **0** steht für eine sichtbare Faust. Ohne Auswahl bleibt der Clip ungelabelt.
3. **Leertaste** kurz drücken, die Pose halten und erneut die **Leertaste** zum Speichern drücken. Für jeden weiteren Clip die Vorgabe neu wählen. **q** speichert eine laufende Aufnahme und beendet das Fenster.

Jede Sitzung erhält einen neuen Ordner in `captures/` (von Git ignoriert). Die MP4 enthält das **vollständige Kamerabild** einschließlich der Umgebung, ohne Ton, Rahmen oder Text. Die gleichnamige JSON-Datei dokumentiert Pose, Ausschnitt und Bildzeitpunkte. Auf einem synchronisierten Desktop kann der Systemdienst auch diesen Ordner synchronisieren. Mit `--output "$HOME/.local/share/hand-gesture-recognition/captures"` lässt sich ein Ziel außerhalb des Desktops wählen.

## Finger zählen mit MediaPipe

Eine sichtbare geschlossene Faust ergibt **0**. Die Zahlen **1–5** geben die Anzahl der ausgestreckten Finger an, zum Beispiel Daumen-hoch als **1**. Keine erkannte Hand wird als `no hand` angezeigt.

Die Befehle im Repositoryverzeichnis ausführen. Auf macOS liegen die Python-Umgebung und das Modell so auch bei einem synchronisierten Desktop lokal im Benutzerverzeichnis.

```sh
python3.13 -m venv "$HOME/.local/share/hand-gesture-recognition/venv"
"$HOME/.local/share/hand-gesture-recognition/venv/bin/python" -m pip install -r requirements-finger-count.txt
"$HOME/.local/share/hand-gesture-recognition/venv/bin/python" -m gesture.finger_count --camera 0 \
  --model-path "$HOME/.local/share/hand-gesture-recognition/hand_landmarker.task"
```

Der Hand Landmarker wird beim ersten Start aus der gepinnten Quelle geladen. Der Modus markiert die Handpunkte und zeigt die erkannten ausgestreckten Finger. Eine beliebige Bilddatei lässt sich über `--image PFAD_ZUM_BILD` prüfen.

Der geführte Kameratest fordert alle 32 Kombinationen und danach ein leeres Kamerabild an:

```sh
"$HOME/.local/share/hand-gesture-recognition/venv/bin/python" -m gesture.finger_count --camera 0 \
  --model-path "$HOME/.local/share/hand-gesture-recognition/hand_landmarker.task" \
  --benchmark runs/finger-count-trial.json
```

Nur die genannten Finger ausstrecken, die **Leertaste** kurz drücken und die Pose bis zur nächsten Aufforderung halten. Der Test erfasst die Vorhersage nach einer Sekunde und blendet sie währenddessen aus. **s** überspringt eine Pose, **q** beendet den Versuch. Ergebnisse werden nach jeder Eingabe lokal als JSON geschrieben. Die Datei enthält erwartete und erkannte Finger, keine Bilder. Für eine neue Sitzung einen anderen Dateinamen wählen. [Erste Ergebnisse](docs/ergebnisse.md#fingerzählen-mit-mediapipe)

## MobileNet für feste HaGRID-Gesten

Die sieben Klassen sind `fist`, `one`, `peace`, `three`, `four`, `palm` und `no_gesture`. Die Zahlen 0–5 bezeichnen die festen Posen in der **[Gestenübersicht mit Originalbildern](docs/gesten.md)**. Andere Fingerkombinationen werden nicht automatisch gleichgesetzt; Daumen-hoch ist ein Negativbeispiel.

## Einrichtung

Getestet mit Python 3.13 auf einem Mac mit Apple M3, 16 GiB RAM und MPS. `curl` muss verfügbar sein; unter macOS ist es vorinstalliert. Paketversionen sind in requirements.txt festgehalten.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Alle folgenden Befehle im Repositoryverzeichnis ausführen. Für CPU-Ausführung kann bei Training, Auswertung und Vorhersage `--device cpu` ergänzt werden.

## Daten vorbereiten

```sh
python -m gesture.prepare
```

Der Befehl lädt das gepinnte, ungefähr 1 GB große Archiv, prüft dessen SHA-256 und stellt die lokalen Ausschnitte anhand des versionierten Manifests wieder her. Bereits vorhandene, lesbare Ausschnitte werden weiterverwendet. Auf einem neuen Checkout bleiben damit Daten und Splits identisch.

`metadata/manifest.csv` enthält 3.500 Beispiele: 2.450 Training, 525 Validierung und 525 Test. Jede Klasse hat 500 Beispiele. Personen, Quellbilder und identische Quelldateien überschneiden sich nicht zwischen den Splits. Die Datenprüfung schließt Dokumentationspersonen vom finalen Test aus.

`--overwrite` wählt Daten neu aus. Das ist eine Änderung des Versuchsaufbaus und erfordert neue Versuche statt der Vermischung mit vorhandenen Ergebnissen.

## Trainieren und auswerten

```sh
python -m gesture.train --variant baseline
python -m gesture.train --variant augmentation
python -m gesture.evaluate --checkpoint runs/baseline/best.pt
python -m gesture.evaluate --checkpoint runs/augmentation/best.pt
```

Beide Varianten trainieren zehn Epochen mit denselben Anfangsgewichten und Daten. Nur die Ausgabeschicht wird trainiert. Der Unterschied ist die milde Trainingsaugmentation. Beste Checkpoints und die Auswahl des Demo-Modells beruhen auf dem Validierungs-Macro-F1; Testwerte beeinflussen diese Auswahl nicht.

Vorhandene Trainingsläufe werden nicht überschrieben. Für einen ausdrücklich neuen Lauf einen anderen `--run-name` verwenden. Der automatische Vergleich betrachtet die beiden kanonischen Läufe baseline und augmentation. Ein separater technischer Kurzlauf ist über `--smoke` möglich.

Rohdaten, Ausschnitte und Modellgewichte bleiben lokal in data/ und runs/. Der GitHub-Checkout enthält Skripte, Konfiguration, Manifest und gemessene Ergebnisse. Die lokalen trainierten Gewichte liegen in `runs/baseline/best.pt` und `runs/augmentation/best.pt`; sie werden durch die Trainingsbefehle neu erzeugt.

Für die explorative Verbesserung der Gesamt-Accuracy bleibt MobileNet eingefroren. Diese Befehle vergleichen längeres Training des linearen Kopfs mit einem Kopf mit zusätzlicher Schicht:

```sh
python -m gesture.train --variant baseline --run-name linear-30 --epochs 30 --selection-metric accuracy --cache-features
python -m gesture.train --variant baseline --run-name mlp-30 --epochs 30 --hidden-size 128 --selection-metric accuracy --cache-features
python -m gesture.evaluate --checkpoint runs/linear-30/best.pt --split val
python -m gesture.evaluate --checkpoint runs/mlp-30/best.pt --split val
```

Der [Vergleich mit mehr HaGRID-Trainingsdaten](docs/ergebnisse.md#vergleich-mit-mehr-hagrid-trainingsdaten) verwendet den zusätzlichen Trainingsindex und dieselben Validierungsbilder wie `camera-position-30`:

```sh
python -m gesture.train --variant camera-position --run-name camera-position-expanded-30 --epochs 30 --hidden-size 128 --selection-metric accuracy --cache-features --extra-train-manifest metadata/training_expansion.csv
python -m gesture.evaluate --checkpoint runs/camera-position-expanded-30/best.pt --split val
```

## Bilder und Kamera

```sh
python -m gesture.predict --example three
python -m gesture.predict --image PFAD_ZUM_HANDAUSSCHNITT.png
python -m gesture.predict --camera 0
```

Ohne `--checkpoint` wird das anhand der Validierung ausgewählte Modell aus results/selected_model.json verwendet. `--example` schneidet die Hand anhand der dokumentierten Originalannotation aus; `--image` erwartet bereits einen Handausschnitt. Eine automatische Handlokalisierung ist nicht enthalten.

Für die Webcam variiert `camera-context-30` die Ausschnittgröße. Der bisher für die Demo verwendete Checkpoint `camera-position-30` ergänzt verschobene Ausschnitte:

```sh
python -m gesture.train --variant camera-context --run-name camera-context-30 --epochs 30 --hidden-size 128 --selection-metric accuracy --cache-features
python -m gesture.train --variant camera-position --run-name camera-position-30 --epochs 30 --hidden-size 128 --selection-metric accuracy --cache-features
python -m gesture.predict --checkpoint runs/camera-position-30/best.pt --camera 0
```

Im Kamerafenster die ganze Hand mittig ins grüne Quadrat halten. Als Ausgangspunkt füllt sie ungefähr zwei Drittel der Höhe. Für `three` Zeige-, Mittel- und Ringfinger strecken. `q` beendet das Fenster und gibt die Kamera frei. Der angezeigte Score ist ein Modellwert, keine kalibrierte Wahrscheinlichkeit korrekter Erkennung.

macOS muss den Kamerazugriff für die startende Anwendung freigeben. Ein kurzer Test ohne Fenster und ohne Speicherung ist möglich:

```sh
python -m gesture.predict --camera 0 --headless --max-frames 1
```

## Gemessene Ergebnisse

Ein Durchlauf je Variante, 525 Testbeispiele von 320 Personen, 75 Beispiele pro Klasse:

| Variante | Validierungs-Macro-F1 | Test-Accuracy | Test-Macro-F1 |
| --- | ---: | ---: | ---: |
| Baseline | 0,7666 | 81,33 % | 0,8130 |
| Augmentation | 0,7398 | 79,43 % | 0,7919 |

Die Baseline wurde für die Demo gewählt. Die beiden Haupttrainingsläufe dauerten zusammen etwa 115 Sekunden auf MPS, ohne Einrichtung und Download. Ein einzelner Seed erlaubt keine Aussage über statistisch abgesicherte Überlegenheit.

Im anschließenden Vergleich mit eingefrorenem MobileNet stieg die Gesamt-Accuracy auf denselben 525 Validierungsbildern von 76,95 % auf 80,76 % mit längerem linearem Training und auf 83,24 % mit einer zusätzlichen verborgenen Schicht. Beide Läufe zusammen dauerten rund 30 Sekunden auf MPS. Der beste Checkpoint für den nächsten Versuch stammt aus Epoche 20. [Validierungsvergleich](docs/ergebnisse.md#gesamt-accuracy-bei-eingefrorenem-mobilenet)

Im begleiteten Live-Test schätzte der Nutzer die Erkennung auf ungefähr 70 %, besonders mit Verwechslungen von `three` zu `peace`. Das ist eine qualitative Einschätzung ohne gelabelte Versuchsreihe und keine separat gemessene Webcam-Accuracy. Sie zeigt eine Grenze der Übertragung von HaGRID auf die eigene Kamera. Details: [Ergebnisbericht](docs/ergebnisse.md).

Beim anschließenden Live-Versuch mit dem neuen Kopf funktionierten vor allem Faust und 5. Mit zusätzlichem Training auf quadratischen Ausschnitten stieg die Accuracy auf 178 breiten HaGRID-Ausschnitten von 18,0 % auf 59,0 %. Auf den 525 normalen Validierungsbildern erreicht das Kameramodell 82,10 %. Im Live-Test mit diesem Modell hing die Erkennung von 1 und 2 von der Position ab, 3 flackerte zwischen mehreren Vorhersagen und 4 wurde meist als 5 erkannt. [Ausschnittvergleich](docs/ergebnisse.md#einfluss-des-bildausschnitts)

Das zusätzliche Training mit verschobenen Ausschnitten steigerte die Accuracy auf diagonal verschobenen HaGRID-Ausschnitten von 64,6 % auf 68,9 %. Die Verwechslung von 4 mit 5 trat seltener auf. Der Nutzer berichtete im anschließenden Live-Test von einer deutlichen Verbesserung. In der Aufnahme sind vereinzelte Verwechslungen weiter sichtbar. [Positionsvergleich](docs/ergebnisse.md#einfluss-der-handposition)

Mit 2.062 zusätzlichen HaGRID-Trainingsbeispielen stieg die Gesamt-Accuracy bei gleichem Updatebudget von 81,71 % auf 83,24 %. Die Erkennung von 3 verschlechterte sich auf den normalen Validierungsbildern und im anschließenden Live-Versuch. Für die Demo bleibt der ursprüngliche Positionslauf vorgesehen. [Vergleich mit mehr Trainingsdaten](docs/ergebnisse.md#vergleich-mit-mehr-hagrid-trainingsdaten)

## Prüfungen

```sh
python -m pytest -q
```

Die automatisierten Tests prüfen unter anderem Aufnahme und Videoformat mit synthetischen Bildern, Fingerzählung, Datensplit-Leakage, Farbreihenfolge, das Laden beider Kopftypen, die Auswahl der quadratischen Kontexte und die Verteilung der Trainingsansichten pro Epoche. Training, Einzelbildmodus und Kamerazugriff wurden zusätzlich praktisch durchlaufen.

## Projekt und Dokumentation

- [Aktueller Projektplan und Prüfungsanforderungen](docs/planung.md)
- [Technische Umsetzung und Befehle](docs/implementierung.md)
- [Entscheidungen](docs/entscheidungen.md)
- [Gestenübersicht mit Originalbildern](docs/gesten.md)
- [Datensatzbewertung](docs/datenbewertung.md)
- [Ergebnisse und Grenzen](docs/ergebnisse.md)
- [KI-Nutzungsprotokoll](docs/ki-nutzung.md)

Vorgesehen sind insgesamt 8 Stunden aktive Projektarbeit und bei Bedarf höchstens 16 Stunden zusätzliche Trainingszeit. Die verbindliche Moodle-Frist ist noch zu prüfen. Das Paper darf maximal vier IEEE-Seiten inklusive aller Inhalte umfassen und steht noch aus.

Nicht mehr verwendeter Code und veraltete Dokumentation werden entfernt oder aktualisiert. Für berichtete Ergebnisse benötigte Trainings- und Auswertungsskripte bleiben erhalten. Datenquelle: [cj-mills/hagrid-sample-30k-384p](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p); [HaGRID-Bildnachweis und Lizenz](docs/assets/hagrid/NOTICE.md).
