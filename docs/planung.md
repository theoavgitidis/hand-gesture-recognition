# Projektplan

Stand: 01.12.2026. Phase: **Planung**.
Bestätigte Festlegungen stehen in [entscheidungen.md](entscheidungen.md).
Alle nachfolgend ausdrücklich als Vorschlag gekennzeichneten Punkte sind noch offen.

## Ziel und Grenzen

Erkennung von sechs festen statischen HaGRID-Posen einer Hand und einer Auffangklasse.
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
- Abgabe laut Nutzer in zwei Wochen, rechnerisch etwa am 15.12.2026. Das genaue Datum und die Uhrzeit aus Moodle sind noch einzutragen.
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

## Vorschlag für einen machbaren Minimalumfang

Eine Anwendung für **eine Hand in einem festen Bildbereich**, ein kompakter Bildklassifikator und ein kontrollierter Vergleich.
Die feste Bildregion würde eine zusätzliche automatische Handlokalisierung zunächst ersparen.
Bilder ohne Hand müssen ebenfalls durch die Verarbeitung laufen können.

Als Modellansatz bietet sich Transfer Learning mit einem kleinen vortrainierten Bildmodell an.
Die konkrete Architektur, Bibliothek und Trainingsumgebung bleiben offen.
Eine einfache Basiskonfiguration und dieselbe Konfiguration mit Datenaugmentation könnten den Vergleich bilden.
Es soll nur ein zentraler Einflussfaktor untersucht werden.

Mögliche Forschungsfrage, noch nicht beschlossen:

> Welchen Einfluss hat Datenaugmentation auf die Erkennung von sechs statischen HaGRID-Gesten und no_gesture bei unbekannten Personen?

Vorgeschlagene Demo: Mac-Kamera, ausgewerteten Bildbereich anzeigen und pro Bild die Klasse samt Modellkonfidenz einblenden.
Die Demo ergänzt die Auswertung auf einem festen Testdatensatz; Ergebnisse werden nicht allein aus einer Live-Vorführung abgeleitet.

Für das aktuelle Zeitbudget sind umfangreiche Modellsuchen, eigene Objektdetektoren und dynamische Gesten keine eingeplanten Arbeitspakete.

## Datenplanung: HaGRID festgelegt

Verwendet wird der geprüfte Ausschnitt [cj-mills/hagrid-sample-30k-384p](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p), Revision `40b00da827c57b98efb5bc73f5abf49307c713d4`: rund 1 GB, mit Handboxen und Personenkennungen im ZIP-Archiv.
Die sechs positiven Quelllabels werden direkt übernommen; die numerischen Anzeigen erfordern keine neue Fingerzählannotation.
Die [Datensatzbewertung](datenbewertung.md) hält Eignung, Prüfgrenzen und die noch nötige Ergänzung der Auffangklasse fest.

no_gesture benötigt geeignete andere Handhaltungen und Bilder ohne Hand. HaGRIDs entsprechende Handboxen sowie eindeutig andere Gesten kommen als Negativbeispiele infrage; die endgültige Auswahl bleibt offen.
Ähnliche Ansichten derselben Pose dürfen nicht durch pauschale Zuordnung aller übrigen Ordner widersprüchlich als negativ gelabelt werden.
Eigene Kamerabilder aller Klassen werden als Ergänzung und Praxistest vorgeschlagen.

Vorgeschlagene Datenregeln:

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

## Vorgeschlagene Auswertung

- Accuracy und Macro-F1 auf dem festen Testdatensatz.
- Confusion-Matrix für alle sieben Klassen.
- Zusätzlich Fehler bei no_gesture nach „andere Handhaltung“ und „keine Hand“ betrachten.
- Die sechs festgelegten Posen und klare Gegenbeispiele wie Daumen-hoch gezielt testen.
- Basiskonfiguration und Augmentationsvariante mit demselben Split und gleicher Trainingskonfiguration vergleichen; zufällige Startwerte dokumentieren.
- Wenige typische Fehlerbilder und Grenzen erklären.
- Kamerademo als ergänzender Praxistest; Laufzeit/FPS nur berichten, wenn tatsächlich gemessen.

Keine Mindestgenauigkeit oder garantierte Bildrate wird vorab behauptet.

## Vorschlag für die Verteilung der 8 Stunden

| Arbeitspaket | Aktive Zeit | Ergebnis |
| --- | --- | --- |
| Anforderungen und Ansatz festlegen | 0,5 h | Klassen, Forschungsfrage und Umfang |
| Daten prüfen und vorbereiten | 1,5 h | Kleine Auswahl, no_gesture-Beispiele, feste Splits |
| Modell, Vergleich und Auswertung | 1,5 h | Reproduzierbare Konfigurationen, Tabelle, Confusion-Matrix |
| Einfache Kamerademo | 1,0 h | Anzeige der Vorhersage im festen Bildbereich |
| Repository und Nachvollziehbarkeit prüfen | 0,5 h | Aktuelle Skripte, Anleitung und KI-Protokoll |
| Paper schreiben und prüfen | 3,0 h | Maximal vier Seiten im IEEE-Format |
| **Summe** | **8,0 h** | |

Trainingslaufzeit kommt separat hinzu. Falls Datenaufbereitung oder Modelltraining den Rahmen sprengen, zuerst Datenumfang und Demo-Komfort reduzieren.
Die wissenschaftliche Auswertung und das Paper behalten Vorrang.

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

## Nächste Schritte der Planung

1. Konkreten Modellansatz und ein Vergleichsexperiment festlegen.
2. Umfang der Daten, geeignete no_gesture-Beispiele und Ergänzung durch eigene Aufnahmen festlegen.
3. Rolle und einfacher Ablauf der Kamerademo festlegen.
4. Verfügbare Trainingshardware, Teamdaten und verbindliche Moodle-Frist ergänzen.
5. Erst anschließend die Umsetzung beginnen.

## Pflege des Repositorys

Dieser Plan beschreibt ausschließlich den aktuellen Stand.
Überholte Pläne, Anleitungen und nicht verwendeter Code werden entfernt oder aktualisiert; Links und Beispiele werden mitgepflegt.
Für berichtete Ergebnisse notwendige Trainings- und Auswertungsskripte bleiben erhalten.
Datensätze, Kameraaufnahmen und große Gewichte liegen lokal; das Repository enthält später die Beschaffungsschritte, Konfigurationen und nötigen Datenbeispiele im zulässigen Umfang.
