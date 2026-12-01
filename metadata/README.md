# Datenmetadaten

manifest.csv ist der eingefrorene Index der 3.500 tatsächlich verwendeten Ausschnitte. Er enthält keine Bilddaten. data/crops wird lokal aus dem gepinnten ZIP rekonstruiert.

crop_box enthält [links, oben, rechts, unten] in Pixeln des auf 384p heruntergerechneten Quellbilds, einschließlich des festgelegten Rands. source_sha256 prüft die ursprüngliche JPEG-Datei. user_id ist die vom Datensatz bereitgestellte anonyme Personenkennung.

no_gesture hat die Untertypen other_hand und background. Das ursprüngliche Quelllabel bleibt separat erhalten. Alle Ausschnitte einer Person bzw. eines Quellbilds gehören demselben Split an.

Das Manifest wird bei normalem Aufruf von python -m gesture.prepare nicht neu ausgewählt. Fehlende oder beschädigte lokale PNGs werden aus Originalbild und crop_box wiederhergestellt. Eine absichtliche Neuauswahl über --overwrite erfordert neue dokumentierte Trainingsversuche.

[dataset_summary.json](dataset_summary.json) hält Quellrevision, Prüfsummen, Einstellungen, Filterzahlen und Anzahlen je Klasse/Person/Split fest. Bildquelle und Lizenz: [HaGRID-Nachweis](../docs/assets/hagrid/NOTICE.md).

[training_expansion.csv](training_expansion.csv) enthält 2.062 zusätzliche Trainingsausschnitte. Sie stammen aus demselben Archiv und ergänzen den eingefrorenen Index. [training_expansion.json](training_expansion.json) enthält die Prüfsummen und Anzahlen. `python -m gesture.expand` erstellt den Zusatzindex erneut. Das Kontexttraining liest die Bilder direkt aus dem ZIP.
