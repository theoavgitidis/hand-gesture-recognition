# Protokoll zur KI-Nutzung

Stand: 01.12.2026.

Dieses Protokoll hält tatsächlich erfolgte Unterstützung für die spätere Erklärung zur KI-Nutzung fest.
Es ersetzt nicht die vom Kurs vorgeschriebene Vorlage und behauptet keine abschließende Prüfung durch die Studierenden.

Werkzeug: Codex von OpenAI. Die genaue eingesetzte Modellkennung wurde nicht gesondert erfasst und darf nicht nachträglich geraten werden.
Die folgenden Gesprächsinhalte stammen aus dem Projektchat vom 01.12.2026.

| Schritt | Nutzereingabe / Anlass | KI-Unterstützung und betroffene Inhalte | Status der fachlichen Prüfung |
| --- | --- | --- | --- |
| Datensatzsuche | „wir wollen ein dataset mit fist, no fist, 1, 2, 3, 4, 5 (fingers). gibt es welche“; Zeichensetzung gekürzt | Webrecherche zu HaGRID und Fingers; Vorschläge zu Klassenmapping und Überschneidung von no fist mit Fingerzahlen | Autorenquellen gesichtet; konkrete Datenversion, Beispiele und endgültiges Mapping noch nicht geprüft |
| Eignung für das Abschlussprojekt | Nachfrage, ob die Idee zum Abschlussprojekt passt | Aufgabenstellung gelesen; Abgleich mit Anforderungen; Vorschläge zu Forschungsfrage, Modellen und Auswertung | Beide Seiten der Aufgabenstellung durch Textextraktion und Seitenansicht geprüft; Vorschläge nicht als Beschlüsse gewertet |
| Mac-Kamera | Nachfrage zu Tests und Live-Erkennung | Konzept erläutert: Videobilder vorverarbeiten und fortlaufend klassifizieren; feste Bildregion als einfache Möglichkeit vorgeschlagen | Technische Umsetzung noch nicht getestet |
| Repositoryname | Wunsch nach einfachem, technischem Namen | hand-gesture-recognition vorgeschlagen | Vom Nutzer durch Anlage und Benennung des Repositorys übernommen |
| Planung und Dokumentation | Auftrag, Entscheidungen und Code im Repository zu pflegen; Klarstellungen zu no_gesture, Zeitbudget, veralteter Dokumentation und vierseitigem Paper | README, Projektplan, aktuelle Entscheidungen, Arbeitsregeln und dieses Protokoll entworfen; Implementierungs- und Trainingsvorschläge als offen markiert | Anforderungen und Nutzervorgaben abgeglichen; noch keine Implementierung oder experimentellen Ergebnisse |
| Kritische Datensatzbewertung | „evaluiere kritisch ob das vorgeschlagene dataset für unsere aufgabe ok ist oder ob es ein besseres existiert“; Antwort: „Finger zählen: auch Daumen-hoch = 1 und andere Kombinationen zulassen“ | Primärquellen zu HaGRID und Alternativen recherchiert; öffentliche Dateilisten und Datenschemata abgefragt; ZIP-Verzeichnis und Annotationen für sechs HaGRID-Ordner per HTTP-Teilabruf geprüft; zwölf Bilder gesichtet; docs/datenbewertung.md erstellt und aktuelle Planungsdokumente an das Fingerzählen angepasst | Eigene Dateizählung und Metadatenprüfung durchgeführt; Sichtprobe nicht zufällig und auf zwölf Bilder begrenzt; keine umfassende Qualitätsprüfung, keine Modellgüte gemessen; Datensatzwahl war damals noch offen |

Der Datensatzvergleich in der obigen Zeile erfolgte noch für das allgemeine Fingerzählen. Diese Vorgabe wurde anschließend ausdrücklich durch feste HaGRID-Gesten ersetzt.

