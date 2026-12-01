# Ergebnisse des ersten Prototyps

Stand: 01.12.2026. Ein Seed pro Variante, identische Personenaufteilung und Kopfinitialisierung. Die Testdaten wurden erst nach Abschluss beider Haupttrainingsläufe ausgewertet.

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

## Begleiteter Kameratest

Der erste Zugriff wurde von macOS blockiert. Nach Freigabe durch den Nutzer erschien das Kamerafenster und die Vorhersage lief.

Der Nutzer schätzte die korrekte Erkennung auf ungefähr 70 %. Nach zunächst allgemeinem Feedback benannte er three → peace als besonders häufige Verwechslung. Es wurde keine gelabelte Versuchsreihe aufgezeichnet; die Angabe ist ein subjektiver Praxisbefund und keine gemessene Webcam-Accuracy.

Die größere Unsicherheit unter eigener Beleuchtung, Handposition und Hintergrund zeigt eine Grenze der Übertragung. Die genaue Ursache ist mit diesem Test nicht isoliert. Eigene gelabelte Kameradaten wären eine Grundlage für einen späteren getrennten Verbesserungsversuch.

Eine Erinnerung an die festgelegte three-Pose (Zeige-, Mittel-, Ringfinger) wurde in der Oberfläche ergänzt. Dies ändert keine Modellgewichte oder die berichteten Testwerte. Es wurden keine Kamerabilder gespeichert.

## Nachweise und Reproduktion

- [Vergleichstabelle](../results/comparison.csv) und [Validierungsauswahl](../results/selected_model.json)
- [Baseline-Metriken](../results/baseline/metrics.json), [Vorhersagen](../results/baseline/predictions.csv), [Trainingsprotokoll](../results/baseline/training.json)
- [Augmentations-Metriken](../results/augmentation/metrics.json), [Vorhersagen](../results/augmentation/predictions.csv), [Trainingsprotokoll](../results/augmentation/training.json)
- [Qualitativer Live-Test](../results/live_test.json)
- [Ausführung und Tests](../README.md)

Das vorhandene Testset wurde jetzt betrachtet. Weitere Modelländerungen müssen als neue explorative Versuche gekennzeichnet oder auf einem zusätzlichen unabhängigen Holdout geprüft werden. Die hier gespeicherten ursprünglichen Ergebnisse bleiben nachvollziehbar erhalten.
