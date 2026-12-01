# Ergebnisse der Gestenerkennung

## Fingerzählen mit MediaPipe

In einer lokalen Sichtprobe erkannte der Zählmodus unter anderem Daumen-hoch als 1, Zeige- und kleinen Finger als 2 und zwei unterschiedliche Dreierkombinationen. Zwei erkannte OK-Posen ergaben nach Ergänzung der Pinzettengriffregel 3. Bei je einem seitlichen `call`-Beispiel und einem `ok`-Beispiel verfehlte der Detektor die Hand. Die Sichtprobe diente auch zur Entwicklung der Regeln und ist keine unabhängige Auswertung.

### Geführter Kameraversuch

Am 01.12.2026 wurde auf einem Mac je ein Kameramoment pro ausführbarer Pose ausgewertet. Ein erster Durchlauf wurde verworfen, weil Tastendrücke laut Nutzer teilweise nur zum Weitergehen dienten oder bei einer anderen als der geforderten Pose erfolgten. In der Wiederholung erfasste der Test die Ausgabe eine Sekunde nach dem Tastendruck und blendete die Vorhersage währenddessen aus.

Die Wiederholung ergab **28 von 31 korrekten Zählungen (90,3 %)**. In denselben 28 Versuchen stimmten auch die einzelnen Finger. Zeige- und Ringfinger als Zweierkombination wurden übersprungen. Die abschließende Aufforderung für ein leeres Bild wurde in dieser Sitzung nicht aufgezeichnet. Alle 31 erfassten Posen lieferten Handpunkte. Ein separater technischer Kameratest ergab bei leerem Bild `no_hand`.

| Geforderte Anzahl | Richtig | Aufgezeichnet |
| --- | ---: | ---: |
| 0 | 1 | 1 |
| 1 | 5 | 5 |
| 2 | 9 | 9 |
| 3 | 8 | 10 |
| 4 | 5 | 5 |
| 5 | 0 | 1 |

Bei Daumen + Mittel- + kleinem Finger und bei der offenen Hand fehlte in der Ausgabe der Mittelfinger. Bei Daumen + Ring- + kleinem Finger fehlte der kleine Finger. Der Versuch prüfte eine Person in einer Sitzung. Die erwarteten Finger ergeben sich aus den Aufforderungen. Ohne gespeicherte Kamerabilder lässt sich die tatsächliche Ausführung nicht nachträglich prüfen. Die Quote beschreibt die erfassten Versuche dieser Sitzung.

Die 20 automatisierten Tests decken unter anderem Position, Maßstab und Drehung der synthetischen Handpunkte, den verzögerten Aufnahmezeitpunkt und die getrennte Bewertung von Anzahl, genauer Kombination und leerem Bild ab.

## Bildklassifikation

Stand: 01.12.2026. Die erste Runde vergleicht Baseline und Augmentation mit einem Seed, identischer Personenaufteilung und Kopfinitialisierung. Die Testdaten wurden nach Abschluss beider Haupttrainingsläufe ausgewertet.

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

Mit der zusätzlichen Schicht steigen die korrekten Vorhersagen für `peace` von 44 auf 59 und für `three` von 45 auf 54. Bei `four` sinken sie von 54 auf 50. In der letzten Epoche liegt die Validierungs-Accuracy bei 81,14 %, während die Trainings-Accuracy weiter gestiegen ist. Der beste Checkpoint dieses Laufs stammt aus Epoche 20.

Die drei Werte stammen aus der Validierung. Die beiden neuen Modelle wurden auf diesem Split ausgewählt und mit einem Seed trainiert. Ein unabhängiger Bildtest und ein quantitativer Webcam-Test für den neuen Kopf stehen aus.

## Begleiteter Kameratest

Der erste Zugriff wurde von macOS blockiert. Nach Freigabe durch den Nutzer erschien das Kamerafenster und die Vorhersage lief.

Der Nutzer schätzte die korrekte Erkennung auf ungefähr 70 %. Nach zunächst allgemeinem Feedback benannte er three → peace als besonders häufige Verwechslung. Es wurde keine gelabelte Versuchsreihe aufgezeichnet; die Angabe ist ein subjektiver Praxisbefund und keine gemessene Webcam-Accuracy.

