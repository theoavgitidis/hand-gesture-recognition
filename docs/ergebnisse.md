# Ergebnisse der Gestenerkennung

Stand: 01.12.2026. Die erste Runde vergleicht Baseline und Augmentation mit einem Seed, identischer Personenaufteilung und Kopfinitialisierung. Die Testdaten wurden nach Abschluss beider Haupttrainingsläufe ausgewertet.

## Bildklassifikation

3.500 Beispiele: 2.450 Training, 525 Validierung, 525 Test. Je 75 Testbeispiele pro Klasse, insgesamt 320 Testpersonen. Das Datenmanifest ist in [metadata](../metadata/manifest.csv) versioniert.

| Variante | Validierungs-Macro-F1 | Test-Accuracy | Test-Macro-F1 | Trainingszeit |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 0,7666 | 81,33 % | 0,8130 | 51,34 s |
| Augmentation | 0,7398 | 79,43 % | 0,7919 | 63,73 s |

Die Baseline wurde anhand der Validierung für die Demo ausgewählt. Die Augmentation verbesserte die gemessene Erkennung in diesem Versuch nicht. Ein einzelner Seed und kleine Testklassen erlauben keine statistisch abgesicherte allgemeine Aussage.

![Lernkurven beider Varianten](../results/learning_curves.png)

![Confusion-Matrix der Baseline auf 525 Testbeispielen](../results/baseline/confusion_matrix.png)

Die Baseline verwechselt im Bildtest insbesondere peace mit one (17 von 75 peace-Beispielen) und three mit four (16 von 75 three-Beispielen). three wird im Bildtest sechsmal als peace erkannt. Diese Häufigkeiten beschreiben den festen Bildtest, nicht den Live-Test.

Bei anderen Handposen werden in der Baseline 7 von 45 Beispielen fälschlich als Zielgeste erkannt; bei Hintergründen ohne Hand sind es 3 von 30. Für die Augmentationsvariante sind es 4 von 45 bzw. 4 von 30. Die Zahl unbekannter möglicher Handhaltungen ist damit nicht umfassend abgedeckt.

## Gesamt-Accuracy bei eingefrorenem MobileNet

Auf denselben 525 Validierungsbildern mit je 75 Bildern pro Klasse verbessert sich die Gesamt-Accuracy um **6,29 Prozentpunkte**. Die beiden neuen Läufe verwenden dieselben Trainingsbilder, Seed 42 und dieselbe Vorverarbeitung wie die Baseline ohne Augmentation. MobileNet bleibt eingefroren. Für jeden neuen Lauf entscheidet die höchste Validierungs-Accuracy über den Checkpoint, bei Gleichstand der niedrigere Validierungsverlust.

| Klassifikationskopf | Beste Epoche / Laufdauer in Epochen | Richtig | Validierungs-Accuracy | Validierungs-Macro-F1 |
| --- | ---: | ---: | ---: | ---: |
| Ursprünglicher linearer Kopf | 10 / 10 | 404 | 76,95 % | 0,7666 |
| Linearer Kopf, länger trainiert | 29 / 30 | 424 | 80,76 % | 0,8072 |
| Kopf mit 128 verborgenen Einheiten | 20 / 30 | 437 | **83,24 %** | **0,8321** |

Der längere lineare Lauf verwendet dieselbe Kopfinitialisierung wie die ursprüngliche Baseline und erreicht in Epoche 10 dieselbe Accuracy. Die Werte aller 240 MobileNet-Tensoren sind in den drei verglichenen Checkpoints identisch. Das Training der beiden neuen Läufe dauert zusammen 29,64 Sekunden auf MPS einschließlich Merkmalsextraktion und Validierung.

Mit der zusätzlichen Schicht steigen die korrekten Vorhersagen für `peace` von 44 auf 59 und für `three` von 45 auf 54. Bei `four` sinken sie von 54 auf 50. In der letzten Epoche liegt die Validierungs-Accuracy bei 81,14 %, während die Trainings-Accuracy weiter gestiegen ist. Der Checkpoint aus Epoche 20 ist der Kandidat für das anschließende Fine-Tuning.

Die drei Werte stammen aus der Validierung. Die beiden neuen Modelle wurden auf diesem Split ausgewählt und mit einem Seed trainiert. Ein unabhängiger Bildtest und ein quantitativer Webcam-Test für den neuen Kopf stehen aus.

## Begleiteter Kameratest

Der erste Zugriff wurde von macOS blockiert. Nach Freigabe durch den Nutzer erschien das Kamerafenster und die Vorhersage lief.

Der Nutzer schätzte die korrekte Erkennung auf ungefähr 70 %. Nach zunächst allgemeinem Feedback benannte er three → peace als besonders häufige Verwechslung. Es wurde keine gelabelte Versuchsreihe aufgezeichnet; die Angabe ist ein subjektiver Praxisbefund und keine gemessene Webcam-Accuracy.

Die größere Unsicherheit unter eigener Beleuchtung, Handposition und Hintergrund zeigt eine Grenze der Übertragung. Die genaue Ursache ist mit diesem Test nicht isoliert. Eigene gelabelte Kameradaten wären eine Grundlage für einen späteren getrennten Verbesserungsversuch.

Eine Erinnerung an die festgelegte three-Pose (Zeige-, Mittel-, Ringfinger) wurde in der Oberfläche ergänzt. Dies ändert keine Modellgewichte oder die berichteten Testwerte. Es wurden keine Kamerabilder gespeichert.

## Nachweise und Reproduktion

- [Vergleichstabelle](../results/comparison.csv) und [Validierungsauswahl](../results/selected_model.json)
- [Baseline-Metriken](../results/baseline/metrics.json), [Vorhersagen](../results/baseline/predictions.csv), [Trainingsprotokoll](../results/baseline/training.json)
- [Augmentations-Metriken](../results/augmentation/metrics.json), [Vorhersagen](../results/augmentation/predictions.csv), [Trainingsprotokoll](../results/augmentation/training.json)
- Validierung der Accuracy-Runde: [ursprünglicher Kopf](../results/baseline/val/metrics.json), [länger trainierter linearer Kopf](../results/linear-30/val/metrics.json), [Kopf mit verborgener Schicht](../results/mlp-30/val/metrics.json)
- [Qualitativer Live-Test](../results/live_test.json)
- [Ausführung und Tests](../README.md)

Das vorhandene Testset wurde jetzt betrachtet. Weitere Modelländerungen müssen als neue explorative Versuche gekennzeichnet oder auf einem zusätzlichen unabhängigen Holdout geprüft werden. Die hier gespeicherten ursprünglichen Ergebnisse bleiben nachvollziehbar erhalten.
