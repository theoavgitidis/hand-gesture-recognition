# Dokumentation der KI-Nutzung

**Projekt:** Quantitativer Vergleich von MediaPipe und MobileNetV3-Small zur Erkennung von Handgesten

**Stand:** 23.12.2026

## 1. Eingesetztes KI-Werkzeug

| Merkmal | Angabe |
| --- | --- |
| Werkzeug | OpenAI Codex |
| Dokumentierter Nutzungszeitraum | 01.12.–23.12.2026 |
| Sprachmodell | Die genaue Modellkennung der einzelnen Sitzungen wurde nicht gesondert erfasst. |
| Einsatzbereiche | Literatur- und Datensatzrecherche, Projektplanung, Implementierung, Training, Auswertung und Dokumentation |

Die KI-Unterstützung umfasste auch eigenständig von Codex ausgeführte technische Arbeiten. Dazu gehören die Implementierung der Modelle und Auswertungsskripte, die Durchführung von Trainingsläufen sowie die abschließende Modellauswahl und Ergebnisanalyse. Dieses Dokument dient als ergänzender Nachweis zur vorgeschriebenen Erklärung über KI-Nutzung in wissenschaftlichen Arbeiten.

## 2. Arbeitsteilung

| Projektphase | Dokumentierter Beitrag der Studierenden | Beitrag von Codex |
| --- | --- | --- |
| Problemstellung und Planung | Wahl der Handgestenerkennung, Festlegung der Zielgesten und Rahmenbedingungen, Bestätigung der Datensatzauswahl | Recherche, Methodenvergleich und Entwurf des Versuchsaufbaus |
| MobileNet-Entwicklung | Freigabe der Implementierung, Vorgabe der Reihenfolge von Modelloptimierung und Fine-Tuning | Datenpipeline, Klassifikationsköpfe, Trainingscode, Kameramodus und Durchführung der Experimente |
| Praktische Erprobung | Bedienung der Webcam-Demo und Rückmeldungen zu Positionsabhängigkeit, Verwechslungen und Instabilität | Fehleranalyse, kontrollierte Gegenversuche und technische Anpassungen |
| MediaPipe und Vergleich | Anforderung, beliebige Fingerkombinationen zu zählen, Entscheidung für einen quantitativen Vergleich beider Verfahren | Implementierung der geometrischen Zählregeln, Videopipeline und Vorschläge zur Vergleichsmethodik |
| Abschließende Evaluation | Bereitstellung einer eigenen Webcam-Aufnahme und Delegation der verbleibenden Modell- und Auswertungsentscheidungen am 22.12.2026 | Auswahl der Testdaten und Modelle, Fine-Tuning, Durchführung der gepaarten Evaluation und statistische Auswertung |
| Wissenschaftliche Dokumentation | Auftrag zur Erstellung einer Grundlage für das gemeinsame Paper | Projektbericht, Literaturverzeichnis, Abstract-Entwurf, Abbildungen und Formulierungshilfen |

Die Tabelle fasst die im Projektverlauf belegten menschlichen Beiträge zusammen. Eine individuelle Zuordnung zu den beiden Teammitgliedern und eine abschließende eigenständige fachliche Prüfung durch die Studierenden wurden in diesem Protokoll bisher nicht erfasst.

## 3. Qualitätssicherung und Nachvollziehbarkeit