Die größere Unsicherheit unter eigener Beleuchtung, Handposition und Hintergrund zeigt eine Grenze der Übertragung. Die genaue Ursache ist mit diesem Test nicht isoliert. Eigene gelabelte Kameradaten wären eine Grundlage für einen späteren getrennten Verbesserungsversuch.

Eine Erinnerung an die festgelegte three-Pose (Zeige-, Mittel-, Ringfinger) wurde in der Oberfläche ergänzt. Es wurden keine Kamerabilder gespeichert.

Mit dem späteren Checkpoint `mlp-30` meldete der Nutzer, dass vor allem 5 und Faust überwiegend erkannt wurden. Damit war die höhere Accuracy auf den ursprünglichen HaGRID-Ausschnitten im Live-Eindruck allein kein verlässlicher Indikator. Für diesen zweiten Versuch liegt ebenfalls keine Zählung gelabelter Versuche vor.

## Einfluss des Bildausschnitts

Für dieselben 178 Validierungsbilder mit je einer isolierbaren Zielgeste wurden der ursprüngliche Handausschnitt, ein enges Quadrat und ein Quadrat mit 1,7-facher Seitenlänge verglichen. Alle drei Varianten sind um dieselbe Hand zentriert. Die Stichprobe enthält die sechs Zielgesten mit unterschiedlichen Häufigkeiten. Sie umfasst genau die Bilder, bei denen beide Quadrate ins Bild passen und keine zweite annotierte Hand im größeren Quadrat liegt.

| Checkpoint | Ursprünglicher Ausschnitt | Enges Quadrat | Weites Quadrat |
| --- | ---: | ---: | ---: |
| Ursprüngliche Baseline | 80,9 % | 64,0 % | 16,3 % |
| Kopf mit höherer Bild-Accuracy (`mlp-30`) | 86,5 % | 70,8 % | 18,0 % |
| Kopf mit Kontexttraining (`camera-context-30`) | 83,7 % | 79,8 % | 59,0 % |

Der Kontextlauf übernimmt Architektur, Initialisierung und Datenaufteilung von `mlp-30`. Die neuen Ausschnitte enthalten echten Hintergrund aus demselben Quellbild. MobileNet bleibt eingefroren. Der Checkpoint aus Epoche 24 erreicht **82,10 %** auf den normalen 525 Validierungsbildern gegenüber **83,24 %** mit `mlp-30`. Für weite Quadrate steigt die Zahl richtiger Vorhersagen von 32 auf 105. Der neue Kopf wurde auf einer Mischung von Ausschnittgrößen validiert. Der gezeigte Ausschnittvergleich verwendet einen Teil derselben Validierungspersonen und ist explorativ.

Beim Live-Test mit `camera-context-30` wechselte die Erkennung von 3 laut Nutzer etwa alle 0,2 Sekunden zwischen 3, 4 und 5. Die Ausgabe für 2 blieb je nach Position stabil richtig oder stabil bei 5. Die Ausgabe für 1 variierte mit der Position zwischen 0, 1 und gelegentlich 5. Die 4 wurde überwiegend als 5 erkannt. Gelabelte Einzelversuche und gemessene Zeiten liegen für dieses Feedback nicht vor.

Reproduktion nach dem Training der drei Checkpoints:

```sh
python -m gesture.check_roi --checkpoint runs/baseline/best.pt --checkpoint runs/mlp-30/best.pt --checkpoint runs/camera-context-30/best.pt
```

Detailzahlen stehen in [roi_check.json](../results/roi_check.json). Die Accuracy über alle sieben Klassen auf den normalen Ausschnitten steht in den [Validierungsmetriken](../results/camera-context-30/val/metrics.json).

## Einfluss der Handposition

`camera-position-30` ergänzt zum Kontexttraining Ausschnitte mit Versatz von 10 % der Quadratseite auf jeweils einer Achse. Für den Vergleich werden 204 Validierungsbilder ausgewählt, bei denen ein zentriertes Quadrat und alle vier diagonal versetzten Quadrate ins Bild passen und nur die annotierte Zielhand enthalten. Die Diagonalen kommen im Training nicht vor. Die 816 verschobenen Ansichten stammen von denselben 204 Bildern und sind voneinander abhängig.

