# LiveTV+ by Brummi - Betriebsanleitung

Diese Anleitung beschreibt alle Funktionen des Addons (Version 0.21.x).
Addon-ID: `script.tvguide.fullscreen`. Alle Einstellungen findest du unter
**Kodi > Add-ons > LiveTV+ by Brummi > Konfigurieren**; die Addon-Einstellungen
sind auch aus dem Hauptmenue des Guides erreichbar.

Inhalt

1. [Schnellstart](#1-schnellstart)
2. [Oberflaeche und Bedienung](#2-oberflaeche-und-bedienung)
3. [Sender und Streams](#3-sender-und-streams)
4. [EPG (Programmdaten)](#4-epg-programmdaten)
5. [Eigene Quellen: XMLTV und M3U](#5-eigene-quellen-xmltv-und-m3u)
6. [Logos](#6-logos)
7. [Kategorien und Senderliste](#7-kategorien-und-senderliste)
8. [Suche, Listen und Erinnerungen](#8-suche-listen-und-erinnerungen)
9. [Wiedergabe](#9-wiedergabe)
10. [VOD (Filme und Serien)](#10-vod-filme-und-serien)
11. [Design und Darstellung](#11-design-und-darstellung)
12. [Hintergrunddienst und Autostart](#12-hintergrunddienst-und-autostart)
13. [Alle Einstellungen im Ueberblick](#13-alle-einstellungen-im-ueberblick)
14. [Dateien im Profil](#14-dateien-im-profil)
15. [Problembehebung](#15-problembehebung)

---

## 1. Schnellstart

1. Addon installieren (ZIP `LiveTV+by_Brummi-<version>.zip`) und starten.
2. Beim ersten Start werden automatisch geladen:
   - das **Free-EPG** (epgshare01, Region Deutschland),
   - das **Joyn-EPG** fuer die Free-TV-Sender,
   - die Senderliste der installierten **Vavoo-Addons** (falls vorhanden),
   - bei installiertem `plugin.video.liveTv` die Kataloge **Vavoo** und **Geil.to**,
   - bei installiertem `plugin.video.free.tv` die **Free-TV**-Sender.
3. Der Import laeuft mit Fortschrittsanzeige; danach erscheint der Guide.
4. Sender anwaehlen und **OK** druecken - der Stream startet. Gibt es mehrere
   Quellen fuer den Sender, erscheint eine Auswahl.

Ohne Vavoo-/Free-TV-Addon zeigt der Guide nur Programmdaten; Streams kannst du
dann ueber **Stream Setup** (Kontextmenue) oder eigene M3U-Listen hinterlegen.

---

## 2. Oberflaeche und Bedienung

### 2.1 Fenster

| Fenster | Beschreibung |
|---|---|
| **EPG** | Hauptansicht: Sender untereinander, Zeit nach rechts, oben Kategorienleiste, unten Aktionsleiste. |
| **TV-Modus** | Vollbild-Wiedergabe mit LiveTV+ im Hintergrund (Senderwechsel per Tasten). |
| **OSD** | Einblendung ueber dem laufenden Stream: aktueller Sender, Sendung, Fortschritt, naechste Sendung. |
| **Quick-EPG** | Kompaktes EPG als Einblendung waehrend der Wiedergabe. |
| **Letzter Sender** | Einblendung zum schnellen Zurueckwechseln. |
| **Listen** | Senderprogramm, Jetzt, Danach, Suche, Erinnerungen, Autoplays. |

### 2.2 Tasten im EPG

| Aktion | Taste(n) |
|---|---|
| Bewegen | Pfeiltasten |
| Seite hoch/runter (10 Sender) | Bild auf / Bild ab |
| Naechster / vorheriger Tag | Skip vor / zurueck (`.` / `,`) |
| Zur aktuellen Zeit springen | Pos1 (First Page) |
| Zum ersten Sender | Ende (Last Page) |
| Sender abspielen | OK / Enter |
| Stream waehlen (Quellenauswahl) | Play |
| Kontextmenue (Hauptmenue) | C / Menue-Taste |
| Kategorien-Menue (bei Fokus auf Kategorienleiste) | M |
| Senderprogramm des markierten Senders | 1 |
| Jetzt laeuft | 2 |
| Danach | 3 |
| Suche | 4 |
| Erinnerungen | 5 |
| Autoplays | 6 |
| AutoPlayWith/Aufnahmen | 7 |
| Externen Player starten / stoppen | 8 / 9 |
| Erweiterte Info (script.extendedinfo) | I / Info |
| Terminplaner (Erinnern/AutoPlay/Aufnahme) | Lesezeichen-Taste |
| Programmbild loeschen (TVDb/IMDb-Treffer verwerfen) | Entf |
| Zur Kategorienleiste | Show OSD |
| Suche nach Titel / Beschreibung / Kategorie / Sender | Blau / Gruen / Rot / Gelb |
| Beenden | Esc / Zurueck (bei laufender Wiedergabe: zurueck zum TV-Modus) |

Die Tastenbelegung laesst sich unter **Lab1 > Action Editor** aendern (gespeichert
in `commands.json`). Eine Uebersicht zeigt **Help > Command Keys**.

### 2.3 Tasten im TV-Modus (Vollbild)

| Aktion | Taste(n) |
|---|---|
| Zurueck zum EPG | Zurueck / Esc |
| OSD anzeigen | Info / I / OK |
| Letzter Sender | Links |
| "Jetzt laeuft"-Liste | Oben |
| Quick-EPG | Unten |
| Kodi-Vollbild-OSD | Rechts |
| Naechster / vorheriger Sender | Bild auf / Bild ab |
| Letzter Sender (umschalten) | 0 |
| Kontextmenue | C |
| Senderprogramm | 1 |

Mit **Sendernummern** (Playback > Channel Shortcuts) kannst du Sender direkt per
Zifferntasten anwaehlen.

### 2.4 Tasten im OSD / Quick-EPG

| Aktion | Taste(n) |
|---|---|
| Schliessen | Info / Zurueck / Esc |
| Sender hoch/runter | Oben / Unten |
| Sendung vor/zurueck | Links / Rechts |
| Sender wechseln | OK |
| Naechster / vorheriger Sender sofort | Bild auf / Bild ab |

### 2.5 Maus / Touch

Bei Mausbewegung erscheinen Touch-Buttons (abschaltbar: *Appearance > Show Touch
Control Buttons*). Untere Leiste im EPG: **now** (Jetzt), **next** (Danach),
**num** (Sendernummer eingeben), **stop**, **auf** / **ab** (seitenweise durch
die Senderliste). Mausrad blaettert durch die Sender.

### 2.6 Aktionsleiste

Die konfigurierbare Leiste (*Appearance > Show Action Bar*) zeigt Buttons wie
Num, Stop, Search, Title, Now, Next, Remind, Autoplay, Next/Prev (Tag), Home,
First, Favs, Quit. Mit *Reset Action Bar* wird die Standardbelegung aus
`resources/actions.json` wiederhergestellt; eigene Belegung liegt in
`actions.json` im Profil. Mit *Down to Action Bar* erreichst du sie per Pfeil
nach unten.

### 2.7 Kontextmenue (Hauptmenue)

Taste **C** auf einer Sendung oeffnet das Menue mit Programminfo, Bild,
Beschreibung und Buttons:

| Button | Funktion |
|---|---|
| **Play / Stop** | Sender abspielen bzw. Wiedergabe stoppen. |
| **Choose Stream** | Stream aus allen erkannten Quellen waehlen und als Hauptstream speichern. |
| **Add Alt Stream** | Weiteren Stream als Alternative speichern. |
| **Stream Setup** | Stream manuell festlegen (Addon-Ordner, strm/m3u, Playlist, PVR, Catchup, Alternativen loeschen). |
| **Remind / AutoPlay / AutoPlayWith (Record)** | Terminplaner, siehe Abschnitt 8. |
| **Lists** | Senderprogramm, Jetzt, Danach, Suche, Erinnerungen, AutoPlays, Aufnahmen. |
| **iSearch / MySearch** | Titel in Kodi suchen (Einstellung *Appearance > iSearch or MySearch*). |
| **Catchup / Catchup Addon** | Sendung ueber Catchup-Addon (Meta-Stil oder Direkt) abspielen. |
| **Extended Info** | Details ueber script.extendedinfo (TMDb). |
| **Kanaele** | Sender ein-/ausblenden, Reihenfolge und Logos bearbeiten. |
| **Favoriten** | Kodi-Favoriten (oder Simple/Video/Super Favourites). |
| **VOD** | VOD-Fenster (Kodi-Bibliothek: Serien, laufende Serien, neue Episoden, neue Filme). |
| **VOD (xStream)** | xStream/xStreamer oeffnen (Einstellung *VOD-Addon-ID*). |
| **Filme / Serien / Video-Addons** | Kodi-Bibliothek bzw. Video-Addons oeffnen. |
| **Kategorie setzen** | Kategorie fuer den Guide auswaehlen. |
| **Add / Remove Category** | Kategorien anlegen oder entfernen. |
| **Beenden** | LiveTV+ schliessen. |

---

## 3. Sender und Streams

### 3.1 Vavoo-Addons (automatisch)

*Live TV+ > Vavoo-Addons automatisch erkennen* (Standard an): Installierte
Vavoo-basierte Video-Addons werden erkannt und ihre Senderlisten eingelesen.

| Einstellung | Wirkung |
|---|---|
| Nur Sender mit Vavoo-Stream anzeigen | An: nur Sender, fuer die ein Stream existiert. Aus: zusaetzlich alle EPG-Sender ohne Stream. |
| Senderliste aktualisieren alle | 6/12/24/48 Stunden. |
| Im Hintergrund nach Kodi-Start aktualisieren | Senderliste wird vom Dienst erneuert, ohne den Guide zu oeffnen. |
| Vavoo, Geil.to und Free TV in der Stream-Auswahl anbieten | Katalogtreffer erscheinen bei "Stream waehlen" und als Fallback. |
| Nur Laender der Free-EPG-Region einlesen | Schnelleres Einlesen (nur DE bzw. DE/AT/CH). |
| Vavoo-Addon / Senderordner auswaehlen ... | Dialog: automatisch erkennen, Addons selbst waehlen, Senderordner im Addon festlegen, feste Ordner loeschen. |
| Nur diese Addon-IDs nutzen | Komma-getrennte Addon-IDs (leer = automatisch). |
| Feste Senderordner | `plugin://`-Pfade, mit `;` getrennt. |
| Vavoo-Sender jetzt neu einlesen | Erzwingt Neuaufbau beim naechsten Start. |
| Erkannte Addons anzeigen | Bericht: Addons, Senderzahlen, letzte Aktualisierung, VOD-Addons, Joyn-EPG-Stand, Logo-Index. |

### 3.2 Vavoo / Geil.to ueber plugin.video.liveTv

Ist `plugin.video.liveTv` installiert und aktiv, werden dessen Kataloge
**Vavoo** und **Geil.to** direkt ueber die Bibliothek gelesen (ohne
Oberflaeche). Stream-Adressen werden erst beim Abspielen aufgeloest. Die Sender
erscheinen in der Stream-Auswahl als `Vavoo - ...` bzw. `Geil.to - ...`.

### 3.3 Free TV (plugin.video.free.tv)

Ist Free TV installiert, stehen seine Live-Sender als **Free TV** zur Auswahl.
Free TV loest den Stream auf, LiveTV+ bleibt fuer den Senderwechsel aktiv
(Bild auf/ab zum Umschalten, Zurueck zur Senderliste).

### 3.4 Stream-Auswahl beim Abspielen

Beim Druecken von **OK** auf einem Sender:

- Gibt es genau eine Quelle, startet sie sofort.
- Gibt es mehrere (Hauptstream, Alternativen, Vavoo/Geil.to/Free-TV-Treffer,
  M3U-Eintraege), erscheint eine Liste `Quelle - Sendername`. Mit
  *Playback > Use Alternative Streams as a Fallback Only* startet stattdessen
  der Hauptstream und die anderen dienen nur als Ersatz.
- Faellt ein Stream aus, bietet LiveTV+ passende Alternativen aus dem Katalog an
  (*Try Other Alternative Streams if Play Fails*).

### 3.5 Streams manuell festlegen (Stream Setup)

Kontextmenue > **Stream Setup**:

| Reiter | Funktion |
|---|---|
| **Addon** | Video-Addon waehlen, Ordner durchsuchen, Eintrag als Stream setzen (Vorschau moeglich). |
| **Favourites** | Kodi-Favorit als Stream. |
| **strm/m3u** | Eigene `.strm`-/`.m3u`-Datei oder URL. |
| **Import Playlist / Import PVR** | Streams aus Playlist bzw. PVR-Kanaelen zuordnen. |
| **Catchup Channel** | Sender als Catchup-Kanal (Haupt- oder Alternativstream). |
| **Alt Stream / Clear Alt Stream** | Alternative speichern oder alle Alternativen loeschen. |
| **Add Folder** | Addon-Ordner dauerhaft als Senderquelle hinzufuegen (`addons.ini`). |

Zuordnungen lassen sich unter **Backup** exportieren/importieren/loeschen
(Haupt- und Alternativ-Zuordnungen getrennt).

### 3.6 Senderquellen per Datei (Optional)

| Einstellung | Funktion |
|---|---|
| Import addons.ini | Addon-Ordner aus Datei/URL (ueberschreibt oder mischt lokale `addons.ini`), optional AES-verschluesselt (`key`, `Encode`). |
| addons.ini m3u Playlist Subscriptions | M3U-Abos aus der addons.ini verwalten. |
| Refresh Addon Folders | Alle Addon-Ordner neu einlesen (dauert). |
| Import mapping.ini / m3u | Sender-zu-Stream-Zuordnungen (`id=url` bzw. M3U mit tvg-id), optional verschluesselt, optional Reihenfolge der M3U uebernehmen. |
| Import tsv (alt.mappings) | Alternative Zuordnungen: `id<TAB>name<TAB>url`. |
| Authentication | Benutzer/Passwort fuer geschuetzte URLs. |

---

## 4. EPG (Programmdaten)

### 4.1 Grundeinstellung ("Basis")

Die Basis wird automatisch aus diesen Teilen zusammengesetzt und als
`livetv_epg.xml` im Profil abgelegt:

1. **Free-EPG** (epgshare01) - *Integriertes Free-EPG nutzen*, Region
   *Deutschland* oder *Deutschland + Oesterreich + Schweiz*.
2. **Joyn-EPG** - *Joyn-EPG zusaetzlich nutzen*: Programmdaten der Joyn-Live-
   Sender direkt von der Joyn-API (anonym, ohne Konto), gespeichert als
   `epg_joyn_<Region>.xml`. Ergaenzt Free-TV- und Vavoo-Sender, die im Free-EPG
   fehlen; bei Sendern in beiden Quellen hat das Free-EPG Vorrang.
3. **Sender mit Stream** aus Vavoo / Geil.to / Free TV, per Namen dem EPG
   zugeordnet.

Die Basis wird neu aufgebaut, wenn sich Quellen, Senderliste oder Sortierung
aendern. Download-Intervall: *Quelle > Herunterladen in diesem Intervall*
(Standard 24 h); Joyn hoechstens alle 24 h.

### 4.2 Weitere Datenquellen (Lab2)

Statt XMLTV kann (experimentell) *SchedulesDirect*, *tvguide.co.uk* oder *yo.tv*
als Quelle gewaehlt werden. Nach dem Wechsel Dialog mit OK schliessen und Guide
neu starten.

### 4.3 EPG zuruecksetzen

*Datenbank zuruecksetzen > Reset EPG Data* loescht nur Programmdaten, *Reset
Everything* alles inkl. Zuordnungen und Einstellungen. Nur bei defekter
Datenbank verwenden.

---

## 5. Eigene Quellen: XMLTV und M3U

Grundsatz: **Eigene Daten kommen komplett zur Basis hinzu, die Basis bleibt
erhalten.**

### 5.1 Eigene XMLTV-Dateien (bis zu drei)

- Quelle 1: *Quelle > XMLTV Source* (Datei oder URL), Zeitversatz unter
  *XMLTV Timezone Offset*.
- Quelle 2 und 3: *Lab3 > XMLTV Secondary / Tertiary Source*, jeweils mit
  eigenem Zeitversatz.
- Optionen: `.gz` erkennen, md5-Pruefung, HTML-Entity-Fehler reparieren
  (*Fix xmltv html entity errors*), vierstelliges Datum als Filmjahr werten.

So werden die Daten eingereiht:

| Fall | Verhalten |
|---|---|
| Sender-ID oder Sendername ist in der Basis (oder einer frueheren eigenen Quelle) schon vorhanden | Der vorhandene Sender bleibt mit Stream, Logo und Position. Die Sendungen aus der eigenen XML werden ihm zugeordnet und **fuellen nur Zeiten, fuer die noch kein Programm vorliegt**. Namensvergleich ignoriert HD/SD, Laenderkuerzel und Sonderzeichen ("Das Erste HD" = "Das Erste"). |
| Sender ist neu | Sender wird mit **allen** Sendungen uebernommen, inklusive `<stream>`-Element als Stream und `<icon>` als Logo, und nach der eingestellten Sortierung **einsortiert** (nicht hinten angehaengt). |

Sender ohne Sendungen werden standardmaessig ausgeblendet (siehe 7.3); eine
reine Senderliste ohne Programm bleibt damit unsichtbar, bis Daten vorliegen.

### 5.2 Zusaetzliche M3U-Listen

*Live TV+ > Zusaetzliche M3U-Listen verwalten ...*

| Schritt | Beschreibung |
|---|---|
| **M3U-Liste hinzufuegen** | Internetadresse (URL) oder Datei waehlen, Namen vergeben. Die Liste wird sofort eingelesen. |
| Liste antippen | **Neu einlesen** oder **Aus LiveTV+ entfernen**. |

Verhalten der Eintraege:

| Fall | Verhalten |
|---|---|
| `tvg-id` oder Sendername passt zu einem vorhandenen Sender | Eintrag erscheint beim Abspielen als **M3U: Listenname - Sendername** in der Stream-Auswahl. Hauptstream, manuelle Alternativen und eingebaute Quellen bleiben unveraendert. |
| Kein passender Sender | Eintrag wird ein **eigener Sender** (ID `m3u.<tvg-id oder Name>`, Logo aus `tvg-logo`, sonst Online-Logo) mit der M3U-Adresse als Stream, einsortiert nach der Sortierung. Er bleibt **auch ohne EPG-Daten sichtbar**. Liefert eine eigene XMLTV-Quelle Programm mit gleicher ID oder gleichem Namen, wird es ihm zugeordnet. |
| Gleicher Sender mehrfach (auch in mehreren Listen) | Nur ein Sender; weitere Adressen stehen in der Stream-Auswahl bereit. |

Technik: HTTP(S)-Listen werden beim Kodi-Start und danach alle fuenf Minuten im
Hintergrund geprueft (Cache-Header werden genutzt, unveraenderte Listen nicht
erneut geladen; bei Fehler bleibt die letzte gueltige Kopie). Dateilisten werden
manuell neu eingelesen. Grenze 16 MiB pro Liste. Aendert sich der Senderbestand
einer Liste, wird die Senderliste beim naechsten Start des Guides neu
importiert; geaenderte Stream-Adressen gelten sofort.

Dateien: `m3u_sources.json` (Listen), `m3u_online_cache.json` (Online-Stand).

---

## 6. Logos

| Einstellung | Funktion |
|---|---|
| Logos > Enable Channel Logos | Logos anzeigen. |
| External Logo Source | Ordner oder URL mit `<Sendername>.png`. |
| Keep Last Channel Logo Mapping | Logos bei Re-Import nicht ueberschreiben. |
| Use xmltv Logos / Use Addon Folder Logos | Logo aus `<icon>` der XML bzw. aus dem Addon-Eintrag. |
| TheLogoDB.com | Nie / nur wenn fehlend / immer; Cache loeschbar. |
| Crop and Resize Logo Folder | Logoordner zuschneiden und skalieren. |
| Live TV+ > Fehlende Senderlogos online laden | Aus / tv-logos (GitHub) / tv-logos + iptv-org. Namensindex `online_logos.json` woechentlich; *Logo-Index jetzt aktualisieren* erzwingt es. |
| Backup > Download All Channel Logos / Addon Folder Logos | Alle Logos lokal speichern. |

Im Kontextmenue > **Kanaele** kannst du pro Sender ein Logo per Dateiauswahl
setzen.

---

## 7. Kategorien und Senderliste

### 7.1 Kategorien

- Oben im EPG liegt die Kategorienleiste (*Appearance > Up to Categories Bar*:
  nie / nur vom ersten Sender / immer).
- Kategorie-Menue: Fokus auf die Leiste, Taste **M**: *Add Category*, *Add
  Channels*, *Remove Channels*, *Clear Channels*. Gespeichert in
  `categories.ini` (`Sendername=Kategorie`).
- *Optional > Import categories.ini* laedt Kategorien aus Datei/URL.
- *Lab1 > Custom Category Order*: Reihenfolge mit `|` getrennt.
- *Remember Last Category* und *Remember Last EPG Position* merken sich Stand.
- Programmkategorien (aus dem EPG) stehen im Kategorie-Dialog ebenfalls bereit.

### 7.2 Kanaele-Dialog

Kontextmenue > **Kanaele**: Sender ein-/ausblenden, mit Oben/Unten verschieben,
Logo setzen, Speichern. Reihenfolge und Sichtbarkeit werden in der Datenbank
gehalten (bis zum naechsten Neuaufbau durch Quellen-/Sortieraenderung).

### 7.3 Sortierung und Ausblenden

| Einstellung | Funktion |
|---|---|
| Sender ohne EPG-Daten ausblenden (Standard an) | Sender ohne Programm erscheinen nicht; Ausnahme: eigene M3U-Sender. Werden sie angezeigt, steht der Sendername in der leeren Zeile. |
| Sortierung der Sender | **Deutsche Senderreihenfolge** (Das Erste, ZDF, RTL, Sat.1, ProSieben, VOX, Kabel Eins, RTL Zwei, ORF, Dritte, ..., dann alle Sky-Sender, dann Rest alphabetisch), **Alphabetisch** oder **Reihenfolge der Quelle**. |
| Eigene Sender zuerst | Komma-getrennt, z. B. `Das Erste, ZDF, ORF 1` - stehen vor allen anderen. |
| Appearance > Sort Order for Channels in Categories | Default / Sorted / categories.ini. |
| Channels per Page | 1 bis 16 Sender pro Seite. |
| Show dummy channels on final page | Letzte Seite mit Leerzeilen auffuellen. |

### 7.4 Sendernummern (Shortcuts)

*Playback > Channel Shortcut Type*: Keine / Index / xmltv-ID / Sortiernummer.
Dazu *Start When Any Number Key Pressed*, *Auto-Play on Numeric Input* (nur
scrollen / im TV-Modus abspielen / immer abspielen), Anzahl Ziffern, sowie der
**Shortcut Editor** (bearbeitet `channel_id_shortcut.ini`).

---

## 8. Suche, Listen und Erinnerungen

### 8.1 Listen

| Liste | Aufruf | Inhalt |
|---|---|---|
| Senderprogramm | 1 / Lists | Alle Sendungen des Senders (Vergangenheit: *Listing View Previous Hours*, Zukunft: *Listing View Future Days*). |
| Jetzt | 2 / Oben im TV-Modus | Laufende Sendungen aller Sender. |
| Danach | 3 | Folgende Sendungen. |
| Suche | 4 | Nach Titel, Beschreibung (*Program Search in Synopsis/Title*), Kategorie oder Sender. |

In den Listen: Links/Rechts wechselt zwischen Senderprogramm, Jetzt und Danach;
**C** oeffnet das Kontextmenue zur Sendung; OK spielt den Sender bzw. zeigt bei
zukuenftigen Sendungen den Terminplaner.

### 8.2 Terminplaner

Pro Sendung (Kontextmenue oder Lesezeichen-Taste):

| Funktion | Beschreibung | Wiederholung |
|---|---|---|
| **Remind** | Hinweis 5 Minuten vor Beginn (*Program Scheduler > Reminders*). | once, always, new, daily, regex (Titel mit `%` als Platzhalter) |
| **AutoPlay** | Sender wird automatisch gestartet (Minuten vor/nach Beginn einstellbar, *Stop After Play*). OSD ist dabei nicht verfuegbar. | once, always, new, daily |
| **AutoPlayWith / Record** | Start in externem Player (`PlayerCoreFactory.xml`) oder Aufnahme per ffmpeg (Programm, Ausgabeordner). Umbenennung zu "Record" per Einstellung. Anleitung: *Help > AutoPlayWith*. | once, always, new, daily |

Listen der Eintraege: Tasten 5 / 6 / 7. Loeschen aller Eintraege: *Program
Scheduler > Clear Reminders / Autoplays / Autoplaywiths*. Der Hintergrunddienst
fuehrt die Termine auch bei geschlossenem Guide aus.

### 8.3 Up Next

*Appearance > Show Up Next*: Einblendung kurz vor Ende der Sendung (Sekunden vor
Ende, Anzeigedauer einstellbar).

---

## 9. Wiedergabe

| Einstellung (Playback) | Funktion |
|---|---|
| Use highest bandwidth stream from m3u url | Bei HLS-Master-Playlists hoechste Bandbreite waehlen. |
| Catchup Channel Type / Addon / Show Catchup Channel / Hours | Catchup-Kanal ueber Meta-Addon (`plugin.video.<name>`) oder direktes Addon; eigener Eintrag im Guide; Stunden rueckwirkend. |
| Always Open Menu on Play | Immer Kontextmenue statt direkt abspielen (Touch). |
| Always Choose Channel / ... if Alternative Streams Exist | Stream-Auswahl immer bzw. nur bei Alternativen anzeigen. |
| Try Other Alternative Streams if Play Fails | Bei Fehler naechste Alternative versuchen. |
| Use Alternative Streams as a Fallback Only | Hauptstream direkt starten, Alternativen nur als Ersatz. |
| OSD Menue aktivieren | Aus: kann Bildstoerungen vermeiden; ohne OSD keine Einblendungen. |
| Alternative Streamingmethode | Fuer manche Addons noetig; nicht mit OSD kombinierbar. |
| Playback OSD / Playback Timeout | Dauer der OSD-Einblendung und Wartezeit auf Streamstart (kumulativ). |
| Stop Playing on Exit | Wiedergabe beim Beenden stoppen. |
| Start Playback in Background/Window | Guide bleibt im Vordergrund. |
| Exit from EPG on Back Button If Playing / Never Exit on Back | Verhalten der Zurueck-Taste. |
| VPN | Mit installiertem *VPN Manager* Verbindung je Sender wechseln (*Use VPN Mgr filtering*, *Always revert*). |

Catchup-URLs pro Sender: *Lab1 > Manage Catchup Urls* mit Platzhaltern
(`%Y %m %d %H %M %D %I %T %S %E %y %B %V %W`); *Ask to Catchup* legt fest, wann
nachgefragt wird.

---

## 10. VOD (Filme und Serien)

- *Live TV+ > VOD-Addon-ID*: leer = xStream/xStreamer automatisch erkennen.
- *VOD-Addon jetzt oeffnen* oder Kontextmenue > **VOD (xStream)**.
- Kontextmenue > **VOD**: Kodi-Bibliotheksansicht (alle Serien, laufende
  Serien, neue Episoden, neue Filme) direkt aus dem Guide.
- **Filme / Serien / Video-Addons** oeffnen die Kodi-Bibliothek.

---

## 11. Design und Darstellung

| Einstellung | Funktion |
|---|---|
| Live TV+ > Farbschema anwenden | Setzt Rot/Gold/Dunkelgrau/Schwarz (fuer aeltere Profile). |
| Appearance > Skin Type / Skin / Skin Folder | Mitgelieferte Skins (Default, Dark, CatBar), eigener Skin im Profil oder externer Ordner. |
| Small EPG Video Preview Window | Kleines Vorschaufenster im EPG. |
| Scale Program Image | Programmbild skalieren. |
| List View for Choose Stream | Stream-Auswahl als einfache Liste. |
| Show Long Date / Custom Date Format | Datumsanzeige, z. B. `{dt:%a %b} {dt.day}`. |
| Show Channel Logo / Addon Logo above Program Image | Zusatzlogos im EPG. |
| Epg Program Title Box Spacing | Abstand der Sendungsboxen. |
| Last Channel Popup in OSD or ContextMenu | Darstellung "letzter Sender". |
| RedrawEPG closing windows in VideoMode | EPG nach Dialogen neu zeichnen. |
| No Programs Message | Text hinter Sendernamen ohne Programm. |
| Show Addon in Context Menu | Addon-Name im Menue. |
| Background | Hintergrundbild (Datei/URL, *Pick Image*), EPG-Hintergrundfarbe, Textur, Zeitleiste, Textfarben, Kategorien-Hintergrund. |
| Lab1 > EPG Font, Separate Title/Subtitle, Program Image from Source, Fall back to Channel Logo | Schrift und Bildquellen. |
| Lab1 > Find Program Images from OMDb/TVDb/IMDb | Programmbilder online suchen (Treffer-Cache loeschbar). |
| Help > Enable help/question mark for invisible buttons | Hilfe-Markierungen fuer unsichtbare Buttons. |

---

## 12. Hintergrunddienst und Autostart

*Startup*:

| Einstellung | Funktion |
|---|---|
| Beim Start von Kodi automatisch starten | Guide startet mit Kodi. |
| Hintergrund Update Service | EPG im Hintergrund aktualisieren: *Update on Login*, Zeitplan nach Intervall (2/6/12/24 h) oder fester Uhrzeit, optional Addon-Ordner mit aktualisieren, Benachrichtigung am Ende. |
| Update Notification Progress | Fortschritt als Benachrichtigung. |

Der Dienst (`service.py`) kuemmert sich ausserdem um Erinnerungen, Autoplays,
die Vavoo-Senderliste (*Im Hintergrund nach Kodi-Start aktualisieren*) und den
Fuenf-Minuten-Abgleich der Online-M3U-Listen.

---

## 13. Alle Einstellungen im Ueberblick

| Kategorie | Inhalt |
|---|---|
| **Help** | Tastenuebersicht, AutoPlayWith-Anleitung, Hilfe-Markierungen. |
| **Live TV+** | Free-EPG, Joyn-EPG, Senderliste (ausblenden, Sortierung, eigene Reihenfolge), Online-Logos, Vavoo-Erkennung, M3U-Listen, VOD-Addon, Farbschema. |
| **Quelle** | XMLTV-Quelle 1, gz/md5, Reset on Start, Intervall, Zeitversatz, Entity-Fix, Sender bei Quellwechsel behalten. |
| **Optional** | Authentifizierung, addons.ini, Kategorien-Import, mapping.ini/m3u, tsv. |
| **Logos** | Logoquellen, TheLogoDB, Zuschneiden. |
| **Playback** | Stream-Verhalten, Catchup, Sendernummern, OSD, Timeouts, Zurueck-Taste. |
| **Appearance** | Skin, Ansicht, Listen, Up Next, Suche, Favoriten, Datum, Touch, Logos, Seitenlaenge, Sortierung in Kategorien, Zuordnung. |
| **Background** | Hintergrundbild und Farben. |
| **Startup** | Autostart, Hintergrunddienst. |
| **Program Scheduler** | Erinnerungen, Autoplays, AutoPlayWith/Record. |
| **Datenbank zuruecksetzen** | EPG oder alles zuruecksetzen. |
| **VPN** | VPN Manager. |
| **Lab1** | Kategorienreihenfolge, Programmbilder, Schrift, Action Editor, MINE-Befehl, Catchup-URLs. |
| **Lab2** | Alternative Datenquellen (SchedulesDirect, tvguide.co.uk, yo.tv). |
| **Lab3** | XMLTV-Quelle 2 und 3. |
| **Backup** | Zuordnungen exportieren/importieren/loeschen, Logos herunterladen. |

---

## 14. Dateien im Profil

`special://profile/addon_data/script.tvguide.fullscreen/`

| Datei | Inhalt |
|---|---|
| `source.db` | EPG-Datenbank (Sender, Sendungen, Zuordnungen, Termine). |
| `livetv_epg.xml` | Zusammengesetzte Basis (Free-EPG + Joyn + Sender mit Stream). |
| `epg_free_<Region>.xml`, `epg_joyn_<Region>.xml` | Heruntergeladene EPG-Dateien. |
| `xmltv.xml`, `xmltv2.xml`, `xmltv3.xml` | Lokale Kopien der eigenen XMLTV-Quellen. |
| `m3u_sources.json`, `m3u_online_cache.json` | Zusaetzliche M3U-Listen. |
| `online_logos.json` | Index der Online-Logos. |
| `addons.ini`, `categories.ini`, `channel_id_shortcut.ini` | Addon-Ordner, Kategorien, Sendernummern. |
| `actions.json`, `commands.json` | Aktionsleiste und Tastenbelegung. |
| `vavoo_detect.json`, `vavoo_channels.json`, `vavoo.ini` | Erkannte Vavoo-Addons, Senderliste und daraus erzeugte Streams. |
| `joyn_session.json` | Anonymes Joyn-Token fuer das Joyn-EPG. |

---

## 15. Problembehebung

| Problem | Loesung |
|---|---|
| Sender fehlt | *Sender ohne EPG-Daten ausblenden* pruefen; *Nur Sender mit Vavoo-Stream anzeigen* ausschalten; *Erkannte Addons anzeigen* kontrollieren; *Vavoo-Sender jetzt neu einlesen*. |
| Eigene XMLTV-Sendungen erscheinen nicht | Fuer bereits vorhandene Sender fuellen sie nur freie Zeiten. ID oder Name in der XML pruefen; Zeitversatz (*Timezone Offset*) kontrollieren. |
| M3U-Sender erscheint nicht | Liste unter *M3U-Listen verwalten* neu einlesen; danach Guide neu starten (Import). Passt der Name zu einem vorhandenen Sender, erscheint er nur in dessen Stream-Auswahl. |
| Stream startet nicht | Kontextmenue > *Choose Stream* andere Quelle waehlen; *Try Other Alternative Streams* aktivieren; *Alternative Streamingmethode* testen. |
| Bildstoerungen bei Einblendungen | *OSD Menue aktivieren* ausschalten. |
| Import haengt / Datenbank defekt | `db.lock` im Profil loeschen; *Reset EPG Data*, zuletzt *Reset Everything*. |
| Protokoll | Kodi-Log, Zeilen mit `EPGDIAG` und `[script.tvguide.fullscreen]`. |
