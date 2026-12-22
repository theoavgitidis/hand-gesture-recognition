# Bestätigte Entscheidungen

Stand: 22.12.2026. Diese Datei enthält die aktuell gültigen Festlegungen.
Offene technische Vorschläge stehen im [Projektplan](planung.md).

| ID | Entscheidung | Grundlage / Begründung |
| --- | --- | --- |
| D01 | Projektname und Repository: hand-gesture-recognition, theoavgitidis/hand-gesture-recognition. | Vom Nutzer festgelegt. |
| D03 | Sieben Klassen: fist, one, peace, three, four, palm und no_gesture. Die sechs festen HaGRID-Posen werden als Faust/0 und 1–5 angezeigt. | Technische Konkretisierung des bestätigten Ziels fester, zum Datensatz passender Gesten. [Definitionen und Bilder](gesten.md) |
| D04 | no_gesture umfasst sonstige Handhaltungen außerhalb der sechs Zielposen sowie Bilder ohne Hand. Daumen-hoch ist ein Negativbeispiel. | Ursprüngliche Definition von „no fist“, angewendet auf die nun festgelegten Gesten. |
| D05 | Budget: 8 Stunden aktive Arbeit insgesamt; zusätzlich bei Bedarf bis zu 16 Stunden Trainingslaufzeit. Abgabe in zwei Wochen. | Zeitvorgabe des Nutzers; genaue Moodle-Frist ist noch offen. |
| D06 | Der Umfang muss in einem vierseitigen Paper erklärbar sein. | Explizite Nutzervorgabe und Prüfungsanforderung; maximal vier Seiten inklusive allem. |
| D07 | Entscheidungen, Planung und späterer Code werden hier dokumentiert, versioniert und gepusht. | Expliziter Auftrag des Nutzers. |
| D08 | Nicht mehr verwendeten Code und veraltete Dokumentation entfernen oder aktualisieren. | Expliziter Auftrag des Nutzers. Für berichtete Experimente benötigte Skripte bleiben verwendete Projektbestandteile. |
| D10 | HaGRID mit festen, zum Datensatz passenden Gesten verwenden. Als Datenbasis dient der bereits geprüfte kleine 30k-Ausschnitt. | Ausdrückliche Entscheidung des Nutzers am 01.12.2026; ersetzt D09 zum allgemeinen Fingerzählen. Der Ausschnitt konkretisiert die zuvor empfohlene kleine HaGRID-Version. |
| D11 | Für jede Klasse ein echtes HaGRID-Bild in die Dokumentation aufnehmen, mit Originalbezeichnung und Quelle. | Ausdrücklicher Auftrag des Nutzers. no_gesture wird durch die andere HaGRID-Pose like illustriert und als eigene Zuordnung gekennzeichnet. |
| D12 | Die Implementierung auf Grundlage des entworfenen Plans durchführen, bei Bedarf Nutzereingaben einholen. | Ausdrückliche Freigabe des Nutzers; ersetzt die anfängliche Planungsphase D02. |
| D13 | MobileNetV3-Small als eingefrorener Merkmalsextraktor, globale Mittelung und eigener linearer Kopf; 4.039 trainierbare Parameter. | Technische Umsetzung des freigegebenen Plans. BatchNorm-Zustände bleiben eingefroren. |
| D14 | 3.500 Beispiele mit gleichem Klassenumfang und personengetrennten Splits; ein Seed und je zehn Epochen für Baseline und Augmentation. | Ausgeführter, dokumentierter Vergleich; gleiche Kopfinitialisierung und identisches Manifest geprüft. |
| D15 | Die ursprüngliche Baseline wurde für die erste Kamera-Demo ausgewählt (historisch, durch D24 für die aktuelle Demo ersetzt). | Höherer damaliger Validierungs-Macro-F1 und Auswahl vor Verwendung der Testwerte. |
| D16 | Bildtestmetriken und qualitativen Live-Eindruck getrennt berichten. | Nutzer schätzt Webcam-Erkennung auf etwa 70 % und nennt insbesondere three → peace. Keine gelabelte Live-Versuchsreihe vorhanden. |
| D17 | Zuerst die Gesamt-Accuracy mit eingefrorenem MobileNet verbessern. Ein mögliches Fine-Tuning folgt danach als eigenes Experiment. | Vom Nutzer festgelegte Reihenfolge. Die erste Runde vergleicht Klassifikationsköpfe anhand der Gesamt-Accuracy auf der Validierung. [Ergebnisse](ergebnisse.md) |
| D18 | Einen kontrollierten Versuch mit mehr HaGRID-Trainingsdaten vor dem Fine-Tuning durchführen. | Vom Nutzer bestätigt. Referenz ist `camera-position-30`. Die Validierungsbilder und das Updatebudget sind in beiden Läufen identisch. [Versuchsaufbau](implementierung.md#mehr-hagrid-trainingsdaten) |
| D19 | Mit einem MediaPipe-Modus beliebige Fingerkombinationen zählen. Eine geschlossene Faust ist 0 und jeder ausgestreckte Finger einschließlich Daumen trägt 1 bei. | Neue Aufgabenstellung im Chat mit anschließender Freigabe zur Umsetzung. Die festen HaGRID-Gesten bleiben Grundlage des bisherigen MobileNet-Vergleichs. [Umsetzung](implementierung.md#finger-zählen-mit-mediapipe) |
| D20 | MediaPipe mit Zählregeln und MobileNet quantitativ vergleichen. | Das Team hat diesen Vergleich als Schwerpunkt der Projektarbeit festgelegt. Die bisherigen separaten Ergebnisse bleiben als Vorversuche erhalten. |
| D21 | Videos mit demselben Quadrat wie in der MobileNet-Demo aufnehmen und später gespeicherte Videos öffnen können. | Die Markierung hilft, die Hand im ausgewerteten Bereich zu halten. Der [Versuchsplan](planung.md#versuchsaufbau-des-quantitativen-vergleichs) legt die gemeinsamen Ausschnitte und Metriken fest. |

| D22 | Die abschließende Modellwahl, Datenauswahl und Auswertung autonom finalisieren. | Der Nutzer delegierte diese Entscheidungen am 22.12.2026. Modelle dürfen weiterentwickelt werden, der Stand vom Commit `2fbd6d2` und die früheren Checkpoints bleiben wiederherstellbar. |
| D23 | Die beiden Verfahren auf 478 gemeinsamen Validierungsquadraten auswählen, dann auf 490 neuen HaGRID-Personen und den unabhängigen Videodaten vergleichen. | Festlegung unter D22. Acht frühere MobileNet-Varianten und zwei Fine-Tuning-Läufe, neun MediaPipe-Regelvarianten; Auswahl anhand des Validierungs-Macro-F1 und bei Gleichstand der Accuracy. Für Videos ein Versuch pro vorab markiertem Intervall. [Versuchsaufbau](planung.md#versuchsaufbau-des-quantitativen-vergleichs) |

| D24 | `comparison-finetune-last6` als endgültigen MobileNet-Checkpoint verwenden. MediaPipe nutzt im Vergleich die gelockerte Regel der langen Finger und die ursprüngliche Daumenregel. | Auswahl auf 478 gemeinsamen Validierungsquadraten, vor dem neuen Test. Die gemeinsamen Messungen sind [ausgewertet](ergebnisse.md#abschließender-gemeinsamer-vergleich-22122026). |

Die [Umsetzung](implementierung.md) und [Ergebnisse](ergebnisse.md) sind dokumentiert. Das vierseitige Paper und die formalen Abgabedaten stehen noch aus.
