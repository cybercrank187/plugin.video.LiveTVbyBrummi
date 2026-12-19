# LiveTV+ by Brummi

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
## EPG, Logos und Senderliste

**Joyn-EPG:** LiveTV+ laedt die Programmdaten der Joyn-Live-Sender direkt von
der Joyn-API (anonym, ohne Konto) fuer die Region des Free-EPG und legt sie als
`epg_joyn_<Region>.xml` im Profil ab (Erneuerung im EPG-Intervall, hoechstens alle 24 h, zusammen mit dem Free-EPG; Joyn liefert
rund einen Tag voraus). Free-TV-Sender (die Joyn-Sender) und Vavoo-Sender, die
im Free-EPG fehlen, bekommen so Programmdaten; bei Sendern, die in beiden
Quellen vorkommen, hat das Free-EPG Vorrang. Abschaltbar unter
*Live TV+ > Joyn-EPG zusaetzlich nutzen*.

**Eigene XMLTV-Quellen:** Unter *XMLTV* koennen bis zu drei eigene Dateien
oder URLs eingetragen werden. Sie aendern nichts an der Grundeinstellung
(Vavoo-/Free-TV-Sender, Free-EPG, Joyn-EPG, Reihenfolge): Die Grundeinstellung
wird zuerst importiert, danach kommen aus der eigenen XML nur Sender hinzu,
deren ID dort noch nicht vorhanden ist (inklusive ihrer Sendungen). Werden
Sender ohne EPG-Daten angezeigt, steht in deren Zeile der Sendername.

**Online-Logos:** Fehlende Senderlogos werden aus
[tv-logo/tv-logos](https://github.com/tv-logo/tv-logos) und
[iptv-org](https://github.com/iptv-org/api) ergaenzt. Der Namensindex wird im
Profil (`online_logos.json`) gespeichert und woechentlich erneuert; die
Bilder selbst laedt Kodi bei Bedarf. Abschaltbar unter *Live TV+ > Fehlende
Senderlogos online laden*.

**Senderliste:** Sender ohne EPG-Daten werden standardmaessig ausgeblendet
(*Live TV+ > Sender ohne EPG-Daten ausblenden*). Die Sortierung folgt der
deutschen Senderreihenfolge (Das Erste, ZDF, RTL, Sat.1, ProSieben, VOX,
Kabel Eins, RTL Zwei, ORF, Dritte, ..., danach alle Sky-Sender, danach der
Rest alphabetisch). Eigene Sender koennen Komma-getrennt an den Anfang
gestellt werden; alternativ ist alphabetische Sortierung oder die
Reihenfolge der Quelle waehlbar. In der unteren Leiste blaettern **auf** und
**ab** seitenweise durch die Senderliste.
