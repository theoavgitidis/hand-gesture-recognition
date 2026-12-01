# Implementierungsplan

Stand: 01.12.2026. **Ausgearbeiteter Vorschlag; noch keine Modellimplementierung oder Trainingsläufe.**
Bestätigt sind HaGRID, die [sieben Klassen](gesten.md), das Zeitbudget und das vierseitige Paper. Die folgenden technischen Festlegungen bilden den vorgeschlagenen Ansatz.

## 1. Ziel der ersten Version

Eine lokale Python-Anwendung klassifiziert einen Bildausschnitt als fist, one, peace, three, four, palm oder no_gesture.
Dieselbe Vorverarbeitung und derselbe gespeicherte Klassifikator werden für Einzelbilder und die Mac-Kamera verwendet.
Für die Live-Demo hält der Nutzer eine Hand in einen eingeblendeten quadratischen Bereich. Die Hand soll diesen Bereich mit etwas Rand ausfüllen.
Das Modell verarbeitet auch den leeren Bereich; no_gesture ist eine gelernte Klasse.

Der Umfang umfasst einen Modelltyp, zwei Trainingsvarianten und ein einfaches Kamerafenster. Automatische Handlokalisierung, mehrere Hände, Weboberfläche und Modellvergleiche mit weiteren Architekturen sind nicht eingeplant.

## 2. Technik und Modell

| Bestandteil | Vorschlag |
| --- | --- |
| Umgebung | Projektlokale Python-Umgebung; kompatible Paketversionen bei der Einrichtung festhalten |
| Modellbibliothek | PyTorch und TorchVision |
| Modell | MobileNetV3-Small mit ausdrücklich gewählten ImageNet-Gewichten IMAGENET1K_V1 |
| Eigener Klassifikator | Globales Average Pooling der Merkmale und eine neue lineare Ausgabeschicht für sieben Klassen |
| Trainierbare Parameter | Nur die neue Ausgabeschicht; vortrainierter Merkmalsextraktor bleibt eingefroren und im eval-Modus |
| Bildverarbeitung / Kamera | Pillow für Bilddateien, OpenCV für Kamerazugriff und Anzeige |
| Auswertung | scikit-learn für Metriken und Matplotlib für Abbildungen |
| Datenbezug | huggingface_hub mit festgehaltener Dataset-Revision |
| Konfiguration | Eine gemeinsame JSON-Datei mit den beiden Varianten baseline und augmentation |

Lokal ermittelte Hardware: Apple M3, arm64, 16 GiB RAM. MPS wird bei der Einrichtung auf tatsächliche Verfügbarkeit geprüft; CPU bleibt als Ausführungsoption erhalten. Es wurde noch kein Laufzeittest des Modells durchgeführt.

Die ImageNet-Gewichte liefern allgemeine Bildmerkmale. Wir entwickeln und trainieren die Zuordnung dieser Merkmale zu unseren sieben Gesten selbst.
BatchNorm-Zustände des eingefrorenen Teils dürfen beim Training nicht weiterlaufen; requires_grad=False allein genügt dafür nicht.