| Weiterer Schritt | Nutzereingabe / Anlass | KI-Unterstützung | Prüfung |
| --- | --- | --- | --- |
| Feste Gesten und Bilddokumentation | „dann können wir weiter mit hagrid machen und festen gästen die zu dem dataset passen“ sowie Auftrag, für jede festgelegte HaGRID-Geste ein Bild aufzunehmen | Ziel auf feste HaGRID-Gesten konkretisiert; aktuelle Pläne und Datensatzbewertung ersetzt; sieben Originalbilder aus dem gepinnten Ausschnitt ausgewählt und als docs/gesten.md eingebunden; Quellenmanifest, Bildnachweis und Original-Lizenztext ergänzt | Alle sieben Bilder visuell auf die gezeigte Pose geprüft; ZIP-CRC geprüft und SHA-256 erfasst; JPEG-Dateien unverändert übernommen. Modellgüte noch nicht gemessen |
| Implementierungsplan | „entwerfe einen plan für die implementierung“ | docs/implementierung.md mit Modellvorschlag, Datenaufbereitung, kontrolliertem Vergleich, Prüfungen, Kamerademo und Gesamtzeitbudget erstellt; Projektplan und Verweise aktualisiert | Hardware lokal als Apple M3 mit 16 GiB RAM ermittelt; aktuelle offizielle PyTorch-/TorchVision-/OpenCV-Dokumentation geprüft; technische Werte damals als Vorschläge markiert. Zu diesem Zeitpunkt keine Pakete installiert und keine Modell- oder Kameratests durchgeführt |
| Implementierung, Training und Kamera | „du darfst mit der implementierung anfangen und mich nach bedarf nach input fragen“; anschließend Kamerafreigabe und Nutzerfeedback zur Erkennung | Konfiguration, gesture-Module, neun automatisierte Tests, reproduzierbarer Datenindex und Wiederherstellung, Trainings-/Auswertungscode, Bild-/Kameramodus, Paketpins, Ergebnistabellen und Abbildungen erzeugt; Dokumentation auf tatsächlichen Stand gebracht | 3.500 Ausschnitte vorbereitet; Archiv-Prüfsumme und getrennte Personen/Quellen geprüft; 24 Trainingsausschnitte gesichtet; Kurzlauf und zweimal zehn Epochen auf MPS; identische Kopfinitialisierung/Manifest geprüft; Bildtest ausgewertet; Kamerafenster nach macOS-Freigabe vom Nutzer geprüft. Baseline: 81,33 % Test-Accuracy; Webcam: ungefähr 70 % als subjektive Schätzung, besonders three → peace |

Die Umsetzung wurde im Chat ausdrücklich freigegeben. Die Studierenden müssen Inhalte und Code fachlich nachvollziehen, selbst prüfen und für die Abgabe verantworten; das Protokoll ersetzt die offizielle KI-Erklärung nicht.

