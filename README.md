# LiveTV+ by Brummy

Mit installiertem und aktiviertem `plugin.video.liveTv` bietet die Senderauswahl
passende Streams aus **Vavoo** und **Geil.to** an. LiveTV+ liest beide Kataloge
ueber die Bibliothek des Add-ons, ohne dessen Oberflaeche zu oeffnen. Die
Senderliste wird im LiveTV+-Profil zwischengespeichert; Stream-Adressen werden
erst zur Wiedergabe aufgeloest.

Fest eingetragene Senderordner werden weiterhin ueber Kodi gelesen.

Mit installiertem und aktiviertem Free TV (`plugin.video.free.tv`) stehen
passende Live-Sender im selben Dialog als **Free TV** zur Auswahl. Free TV
loest den Stream auf; LiveTV+ bleibt fuer den Senderwechsel im Vordergrund.
Standardtasten: Bild auf/ab zum Umschalten, Zurueck zur Senderliste.

Unter **Live TV+ > Zusaetzliche M3U-Listen verwalten** koennen mehrere
Playlists als Datei oder HTTP(S)-URL hinzugefuegt werden. Passende Eintraege
erscheinen im gleichen Senderdialog als **M3U: Listenname**. Die Zuordnung
nutzt zuerst `tvg-id`, sonst den Sendernamen. Diese Liste ersetzt weder
Hauptstreams noch manuelle Alternativen oder die eingebauten Quellen und
legt keine neuen EPG-Sender an. Die Listen lassen sich im selben Menue
einzeln neu einlesen oder entfernen. HTTP(S)-Listen werden beim Kodi-Start
und danach alle fuenf Minuten im Hintergrund geprueft, auch ohne geoeffnete
Senderliste. Wenn der Anbieter HTTP-Cache-Header unterstuetzt, wird eine
unveraenderte Liste nicht erneut uebertragen. Bei einem Fehler bleibt die
letzte gueltige Kopie nutzbar. Dateilisten werden manuell neu eingelesen.
Pro Liste gilt eine Grenze von 16 MiB; die Anzahl der Listen ist nicht fest
begrenzt.