Grundlagen: [TorchVision MobileNetV3-Small](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.mobilenet_v3_small.html), [PyTorch Transfer Learning](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html), [MPS-Backend](https://docs.pytorch.org/docs/stable/notes/mps.html).

## 3. Datenaufbereitung

1. Das bereits geprüfte [30k-Archiv](datenbewertung.md) in der festgelegten Revision lokal beziehen. Nur vorhandene Bilddateien mit ihren JSON-Annotationen verknüpfen.
2. Einen Index mit Quellbild, user_id, Handbox und Quelllabel erstellen. Unvollständige Annotationen, ungültige Boxen und sehr kleine oder unklare Hände herausfiltern; Ausschlusszahlen protokollieren.
3. Die sechs positiven Labels direkt übernehmen. Als anfängliche Zielgröße höchstens 500 brauchbare Beispiele pro Klasse verwenden. Eine kleinere tatsächliche Auswahl ist zulässig und wird berichtet.
4. Für no_gesture ungefähr 300 Handausschnitte aus den klar anderen Posen like, dislike, call und rock sowie 200 Hintergrundausschnitte ohne Hand vorsehen. Keine pauschale Zuordnung sämtlicher anderer HaGRID-Labels. Unklare Grenzfälle ausschließen.
5. Hintergrundausschnitte aus HaGRID-Bildern erzeugen, die sich mit keiner annotierten, zusätzlich gepufferten Handbox überschneiden. Stichproben visuell prüfen. Bei unzureichenden Beispielen kleine eigene Aufnahmeserien ergänzen; dann alle Klassen mit derselben Kamera aufnehmen und nach Personen/Sitzungen gruppieren.
6. Personen ungefähr im Verhältnis 70/15/15 auf Training, Validierung und Test aufteilen. Danach Ausschnitte und die Klassenauswahl je Split erzeugen. Alle Ausschnitte eines Ursprungsbilds bleiben zusammen. Dokumentationsbilder und ihre Personen werden vom finalen Test ausgeschlossen.
7. Mit demselben Seed die Auswahl festhalten; Klassenzahlen und beide Negativtypen pro Split prüfen. Die Zielgröße ist etwa 3.500 Beispiele insgesamt, keine bereits bestätigte Datenmenge. In Validierung und Test sollen beide Negativtypen vertreten sein.

Vor dem ersten Training werden Labelreihenfolge, Manifest und Splits eingefroren. Änderungen an Daten oder Splits erfordern anschließend einen neuen, benannten Versuch für beide Trainingsvarianten.

Die Original-no_gesture-Handboxen können später nach Sichtprüfung ergänzen. Für die erste Version vermeiden die eindeutigen anderen Posen zusätzlichen Aufwand für die Beurteilung unklarer ruhender Hände. Das Modell wird dadurch nicht automatisch alle unbekannten Handhaltungen zuverlässig zurückweisen; dies bleibt eine Grenze der Auswertung.

## 4. Einheitliche Vorverarbeitung

- HaGRID-Handbox um etwa 20 % pro Seite erweitern, auf das Bild begrenzen und mit neutralem Rand quadratisch ergänzen. Den genauen Randwert in der Konfiguration speichern.
- Ganze Hand erhalten; mit bilinearer Interpolation auf 224 × 224 Pixel skalieren, in RGB umwandeln und mit den ImageNet-Normalisierungswerten der gewählten Gewichte normalisieren.
- Beim Kamerabild zuerst den festen Bereich auswählen und OpenCVs BGR-Reihenfolge in RGB umwandeln; danach dieselbe Funktion wie für Bilddateien verwenden.
- Den zentralen Standardschnitt der TorchVision-Vorverarbeitung nicht ungeprüft übernehmen: Er könnte Fingerspitzen entfernen. Unsere angepasste Größenbehandlung wird dokumentiert.
- Für die Vergleichsvariante ausschließlich im Training milde Rotation bis etwa ±10° sowie geringe Helligkeits- und Kontraständerungen anwenden. Genügend Rand erhalten und Beispiele visuell kontrollieren.
- Validierung und Test bleiben deterministisch und ohne zufällige Augmentation.

Die konkreten Augmentationsstärken werden vor den beiden Hauptläufen festgelegt. Sie sind Startwerte, keine bereits optimierten Hyperparameter.

## 5. Training und kontrollierter Vergleich

Forschungsfrage als Vorschlag: **Verbessert milde Datenaugmentation die Erkennung der festgelegten Gesten bei unbekannten Personen?**

| Einstellung | Gemeinsamer Startwert |
| --- | --- |
| Eingabe | 224 × 224 RGB |
| Ausgaben | Sieben Logits in gespeicherter Labelreihenfolge |
| Verlust | Cross-Entropy auf den Logits |
| Optimierer | AdamW für die neue Ausgabeschicht |
| Lernrate / Weight Decay | 0,001 / 0,0001 |
| Batchgröße | 32; bei Speicherproblemen für beide Varianten gleich reduzieren |
| Laufumfang | Höchstens 10 Epochen je Variante |
| Checkpoint | Höchster Macro-F1 auf der Validierung; bei Gleichstand geringerer Validierungsverlust |
| Startbedingungen | Gleicher Split, gleiche Anfangsgewichte des Kopfes und gleicher dokumentierter Seed |
| Unterschied | Baseline ohne zufällige Augmentation; Vergleich mit den festgelegten Transformationen |

Vor den Hauptläufen ein kurzer Durchlauf mit wenigen Beispielen: Daten laden, einen Batch trainieren, speichern, neu laden und vorhersagen.
Loss, Accuracy, Validierungs-Macro-F1 und Laufzeit pro Epoche protokollieren. Den finalen Test während der Entwicklung nicht zur Modellwahl verwenden.
Die 16 Stunden zusätzliche Trainingszeit sind eine Obergrenze für alle Läufe zusammen. Nach einem kurzen Lauf die voraussichtliche Dauer prüfen und nötigenfalls den gemeinsamen Umfang beider Varianten reduzieren.

Der Vergleich umfasst zunächst einen Seed. Unterschiede werden als explorativer Befund dargestellt, nicht als statistisch abgesicherte Überlegenheit.

## 6. Auswertung und Kamera

Nach Abschluss der Modellwahl beide vorab definierten Varianten auf demselben finalen Test auswerten. Danach keine Änderungen aufgrund dieser Testergebnisse als ungetestete Verbesserung ausgeben.

- Eine Ergebnistabelle: Accuracy, Macro-F1 und F1 je Klasse; Testumfang immer mit angeben.
- Eine Confusion-Matrix des anhand der Validierung gewählten Demo-Modells; beide Matrizen und Einzelvorhersagen für die Nachvollziehbarkeit speichern.
- Für no_gesture zusätzlich getrennt berichten, wie oft andere Handhaltungen und Bilder ohne Hand fälschlich als Zielgeste erkannt werden.
- Einige typische Verwechslungen und den Unterschied zwischen HaGRID-Ausschnitten und eigener Webcam diskutieren.

Die Demo zeigt Kamerabild, Bildbereich, Klassenname und Modellscore. Sie beendet sich über q und gibt die Kamera frei. Ein kurzer manueller Durchlauf umfasst alle sechs Zielposen, Daumen-hoch und einen leeren Bereich.
Erste Version ohne zeitliche Glättung. Eine spätere Glättung ist optional und gehört nicht zur Bildklassifikationsmetrik. Falls FPS gemessen werden, Kamerapipeline und reine Modelllaufzeit unterscheiden.
Kamerazugriff und tatsächliche Kompatibilität werden in der Umsetzung geprüft. [OpenCV-Kamerabeispiel](https://docs.opencv.org/4.x/dd/d43/tutorial_py_video_display.html)

## 7. Geplante Dateien und Ergebnisse

Die folgenden Pfade beschreiben die künftige Struktur; sie sind noch nicht implementiert.

| Pfad | Aufgabe |
| --- | --- |
| requirements.txt | Reproduzierbare Paketversionen |
| configs/experiment.json | Gemeinsame Parameter, Datenquelle, Klassenreihenfolge und Varianten |
| gesture/prepare.py | Download, Index, Personensplits und Ausschnitte |
| gesture/data.py | Gemeinsame Vorverarbeitung und Dataset |
| gesture/model.py | Modellaufbau, eingefrorene Merkmale und Checkpoints |
| gesture/train.py | Trainingsschleife und Auswahl des besten Checkpoints |
| gesture/evaluate.py | Metriken, Vorhersagetabelle und Abbildungen |
| gesture/predict.py | Einzelbild- und Kameramodus mit identischer Vorverarbeitung |
| metadata/manifest.csv | Kleine versionierte Liste ausgewählter Quellen, Boxen, Labels, Negativtyp und Splits |
| metadata/dataset_summary.json | Dataset-Revision, Filterzahlen, Klassenzahlen und Manifest-Prüfsumme |
| results/ | Kleine CSV-/JSON-Ergebnisse, Lernkurven und Confusion-Matrices |
| tests/test_pipeline.py | Kritische Daten- und Modellprüfungen |

Rohdaten und Ausschnitte liegen unter data/, Checkpoints unter runs/; beides bleibt lokal.
Ein Checkpoint enthält Architektur, Gewichtskennung, Zustandswerte des trainierten Modells, Klassenreihenfolge, Vorverarbeitung, Konfiguration und Manifest-Prüfsumme.
Ein einfaches Python-Paketverzeichnis mit __init__.py genügt; keine zusätzliche Build- oder Deployment-Infrastruktur.

Vorgesehene Bedienung: Daten vorbereiten, baseline trainieren, augmentation trainieren, auswerten, anschließend Bild- oder Kameramodus starten. Die spätere README erhält die tatsächlich funktionierenden Befehle.

## 8. Reihenfolge und Gesamtbudget

| Reihenfolge | Aktive Zeit | Überprüfbares Ergebnis |
| --- | ---: | --- |
| Planung abschließen | 0,5 h | Ansatz, Forschungsfrage und einheitliche Konfiguration |
| Umgebung und kurzer Funktionslauf | 0,5 h | Imports, Gewichte und ein Vorwärtslauf mit Testtensor auf MPS/CPU funktionieren |
| Daten vorbereiten und prüfen | 1,5 h | Sichtgeprüfte Beispiele, Manifest, feste Personensplits |
| Modell und zwei Trainingsvarianten | 1,0 h | Trainingsskript, Protokolle und ladbare Checkpoints |
| Finale Auswertung | 0,5 h | Tabelle, Confusion-Matrices, Fehlerbeispiele |
| Einfache Kamerademo | 0,5 h | Alle Zielposen und Negativfälle manuell durchlaufen |
| Repository und Nachvollziehbarkeit | 0,5 h | Funktionsfähige Anleitung, aktuelle Dateien und KI-Protokoll |
| Paper und Schlussprüfung | 3,0 h | Maximal vier IEEE-Seiten inklusive allem |
| **Gesamt** | **8,0 h** | **Zusätzlich höchstens 16 h Trainingslaufzeit** |

Die Planungszeit ist Teil dieser acht Stunden, keine zusätzliche neue Zeitfreigabe. Bereits verbrauchte aktive Zeit ist vom verbleibenden Budget abzuziehen. Die Aufteilung ist knapp und setzt einen einfachen Prototyp voraus.
Bei Verzögerungen zuerst Komfortfunktionen streichen und die Datenauswahl verkleinern; den Vergleich für beide Varianten konsistent halten. Auswertung und Paper behalten Vorrang.

## 9. Prüfpunkte und Abgabe

- Vor Training: keine Personen- oder Ursprungsbildüberschneidung zwischen Splits; alle sieben Klassen und beide Negativtypen im Test vertreten; dokumentierte Ausschlussregeln.
- Vor Hauptläufen: gültige Batches und Logits, endlicher Verlust, eingefrorene Merkmale einschließlich BatchNorm; Modell nach Speichern/Laden mit derselben Klassenreihenfolge verwendbar.
- Vor Demo: identische Bildvorverarbeitung, korrekte Farbreihenfolge, verständliche Fehler bei nicht verfügbarer Kamera und Freigabe beim Beenden.
- Vor Abgabe: vollständige Skripte und Konfigurationen, Datenbeispiele und Quellen; Ergebnisse im Paper entsprechen gespeicherten Tabellen; höchstens vier Seiten; KI-Erklärung und Protokoll vollständig.

Für das Paper genügen eine kompakte Beschreibung von Daten/Splits und Transfer Learning, eine Ergebnistabelle sowie eine Confusion-Matrix mit Fehlerdiskussion. Die vorhandene Gestengalerie bleibt in der Repository-Dokumentation und muss nicht als sieben große Einzelbilder ins Paper.
