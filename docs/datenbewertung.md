# Kritische Datensatzbewertung

Stand: 01.12.2026. Recherche und begrenzte eigene Datenprüfung, keine Modellversuche.
Dies ist eine technische Empfehlung; die endgültige Datensatzwahl ist noch offen.

## Urteil für unsere präzisierte Aufgabe

**HaGRID ist als Rohmaterial brauchbar, aber kein fertiger Datensatz für unser Fingerzählen.**
Der Nutzer möchte unterschiedliche Fingerkombinationen derselben Zahl zuordnen, beispielsweise Daumen-hoch und Zeigefinger jeweils zu 1.
Die frühere Empfehlung fester Zielgesten war dafür zu eng. Zählbare andere Gesten dürfen nicht zu no_gesture werden.

Unter den geprüften öffentlichen Angeboten wurde kein nachweislich vollständiger Ersatz gefunden, der beliebige Fingerkombinationen von 0 bis 5, Bilder ohne Hand, passende RGB-Aufnahmen und überprüfbare Personensplits gleichzeitig direkt liefert.
Der beste geprüfte Kompromiss ist eine kleine, neu zugeordnete HaGRID-Teilmenge plus gezielte eigene Aufnahmen fehlender Kombinationen und aller Kameraklassen.
Eine umfassende Erkennung beliebiger Kombinationen lässt sich im Budget von 8 Stunden nicht vorab zusichern.

## Die entscheidenden Lücken von HaGRID