| Prüfbereich | Durchgeführte Überprüfung | Nachweis |
| --- | --- | --- |
| Datenqualität | Sichtung von Beispielbildern, Abgleich mit Annotationen und Prüfung der Quellen | [Datenindex](../metadata/manifest.csv), [Beispielquellen](assets/hagrid/sources.json) |
| Unabhängigkeit der Daten | Prüfung auf Überschneidungen zwischen Personen, Bildkennungen und Dateiprüfsummen | [Testindex](../metadata/comparison_holdout.csv), [Validierungsindex](../metadata/comparison_validation.csv) |
| Kontrollierte Experimente | Vergleich mit identischen Daten und Initialisierungen, bei Datenerweiterung zusätzlich konstantem Updatebudget | [Trainingskonfiguration](../configs/experiment.json), [Fine-Tuning-Protokoll](../results/comparison-finetune-last6/training.json) |
| Modellauswahl | Festlegung der finalen Varianten anhand von 478 gemeinsamen Validierungsausschnitten vor der Auswertung der unabhängigen Testdaten | [Auswahlprotokoll](../results/comparison_selection.json) |
| Softwareprüfung | Automatisierte Tests für Datenpipeline, Fingerzählung, Aufnahme und gemeinsamen Vergleich. Zuletzt bestanden am 22.12.2026 alle 31 Tests. | [Pipeline-Tests](../tests/test_pipeline.py), [Vergleichstests](../tests/test_comparison.py), [Fingerzähltests](../tests/test_finger_count.py), [Aufnahmetests](../tests/test_record.py) |
| Ergebnisprüfung | Separate Nachrechnung zentraler Metriken und Fallzahlen aus den exportierten Einzelentscheidungen durch Codex | [Einzelentscheidungen](../results/final_comparison/decisions.csv), [Metriken](../results/final_comparison/metrics.json), [Zusammenfassung](../results/final_comparison/summary.csv) |

Die praktischen Webcam-Rückmeldungen stammen vom Nutzer. Die automatisierten Tests, Prüfungen der Trainings- und Testdaten, Nachrechnungen sowie zahlreiche visuelle Stichproben wurden von Codex durchgeführt. Diese Nachweise ermöglichen die anschließende fachliche Kontrolle durch die Studierenden.

## 4. Kritische Reflexion

Die Kombination aus praktischem Nutzerfeedback und KI-unterstützter Entwicklung machte es möglich, verschiedene Modellvarianten innerhalb des begrenzten Zeitbudgets systematisch zu vergleichen. Besonders aufschlussreich waren die Unterschiede zwischen der Güte auf eng ausgeschnittenen HaGRID-Bildern und der Übertragbarkeit auf Webcam-Bilder.

- Die frühen Webcam-Tests zeigten trotz guter Bildtestergebnisse Probleme mit Handpositionen und ähnlichen Gesten. Daraus entstanden kontrollierte Ausschnitt- und Positionsversuche.
- Zusätzliche Trainingsdaten verbesserten die Gesamt-Accuracy, verschlechterten jedoch die Erkennung der Geste 3. Ein gesonderter Gegenversuch untersuchte diesen Effekt.
- Frühe MediaPipe-Tests nutzten Beispiele auch zur Einstellung geometrischer Regeln. Der abschließende Vergleich verwendete einen gesonderten Validierungs- und Testaufbau für beide Verfahren.
- Die Webcam-Einschätzung von ungefähr 70 % war ein subjektiver Eindruck. Die quantitativen Ergebnisse stammen aus den danach dokumentierten, gelabelten Teststichproben.
- Die eigenen Webcam-Daten des abschließenden Vergleichs umfassen nur Wiederholungen einer Geste und leere Intervalle. Die Aussagekraft ist entsprechend begrenzt.

Diese Reflexion fasst die dokumentierten Projektbeobachtungen zusammen. Vor der Abgabe sollen beide Studierenden insbesondere die theoretischen Grundlagen, die Auswahl der Vergleichsmetriken, den Umgang mit Testdaten und die Interpretation der Messergebnisse selbst nachvollziehen. Ihre konkreten Prüfschritte, individuellen Beiträge und Erkenntnisse sind noch zu ergänzen. Auch die offizielle KI-Erklärung ist noch auszufüllen.

## Anhang A – Chronologisches Nutzungsprotokoll