Zum Auftrag „wir wollen erstmal die gesamt accuraccy verbessern und dann finetunen“ ergänzte Codex einen optionalen Klassifikationskopf mit verborgener Schicht, die Wiederverwendung eingefrorener Merkmale, Checkpoint-Auswahl nach Accuracy sowie den Test für das Speichern und Laden beider Kopftypen. Codex führte den Vergleich auf MPS aus, wertete die gespeicherten Checkpoints auf denselben 525 Validierungsbildern aus und prüfte die Identität aller MobileNet-Tensoren. Die zehn automatisierten Tests bestanden. Der beste neue Kopf erreichte 83,24 % Validierungs-Accuracy gegenüber 76,95 % für die ursprüngliche Baseline. [Ergebnisbericht](ergebnisse.md#gesamt-accuracy-bei-eingefrorenem-mobilenet)

Nach dem Webcam-Feedback „5 or fist mostly correct detected, everything else though not“ dokumentierte Codex den zweiten Live-Eindruck, ergänzte einen Ausschnittvergleich und implementierte den Trainingslauf mit quadratischen Ausschnitten aus dem HaGRID-Quellbild. Codex führte den Lauf auf MPS aus, verglich drei Checkpoints auf 178 Bildern, prüfte die sieben Klassen auf der normalen Validierung und ergänzte einen Regressionstest für zweite Hände und Hintergründe. [Ausschnittvergleich](ergebnisse.md#einfluss-des-bildausschnitts)

Nach Nutzerfeedback zu positionsabhängigen Fehlern bei 1 und 2, wechselnden Ausgaben bei 3 und häufigen Verwechslungen von 4 mit 5 unter `camera-context-30` ergänzte Codex Training mit verschobenen Ausschnitten und einen Positionsvergleich. Codex führte den Lauf auf MPS durch, verglich den neuen Kopf auf vier Diagonalansichten von 204 Validierungsbildern, dokumentierte Gewinne und Rückgänge und erweiterte die Prüfung für zweite Hände in verschobenen Ausschnitten. [Positionsvergleich](ergebnisse.md#einfluss-der-handposition)

Auf Bitte des Nutzers schnitt Codex 20 Sekunden aus einer lokalen Bildschirmaufnahme des Kameratests und sichtete einzelne Bilder. Codex dokumentierte die vom Nutzer berichtete Verbesserung und die in der Aufnahme beobachteten Verwechslungen. Die Aufnahme und der Ausschnitt blieben lokal. [Ergebnisbericht](ergebnisse.md#einfluss-der-handposition)

Nach der Freigabe „continue with that“ erzeugte Codex einen Trainingszusatzindex mit 2.062 HaGRID-Beispielen, implementierte den Sampler mit festen Klassenquoten und führte einen kontrollierten Vergleich auf MPS aus. Codex reproduzierte den Zusatzindex bytegenau, prüfte die Splits und identische Modellinitialisierung und dokumentierte die Gesamtverbesserung sowie die Verschlechterung bei 3. [Vergleich mit mehr Trainingsdaten](ergebnisse.md#vergleich-mit-mehr-hagrid-trainingsdaten)

Nach dem Bericht des Nutzers, dass das Modell mit allen Zusatzdaten die 3 im Live-Versuch nicht erkannte, dokumentierte Codex die Beobachtung, sichtete je 16 ursprüngliche und zusätzliche Dreierbeispiele und führte einen kontrollierten Lauf ohne neue Dreierbeispiele durch. Codex verglich die dafür erhaltenen Checkpoints auf normalen und veränderten Validierungsausschnitten. [Gegenversuch](ergebnisse.md#zusatzdaten-ohne-neue-dreierbeispiele)

Auf die Frage nach beliebigen Fingerkombinationen erprobte Codex separat MediaPipe Hand Landmarker und geometrische Regeln auf einer kleinen Auswahl vorhandener HaGRID-Bilder. Die Beispielbilder dienten auch zum Einstellen der Regeln. Nach „continue“ erstellte Codex den Einzelbild- und Kameramodus, ergänzte die Prüfung eines Pinzettengriffs und implementierte den geführten Versuch für alle 32 Kombinationen. Codex prüfte Beispielszenen und den lokalen Kamerastart. Für die Wiederholung des geführten Versuchs ergänzte Codex nach Nutzerfeedback einen Countdown und blendete die Vorhersagen während der Aufnahme aus. [Implementierung](implementierung.md#finger-zählen-mit-mediapipe)

Am 02.12.2026 untersuchte Codex einen vom Nutzer gemeldeten langsamen Kamerastart. Codex identifizierte ausgelagerte Dateien im synchronisierten Desktopverzeichnis, richtete eine lokale Python-Umgebung ein und ergänzte einen konfigurierbaren Modellspeicher. Codex prüfte die Bilderkennung und den Abruf eines Webcam-Bildes mit der neuen Umgebung. [Einrichtung](../README.md#finger-zählen-mit-mediapipe)

## Fortführung

Bei weiteren Arbeiten tatsächliche Prompts bzw. eindeutig zuordenbare Gesprächsschritte, erzeugte oder geänderte Dateien, wesentliche Übernahmen und durchgeführte Prüfungen ergänzen.
Für Modelltraining und Ergebnisanalyse später insbesondere festhalten, welche Skripte und Auswertungen KI-unterstützt entstanden sind.
Eine genaue Modellkennung ergänzen, falls sie zuverlässig verfügbar ist.
