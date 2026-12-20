# LiveTV+ by Brummi

Eine Betriebsanleitung aller Funktionen steht in [BEDIENUNG.md](BEDIENUNG.md).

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
Playlists als Datei oder HTTP(S)-URL hinzugefuegt werden. Eintraege, die zu
einem vorhandenen Sender passen (zuerst `tvg-id`, sonst Sendername),
erscheinen im gleichen Senderdialog als **M3U: Listenname** - sie ersetzen
weder Hauptstreams noch manuelle Alternativen oder die eingebauten Quellen.
Alle anderen Eintraege werden als eigene Sender (mit `tvg-logo`) in die
Senderliste einsortiert und bleiben auch ohne EPG-Daten sichtbar; liefert
eine eigene XMLTV-Quelle Programm fuer sie (gleiche ID oder gleicher Name),
wird es zugeordnet. Die Listen lassen sich im selben Menue einzeln neu
einlesen oder entfernen; geaenderte Sender werden beim naechsten Start der
Senderliste uebernommen. HTTP(S)-Listen werden beim Kodi-Start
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

**Eigene XMLTV-Quellen:** Unter *Quelle* (XMLTV) und *Lab3* koennen bis zu
drei eigene Dateien oder URLs eingetragen werden. Sie kommen komplett zur
Grundeinstellung (Vavoo-/Free-TV-Sender, Free-EPG, Joyn-EPG) hinzu, ohne sie
zu veraendern: Neue Sender werden mit allen Sendungen uebernommen und nach der
eingestellten Sortierung einsortiert. Ein Sender, den es schon gibt (gleiche
ID oder gleicher Name, z. B. "Das Erste HD" = "Das Erste"), behaelt Stream,
Logo und Platz der Grundeinstellung; seine Sendungen aus der eigenen XML
fuellen nur Zeiten, fuer die noch kein Programm vorliegt. Werden Sender ohne
EPG-Daten angezeigt, steht in deren Zeile der Sendername.
<img width="1006" height="968" alt="info" src="https://github.com/user-attachments/assets/dd236ae7-2c04-426e-9995-4ee3e8091f07" />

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