Die folgenden Aufträge sind **redaktionell strukturierte, sinngemäße Zusammenfassungen** der tatsächlich dokumentierten Nutzereingaben und Gesprächsschritte. Kurze Rückfragen, Freigaben und zusammengehörige Anweisungen wurden gebündelt. Die formulierten Aufträge sind keine wörtlichen Originalprompts. Die konkrete Umsetzung und die von Codex selbst gewählten Prüfungen sind jeweils gesondert aufgeführt.

### A.1 Datensatzrecherche und Projektkonzeption (01.12.2026)

**Auftragszusammenfassung**

Recherchiere geeignete Datensätze für die Erkennung einer Faust, der Fingerzahlen eins bis fünf sowie einer Auffangklasse. Bewerte die Übereinstimmung der verfügbaren Labels mit der vorgesehenen Aufgabe. Berücksichtige die Mac-Webcam als Anwendungsfall, die zeitlichen Rahmenbedingungen und die Anforderungen des Abschlussprojekts. Entwickle eine umsetzbare Projektidee und dokumentiere die Entscheidungen.

**KI-Beitrag und Prüfung**

Codex recherchierte HaGRID, Fingers und weitere Alternativen, analysierte Überschneidungen von Fingerzahlen und Auffangklassen und entwickelte Vorschläge für Datenmapping, Forschungsfrage, Modelle und Auswertung. Die beiden Seiten der Aufgabenstellung wurden per Textextraktion und Sichtprüfung geprüft. Die erste Datensatzbewertung bezog sich auch auf allgemeines Fingerzählen einschließlich Daumen-hoch. Primärquellen, öffentliche Dateilisten und Datenschemata wurden geprüft. Über HTTP-Teilabrufe wurden das ZIP-Verzeichnis und die Annotationen von sechs HaGRID-Ordnern abgeglichen. Die anfängliche Sichtprobe umfasste zwölf nicht zufällig ausgewählte Bilder. Zu diesem Zeitpunkt erfolgten weder Modelltraining noch eine umfassende Qualitätsprüfung. Codex erläuterte außerdem eine feste Bildregion für die Webcam, schlug den Repositorynamen vor und entwarf die Planungsdokumentation.

### A.2 Festlegung der Zielgesten und Implementierung (01.12.2026)

**Auftragszusammenfassung**

Verwende HaGRID als Datenbasis und konzentriere die Klassifikation auf feste, zum Datensatz passende Handgesten. Dokumentiere jede festgelegte Klasse mit einem Originalbeispiel. Entwirf einen Implementierungsplan für Datenaufbereitung, Modell, Training und kamerabasierte Erkennung und setze ihn nach Freigabe um.

**KI-Beitrag und Prüfung**

Nach der Festlegung durch den Nutzer konkretisierte Codex die Aufgabe, überarbeitete die Datensatzbewertung und wählte sieben Originalbilder mit Herkunftsnachweis aus. Alle sieben Bilder wurden visuell geprüft, die ZIP-CRC und SHA-256-Prüfsummen kontrolliert und die JPEG-Dateien unverändert übernommen. Die Auffangklasse wurde separat definiert. Codex prüfte die verfügbare Hardware (Apple M3, 16 GiB RAM) sowie die PyTorch-, TorchVision- und OpenCV-Dokumentation.

Codex implementierte die Konfiguration, Datenpipeline, den Klassifikator, Trainings- und Auswertungsskripte, den Bild- und Kameramodus sowie zunächst neun automatisierte Tests. Es wurden 3.500 Ausschnitte vorbereitet, die Archiv-Prüfsumme und getrennte Personen bzw. Quellen geprüft und 24 Trainingsausschnitte gesichtet. Zwei zehn Epochen umfassende Trainingsläufe auf MPS wurden nach einem Funktionslauf mit identischer Kopfinitialisierung und identischem Manifest durchgeführt. Die Baseline erreichte 81,33 % Test-Accuracy. Der Nutzer testete die Webcam nach der macOS-Kamerafreigabe und schätzte die Erkennung auf etwa 70 %, besonders mit Verwechslungen von 3 und 2.

