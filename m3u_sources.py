import hashlib
import json
import os
import re
from functools import lru_cache
from urllib.parse import urlsplit
from uuid import uuid4

import requests
import xbmc
import xbmcgui
import xbmcvfs

import vavoo


PLAYLISTS_FILE = os.path.join(vavoo.PROFILE, 'm3u_sources.json')
ONLINE_CACHE_FILE = os.path.join(vavoo.PROFILE, 'm3u_online_cache.json')
REFRESH_INTERVAL = 5 * 60
HEADING = 'LiveTV+ - Zusatzquellen'
EXTINF = re.compile(r'^#EXTINF:((?:"[^"]*"|[^",])*),(.*)$', re.I)
TVG_ID = re.compile(r'\btvg-id="([^"]*)"', re.I)
TVG_LOGO = re.compile(r'\btvg-logo="([^"]*)"', re.I)
CHANNEL_ID_PREFIX = 'm3u.'
MAX_PLAYLIST_BYTES = 16 * 1024 * 1024
STREAM_SCHEMES = ('http', 'https', 'rtsp', 'rtmp', 'udp', 'rtp', 'plugin')


def _read_playlists(path):
    try:
        with open(path, encoding='utf-8') as f:
            playlists = json.load(f)
    except FileNotFoundError:
        return []
    if not isinstance(playlists, list):
        raise ValueError('Ungueltige Liste der M3U-Quellen')
    return playlists


def _parse_playlist(data):
    entries = []
    pending = None
    for line in data.lstrip('\ufeff').splitlines():
        line = line.strip()
        if line.upper().startswith('#EXTINF:'):
            info = EXTINF.match(line)
            pending = None
            if info and info[2].strip():
                tvg_id = TVG_ID.search(info[1])
                logo = TVG_LOGO.search(info[1])
                pending = (tvg_id[1].strip() if tvg_id else '', info[2].strip(), logo[1].strip() if logo else '')
        elif line and not line.startswith('#') and pending:
            scheme, _, address = line.partition('://')
            if address and scheme.lower() in STREAM_SCHEMES:
                tvg_id, name, logo = pending
                entries.append([tvg_id, name, line, logo])
            pending = None
    if not entries:
        raise ValueError('Keine abspielbaren Sender in der M3U-Liste')
    return entries


def _download_playlist(location, previous=None):
    headers = {}
    if previous:
        if previous.get('etag'):
            headers['If-None-Match'] = previous['etag']
        if previous.get('last_modified'):
            headers['If-Modified-Since'] = previous['last_modified']
    with requests.get(location, timeout=15, stream=True, headers=headers) as response:
        if response.status_code == 304 and headers:
            return previous
        response.raise_for_status()
        body = bytearray()
        for chunk in response.iter_content(chunk_size=65536):
            body.extend(chunk)
            if len(body) > MAX_PLAYLIST_BYTES:
                raise ValueError('M3U-Liste zu gross')
        return {'entries': _parse_playlist(body.decode('utf-8-sig')),
                'etag': response.headers.get('ETag'),
                'last_modified': response.headers.get('Last-Modified')}


def _is_online(location):
    return urlsplit(location).scheme in ('http', 'https')


def _fetch_playlist(location):
    if _is_online(location):
        return _download_playlist(location)['entries']
    file = xbmcvfs.File(location, 'rb')
    try:
        body = file.readBytes(MAX_PLAYLIST_BYTES + 1)
    finally:
        file.close()
    if len(body) > MAX_PLAYLIST_BYTES:
        raise ValueError('M3U-Liste zu gross')
    return _parse_playlist(body.decode('utf-8-sig'))


def _log_error(action, error, level):
    xbmc.log('[%s] M3U-Zusatzquellen: %s (%s)' % (vavoo.ADDON_ID, action, type(error).__name__), level)


def _read_online_cache(path):
    try:
        with open(path, encoding='utf-8') as f:
            cache = json.load(f)
        if not isinstance(cache, dict):
            raise ValueError('Ungueltiger M3U-Online-Cache')
        return cache
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as error:
        _log_error('Online-Cache nicht lesbar', error, xbmc.LOGWARNING)
        return {}


def _playlist_revision(playlist):
    return playlist.get('revision') or hashlib.sha256(playlist['location'].encode('utf-8')).hexdigest()


def _refresh_online_playlists(monitor):
    previous = _read_online_cache(ONLINE_CACHE_FILE)
    refreshed = {}
    for playlist in _read_playlists(PLAYLISTS_FILE):
        if monitor.abortRequested():
            return
        location = playlist['location']
        if not _is_online(location):
            continue
        revision = _playlist_revision(playlist)
        cached = previous.get(revision)
        try:
            refreshed[revision] = _download_playlist(location, cached)
        except (OSError, ValueError) as error:
            _log_error('Online-Liste nicht aktualisiert', error, xbmc.LOGWARNING)
            if cached:
                refreshed[revision] = cached
    if refreshed != previous:
        vavoo._write_json(ONLINE_CACHE_FILE, refreshed)


def refresh_periodically(monitor):
    while not monitor.abortRequested():
        try:
            _refresh_online_playlists(monitor)
        except (OSError, ValueError, KeyError, TypeError) as error:
            _log_error('Hintergrundabgleich fehlgeschlagen', error, xbmc.LOGWARNING)
        if monitor.waitForAbort(REFRESH_INTERVAL):
            return


def _file_revision(path):
    try:
        stat = os.stat(path)
        return stat.st_mtime_ns, stat.st_ino
    except FileNotFoundError:
        return None


