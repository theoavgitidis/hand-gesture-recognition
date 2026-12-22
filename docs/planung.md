# Projektplan

Stand: 22.12.2026. **Videoaufnahme umgesetzt. Gemeinsamer Videoimport, quantitativer Vergleich und Paper offen.**
Bestätigte Festlegungen stehen in [entscheidungen.md](entscheidungen.md).
Alle nachfolgend ausdrücklich als Vorschlag gekennzeichneten Punkte sind noch offen.

## Ziel und Grenzen

Das Team vergleicht **MediaPipe Hand Landmarker mit eigenen Zählregeln** und **MobileNetV3-Small mit trainiertem Klassifikationskopf** quantitativ. Die [Aufnahme](../README.md#videos-mit-dem-mobilenet-quadrat-aufnehmen) verwendet das Quadrat der MobileNet-Demo. Beide Verfahren sollen später dieselben gespeicherten Videos auswerten. Bisherige HaGRID-Testwerte und die Trefferquote des geführten Zählversuchs stammen aus unterschiedlichen Aufgaben und Stichproben. Daraus lässt sich keine Rangfolge ableiten.

## Vorschlag für den Videovergleich

> Wie zuverlässig erkennen beide Verfahren die angezeigte Zahl von 0 bis 5 bei sechs festgelegten Handposen im selben Kameraausschnitt?

**Gemeinsame Aufgabe.** Für MobileNet die sechs [Zielposen](gesten.md) auf 0–5 abbilden, für MediaPipe die ermittelte Fingerzahl verwenden. Bei einer Zielpose zählt jede fehlende Zahl als Fehler, auch `no_gesture`, `no_hand`, `uncertain` oder `multiple_hands`. Eine Faust ergibt 0. Andere Kombinationen wie Daumen-hoch liegen außerhalb der gemeinsamen Aufgabe. Die korrekte Zahl belegt keine Erkennung der exakten Fingerkombination.

**Aufnahmen.** Als überschaubare Serie schlagen wir zwei Personen mit je fünf neu angesetzten Clips pro Pose vor, also 60 Posenclips. Pro Person zusätzlich fünf Clips ohne Hand separat prüfen. Reihenfolge variieren, die Hand zwischen Clips absenken und die gewählte Pose jeweils rund drei Sekunden ruhig halten. Pro Person eine eigene Sitzung verwenden. Vorgaben, Handposition und technische Vollständigkeit vor Sichtung der Vorhersagen prüfen. Ungelabelte, unterbrochene, zu kurze oder falsch ausgeführte Clips dokumentieren und neu aufnehmen.

**Vergleich.** Vor der Testserie Modellstand (Vorschlag für MobileNet `camera-position-30`), Zählregeln und Messverfahren festhalten. Pro Clip denselben gespeicherten Ausschnitt und dieselben Frames chronologisch an beide Verfahren geben. MediaPipe-Tracking zu Clipbeginn zurücksetzen. Für die Hauptwertung das erste Bild ab 1.000 ms laut Aufnahmezeitstempel verwenden. Ein Clip ergibt einen Versuch. Die vielen ähnlichen Bilder darin liefern keine unabhängigen Versuche.

| Kriterium | Berechnung |
| --- | --- |
| **Hauptwert: Accuracy pro Clip** | Richtige Zahlen geteilt durch alle gültigen Posenclips. Zusätzlich die Differenz in Prozentpunkten und die Anzahlen „nur MediaPipe richtig“ und „nur MobileNet richtig“ berichten. |
| Fehler nach Pose | Pro Zahl den Anteil korrekter Versuche (Recall) und eine Verwechslungsmatrix mit eigener Spalte „keine Zahl“ zeigen. Besonders 3 → 2 und 4 → 5 prüfen. |
| Stabilität beim Halten | Von 1 bis 2 Sekunden die Wechsel zwischen aufeinanderfolgenden Ausgaben je Sekunde ermitteln, einschließlich Ausfällen. Pro Clip berechnen und über Clips mitteln. Eine dauerhaft falsche Zahl bleibt ein Fehler. |
| Leere Bilder | Anteil leerer Clips, bei denen am Messzeitpunkt eine Zahl erscheint, getrennt von der Hauptwertung ausweisen. |

Die Ergebnisse zusätzlich nach Person aufschlüsseln. Bei zwei Personen beschreiben die Werte diese Aufnahmeserie. Die Testclips bleiben von der Anpassung der Regeln und der Modellwahl ausgeschlossen.

**Verfügbares externes Material.** 15 visuell geprüfte WLASL-Videos und zwei ASL-Citizen-Videos decken gemeinsam die sechs Zielposen ab. Drei weitere WLASL-Videos der 4 mit eng zusammenliegenden Fingern eignen sich für einen ergänzenden Robustheitstest. Die [Metadaten](../metadata/README.md#externe-videobeispiele-wlasl) dokumentieren Quellen und Zeitbereiche. Für einen ergänzenden Test sind die markierten Zeitintervalle und ein gemeinsamer Handausschnitt zu verwenden. Die jeweiligen Handpositionen und Posedauern können von unseren geplanten Aufnahmen abweichen. Es wurden noch keine Modellvorhersagen erfasst.

**Eigene Probeaufnahme.** Eine erste Webcam-Aufnahme enthält 1.560 Bilder und neun getrennte Darstellungen der 4. In der Sichtprüfung wurden neun Poseintervalle sowie sechs leere Intervalle ausgewählt und mit Bildnummern und tatsächlichen Aufnahmezeiten lokal annotiert. Drei der ausgewählten Poseintervalle sind kürzer als eine Sekunde. Die übrigen werden vor einer Auswertung anhand der festgelegten Zeitfenster geprüft. Alle Abschnitte stammen von derselben Aufnahmesitzung. Für einen ausgewogenen Webcam-Vergleich fehlen Aufnahmen der anderen fünf Posen.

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
Die Versuche mit eingefrorenem MobileNet sind im [Ergebnisbericht](ergebnisse.md) dokumentiert. Weiteres Fine-Tuning bleibt optional. Vorrang haben der gemeinsame Videovergleich und das Paper.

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

1. Videoimport für beide Verfahren ergänzen und mit Probeclips prüfen.
2. Gemeinsame Aufgabe und Bewertungskriterien festlegen, Testserie aufnehmen und auswerten.
3. Vierseitiges IEEE-Paper mit Methoden, Ergebnissen und Grenzen erstellen.
4. Teamdaten, Matrikelnummern und verbindliches Moodle-Datum ergänzen.
5. Vorgeschriebene KI-Erklärung anhand des laufend gepflegten Protokolls ausfüllen.

## Pflege des Repositorys

Dieser Plan beschreibt ausschließlich den aktuellen Stand.
Überholte Pläne, Anleitungen und nicht verwendeter Code werden entfernt oder aktualisiert; Links und Beispiele werden mitgepflegt.
Für berichtete Ergebnisse notwendige Trainings- und Auswertungsskripte bleiben erhalten.
Datensätze, Kameraaufnahmen und große Gewichte liegen lokal; das Repository enthält die Beschaffungsschritte, Konfigurationen und Datenbeispiele im zulässigen Umfang.