### A.3 Optimierung des MobileNet-Klassifikationskopfs (01.12.2026)

**Auftragszusammenfassung**

Verbessere zunächst die Gesamt-Accuracy des bestehenden Klassifikators bei eingefrorenem MobileNet. Untersuche alternative Klassifikationsköpfe und verschiebe das Fine-Tuning des Backbones auf einen späteren Versuch.

**KI-Beitrag und Prüfung**

Codex ergänzte einen Kopf mit verborgener Schicht, die Wiederverwendung eingefrorener Merkmale und die Checkpoint-Auswahl nach Accuracy. Die gespeicherten Varianten wurden auf denselben 525 Validierungsbildern geprüft. Die Identität aller MobileNet-Tensoren wurde kontrolliert, und zehn automatisierte Tests einschließlich Speichern und Laden der Kopftypen bestanden. Der beste neue Kopf erreichte 83,24 % Validierungs-Accuracy gegenüber 76,95 % für die ursprüngliche Baseline.

### A.4 Übertragbarkeit auf die Webcam (01.12.2026)

**Auftragszusammenfassung**

Untersuche die im Live-Test beobachteten Fehler. Faust und fünf Finger werden überwiegend korrekt erkannt, andere Gesten häufig fehlerhaft. Berücksichtige insbesondere die Positionsabhängigkeit bei 1 und 2, die instabile Ausgabe bei 3 und die Verwechslung von 4 mit 5. Entwickle geeignete Verbesserungen und prüfe sie anhand weiterer Kameraerfahrungen.

**KI-Beitrag und Prüfung**

Codex ergänzte einen Ausschnittvergleich und Training auf quadratischen Ausschnitten aus dem HaGRID-Quellbild. Es verglich drei Checkpoints auf 178 Bildern, prüfte die sieben Klassen auf der normalen Validierung und ergänzte einen Test für zweite Hände und Hintergründe. Nach weiterem Nutzerfeedback folgte das Training mit verschobenen Ausschnitten und ein Positionsvergleich auf vier Diagonalansichten von 204 Validierungsbildern. Codex dokumentierte Verbesserungen und Rückgänge und erweiterte die Prüfung für zweite Hände in verschobenen Ausschnitten. Die Trainingsläufe wurden auf MPS ausgeführt. Eine 20 Sekunden lange lokale Bildschirmaufnahme des Kameratests wurde stichprobenartig gesichtet. Der Nutzer berichtete von einer Verbesserung, einzelne Verwechslungen blieben erkennbar. Die Aufnahme blieb lokal. [Ausschnittprüfung](../results/roi_check.json), [Positionsprüfung](../results/position_check.json)

### A.5 Erweiterung der Trainingsdaten und Gegenversuch (01.12.2026)

**Auftragszusammenfassung**

Untersuche den Einfluss zusätzlicher HaGRID-Trainingsbeispiele auf die Erkennungsqualität. Gehe nach dem anschließenden Live-Feedback dem Ausfall der Erkennung der Geste 3 nach und überprüfe, ob die zusätzlichen Dreierbeispiele dafür eine relevante Ursache sind.

**KI-Beitrag und Prüfung**

Codex erzeugte einen Zusatzindex mit 2.062 Beispielen und implementierte den Sampler mit festen Klassenquoten. Es führte einen kontrollierten Vergleich auf MPS mit überprüften Splits und identischer Initialisierung durch und reproduzierte den Zusatzindex bytegenau. Die Gesamt-Accuracy verbesserte sich, während die Erkennung der 3 schlechter wurde. Nach der Nutzerrückmeldung sichtete Codex je 16 ursprüngliche und zusätzliche Dreierbeispiele und führte einen Gegenversuch ohne neue Dreierbeispiele durch. Die Checkpoints wurden auf normalen und veränderten Validierungsausschnitten verglichen. [Zusatzindex](../metadata/training_expansion.csv), [Positionsprüfung mit Zusatzdaten](../results/data_expansion_position_check.json), [Gegenversuch](../results/three_ablation_position_check.json)