@lru_cache(maxsize=1)
def _index_playlists(path, _modified, cache_path, _cache_modified):
    indexed = []
    online_cache = _read_online_cache(cache_path)
    for playlist in _read_playlists(path):
        ids = {}
        names = {}
        cached = online_cache.get(_playlist_revision(playlist))
        entries = cached['entries'] if cached else playlist['entries']
        # Aeltere Caches enthalten noch kein tvg-logo (drei Felder)
        entries = [(e[0], e[1], e[2], e[3] if len(e) > 3 else '') for e in entries]
        for tvg_id, name, url, _logo in entries:
            if tvg_id:
                ids.setdefault(tvg_id, []).append((name, url))
            names.setdefault(vavoo.normalize(name), []).append((name, url))
        indexed.append((playlist['name'], ids, names, entries))
    return indexed


def _indexed_playlists():
    modified = _file_revision(PLAYLISTS_FILE)
    if modified is None:
        return []
    return _index_playlists(PLAYLISTS_FILE, modified, ONLINE_CACHE_FILE, _file_revision(ONLINE_CACHE_FILE))


def matching_streams(channel, exclude=()):
    """Return additional (URL, label) choices, without changing channel mappings."""
    choices = []
    seen = set(exclude)
    key = vavoo.normalize(channel.title)
    for label, ids, names, _entries in _indexed_playlists():
        for name, url in ids.get(channel.id) or names.get(key, []):
            if url not in seen:
                seen.add(url)
                choices.append((url, 'M3U: %s - %s' % (label, name)))
    return choices


def channels_signature():
    """Kennung der Sender aller M3U-Listen (ohne Adressen); aendert sie sich, wird das EPG neu importiert."""
    digest = hashlib.md5()
    for _label, _ids, _names, entries in _indexed_playlists():
        for tvg_id, name, _url, logo in entries:
            digest.update(('%s|%s|%s\n' % (tvg_id, name, logo)).encode('utf-8'))
    return digest.hexdigest()


def extra_channels(known_ids=(), known_names=()):
    """M3U-Eintraege ohne passenden vorhandenen Sender als neue Sender: (id, name, logo, url).

    Eintraege, deren tvg-id oder normalisierter Name bereits bekannt ist, bleiben
    Zusatz-Streams des vorhandenen Senders (siehe matching_streams). Derselbe Sender
    aus mehreren Listen wird nur einmal angelegt; weitere Adressen stehen beim
    Abspielen zur Auswahl.
    """
    result = []
    seen_ids = set()
    seen_names = set()
    for _label, _ids, _names, entries in _indexed_playlists():
        for tvg_id, name, url, logo in entries:
            key = vavoo.normalize(name)
            if (tvg_id and tvg_id in known_ids) or (key and key in known_names) or key in seen_names:
                continue
            cid = CHANNEL_ID_PREFIX + (tvg_id or key or hashlib.sha256(url.encode('utf-8')).hexdigest()[:10])
            if cid in seen_ids or cid in known_ids:
                continue
            seen_ids.add(cid)
            if key:
                seen_names.add(key)
            result.append((cid, name, logo, url))
    return result


def _add_playlist(dialog, playlists):
    kind = dialog.select('M3U-Quelle hinzufuegen', ['Internetadresse (URL)', 'Datei'])
    if kind < 0:
        return False
    if kind == 0:
        location = dialog.input('M3U-URL').strip()
        if location and not _is_online(location):
            raise ValueError('HTTP- oder HTTPS-Adresse erwartet')
    else:
        location = dialog.browseSingle(1, 'M3U-Datei waehlen', 'files', '.m3u|.m3u8')
    if not location:
        return False
    name = dialog.input('Name der M3U-Liste').strip()
    if not name:
        return False
    entries = _fetch_playlist(location)
    playlists.append({'name': name, 'location': location, 'entries': entries, 'revision': uuid4().hex})
    return True


def _report_error(dialog, error):
    _log_error('Liste nicht lesbar oder speicherbar', error, xbmc.LOGERROR)
    dialog.notification(HEADING, 'M3U-Liste konnte nicht geladen oder gespeichert werden.',
                        xbmcgui.NOTIFICATION_ERROR)


def manage():
    dialog = xbmcgui.Dialog()
    while True:
        try:
            playlists = _read_playlists(PLAYLISTS_FILE)
            index = dialog.select(HEADING, ['M3U-Liste hinzufuegen'] + [p['name'] for p in playlists])
        except (OSError, ValueError, KeyError, TypeError) as error:
            _report_error(dialog, error)
            return
        if index < 0:
            return
        try:
            if index == 0:
                if not _add_playlist(dialog, playlists):
                    continue
            else:
                playlist = playlists[index - 1]
                action = dialog.select(playlist['name'], ['Neu einlesen', 'Aus LiveTV+ entfernen'])
                if action == 0:
                    playlist['entries'] = _fetch_playlist(playlist['location'])
                    # Ignore snapshots from a background request for the previous manual version.
                    playlist['revision'] = uuid4().hex
                elif action == 1 and dialog.yesno(HEADING, 'Diese Zusatzquelle aus LiveTV+ entfernen?'):
                    playlists.pop(index - 1)
                else:
                    continue
            vavoo._write_json(PLAYLISTS_FILE, playlists)
            dialog.notification(HEADING, 'Gespeichert - neue Sender erscheinen beim naechsten Start der Senderliste',
                                xbmcgui.NOTIFICATION_INFO, 4000, False)
        except (OSError, ValueError, RuntimeError) as error:
            _report_error(dialog, error)


if __name__ == '__main__':
    manage()
