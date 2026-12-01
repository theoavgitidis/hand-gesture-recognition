# Projektplan

Stand: 01.12.2026. Phase: **Planung**.
Bestätigte Festlegungen stehen in [entscheidungen.md](entscheidungen.md).
Alle nachfolgend ausdrücklich als Vorschlag gekennzeichneten Punkte sind noch offen.

## Ziel und Grenzen

Zählen ausgestreckter Finger einer Hand mit den Ausgaben 0–5 und einer Auffangklasse.
Die Fingerkombination soll die Zahl nicht verändern: Daumen-hoch und ausgestreckter Zeigefinger zählen jeweils als 1.
Eine Beschränkung auf eine feste Pose pro Zahl ist ausdrücklich nicht gewünscht.
Vor der Annotation müssen Regeln für teilweise gebeugte Finger, Verdeckung und schwer beurteilbare Ansichten festgelegt werden.
Beliebige Fingerkombinationen sind das Anwendungsziel; ihre vollständige Abdeckung und zuverlässige Erkennung sind noch nicht nachgewiesen.

| Klasse | Bedeutung |
| --- | --- |
| fist / 0 | Hand mit 0 ausgestreckten Fingern, einschließlich geschlossener Faust |
| 1 bis 5 | Anzahl ausgestreckter Finger, unabhängig davon, welche Finger ausgestreckt sind |
| no_gesture | Keine Hand oder eine nach den noch festzulegenden Regeln nicht bewertbare Handansicht |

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

> Welchen Einfluss hat Datenaugmentation auf die Erkennung der Fingerzahlen 0–5 und no_gesture bei unbekannten Personen und unterschiedlichen Fingerkombinationen?

Übliche Bildaugmentation erzeugt keine neuen Fingerkombinationen. Die Daten müssen die Kombinationen selbst ausreichend abdecken; das ist vor dem Training zu prüfen.

Vorgeschlagene Demo: Mac-Kamera, ausgewerteten Bildbereich anzeigen und pro Bild die Klasse samt Modellkonfidenz einblenden.
Die Demo ergänzt die Auswertung auf einem festen Testdatensatz; Ergebnisse werden nicht allein aus einer Live-Vorführung abgeleitet.

Für das aktuelle Zeitbudget sind umfangreiche Modellsuchen, eigene Objektdetektoren und dynamische Gesten keine eingeplanten Arbeitspakete.

## Datenplanung: Auswahl offen

Die [kritische Datensatzbewertung](datenbewertung.md) empfiehlt HaGRID nur als ergänzungsbedürftige Datenbasis für das präzisierte Fingerzählen.
Ein konkret geprüfter, praktikabler Kandidat ist [cj-mills/hagrid-sample-30k-384p](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p): rund 1 GB, mit Handboxen und Personenkennungen im ZIP-Archiv.
Die komplette HaGRID-Version ist für das Zeitbudget ungeeignet.

Vorgeschlagen wird eine kleine Auswahl mit neuer Zuordnung der Gestenlabels zu Fingerzahlen, ergänzt um fehlende Kombinationen und eigene Kamerabilder aller Klassen.
Das frühere Schema „one = 1, peace = 2, Rest = no_gesture“ ist für unsere Aufgabe unvollständig: Beispielsweise müssen auch Daumen-hoch und andere zählbare Gesten die richtige Zahl erhalten.
HaGRIDs ursprüngliches no_gesture darf ebenfalls nicht pauschal übernommen werden, weil solche Hände für unsere Zählaufgabe durchaus bewertbar sein können.
Hintergrundbilder ohne Hand müssen zusätzlich enthalten sein.

Die Dateiauswahl, das konkrete Mapping und der Umfang eigener Aufnahmen bleiben offen. Alle Detailbefunde, Alternativen und Quellen stehen in der Datensatzbewertung.

Vorgeschlagene Datenregeln:

- Kleine, möglichst ausgewogene Auswahl pro Fingerzahl; zusätzlich die tatsächlich vorkommenden Fingerkombinationen erfassen.
- Keine zählbaren anderen Handgesten als no_gesture labeln. Regeln für unbewertbare Handansichten vorab festlegen.
- Unbewertbare Handansichten und Bilder ohne Hand innerhalb von no_gesture getrennt zählen und auswerten.
- Bei eigenen Aufnahmen mehrere Hintergründe und getrennte Aufnahmesitzungen berücksichtigen.
- Personen und zusammengehörige Aufnahmeserien vor dem Erzeugen von Ausschnitten auf Splits verteilen. Keine zufällige Aufteilung benachbarter Videoframes.
- Training, Validierung und Test festhalten; den Testdatensatz nicht zur Modellwahl verwenden.
- Ausschnitt, Farbraum, Größe und Normalisierung bei Training und Kamera identisch behandeln.
- Ein Modell auf Handausschnitten auch auf vergleichbaren Kameraregionen prüfen; unterschiedliche Bildausschnitte als mögliche Fehlerquelle dokumentieren.
- Eigene Kamerabilder in allen Klassen verwenden, damit die Datenquelle nicht zum Ersatzmerkmal für no_gesture wird.

## Vorgeschlagene Auswertung

- Accuracy und Macro-F1 auf dem festen Testdatensatz.
- Confusion-Matrix für alle sieben Klassen.
- Zusätzlich Fehler bei no_gesture nach „unbewertbare Handansicht“ und „keine Hand“ betrachten.
- Verschiedene Fingerkombinationen gezielt testen, einschließlich Daumen-hoch als 1. Keine allgemeine Kombinationserkennung allein aus Tests auf Standardzählposen ableiten.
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

1. Zählregeln für uneindeutige Fingerstellungen und unbewertbare Ansichten festlegen.
2. Empfohlene Datenquelle, Kombinationenabdeckung und Ergänzung durch eigene Aufnahmen festlegen.
3. Modellansatz, Vergleichsexperiment und Rolle der Kamerademo festlegen.
4. Verfügbare Trainingshardware, Teamdaten und verbindliche Moodle-Frist ergänzen.
5. Erst anschließend die Umsetzung beginnen.

## Pflege des Repositorys

Dieser Plan beschreibt ausschließlich den aktuellen Stand.
Überholte Pläne, Anleitungen und nicht verwendeter Code werden entfernt oder aktualisiert; Links und Beispiele werden mitgepflegt.
Für berichtete Ergebnisse notwendige Trainings- und Auswertungsskripte bleiben erhalten.
Datensätze, Kameraaufnahmen und große Gewichte liegen lokal; das Repository enthält später die Beschaffungsschritte, Konfigurationen und nötigen Datenbeispiele im zulässigen Umfang.