1. **Gestenlabel statt Fingerzahl.** one allein deckt die Klasse 1 nicht ab. Auch etwa like/dislike müssen nach der sichtbaren Fingerzahl zugeordnet werden. Andere Zwei- und Dreifingerposen brauchen ebenfalls passende Zahlenlabels. Das vorhandene Label sagt nichts über eine vollständige Abdeckung aller Kombinationen aus. [Autorenrepository](https://github.com/hukenovs/hagrid)
2. **Andere Definition von no_gesture.** HaGRID verwendet diese Annotation für Hände außerhalb seiner Zielgesten. Manche davon können für unsere Aufgabe klar zählbar sein. Sie müssen neu bewertet werden; Bilder ohne Hand sind zusätzlich nötig. [HaGRID-Paper](https://openaccess.thecvf.com/content/WACV2024/papers/Kapitanov_HaGRID_--_HAnd_Gesture_Recognition_Image_Dataset_WACV_2024_paper.pdf)
3. **Aufnahmeunterschiede.** In der eigenen Sichtprobe sind häufig große Bildbereiche um die Person und teils kleine Hände zu sehen. Für eine nahe Webcam-Hand sollten Handboxen mit etwas Kontext verwendet und kleine/unklare Hände gefiltert werden. Der Kamerabildbereich muss zu diesen Ausschnitten passen. Das ist unsere Folgerung aus der Sichtprobe, keine gemessene Modellleistung.
4. **Datenaufwand.** Die aktuelle Vollversion ist etwa 1,5 TB groß; selbst die offiziell verlinkte 512px-Version ist mit 119,4 GB für unser Zeitbudget unpraktisch. [Offizielle Downloads](https://github.com/hukenovs/hagrid#downloads)

Bildrotation, Spiegelung und Farbänderungen erzeugen keine neuen Fingerkombinationen. Diese Lücke benötigt echte Beispiele oder einen Ansatz, der die Fingerstellung einzeln modelliert.

## Konkreter kleiner Kandidat und eigene Prüfung

Geprüft wurde [cj-mills/hagrid-sample-30k-384p](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p) bei Revision `40b00da827c57b98efb5bc73f5abf49307c713d4`.
Das ZIP-Archiv ist 1.009.688.861 Byte groß und enthält 31.833 Bilddateien.
Es enthält die ursprünglichen JSON-Annotationen; die automatische Hugging-Face-Ansicht zeigt hingegen nur Bild und Ordnerlabel. Für Handboxen und user_id muss das Archiv ausgewertet werden. [Dateien bei geprüfter Revision](https://huggingface.co/datasets/cj-mills/hagrid-sample-30k-384p/tree/40b00da827c57b98efb5bc73f5abf49307c713d4), [öffentliches Datenschema](https://datasets-server.huggingface.co/info?dataset=cj-mills%2Fhagrid-sample-30k-384p).

Eigene Prüfung: ZIP-Verzeichnis per HTTP-Teilabruf gelesen; vorhandene Bildnamen mit den Annotationen von sechs Ordnern abgeglichen. Die Annotationen umfassen auch Bilder außerhalb des Ausschnitts, deshalb wurden ausschließlich vorhandene Bilddateien gezählt.

| Ordner | Vorhandene Bilder | Mit Annotation | Verschiedene user_id im Ordner | no_gesture-Handboxen |
| --- | ---: | ---: | ---: | ---: |
| fist | 1.735 | 1.735 | 1.250 | 371 |
| one | 1.778 | 1.778 | 1.174 | 466 |
| peace | 1.769 | 1.769 | 1.284 | 366 |
| three | 1.751 | 1.751 | 1.145 | 445 |
| four | 1.805 | 1.805 | 1.159 | 419 |
| palm | 1.770 | 1.770 | 1.216 | 399 |
| **Summe** | **10.608** | **10.608** | **Nicht addieren: Personen können mehrfach vorkommen** | **2.466** |

Für alle 10.608 abgeglichenen Bilder war eine user_id vorhanden. Das ermöglicht eine Trennung nach Personen.
Bei einem Bild im fist-Ordner fehlt das fist-Label in der Annotation. Deshalb Ordnerlabels nicht ungeprüft als Wahrheit verwenden.
Die 2.466 no_gesture-Boxen sind andere Hände in Bildern; sie sind weder 2.466 Hintergrundbilder noch automatisch gültige Beispiele unserer Klasse no_gesture.

Zusätzlich wurden die ersten zwei Dateien jedes der sechs Ordner visuell geprüft, insgesamt zwölf Bilder. Das ist eine nicht zufällige Sichtprobe und keine vollständige Qualitäts-, Duplikat- oder Kombinationenprüfung.
Die weiteren zwölf Ordner wurden im Archiv gezählt, aber noch nicht bildweise oder anhand ihrer Annotationen geprüft.
Das Archiv enthält beispielsweise zusätzlich like, dislike, call, rock und weitere Gestenvarianten, die bei einer Zuordnung zu Fingerzahlen berücksichtigt werden sollten.

## Vergleich der näheren Alternativen

| Angebot | Vorteil | Entscheidender Nachteil für uns | Bewertung |
| --- | --- | --- | --- |
| [Fingers / Koryakin](https://www.kaggle.com/datasets/koryakinp/fingers) | Direkte Labels 0–5, 21.600 Bilder mit 128 × 128 Pixeln | Graustufen, spezielle Beleuchtung/Pose; keine belegte vollständige Kombinationenabdeckung oder passende no-hand-Klasse | Einfacher Übungsdatensatz, keine bessere Basis für die gewünschte Webcam-Anwendung. Die FINNger-Autoren berichten ausdrücklich über die geringe Nähe zu realen Aufnahmen. [Primärstudie](https://arxiv.org/html/2105.12281#S3) |
| [Human–Robot Finger-Counting](https://github.com/EPSRC-NUMBERS/Human-Robot_Finger-Counting_Dataset) | Fingerzahlen als Lernziel, menschliche RGB-Aufnahmen und einige alternative Konfigurationen | Der menschliche Teil umfasst 2.346 Aufnahmen in zwei Personensätzen; nur 1–5, kontrollierter Hintergrund; 0 und no_gesture fehlen | Inhaltlich näher am Zählen, aber durch geringe Personenvielfalt und fehlende Klassen kein besserer vollständiger Ersatz. [Autorenpaper, Abschnitt 2.1](https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2021.619504/full) |
| [NUS Hand Posture II](https://www.ece.nus.edu.sg/stfpage/elepv/NUS-HandSet/) | RGB, 40 Personen, auch 2.000 Hintergrundbilder | Zehn andere Poseklassen, überwiegend 160 × 120; vollständige Abdeckung unserer Fingerkombinationen nicht belegt | Als mögliche Hintergrundquelle interessant; als neue Hauptquelle ist kein Vorteil nachgewiesen |
| [OUHANDS](https://oulurepo.oulu.fi/handle/10024/25310) | RGB trotz RGB-D-Aufnahme, Handboxen und Non-Hand-Bilder | Zehn Poseklassen und 23 Personen; vollständige Abdeckung beliebiger Fingerkombinationen nicht belegt; aktuellen Datenzugriff nicht verifiziert | Nicht allein wegen der RGB-D-Kamera ungeeignet, aber kein belegter besserer Ersatz. [Autorenpaper](https://oulurepo.oulu.fi/bitstream/handle/10024/25310/nbnfi-fe2019091628291.pdf?sequence=1) |
| [UPM Multi-Modal Hand Gesture](https://www.gti.ssr.upm.es/data/multimodalhandgesture_dataset.html) | Viele passende Finger- und Handposen | Infrarotbilder und Leap-Motion-Skelettdaten statt normaler RGB-Kamerabilder | Für direktes Training auf Mac-Kamerabildern unpassende Bildmodalität |

Weitere HaGRID-Aufbereitungen ändern die semantische Lücke nicht:

- [cj-mills/hagrid-classification-512p-no-gesture-150k](https://huggingface.co/datasets/cj-mills/hagrid-classification-512p-no-gesture-150k) ist mit rund 3,81 GB handlicher als die Vollversion und bereits für Klassifikation aufbereitet. Das [veröffentlichte Schema](https://datasets-server.huggingface.co/info?dataset=cj-mills%2Fhagrid-classification-512p-no-gesture-150k) enthält jedoch nur image und label. Personenkennungen müssten für eine belastbare Trennung separat rekonstruiert werden. Daher ist es für unsere geplante Auswertung weniger bequem als das geprüfte 30k-Archiv.
- Bei [ntsrigaud/hagrid-subset](https://huggingface.co/datasets/ntsrigaud/hagrid-subset) nennt die Karte 19.200 Bilder, die aktuelle Anzeige dagegen 154.758 Zeilen und 213 GB. Außerdem behauptet die Karte eine vom Original geerbte MIT-Lizenz, während das Autorenrepository eine Variante von CC BY-SA 4.0 nennt. Diese Widersprüche sind vor Verwendung zu klären. Der Name „subset“ belegt weder geringe Downloadgröße noch gute Aufbereitung. Es erfolgte keine vollständige Prüfung dieses Angebots.

## Empfehlung im Budget von 8 Stunden

1. Das geprüfte 30k-Archiv als Kandidaten beibehalten, mit kleiner Auswahl je Fingerzahl beginnen und geeignete Gestenvarianten mitzählen.
2. Zuerst eine sichtgeprüfte Zuordnung von HaGRID-Gesten zu Fingerzahlen erstellen. Die ursprünglichen no_gesture-Hände nur nach neuer Prüfung übernehmen.
3. Fehlende Fingerkombinationen und Bilder ohne Hand durch kleine eigene Aufnahmeserien ergänzen. Auch positive Zahlenklassen mit derselben Kamera aufnehmen, damit das Modell nicht die Datenquelle statt der Fingerzahl lernt.
4. Nach Person und Aufnahmeserie trennen, dann Ausschnitte erzeugen. Falls Varianten desselben Ursprungsbilds entstehen, müssen sie im selben Split bleiben.
5. Mehrere Fingerkombinationen ausdrücklich testen. Aussagen im Paper auf die tatsächlich geprüften Kombinationen, Personen und Ansichten begrenzen.

Eigene Aufnahmen allein wären für unsere Kamerabedingungen passend, liefern mit nur wenigen verfügbaren Personen aber keinen überzeugenden Nachweis der Übertragbarkeit auf unbekannte Personen. Die Kombination mit öffentlichen Daten ist deshalb der bevorzugte Vorschlag.
Falls die Prüfung fehlender Kombinationen den Datenaufbereitungsrahmen sprengt, muss der Modellansatz oder die Reichweite der Ergebnisbehauptungen angepasst werden. Eine stillschweigende Rückkehr zu nur einer Pose pro Zahl würde der bestätigten Aufgabe widersprechen.

Die offene Grenze von no_gesture muss vor der Datenerstellung präzisiert werden: Keine Hand ist nicht dasselbe wie eine Hand mit 0 ausgestreckten Fingern. Verdeckte oder halb gebeugte Finger erfordern eine konsistente Annotationsregel.

Diese Empfehlung wurde anhand von Quellen, Metadaten und der begrenzten Sichtprobe abgeleitet. Es wurde kein Fingerzähler trainiert; die praktische Erkennungsqualität ist offen.