### A.6 MediaPipe-Fingerzählung (01.–02.12.2026)

**Auftragszusammenfassung**

Entwickle zusätzlich ein Verfahren, das beliebige Kombinationen ausgestreckter Finger zählt, einschließlich des Daumens. Ermögliche die Erprobung mit der Webcam und einen geführten Test über alle 32 Fingerkombinationen. Verbessere die Bedienung anhand des Nutzerfeedbacks.

**KI-Beitrag und Prüfung**

Codex erprobte MediaPipe Hand Landmarker und geometrische Regeln auf einer kleinen Auswahl vorhandener HaGRID-Bilder, die zugleich zur Einstellung der Regeln diente. Nach Freigabe implementierte es Einzelbild- und Kameramodus, eine Prüfung des Pinzettengriffs und den geführten Versuch für alle 32 Kombinationen. Beispielszenen und lokaler Kamerastart wurden geprüft. Auf Nutzerfeedback ergänzte Codex einen Countdown und blendete Vorhersagen während der Testaufnahme aus. Am 02.12.2026 untersuchte es den gemeldeten langsamen Kamerastart, identifizierte ausgelagerte Dateien im synchronisierten Desktopverzeichnis, richtete eine lokale Python-Umgebung ein und ergänzte einen konfigurierbaren Modellspeicher. Bilderkennung und Webcam-Zugriff wurden praktisch geprüft. [Fingerzählung](../gesture/finger_count.py), [Geführter Versuch](../gesture/count_trials.py)

### A.7 Konzeption des quantitativen Vergleichs (22.12.2026)

**Auftragszusammenfassung**

Bereite einen quantitativen Vergleich von MediaPipe und MobileNet vor. Stelle eine Videoaufnahme bereit, bei der das MobileNet-Quadrat sichtbar ist, sodass die Hand im vorgesehenen Bereich positioniert werden kann. Ermögliche den späteren Import gespeicherter Videos und entwirf einen geeigneten gemeinsamen Versuchsaufbau.

**KI-Beitrag und Prüfung**

Codex implementierte die Aufnahme mit optionalen Zielvorgaben und Zeitstempeln, teilte die Ausschnittberechnung mit dem Vorhersagemodus und schlug eine gemeinsame Aufgabe, Stichprobe und Messgrößen vor. 25 Tests bestanden. Synthetische Bildfolgen, ein OpenCV-Fenster und die MP4-Kodierung und -Dekodierung wurden geprüft. Die gemeinsame Messung stand zu diesem Zeitpunkt noch aus. [Aufnahme](../gesture/record.py), [Ausschnittberechnung](../gesture/roi.py)

### A.8 Recherche geeigneter Videodaten (22.12.2026)

**Auftragszusammenfassung**

Recherchiere bereits vorhandene Videos, die für den quantitativen Vergleich verwendet werden können. Prüfe, ob die sichtbaren Handstellungen exakt zu den sechs HaGRID-Zielgesten passen. Untersuche insbesondere die Übereinstimmung der Vier-Finger-Pose und berücksichtige geeignete Datensatzquellen sowie deren Zugangsbedingungen.

**KI-Beitrag und Prüfung**

