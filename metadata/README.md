# Datenmetadaten

manifest.csv ist der eingefrorene Index der 3.500 tatsächlich verwendeten Ausschnitte. Er enthält keine Bilddaten. data/crops wird lokal aus dem gepinnten ZIP rekonstruiert.

crop_box enthält [links, oben, rechts, unten] in Pixeln des auf 384p heruntergerechneten Quellbilds, einschließlich des festgelegten Rands. source_sha256 prüft die ursprüngliche JPEG-Datei. user_id ist die vom Datensatz bereitgestellte anonyme Personenkennung.

no_gesture hat die Untertypen other_hand und background. Das ursprüngliche Quelllabel bleibt separat erhalten. Alle Ausschnitte einer Person bzw. eines Quellbilds gehören demselben Split an.

Das Manifest wird bei normalem Aufruf von python -m gesture.prepare nicht neu ausgewählt. Fehlende oder beschädigte lokale PNGs werden aus Originalbild und crop_box wiederhergestellt. Eine absichtliche Neuauswahl über --overwrite erfordert neue dokumentierte Trainingsversuche.

[dataset_summary.json](dataset_summary.json) hält Quellrevision, Prüfsummen, Einstellungen, Filterzahlen und Anzahlen je Klasse/Person/Split fest. Bildquelle und Lizenz: [HaGRID-Nachweis](../docs/assets/hagrid/NOTICE.md).

[training_expansion.csv](training_expansion.csv) enthält 2.062 zusätzliche Trainingsausschnitte. Sie stammen aus demselben Archiv und ergänzen den eingefrorenen Index. [training_expansion.json](training_expansion.json) enthält die Prüfsummen und Anzahlen. `python -m gesture.expand` erstellt den Zusatzindex erneut. Das Kontexttraining liest die Bilder direkt aus dem ZIP.

## Externe Videobeispiele (WLASL)

[wlasl_video_candidates.csv](wlasl_video_candidates.csv) enthält 18 visuell ausgewählte RGB-Videos aus [WLASL](https://huggingface.co/datasets/Voxel51/WLASL), Revision `3cf8daaac08088798f539d62fa511028bf5e6fd0`. Die unveränderten MP4-Dateien wurden unter `data/external_videos/wlasl-subset/` abgelegt. Das Manifest enthält für jedes Video das ursprüngliche Label, die anonyme WLASL-Personenkennung, das Ziel im Projekt, die Download-URL und SHA-256. `pose_start_frame` und `pose_end_frame` sind nullbasierte, inklusive Grenzen für die visuell kontrollierte Pose. `representative_frame` bezeichnet ein Bild in der Mitte des ausgewählten Zeitabschnitts. Die Originalvideos enthalten auch Übergänge.

Die Auswahl umfasst 3 × Faust, 2 × 1, 3 × 2, 3 × 3, 3 × 4 und 4 × 5 von acht WLASL-Personenkennungen. Die Innenseite der Hand ist in den ausgewählten Zeitabschnitten sichtbar. Die ASL-Buchstaben S, V und W liefern die entsprechenden Fingerstellungen für 0, 2 und 3. Bei B liegen die vier ausgestreckten Finger eng zusammen und der Daumen ist gebeugt. In einer Sichtprobe von 42 zufällig ausgewählten HaGRID-Trainingsausschnitten der 4 (Seed 42) waren die Finger dagegen überwiegend gespreizt. Die drei B-Videos sind deshalb über `review_status=robustness_variant` für einen ergänzenden Test markiert. Die anderen 15 Videos tragen `standard_pose`. Für die offene Hand wurden auch entsprechende Abschnitte aus anderen Gebärden gewählt. Ein scheinbares Video der 1 bestand im geprüften Bereich aus identischen Bildern und wurde ausgeschlossen. Alle 18 ausgewählten Abschnitte ließen sich dekodieren und enthielten unterschiedliche aufeinanderfolgende Bilder.

Die Bildausschnitte und die kurzen, verschieden langen Zeitintervalle entsprechen nur teilweise unserem Webcam-Protokoll. WLASL eignet sich hier als ergänzender explorativer Videotest. Eine gemeinsame quantitative Auswertung ist noch offen. Nutzungsbedingungen und Zitierangaben stehen in der [Datensatzbeschreibung](https://huggingface.co/datasets/Voxel51/WLASL) und im [Originalprojekt](https://github.com/dxli94/WLASL). Die Videodateien werden nicht veröffentlicht.

## Ergänzung für die Standardpose 4 (ASL Citizen)

Aus [ASL Citizen](https://www.microsoft.com/en-us/research/project/asl-citizen/) wurden gezielt 32 Videoaufnahmen mit dem Quelllabel `FOUR` heruntergeladen und visuell geprüft. Zwei zeigen im markierten Zeitabschnitt vier gespreizte Finger, den gebeugten Daumen und die Handfläche zur Kamera. Die beiden unveränderten RGB-Videos (640 × 480 Pixel) und die private CSV mit Videoquelle, Prüfsummen und Zeitintervallen sind lokal unter `~/.local/share/hand-gesture-recognition/external-videos/asl-citizen-four/` abgelegt. Es gelten die [Lizenzbedingungen für nicht-kommerzielle Forschung](https://www.microsoft.com/en-us/research/project/asl-citizen/dataset-license/). Die Videodateien und privaten Quelldaten verbleiben außerhalb des Repositorys. Die verworfenen Kandidaten wurden lokal entfernt.

Für einen ergänzenden Vergleich liegen damit 17 passende Aufnahmen (15 WLASL und 2 ASL Citizen) und drei weitere Varianten der 4 vor. Die Modellleistung wurde noch nicht gemessen.