| Checkpoint | Zentriert richtig | Verschoben richtig | Andere Vorhersage als zentriert | 4 als 5 in verschobenen Ansichten |
| --- | ---: | ---: | ---: | ---: |
| `camera-context-30` | 66,7 % | 64,6 % | 25,0 % | 54 von 156 |
| `camera-position-30` | 71,6 % | 68,9 % | 24,0 % | 34 von 156 |

Die verschobenen Ansichten von 1, 3 und 4 wurden häufiger richtig erkannt. Die Zahl richtig erkannter Zweien blieb bei 42 von 80. Bei der 5 ging sie von 146 auf 132 von 196 zurück. Auf den normalen 525 Validierungsbildern erreichte der neue Kopf **81,71 %** gegenüber 82,10 % mit `camera-context-30`. Die Vorhersagen änderten sich bei einem Positionswechsel fast gleich häufig.

Im anschließenden Live-Versuch mit `camera-position-30` berichtete der Nutzer von einer deutlichen Verbesserung. In einem lokal gesichteten Ausschnitt von 20 Sekunden blieben einzelne Wechsel von 4 zu 5 und von 3 zu 4 sichtbar. Der Befund ist qualitativ. Gelabelte Einzelversuche und eine gemessene Webcam-Accuracy liegen weiterhin nicht vor.

```sh
python -m gesture.check_roi --positions --checkpoint runs/camera-context-30/best.pt --checkpoint runs/camera-position-30/best.pt
```

[Positionsvergleich](../results/position_check.json) und [Validierungsmetriken](../results/camera-position-30/val/metrics.json).

## Vergleich mit mehr HaGRID-Trainingsdaten

Der Trainingspool stieg von 2.450 auf 4.512 Beispiele und umfasst 688 zusätzliche Personen. Beide Läufe verwendeten dieselbe Kopfinitialisierung, sieben Ausschnittvarianten, feste Validierung und 536 Optimiererschritte pro Epoche über 30 Epochen. Die zusätzlichen Trainingsansichten wurden mit festen Klassenquoten pro Epoche gezogen. Im Lauf kamen alle 31.584 Ansichten des größeren Pools mindestens einmal vor. MobileNet blieb eingefroren.

| Validierung | `camera-position-30` | `camera-position-expanded-30` |
| --- | ---: | ---: |
| Normale Ausschnitte aller sieben Klassen (525 Bilder) | 429 / 525 · 81,71 % | 437 / 525 · **83,24 %** |
| Macro-F1 auf denselben 525 Bildern | 0,8170 | **0,8301** |
| Gemischte Kameraansichten zur Checkpoint-Auswahl (3.675 Ansichten) | 75,89 % | **78,20 %** |
| Diagonal verschobene Ausschnitte (816 Ansichten) | 562 / 816 · 68,87 % | 588 / 816 · **72,06 %** |
| Weite Quadrate (178 Bilder) | 110 / 178 · 61,80 % | 116 / 178 · **65,17 %** |

Auf den normalen Ausschnitten sank die Zahl richtig erkannter Dreien von 56 auf 45 von 75. Die 4 stieg von 51 auf 55 und die 5 von 64 auf 72. Bei diagonal verschobenen Ansichten wurde 4 in 31 statt 34 von 156 Fällen als 5 erkannt. Die Vorhersagen unterschieden sich in 21,3 % statt 24,0 % der Fälle von denen auf dem jeweiligen zentrierten Ausschnitt. Bei den engen Quadraten sank die Accuracy von 83,15 % auf 80,90 %. Die Bildvarianten stammen von bereits verwendeten Validierungspersonen. Die Beobachtungen beruhen auf einem Seed.

Im Live-Versuch mit `camera-position-expanded-30` wurde 3 laut Nutzer bei keinem seiner Versuche erkannt. 4 erschien gelegentlich als 5, die übrigen Ausgaben waren laut Nutzer recht stabil. Eine gelabelte Zählung und ein neuer unabhängiger Test stehen aus. Für die Demo bleibt deshalb `camera-position-30` die bisher erprobte Variante.