Codex recherchierte [EgoGesture](https://nlpr.ia.ac.cn/iva/yfzhang/datasets/egogesture.html) (2.081 RGB-D-Videos, 50 Personen, statische Zahlenposen, rund 46 GB und freigabepflichtiger Zugang), [UniData](https://huggingface.co/datasets/UniDataPro/gesture-recognition/blob/main/Gesture%20Recognition.csv) (Vorschau mit 15 Sätzen zu je fünf MP4-Dateien) und ein [Fingerzählprojekt](https://github.com/Paradiddle131/Finger-Count-Detection-Using-Deep-Learning), dessen verlinkter Datenordner nicht geprüft werden konnte. Für EgoGesture bereitete Codex auf gesonderten Nutzerauftrag die offizielle Zugangsvereinbarung als ausfüllbares PDF mit bereitgestellten Kontaktdaten und überprüfter Hochschulanschrift vor. Die erforderliche Unterschrift und das Datum blieben offen. Das PDF befindet sich außerhalb des Repositorys.

Codex sichtete 100 WLASL-Kandidaten, zwei öffentlich verfügbare Zählvideos und die UniData-Stichprobe. Es wählte 18 WLASL-Clips mit geeigneten sichtbaren Fingerstellungen aus und prüfte Bildintervalle, Dekodierbarkeit und Bildänderungen. Ein Clip mit identischen Bildern wurde ausgeschlossen. Drei WLASL-B-Videos zeigen vier dicht zusammenliegende Finger. Ein Vergleich mit einer zufälligen Sichtprobe von 42 HaGRID-Viererbeispielen (Seed 42) zeigte überwiegend gespreizte Finger im HaGRID-Datensatz. Codex kennzeichnete die B-Clips deshalb als gesonderte Robustheitsvariante. Zusätzlich prüfte es zwei WLASL-FOURTH- und 32 ASL-Citizen-FOUR-Videos und wählte zwei geeignete ASL-Citizen-Clips. Die Poseintervalle und Prüfsummen wurden dokumentiert. Die Modellvorhersagen wurden in dieser Phase noch nicht betrachtet. [Kandidatenindex](../metadata/wlasl_video_candidates.csv)

### A.9 Abschließende Modellentwicklung und Datenauswahl (22.12.2026)

**Auftragszusammenfassung**

Finalisiere die verbleibende Modellentwicklung, Modellauswahl und quantitative Auswertung eigenständig. Der bisherige Entwicklungsstand muss vollständig wiederherstellbar bleiben. Beziehe die ausgewählten externen Videos und die bereitgestellte eigene Webcam-Aufnahme in den Vergleich ein.

**KI-Beitrag und Prüfung**

Codex sicherte den bisherigen Git-Stand `2fbd6d2` durch einen lokalen Tag und erfasste die Prüfsummen bisheriger Modellgewichte. Es entwickelte den gemeinsamen Videoimport, die gepaarte Auswertung und die Metriken. Die KI erzeugte 478 gemeinsame Validierungsquadrate und 490 zusätzliche HaGRID-Testquadrate von 490 zuvor unbenutzten Personen und führte zwei Fine-Tuning-Läufe auf MPS aus. Ausgehend von `camera-position-30` wurden sechs bzw. 13 Merkmalsblöcke mit separater Lernrate und eingefrorenen BatchNorm-Laufstatistiken trainiert. Zehn MobileNet- und neun MediaPipe-Regelvarianten wurden anhand der gemeinsamen Validierung verglichen. Das Indexskript reproduzierte beide Manifest-Prüfsummen bytegenau. 31 Tests bestanden. Die gesicherten Gewichte behielten ihre Prüfsummen.

Für die abschließenden Videos sichtete Codex 172 weitere WLASL- und 31 ASL-Citizen-FOURTH-Clips anhand von Übersichten und vergrößerten Poseintervallen. Zusätzlich zu den vorhandenen 17 passenden Videos wurden 16 WLASL- und acht ASL-Citizen-Beispiele ausgewählt, insgesamt 41 Referenzposen. Codex bestimmte die gemeinsamen Quadrate, prüfte Intervallgrenzen, Dekodierbarkeit und Bildänderungen und speicherte die zulässigen Quellenmetadaten. Die eigene Webcam-Aufnahme wurde anhand von Bildübersichten im Abstand einer Sekunde bzw. Viertelsekunde gesichtet und in neun Wiederholungen der 4 und sechs leere Intervalle unterteilt. Die Grenzen wurden durch Dekodierung geprüft. Die Modellwahl und die Testdaten wurden vor Betrachtung der Testergebnisse festgelegt. [Modellauswahl](../results/comparison_selection.json), [Testindex](../metadata/comparison_holdout.csv), [Videoindex](../metadata/comparison_videos.csv)

### A.10 Durchführung und Dokumentation der Evaluation (22.12.2026)

**Auftragszusammenfassung**

Schließe den beauftragten quantitativen Vergleich der beiden Verfahren ab. Erstelle anschließend einen umfassenden Markdown-Bericht mit den verwendeten Quellen, theoretischen Grundlagen, Methoden und Ergebnissen als Arbeitsgrundlage für das gemeinsame Paper.

**KI-Beitrag und Prüfung**

Nach Festlegung des Versuchsaufbaus in Commit `ab7b019` führte Codex den Vergleich auf der Apple-M3-CPU aus. Es verarbeitete 490 HaGRID-Bilder und 59 markierte Videoabschnitte mit insgesamt 1.798 ausgewerteten Bildern einschließlich Videoframes. Die 549 Hauptentscheidungen, Zeitmittelpunkte, Frame-Accuracies, Fallzahlen und aggregierten Kennzahlen wurden anhand der exportierten CSVs separat nachgerechnet. Codex analysierte die Fehlerzustände und Fingerzuordnungen und sichtete je acht HaGRID-Detektions-, Dreier- und MobileNet-Fehler sowie einen falsch positiven Hintergrund. Die Modelle wurden danach beibehalten. Codex erstellte Tabellen, fünf PDF-/PNG-Abbildungen sowie den Ergebnisbericht und prüfte den gemeinsamen Videoimport ohne Benutzeroberfläche mit CSV-Export der eigenen Aufnahme und mit einem öffentlichen Video im OpenCV-Fenster auf MPS. Alle 31 automatisierten Tests bestanden erneut.

Für den Paper-Bericht überprüfte Codex Stichproben, Konfigurationen, Quellcode, Modellauswahl, Metrikdefinitionen und Ergebnisdateien, ergänzte Methodentheorie und Primärliteratur zu ImageNet, AdamW und statistischen Verfahren und erstellte eine Literaturdatenbank mit 24 Einträgen. Codex entwarf eine IEEE-Gliederung, einen englischen Abstract und Bildunterschriften als Schreibhilfe. Die lokalen Dateiverweise, Literaturverweise, zehn MobileNet-Validierungsresultate und Fallzahlen wurden geprüft. Die Messergebnisse stammen aus den vorherigen Experimenten. [Ergebnisdaten](../results/final_comparison/metrics.json), [Metriken nach Klasse](../results/final_comparison/per_class.csv)

### A.11 Redaktionelle Überarbeitung der Abgabedokumentation (23.12.2026)

**Auftragszusammenfassung**

Strukturiere das vorhandene KI-Nutzungsprotokoll als wissenschaftliche Dokumentation mit übersichtlicher Arbeitsteilung, Qualitätssicherung, Reflexion und einem detaillierten Anhang. Formuliere die Aufträge professionell und fasse kurze Gesprächsschritte zusammen. Halte die separat benannten internen Planungs- und Arbeitsunterlagen außerhalb des aktuellen Abgabestands.

**KI-Beitrag**

Codex prüfte die Aufgabenstellung und gliederte die bestehende Dokumentation neu. Die Auftragszusammenfassungen wurden sprachlich und strukturell überarbeitet. Die technischen Beiträge, Delegation, Messungen und Prüfgrenzen wurden auf Grundlage des bisherigen Protokolls übernommen. Die dokumentierten Nutzerbeiträge und die noch ausstehende studentische Prüfung wurden ausdrücklich ausgewiesen. Codex konfigurierte die benannten Arbeitsunterlagen für die lokale Ablage und passte die Verweise auf die weiterhin verfügbaren technischen Nachweise an.
