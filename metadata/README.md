# Datenmetadaten

manifest.csv ist der eingefrorene Index der 3.500 tatsächlich verwendeten Ausschnitte. Er enthält keine Bilddaten. data/crops wird lokal aus dem gepinnten ZIP rekonstruiert.

crop_box enthält [links, oben, rechts, unten] in Pixeln des auf 384p heruntergerechneten Quellbilds, einschließlich des festgelegten Rands. source_sha256 prüft die ursprüngliche JPEG-Datei. user_id ist die vom Datensatz bereitgestellte anonyme Personenkennung.

no_gesture hat die Untertypen other_hand und background. Das ursprüngliche Quelllabel bleibt separat erhalten. Alle Ausschnitte einer Person bzw. eines Quellbilds gehören demselben Split an.

Das Manifest wird bei normalem Aufruf von python -m gesture.prepare nicht neu ausgewählt. Fehlende oder beschädigte lokale PNGs werden aus Originalbild und crop_box wiederhergestellt. Eine absichtliche Neuauswahl über --overwrite erfordert neue dokumentierte Trainingsversuche.

[dataset_summary.json](dataset_summary.json) hält Quellrevision, Prüfsummen, Einstellungen, Filterzahlen und Anzahlen je Klasse/Person/Split fest. Bildquelle und Lizenz: [HaGRID-Nachweis](../docs/assets/hagrid/NOTICE.md).

[training_expansion.csv](training_expansion.csv) enthält 2.062 zusätzliche Trainingsausschnitte. Sie stammen aus demselben Archiv und ergänzen den eingefrorenen Index. [training_expansion.json](training_expansion.json) enthält die Prüfsummen und Anzahlen. `python -m gesture.expand` erstellt den Zusatzindex erneut. Das Kontexttraining liest die Bilder direkt aus dem ZIP.

## Externe Videobeispiele (WLASL)

[wlasl_video_candidates.csv](wlasl_video_candidates.csv) enthält 18 visuell ausgewählte RGB-Videos aus [WLASL](https://huggingface.co/datasets/Voxel51/WLASL), Revision `3cf8daaac08088798f539d62fa511028bf5e6fd0`. Die unveränderten MP4-Dateien wurden unter `data/external_videos/wlasl-subset/` abgelegt. Das Manifest enthält für jedes Video das ursprüngliche Label, die anonyme WLASL-Personenkennung, das Ziel im Projekt, die Download-URL und SHA-256. `pose_start_frame` und `pose_end_frame` sind nullbasierte, inklusive Grenzen für die visuell kontrollierte Pose. `representative_frame` bezeichnet ein Bild in der Mitte des ausgewählten Zeitabschnitts. Die Originalvideos enthalten auch Übergänge.

Die Auswahl umfasst 3 × Faust, 2 × 1, 3 × 2, 3 × 3, 3 × 4 und 4 × 5 von acht WLASL-Personenkennungen. Die Innenseite der Hand ist in den ausgewählten Zeitabschnitten sichtbar. Die ASL-Buchstaben S, V, W und B liefern die entsprechenden Fingerstellungen für 0, 2, 3 und 4. Bei B liegen die vier ausgestreckten Finger eng zusammen und der Daumen ist gebeugt. Für die offene Hand wurden auch entsprechende Abschnitte aus anderen Gebärden gewählt. Ein scheinbares Video der 1 bestand im geprüften Bereich aus identischen Bildern und wurde ausgeschlossen. Alle 18 ausgewählten Abschnitte ließen sich dekodieren und enthielten unterschiedliche aufeinanderfolgende Bilder.

Die Bildausschnitte und die kurzen, verschieden langen Zeitintervalle entsprechen nur teilweise unserem Webcam-Protokoll. WLASL eignet sich hier als ergänzender explorativer Videotest. Eine gemeinsame quantitative Auswertung ist noch offen. Nutzungsbedingungen und Zitierangaben stehen in der [Datensatzbeschreibung](https://huggingface.co/datasets/Voxel51/WLASL) und im [Originalprojekt](https://github.com/dxli94/WLASL). Die Videodateien werden nicht veröffentlicht.