Der beste neue Checkpoint stammt aus Epoche 17. Der Lauf dauerte nach der Vorbereitung der Ausschnitte knapp 90 Sekunden auf MPS. [Trainingsprotokoll](../results/camera-position-expanded-30/training.json), [normale Validierung](../results/camera-position-expanded-30/val/metrics.json), [Positionsvergleich](../results/data_expansion_position_check.json) und [Ausschnittvergleich](../results/data_expansion_roi_check.json).

## Zusatzdaten ohne neue Dreierbeispiele

Nach dem Live-Feedback wurde der erweiterte Lauf mit denselben Einstellungen wiederholt. Aus dem Zusatzindex entfielen ausschließlich die 164 Beispiele für `three`. Alle ursprünglichen Dreierbeispiele blieben enthalten. Insgesamt kamen 1.898 Beispiele hinzu. Eine Sichtprobe von je 16 ursprünglichen und neuen Dreierbeispielen zeigte keine offensichtliche Änderung der gelabelten Pose.

| Validierung | Ursprünglicher Positionslauf | Vollständig erweiterter Lauf | Zusatzdaten ohne neue Dreierbeispiele |
| --- | ---: | ---: | ---: |
| Accuracy auf normalen Ausschnitten | 81,71 % | 83,24 % | 83,81 % |
| 3 korrekt, normale Ausschnitte | 56 / 75 | 45 / 75 | 51 / 75 |
| 3 korrekt, diagonal verschobene Ausschnitte | 37 / 80 | 29 / 80 | 39 / 80 |
| 3 korrekt, weite Quadrate | 6 / 17 | 5 / 17 | 9 / 17 |
| 4 als 5, diagonal verschobene Ausschnitte | 34 / 156 | 31 / 156 | 24 / 156 |

Auf den normalen Ausschnitten wurde 3 in 12 statt 19 Fällen als 2 erkannt. Im ursprünglichen Positionslauf waren es 8. Das Ergebnis ist explorativ und beruht auf einem Seed und denselben Validierungsbildern. Im anschließenden Live-Versuch mit dem Checkpoint aus Epoche 6 wurde 3 laut Nutzer wesentlich häufiger erkannt, während der Gesamteindruck etwas schlechter ausfiel. Die Vergleichsversion wurde für diesen Eindruck nicht ausdrücklich benannt. Für die endgültige Modellauswahl fehlen gelabelte Versuche. Der ursprüngliche Positionslauf bleibt der erprobte Stand für die Demo.

```sh
python -m gesture.train --variant camera-position --run-name camera-position-expanded-without-extra-three-30 --epochs 30 --hidden-size 128 --selection-metric accuracy --cache-features --extra-train-manifest metadata/training_expansion.csv --exclude-extra-class three
```

[Trainingsprotokoll](../results/camera-position-expanded-without-extra-three-30/training.json), [normale Validierung](../results/camera-position-expanded-without-extra-three-30/val/metrics.json), [Positionsvergleich](../results/three_ablation_position_check.json) und [Ausschnittvergleich](../results/three_ablation_roi_check.json).

## Nachweise und Reproduktion

- [Vergleichstabelle](../results/comparison.csv) und [Validierungsauswahl](../results/selected_model.json)
- [Baseline-Metriken](../results/baseline/metrics.json), [Vorhersagen](../results/baseline/predictions.csv), [Trainingsprotokoll](../results/baseline/training.json)
- [Augmentations-Metriken](../results/augmentation/metrics.json), [Vorhersagen](../results/augmentation/predictions.csv), [Trainingsprotokoll](../results/augmentation/training.json)
- Validierung der Accuracy-Runde: [ursprünglicher Kopf](../results/baseline/val/metrics.json), [länger trainierter linearer Kopf](../results/linear-30/val/metrics.json), [Kopf mit verborgener Schicht](../results/mlp-30/val/metrics.json)
- [Qualitativer Live-Test](../results/live_test.json)
- [Ausführung und Tests](../README.md)

Das vorhandene Testset wurde jetzt betrachtet. Weitere Modelländerungen müssen als neue explorative Versuche gekennzeichnet oder auf einem zusätzlichen unabhängigen Holdout geprüft werden. Die hier gespeicherten ursprünglichen Ergebnisse bleiben nachvollziehbar erhalten.
