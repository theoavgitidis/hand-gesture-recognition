# Ergebnisse der Gestenerkennung

## Abschließender gemeinsamer Vergleich (22.12.2026)

Der [Versuchsaufbau](planung.md#versuchsaufbau-des-quantitativen-vergleichs) und die [Modellauswahl](../results/comparison_selection.json) wurden vor der Testmessung in Commit `ab7b019` festgelegt. Beide Systeme erhalten exakt dieselben RGB-Quadrate und geben eine Zahl für jede der sechs Zielposen bzw. keine Zahl für leere Quadrate aus. Die folgenden Werte stammen aus dem neuen, personenbezogen getrennten HaGRID-Test und aus echten Videos.

### Modellwahl und Fine-Tuning

Die einheitliche Validierung enthält 478 Quadrate. Frühere Metriken auf eng ausgeschnittenen Bildern und auf mehrfachen Kontextansichten sind hier durch eine neue Messung auf gemeinsamen Quadraten vergleichbar gemacht worden.

| MobileNet-Variante | Accuracy | Macro-F1 |
| --- | ---: | ---: |
| Baseline | 47,70 % | 0,4577 |
| Augmentation | 43,51 % | 0,4044 |
| Linear 30 | 50,42 % | 0,4833 |
| MLP 30 | 53,35 % | 0,5183 |
| Kamera-Kontext | 72,80 % | 0,7307 |
| Kamera-Position | 72,80 % | 0,7324 |
| Kamera-Position, mehr Daten | 75,73 % | 0,7593 |
| Kamera-Position, mehr Daten ohne neue Dreier | 73,64 % | 0,7375 |
| **Fine-Tuning der letzten sechs Blöcke** | **96,03 %** | **0,9597** |
| Fine-Tuning des gesamten Backbones | 95,61 % | 0,9569 |

Die Fine-Tuning-Läufe verwenden denselben Ausgangscheckpoint `camera-position-30`, dieselben Trainingsdaten, Seed und Aktualisierungszahl. In beiden Läufen wird der Kopf mit 0,0003 und der Backbone mit 0,0001 trainiert. Der gewählte Teil-Fine-Tuning-Lauf hat 863.015 trainierbare Parameter von insgesamt 1.001.767 und sein bestes Validierungsergebnis in Epoche 12. Der gesamte Backbone erreicht sein bestes Ergebnis in Epoche 10. Das Fine-Tuning dauerte 228,5 bzw. 247,1 Sekunden auf MPS. Die zusätzlichen Trainingsläufe dauerten zusammen knapp acht Minuten. [Fine-Tuning 6](../results/comparison-finetune-last6/training.json), [Fine-Tuning 13](../results/comparison-finetune-all/training.json), [Validierungsentwicklung (PDF)](../results/final_comparison/figures/validation_development.pdf), [Lernkurven (PDF)](../results/final_comparison/figures/fine_tuning_curves.pdf).

Bei unverändertem MediaPipe-Landmark-Modell erreicht die bisherige Zählregel 81,59 % Accuracy und 0,8098 Macro-F1. Für den Vergleich wurden die etwas lockereren Regeln der langen Finger gewählt (PIP-Winkel ≥135°, DIP-Winkel ≥120°, Fingerspitzen-/PIP-Abstand zum Handgelenk ≥1,05). Die bisherige Daumenregel (≥138° Gelenkwinkel und geometrische Positionsgrenzen) blieb in der gewählten Variante erhalten. Diese ergibt 82,43 % Accuracy und 0,8172 Macro-F1. Die neun untersuchten Varianten stehen im [Auswahlbericht](../results/comparison_selection.json).

### Genauigkeit auf den Testdaten

| Teststichprobe | Positive Versuche | MediaPipe | MobileNet |
| --- | ---: | ---: | ---: |
| HaGRID, 490 neue Personen inkl. 70 Hintergründe | 420 | 330/420 (78,57 %) | **397/420 (94,52 %)** |
| Externe Videos, sechs Referenzposen | 41 | **36/41 (87,80 %)** | 32/41 (78,05 %) |
| WLASL, Variante 4 mit eng zusammenliegenden Fingern | 3 | 3/3 | 1/3 |
| Eigene Webcam, 4 | 9 | 9/9 | 9/9 |

Auf den 420 positiven HaGRID-Bildern beträgt der Vorsprung von MobileNet 15,95 Prozentpunkte. Das gepaarte, nach Klasse stratifizierte 95-%-Bootstrap-Intervall für **MobileNet minus MediaPipe** liegt bei +11,90 bis +20,00 Prozentpunkten (10.000 Ziehungen, Seed 42). Die 95-%-Wilson-Intervalle der Einzel-Accuracies sind 74,40–82,23 % (MediaPipe) und 91,92–96,32 % (MobileNet). 319 Bilder waren bei beiden korrekt, 78 nur bei MobileNet, 11 nur bei MediaPipe und 12 bei beiden falsch. Der exakte zweiseitige McNemar-Test ergibt p = 1,37 × 10⁻¹³. Einschließlich der 70 leeren Quadrate beträgt der Macro-F1 über sieben Zustände 0,8214 bzw. 0,9530.

In den 41 externen Videos ergibt sich ein deskriptiver Vorsprung von MediaPipe um 9,76 Prozentpunkte. Beide Systeme erkennen 27 dieser Posen korrekt, neun nur MediaPipe und fünf nur MobileNet. Der Macro-Recall über sechs Posen beträgt 87,70 % bzw. 79,29 %. Die 31 WLASL-Videos ergeben 26/31 gegenüber 24/31 und die zehn ASL-Citizen-Videos zur 4 ergeben 10/10 gegenüber 8/10. Die Stichprobe enthält wiederkehrende WLASL-Personen und variiert nach Geste und Quelle. Die Werte beziehen sich auf diese Videos und bekommen keine Signifikanzangabe.

### Genauigkeit nach Pose

| Zahl | HaGRID MediaPipe | HaGRID MobileNet | Externe Videos MediaPipe | Externe Videos MobileNet |
| --- | ---: | ---: | ---: | ---: |
| 0 | 52/70 | 70/70 | 5/5 | 5/5 |
| 1 | 50/70 | 67/70 | 5/5 | 3/5 |
| 2 | 54/70 | 65/70 | 5/6 | 6/6 |
| 3 | 44/70 | 61/70 | 3/7 | 6/7 |
| 4 | 63/70 | 66/70 | 10/10 | 8/10 |
| 5 | 67/70 | 68/70 | 8/8 | 4/8 |

![Recall beider Verfahren pro Geste](../results/final_comparison/figures/recall_by_pose.png)

[Recall-Abbildung als Vektor-PDF](../results/final_comparison/figures/recall_by_pose.pdf). [HaGRID-Verwechslungsmatrizen](../results/final_comparison/figures/confusion_hagrid_holdout.pdf), [Video-Verwechslungsmatrizen](../results/final_comparison/figures/confusion_external_standard.pdf).

### Leere Bilder, Stabilität und Latenz

| Messgröße | MediaPipe | MobileNet |
| --- | ---: | ---: |
| HaGRID, falsche Zahl bei leerem Quadrat | 1/70 (1,43 %) | 0/70 (0 %) |
| Eigene Webcam, falsche Zahl im leeren Abschnitt | 0/6 | 0/6 |
| Externe Referenzvideos, mittlere Frame-Accuracy pro Clip | 88,69 % | 79,08 % |
| Externe Referenzvideos, mittlere Wechsel/s (29 Abschnitte) | 0,48 | 1,56 |
| Eigene Webcam, mittlere Frame-Accuracy pro Viererabschnitt | 97,47 % | 100 % |
| Eigene Webcam, mittlere Wechsel/s (8 Abschnitte) | 0,62 | 0,00 |
| HaGRID, Latenz Median / P95 | 19,93 / 20,23 ms | 30,76 / 31,74 ms |
| Externe Referenzvideos, Latenz Median / P95 | 20,11 / 28,74 ms | 31,94 / 34,83 ms |
| Eigene Webcam, Latenz Median / P95 | 20,39 / 20,87 ms | 39,62 / 40,33 ms |

Die Stabilitätsmessung berücksichtigt nur Abschnitte mit mindestens fünf Frames und mindestens 0,25 Sekunden Dauer. Der Median der Wechselrate ist bei beiden Verfahren auf den 29 externen Referenzintervallen null. Einzelne instabile Abschnitte beeinflussen den Mittelwert. Die mittlere Frame-Accuracy gewichtet jeden positiven Clip gleich. Alle Zeitmessungen sind Wall-Clock-Zeiten der Modellverarbeitung auf derselben CPU des Apple M3, inklusive modellspezifischer Vorverarbeitung und Zähl- bzw. Ausgaberegeln. Die vier Torch-Threads und der MediaPipe-CPU-Delegate (XNNPACK) wurden für die Messung verwendet. Video-Decoding, ROI-Extraktion, Modellinitialisierung und Bildschirmrendering liegen außerhalb der Zeitmessung.

Im eigenen Video werden alle neun Viererabschnitte am Mittelpunkt korrekt bewertet. Über 425 ausgewertete positive Frames gab MediaPipe in vier Fällen `multiple_hands` aus und zählte zweimal 3. MobileNet klassifizierte alle 425 Frames als 4. In den 304 leeren Webcam-Frames lieferten beide Systeme durchgehend keine Zahl. Die eigene Aufnahme stammt von einer Person.

### Fehleranalyse und Interpretation

- Auf HaGRID lieferte MediaPipe bei 62 positiven Bildern keine Zahl (61-mal keine Hand, einmal mehrere Hände). Das sind 62 von 90 Fehlern. Der Median der Quadratseitenlänge beträgt bei `no_hand` 96 Pixel, bei einer erkannten Hand 105 Pixel. Eine Sichtprobe von acht Detektionsfehlern zeigt unter anderem kleine, unscharfe, kontrastarme und stark hinterleuchtete Hände. Die Bildqualität und der zugeschnittene Kontext sind plausible Einflussfaktoren. Die eine falsch positiv erkannte 4 im HaGRID-Hintergrund zeigt bei der Sichtprüfung einen Arm und Kleidung ohne sichtbare Hand.
- Alle 14 HaGRID-Verwechslungen von 3 zu 4 bei MediaPipe entstanden durch zusätzlich als ausgestreckt klassifizierte kleine Finger. Dasselbe Muster trat in vier externen Videos der 3 auf. Die Sichtprüfung von acht HaGRID-Fällen bestätigt die beabsichtigte Fingerstellung. Dies weist auf eine konkrete Schwäche der geometrischen Regel bzw. der geschätzten Gelenkpunkte hin.
- MobileNet verwechselt im HaGRID-Test vor allem benachbarte Zahlen. In den externen Videos tritt eine auffällige Schwäche bei der offenen Hand auf (4/8, vier Fehlentscheidungen zu 2, 3 oder 4). Drei enge ASL-B-Vierervarianten gelangen am Mittelpunkt nur einmal. Die unterschiedlich erfassten Hände und Bildkontexte stellen eine neue Eingabeverteilung gegenüber HaGRID dar.
- Das Fine-Tuning verbessert die Validierung auf den kameraähnlichen Quadraten deutlich. Die neue HaGRID-Stichprobe bestätigt die höhere Leistung dort. MediaPipe zeigt beim Wechsel zu den ausgewählten externen Handszenen eine bessere Trefferquote und niedrigere Latenz. Die beiden Ansätze haben deshalb je nach Eingabebereich unterschiedliche Stärken.
- Die externe Videostichprobe ist klein und visuell ausgewählt, die Klasse 4 stammt im Referenztest vollständig aus ASL Citizen. Quellen und Gesten sind daher teilweise gekoppelt. Die manuell definierten Quadrate geben beiden Systemen die Handposition vor und die kurzen Poseintervalle prüfen die statische Form bei bekanntem Zeitabschnitt. Die eigene Serie zeigt nur die 4 einer Person. Die Trainingsquellen des vortrainierten MediaPipe-Modells sind nicht vollständig auf Überschneidungen überprüfbar. Die Testdaten wurden nach Abschluss der Modellauswahl erstmals ausgewertet und die nachträgliche Fehleranalyse bezog sich auf die festgelegten Modelle.

### Ergebnisdateien

- [Metriken und vollständige Provenienz](../results/final_comparison/metrics.json), [kompakte Tabelle](../results/final_comparison/summary.csv), [Treffer je Klasse](../results/final_comparison/per_class.csv)
- [549 gepaarte Entscheidungen](../results/final_comparison/decisions.csv) und [1.798 ausgewertete Bilder inklusive Videoframes](../results/final_comparison/frame_predictions.csv)
- [Paper-Übergabe](paper-handoff.md), [Ausführung und Reproduktion](implementierung.md#abschließender-vergleich)

Die Metrik- und Vorhersagedateien enthalten für die privaten Videos ausschließlich Auswertungsergebnisse unter anonymen Versuchskennungen. Rohvideos und private Quellenzuordnungen bleiben lokal. Alle 549 Entscheidungen, Bildzahlen, Mittelpunkt-Frame-IDs und aggregierten korrekten/fehlerhaften Vorhersagen wurden zusätzlich aus den exportierten CSVs unabhängig nachgerechnet.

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

Auf den normalen Ausschnitten wurde 3 in 12 statt 19 Fällen als 2 erkannt. Im ursprünglichen Positionslauf waren es 8. Das Ergebnis ist explorativ und beruht auf einem Seed und denselben Validierungsbildern. Im anschließenden Live-Versuch mit dem Checkpoint aus Epoche 6 wurde 3 laut Nutzer wesentlich häufiger erkannt, während der Gesamteindruck etwas schlechter ausfiel. Die Vergleichsversion wurde für diesen Eindruck nicht ausdrücklich benannt. Zu diesem Zeitpunkt fehlten gelabelte Versuche zur endgültigen Auswahl. Der ursprüngliche Positionslauf war der erprobte Stand für die Demo.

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

Die ursprünglichen Testwerte gehören zu den Vorversuchen. Der abschließende Vergleich verwendet den zusätzlichen unabhängigen Holdout und die vorab festgelegten Modelle.
