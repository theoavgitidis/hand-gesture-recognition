# Projektplan

Stand: 22.12.2026. **Implementierung und abschließender quantitativer Vergleich abgeschlossen. Paper-Übergabe verfügbar.**
Bestätigte Festlegungen stehen in [entscheidungen.md](entscheidungen.md).
Alle nachfolgend ausdrücklich als Vorschlag gekennzeichneten Punkte sind noch offen.

## Ziel und Grenzen

Das Team vergleicht **MediaPipe Hand Landmarker mit eigenen Zählregeln** und **MobileNetV3-Small mit trainiertem Klassifikationskopf** quantitativ. Die [Aufnahme](../README.md#videos-mit-dem-mobilenet-quadrat-aufnehmen) verwendet das Quadrat der MobileNet-Demo. Beide Verfahren werten dieselben gespeicherten Videos aus. Bisherige HaGRID-Testwerte und die Trefferquote des geführten Zählversuchs stammen aus unterschiedlichen Aufgaben und Stichproben. Daraus lässt sich keine Rangfolge ableiten.

## Versuchsaufbau des quantitativen Vergleichs

> Wie unterscheiden sich die Genauigkeit, zeitliche Stabilität und Verarbeitungszeit von MediaPipe mit geometrischen Zählregeln und MobileNetV3-Small bei sechs festgelegten Handposen im selben RGB-Bildausschnitt?

**Gemeinsame Aufgabe.** Auf 0–5 ausgestreckte Finger abbilden. Die zugelassenen Eingaben sind die sechs [HaGRID-Zielposen](gesten.md) und Bilder ohne sichtbare Hand im Quadrat. MobileNet klassifiziert die sieben bisherigen Gestenklassen und gibt bei `no_gesture` keine Zahl aus. MediaPipe zählt die ausgestreckten Finger, `no_hand`, `uncertain` und `multiple_hands` ergeben ebenfalls keine Zahl. Jede fehlende Zahl bei einer Zielpose ist ein Fehler. Eine geschlossene Faust entspricht 0. Andere Fingerkombinationen (beispielsweise Daumen-hoch) liegen außerhalb dieser gemeinsamen Testaufgabe.

**Modellwahl.** Das Team delegierte die verbleibenden Entscheidungen und die Finalisierung am 22.12.2026. Auf 478 aus der bisherigen Validierung erzeugten gemeinsamen Quadraten wurden acht frühere MobileNet-Checkpoints und zwei neue Fine-Tuning-Läufe verglichen. Für MediaPipe wurden neun vorab festgelegte Kombinationen aus jeweils drei geometrischen Regelvarianten geprüft. Auswahlkriterium ist der Macro-F1 über die sechs Zahlen und „keine Zahl“, danach Accuracy, bei Gleichstand die Reihenfolge der Kandidaten. Der [Auswahlbericht](../results/comparison_selection.json) fixiert Modelle, Schwellenwerte und Prüfsummen vor dem Test. Die neuen Testdaten sind bei keinem Trainings- oder Auswahlschritt verwendet worden.

**Bildtest.** 490 zusätzliche HaGRID-Bildausschnitte von 490 bisher unbenutzten Personen, je 70 für 0–5 und 70 ohne Hand. Die Personen, Bildkennungen und Dateiprüfsummen werden gegen Trainings-, Validierungs-, bisherige Test- und Dokumentationsdaten geprüft. Die annotierte Handbox ist die Grundlage für einen möglichst 1,5-fach so großen quadratischen Originalausschnitt (bezogen auf die längste Boxseite). Die Handbox muss mindestens 24 Pixel auf der kürzeren Seite und 48 auf der längeren Seite umfassen. Zweite annotierte Hände dürfen das Quadrat nicht schneiden. Hintergrundquadrate werden anhand der Annotationen gewählt. Der Auswahlalgorithmus gibt jeder Person höchstens ein Beispiel und erfüllt die Klassenquoten gemeinsam. Alle verwendeten Quadrate liegen vollständig in den RGB-Bildern. Die [eingefrorenen Indizes](../metadata/comparison_squares.json) sind aus dem gepinnten HaGRID-Archiv reproduzierbar.

**Videotest.** 41 externe Videos mit visuell geprüften Zielposen (31 WLASL, 10 ASL Citizen). Die Stichprobe enthält die sechs Zahlen und 27 datensatzinterne Personenkennungen. Drei WLASL-Videos zeigen die 4 mit eng zusammenliegenden Fingern als zusätzlicher Formtest. Für jedes externe Video wurde ein festes Quadrat mit vollständig sichtbarer Fingerstellung und Handfläche sowie ein zusammenhängender Poseabschnitt vor Modellinferenz visuell ausgewählt. Die Quellvideos zeigen isolierte Gebärden, der Auswertungsabschnitt kann deshalb kurz sein. Eine Auswahl nach Modellvorhersagen findet nicht statt. Der [öffentliche Videoindex](../metadata/comparison_videos.csv) enthält die WLASL-Quellen und exakten Bildgrenzen. Die ASL-Citizen-Quellen bleiben gemäß ihrer Lizenz lokal.

**Eigene Aufnahme.** Eine Webcam-Aufnahme mit 1.560 Bildern derselben Person enthält neun getrennte Darstellungen der 4 und sechs markierte leere Abschnitte. Sie wird mit exakt dem beim Aufnehmen gespeicherten 702 × 702 Pixel großen Quadrat geprüft. Die Zeitwerte stammen aus `frame_times_ms`. Es liegen keine eigenen gelabelten Wiederholungen der anderen Zahlen vor. Daher wird die eigene Aufnahme als ergänzender Praxistest ausgewertet.

**Gleicher Eingang.** Die Bildausschnitte werden beiden Verfahren als identisches RGB-Material übergeben. MobileNet nutzt seine 224 × 224-Bildtransformation und ImageNet-Normalisierung, MediaPipe seine interne Vorverarbeitung. Auf Bildern wird der Hand Landmarker im IMAGE-Modus verwendet. Bei Videos werden alle Frames im annotierten Intervall chronologisch verarbeitet und das Tracking zu jedem Intervall neu initialisiert. Die Videoframes werden ohne Überlagerungen dekodiert. Bei den externen Videos ergibt sich die Zeit aus Bildnummer und dekodierter nomineller Bildrate.

| Kriterium | Berechnung |
| --- | --- |
| Primär: Accuracy pro Bild oder Videoabschnitt | Bei Videos entscheidet das Bild am nächsten zum zeitlichen Mittelpunkt des vorab gelabelten Intervalls. Bei Bildern entscheidet das einzige Bild. Jede positive Pose trägt genau einen Versuch bei. |
| Fehler nach Pose | Recall je Zahl, Macro-Recall der vorhandenen sechs Zahlen und Verwechslungsmatrizen inklusive „keine Zahl“. |
| Zeitliche Genauigkeit | Anteil korrekter Frames pro Poseabschnitt, anschließend gleichgewichtet über Abschnitte gemittelt. |
| Stabilität beim Halten | Wechsel zwischen aufeinanderfolgenden Ausgaben einschließlich „keine Zahl“, geteilt durch die Dauer des Abschnitts. Es werden mindestens fünf Bilder und 0,25 Sekunden gefordert. |
| Fehlerkennung in leeren Quadraten | Anteil der leeren Abschnitte bzw. Bilder, bei denen am Hauptmesspunkt eine Zahl erscheint. |
| Verarbeitungslatenz | Median und 95. Perzentil der Wall-Clock-Latenz der CPU-Ausführung je Vorhersage (inklusive modellspezifischer Vor- und Nachverarbeitung) in Millisekunden. Das Dekodieren, Bildschirmausgabe und die Initialisierung des Modells werden außerhalb des Zeitintervalls ausgeführt. |

Die gepaarte Differenz der Accuracy wird in Prozentpunkten und anhand von „nur MediaPipe richtig“, „nur MobileNet richtig“, „beide richtig“ und „beide falsch“ berichtet. Für den neuen Bildtest mit jeweils einer Person pro Bild wurden Wilson-Intervalle, ein nach Klasse stratifizierter gepaarter Bootstrap für die Differenz und ein exakter McNemar-Test berechnet. Für die ausgewählten Videos mit wiederkehrenden Personen werden deskriptive Werte pro Stichprobe und Quelle berichtet. Eine repräsentative Aussage über Webcam-Nutzer oder statistische Unabhängigkeit aller Videoframes wäre aus diesen Aufnahmen nicht begründbar.

## Bisherige Aufgaben

Der aktuelle MediaPipe-Modus zählt 0–5 ausgestreckte Finger einer Hand bei beliebiger Fingerkombination. Ein eigener Zustand kennzeichnet ein Bild ohne erkannte Hand.

Die ursprüngliche Vergleichsaufgabe erkennt sechs feste statische HaGRID-Posen einer Hand und eine Auffangklasse.
Die Anzeigen Faust/0 und 1–5 bezeichnen die jeweiligen Zielgesten. Andere Fingerkombinationen derselben Fingerzahl werden nicht automatisch gleichgesetzt.
Die [Gestenübersicht](gesten.md) enthält für jede Klasse ein unverändertes HaGRID-Originalbild als Referenz.
Skalierung, Position und Beleuchtung dürfen variieren; die gewählte Handpose bleibt das Klassenziel.

| Klasse | Bedeutung |
| --- | --- |
| fist / Faust / 0 | Geschlossene Faust |
| one / 1 | Zeigefinger ausgestreckt, übrige Finger gebeugt |
| peace / 2 | Zeige- und Mittelfinger als V ausgestreckt |
| three / 3 | Zeige-, Mittel- und Ringfinger ausgestreckt; Daumen und kleiner Finger gebeugt |
| four / 4 | Vier lange Finger ausgestreckt; Daumen gebeugt |
| palm / 5 | Offene Handfläche mit fünf gespreizten Fingern |
| no_gesture | Andere Handhaltung außerhalb der Zielposen oder keine Hand im ausgewerteten Bildbereich |

no_gesture ist eine reguläre Klasse. Eine geringe Modellkonfidenz allein ersetzt keine Trainingsbeispiele dieser Klasse.

## Zeit und Abgabe

- Insgesamt 8 Stunden aktive Projektarbeit, einschließlich Auswertung und Paper.
- Bei Bedarf zusätzlich höchstens 16 Stunden Trainingslaufzeit; kein Ziel, dieses Budget auszuschöpfen.
- Die ursprüngliche Schätzung der Abgabefrist ist verstrichen. Verbindliches Datum und Uhrzeit aus Moodle sind noch offen.
- Der vollständige Ansatz muss auf maximal vier IEEE-Seiten inklusive Abstract, Abbildungen und Referenzen darstellbar sein.

## Prüfungsanforderungen

Quelle: lokal vorliegende Aufgabenstellung „Abschlussprojekt: Künstliche Intelligenz“, DHBW Stuttgart, 2026, Prof. Dr. Matthias Drüppel, Datei Abschluss_Projekt.pdf, Seiten 1–2. Die Original-PDF wurde gelesen; sie wird hier nicht mitveröffentlicht.

- Zwei Studierende pro Team.
- Freie ML-/KI-Themenwahl; öffentliche Datensätze und selbst gelabelte Daten sind erlaubt.
- Eigenständige Bearbeitung; externe Projekte nicht unverändert nachbauen.
- Systematische Entwicklung entlang der Vorlesungsinhalte ist das wichtigste Bewertungskriterium. Finale Performance ist weniger entscheidend.
- Paper mit maximal vier Seiten und zwei Spalten im IEEE-Template, einschließlich aller Inhalte.
- Problemstellung, Theorie/Ansatz, Daten, Modell, Hyperparameter, Entwicklung und Ergebnisse erläutern.
- IEEE-Zitierstil; Englisch empfohlen, Deutsch erlaubt.
- Dateiname: `Paper_KI_<Nachname1>_<Nachname2>.pdf`; Matrikelnummern auf der ersten Seite.
- Alle Entwicklungsskripte und Datenbeispiele als ZIP oder über ein im Paper verlinktes öffentliches GitHub-Repository abgeben. Der vollständige Trainingsdatensatz ist nicht erforderlich.
- Vorgeschriebene Erklärung zur KI-Nutzung ausfüllen; LLM-Nutzung genau dokumentieren. [Unser Protokoll](ki-nutzung.md) unterstützt diese Erklärung.
- Abgabe über Moodle; genaue Frist dort prüfen.
- Bewertung: 60 Punkte Inhalt, 30 Punkte wissenschaftliches Arbeiten, 10 Punkte Dokumentation.

## Bisherige MobileNet-Versuche

Eine Anwendung für **eine Hand in einem festen Bildbereich**, ein kompakter Bildklassifikator und ein kontrollierter Vergleich.
Die feste Bildregion erspart eine zusätzliche automatische Handlokalisierung.
Bilder ohne Hand müssen ebenfalls durch die Verarbeitung laufen können.

Die [Implementierungsdokumentation](implementierung.md) beschreibt PyTorch und MobileNetV3-Small als eingefrorenen Merkmalsextraktor mit eigener Ausgabeschicht für sieben Klassen.
Datenaufbereitung, Training, Auswertung und Bild-/Kameramodus sind umgesetzt. Baseline und Augmentationsvariante wurden mit identischen Daten und Anfangsgewichten trainiert; der Unterschied ist die Trainingsaugmentation.

Untersuchte Forschungsfrage:

> Welchen Einfluss hat Datenaugmentation auf die Erkennung von sechs statischen HaGRID-Gesten und no_gesture bei unbekannten Personen?

Umgesetzte Demo: Mac-Kamera mit festem Bildbereich, Klassenanzeige und Modellscore. Nach macOS-Kamerafreigabe vom Nutzer getestet.
Der Nutzer schätzte die Erkennung in der ursprünglichen Demo auf etwa 70 %, besonders mit three → peace als Fehler. Mit dem späteren Kopf erkannte die Kamera laut Nutzer überwiegend Faust und 5. Ein zusätzlicher Versuch mit variierenden Ausschnitten verbesserte die Accuracy auf weiten HaGRID-Ausschnitten. Im Live-Test dieses Modells blieben Positionsfehler bei 1 und 2, wechselnde Ausgaben bei 3 und häufige Verwechslungen von 4 mit 5. [Ergebnisbericht](ergebnisse.md)

Ein weiterer Vergleich mit verschobenen Ausschnitten ergab höhere Accuracy auf diagonal versetzten Ansichten und weniger Fehler 4 → 5. Der Nutzer berichtete mit diesem Checkpoint von einer deutlichen Verbesserung in der Webcam. Die Aufnahme zeigt weiterhin einzelne Fehler. [Positionsvergleich](ergebnisse.md#einfluss-der-handposition)

Für das aktuelle Zeitbudget sind umfangreiche Modellsuchen, eigene Objektdetektoren und dynamische Gesten keine eingeplanten Arbeitspakete.

## Datenplanung: HaGRID festgelegt

Verwendet wird der geprüfte Ausschnitt [cj-mills/hagrid-sample-30k-384p](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p), Revision `40b00da827c57b98efb5bc73f5abf49307c713d4`: rund 1 GB, mit Handboxen und Personenkennungen im ZIP-Archiv.
Die sechs positiven Quelllabels werden direkt übernommen; die numerischen Anzeigen erfordern keine neue Fingerzählannotation.
Die [Datensatzbewertung](datenbewertung.md) hält Eignung, Prüfgrenzen und die noch nötige Ergänzung der Auffangklasse fest.

Verwendet werden 3.500 Beispiele, 500 pro Klasse: 2.450 Training, 525 Validierung und 525 Test. no_gesture enthält 300 Handposen aus like/dislike/call/rock und 200 Hintergrundausschnitte.
Die [Metadaten](../metadata/dataset_summary.json) halten die tatsächliche Auswahl, Personenaufteilung und Filterzahlen fest. Eigene Kameraaufnahmen wurden nicht als Trainingsdaten gespeichert oder ergänzt.
Für den bestätigten Vergleich mit mehr HaGRID-Daten stehen 2.062 zusätzliche Trainingsausschnitte in einem [separaten Index](../metadata/training_expansion.csv). Die bisherigen Validierungs- und Testbilder bleiben erhalten.
Der erweiterte Lauf erreichte eine höhere Gesamt-Accuracy. Im Live-Versuch meldete der Nutzer einen Ausfall der Erkennung von 3. Ein Gegenversuch mit den ursprünglichen Dreierbeispielen verbesserte die Erkennung auf verschobenen Validierungsbildern. Im Live-Versuch erkannte er 3 laut Nutzer wesentlich häufiger, bei etwas schlechterem Gesamteindruck. [Vergleich](ergebnisse.md#zusatzdaten-ohne-neue-dreierbeispiele)
Ähnliche Ansichten derselben Pose dürfen bei einer späteren Ergänzung nicht widersprüchlich als negativ gelabelt werden.

Angewandte Datenregeln und Regeln für spätere Ergänzungen:

- Kleine, möglichst ausgewogene Auswahl pro Zielklasse; Originalannotation pro Hand verwenden.
- Keine pauschale Übernahme von Ordnerlabels für alle Hände im Bild. Unklare, abgeschnittene oder zu kleine Hände prüfen und gegebenenfalls ausschließen.
- Andere Handhaltungen und Bilder ohne Hand innerhalb von no_gesture getrennt zählen und auswerten.
- Bei eigenen Aufnahmen mehrere Hintergründe und getrennte Aufnahmesitzungen berücksichtigen.
- Personen und zusammengehörige Aufnahmeserien vor dem Erzeugen von Ausschnitten auf Splits verteilen. Keine zufällige Aufteilung benachbarter Videoframes.
- Training, Validierung und Test festhalten; den Testdatensatz nicht zur Modellwahl verwenden.
- Ausschnitt, Farbraum, Größe und Normalisierung bei Training und Kamera identisch behandeln.
- Ein Modell auf Handausschnitten auch auf vergleichbaren Kameraregionen prüfen; unterschiedliche Bildausschnitte als mögliche Fehlerquelle dokumentieren.
- Eigene Kamerabilder in allen Klassen verwenden, damit die Datenquelle nicht zum Ersatzmerkmal für no_gesture wird.
- Die bereits visuell geprüften Dokumentationsbilder und ihre Personen nicht als unangetasteten finalen Test verwenden; ihre Kennungen stehen im Quellenmanifest der Gestenübersicht.

## Durchgeführte HaGRID-Auswertung

- Accuracy und Macro-F1 auf dem festen Testdatensatz.
- Confusion-Matrix für alle sieben Klassen.
- Zusätzlich Fehler bei no_gesture nach „andere Handhaltung“ und „keine Hand“ betrachten.
- Die sechs festgelegten Posen und klare Gegenbeispiele wie Daumen-hoch gezielt testen.
- Basiskonfiguration und Augmentationsvariante mit demselben Split und gleicher Trainingskonfiguration vergleichen; zufällige Startwerte dokumentieren.
- Wenige typische Fehlerbilder und Grenzen erklären.
- Kamerademo als ergänzender Praxistest; Laufzeit/FPS nur berichten, wenn tatsächlich gemessen.

Die Baseline erreicht 81,33 % Test-Accuracy und 0,8130 Macro-F1; die Augmentationsvariante 79,43 % und 0,7919. Die Baseline wurde anhand der Validierung für die Demo gewählt. Tabellen, Abbildungen und Grenzen stehen im [Ergebnisbericht](ergebnisse.md).

## Verteilung der 8 Stunden

Der ursprüngliche Budgetrahmen umfasst insgesamt 5 Stunden aktive Planung/Umsetzung/Auswertung und 3 Stunden für das Paper. Bereits geleistete Arbeit ist darin enthalten; eine vollständige aktive Zeiterfassung wurde nicht geführt.
Die beiden Haupttrainingsläufe dauerten zusammen etwa 115 Sekunden auf MPS; einschließlich separatem Kurzlauf etwa 118 Sekunden. Diese Laufzeiten ersetzen keine Erfassung der aktiven Projektarbeit. Die Obergrenze zusätzlicher Trainingszeit bleibt 16 Stunden.
Die Versuche mit eingefrorenem MobileNet sind im [Ergebnisbericht](ergebnisse.md) dokumentiert. Für den abschließenden Vergleich wurden zusätzlich zwei Fine-Tuning-Läufe mit insgesamt 475,7 Sekunden Trainingszeit durchgeführt. Der gemeinsame Video- und Bildtest verwendet den vorher festgelegten besten Validierungsstand.

## Finger zählen mit MediaPipe

Der MediaPipe-Modus prüft die fünf Finger anhand von 21 Handpunkten und summiert die ausgestreckten Finger. Für die Zählaufgabe entspricht eine erkannte geschlossene Faust der 0 und Daumen-hoch der 1. Ein geführter Kameraversuch prüft die Zahlen und die genaue Fingerkombination getrennt. Für jede Kombination wird eine Pose vorgegeben. Ein leeres Kamerabild ist zum Abschluss vorgesehen. In der Wiederholung waren 28 von 31 erfassten Fingerkombinationen korrekt. Eine Kombination wurde übersprungen und das leere Bild wurde in dieser Sitzung nicht erfasst. [Ergebnisse](ergebnisse.md#fingerzählen-mit-mediapipe)

## Vorschlag für das vierseitige Paper

| Ungefähres Seitenbudget | Inhalt |
| --- | --- |
| 0,5 Seiten | Abstract, Motivation und Forschungsfrage |
| 1,0 Seiten | Daten, Klassen und Splits |
| 0,75 Seiten | Methode, Theorie und Versuchsaufbau |
| 1,0 Seiten | Ergebnisse, Confusion-Matrix, Fehleranalyse und Grenzen |
| 0,75 Seiten | Fazit und Referenzen |
| **4,0 Seiten** | **Gesamt einschließlich Abbildungen** |

Die Verteilung ist ein Schreibbudget, keine zusätzliche Formatvorgabe des Dozenten.

## Noch offene Abgabearbeit

Die technische Umsetzung und die Messungen sind abgeschlossen. [Paper-Übergabe](paper-handoff.md) und [Ergebnisse](ergebnisse.md#abschließender-gemeinsamer-vergleich-22122026) enthalten die Voraussetzungen für das Schreiben.

1. Vierseitiges IEEE-Paper mit Methoden, Ergebnissen und Grenzen verfassen und fachlich prüfen.
2. Teamdaten, Matrikelnummern und verbindliches Moodle-Abgabedatum ergänzen.
3. Vorgeschriebene KI-Erklärung anhand des laufend gepflegten Protokolls ausfüllen und die Abgabe vornehmen.

## Pflege des Repositorys

Dieser Plan beschreibt ausschließlich den aktuellen Stand.
Überholte Pläne, Anleitungen und nicht verwendeter Code werden entfernt oder aktualisiert; Links und Beispiele werden mitgepflegt.
Für berichtete Ergebnisse notwendige Trainings- und Auswertungsskripte bleiben erhalten.
Datensätze, Kameraaufnahmen und große Gewichte liegen lokal; das Repository enthält die Beschaffungsschritte, Konfigurationen und Datenbeispiele im zulässigen Umfang.
