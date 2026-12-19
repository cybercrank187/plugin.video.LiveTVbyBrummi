# -*- coding: utf-8 -*-
#
#  Live TV+ by Brummi (vmod-scripts) - Vavoo-Integration und EPG-Zusammenfuehrung
#
#  Liest Live-Sender ueber Kodi-JSON-RPC oder direkt aus den Vavoo- und
#  Geil.to-Katalogen des installierten liveTv-Addons. Dessen Bibliothek loest
#  direkte Katalogeintraege erst bei der Wiedergabe auf.
#
#  This Program is free software; you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation; either version 2, or (at your option)
#  any later version.
#
import builtins
import json
import datetime
import os
import re
import sys
import time
import hashlib
from types import ModuleType
from urllib.parse import parse_qs, quote, unquote, urlsplit
from xml.etree import ElementTree
from xml.sax.saxutils import escape, quoteattr

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

ADDON_ID = 'script.tvguide.fullscreen'
ADDON = xbmcaddon.Addon(ADDON_ID)
PROFILE = xbmcvfs.translatePath('special://profile/addon_data/%s/' % ADDON_ID)
CACHE_FILE = os.path.join(PROFILE, 'vavoo_channels.json')
DETECT_FILE = os.path.join(PROFILE, 'vavoo_detect.json')
INI_FILE = os.path.join(PROFILE, 'vavoo.ini')
COMBINED_EPG = os.path.join(PROFILE, 'livetv_epg.xml')
HEADING = 'Live TV+'
FREETV_ID = 'plugin.video.free.tv'
FREETV_LIVE = 'plugin://plugin.video.free.tv/?action=section&kind=live'
FREETV_LABEL = 'Free TV'
LIVETV_ID = 'plugin.video.liveTv'
LIVETV_PROVIDERS = {'vavoo': 'Vavoo', 'geil': 'Geil.to'}
LIVETV_STREAM_PREFIX = 'livetvplus://'
CACHE_VERSION = 3
PROVIDER_ERRORS = (OSError, ImportError, AttributeError, KeyError, TypeError, ValueError, RuntimeError, SyntaxError)

# Fest integriertes, frei zugaengliches EPG (epgshare01.online)
FREE_EPG_URLS = {
    'DE': 'https://epgshare01.online/epgshare01/epg_ripper_DE1.xml.gz',
    'AT': 'https://epgshare01.online/epgshare01/epg_ripper_AT1.xml.gz',
    'CH': 'https://epgshare01.online/epgshare01/epg_ripper_CH1.xml.gz',
}
FREE_EPG_REGIONS = [['DE'], ['DE', 'AT', 'CH']]

# Ordner, die beim Durchsuchen nie geoeffnet werden: Einstellungen, Dialoge,
# Suche, VOD usw. (verhindert unerwuenschte Popups im Quell-Addon)
EXCLUDE_RE = re.compile(
    r'einstell|setting|konfig|config|check|diagnos|such|search|w(ae|ä)hl|choose|select|auswahl|'
    r'film|movie|serie|series|vod|on demand|portal|xs-|xship|refresh|aktualis|update|cache|'
    r'leeren|clear|log|hilfe|help|info|favorit|favourite|merkliste|watchlist|history|verlauf|'
    r'download|account|login|konto|abo|premium|donat|spende|version|changelog|tools?\b|wartung|'
    r'programm|guide|\bepg\b|xxx|adult|erotik',
    re.I)
LIVE_RE = re.compile(r'vavoo|live|\btv\b|sender|channel|kan(ae|ä)le|welt|countr|l(ae|ä)nder|gruppen|groups', re.I)
NAV_RE = re.compile(r'sites?\b|seiten|quellen|sources?\b|plugins?\b|anbieter|provider|addons?\b', re.I)
# Sammelordner ("Alles", "Alle Sender"): enthaelt bereits alle Sender der Ebene
ALL_RE = re.compile(r'^(alle|alles|all)\b', re.I)
# Laenderordner passend zur Free-EPG-Region; andere Laender werden dann nicht gelesen
REGION_RES = {
    'DE': r'deutsch|germany|^de\d?\b',
    'AT': r'(oe|ö)sterreich|austria',
    'CH': r'schweiz|switzerland|swiss',
}
FORMAT_RE = re.compile(r'\[/?(?:COLOR|B|I|UPPERCASE|LOWERCASE|CAPITALIZE|LIGHT)[^\]]*\]', re.I)

MAX_DEPTH = 4
MAX_FOLDERS = 80
# Sekunden je Addon; Fire-TV-Sticks brauchen pro Ordner oft 30 s und mehr
ADDON_TIME_BUDGET = 240
BACKGROUND_TIME_BUDGET = 600

ALIASES = {
    'ard': 'daserste', 'erstes': 'daserste', 'daserstes': 'daserste', 'arddaserste': 'daserste',
    'ersteshd': 'daserste', 'daserstehd': 'daserste',
    'pro7': 'prosieben', 'pro7maxx': 'prosiebenmaxx', 'prosiebenmax': 'prosiebenmaxx', 'pro7fun': 'prosiebenfun',
    'kabel1': 'kabeleins', 'kabel1doku': 'kabeleinsdoku', 'rtl2': 'rtlzwei', 'rtlii': 'rtlzwei', 'rtl2hd': 'rtlzwei',
    'rtltelevision': 'rtl', 'rtlplus': 'rtlup', 'nitro': 'rtlnitro', 'sat1gold': 'sat1gold', 'ntv': 'ntv', 'n24': 'welt',
    'n24doku': 'n24doku', 'super rtl': 'superrtl', 'toggo': 'superrtl',
    'zdfinfo': 'zdfinfo', 'tlc': 'tlc', 'eurosport': 'eurosport1', 'sport1': 'sport1',
    'orf1': 'orf1', 'orf2': 'orf2', 'orfeins': 'orf1', 'orfzwei': 'orf2', 'orf3': 'orfiii', 'orfdrei': 'orfiii',
    'srf1': 'srf1', 'srfzwei': 'srf2', 'puls4': 'puls4', 'servustv': 'servustv',
}

# Deutsche Standard-Senderreihenfolge: (Regex auf den normalisierten Namen, Rang).
# Nicht gelistete Sender folgen alphabetisch; Sky-Sender bilden davor einen eigenen Block.
GERMAN_ORDER = [
    r'^daserste$', r'^zdf$', r'^rtl$', r'^sat1$', r'^prosieben$', r'^vox$', r'^kabeleins$', r'^rtlzwei$',
    r'^orf1$', r'^orf2$',
    # Dritte Programme
    r'^wdr', r'^ndr', r'^br(fernsehen)?$', r'^swr', r'^mdr', r'^hr(fernsehen)?$', r'^rbb', r'^sr(fernsehen)?$',
    r'^radiobremen',
    r'^3sat$', r'^arte$', r'^phoenix$', r'^zdfneo$', r'^zdfinfo$', r'^one$', r'^tagesschau24$', r'^ardalpha$', r'^kika$',
    r'^superrtl$', r'^rtlnitro$', r'^rtlup$', r'^voxup$', r'^sat1gold$', r'^sat1emotions$', r'^prosiebenmaxx$',
    r'^prosiebenfun$', r'^sixx$', r'^tele5$', r'^dmax$', r'^tlc$', r'^kabeleinsdoku$', r'^n24doku$',
    r'^ntv$', r'^welt$', r'^tagesschau$', r'^sport1$', r'^eurosport1$', r'^eurosport2$',
    r'^disneychannel$', r'^nick(elodeon)?$', r'^comedycentral$', r'^mtv$', r'^deluxemusic$',
    r'^servustv', r'^atv$', r'^atv2$', r'^puls4$', r'^puls24$', r'^orfiii$', r'^orfsportplus$',
    r'^srf1$', r'^srf2$', r'^srfinfo$', r'^3plus$', r'^4plus$', r'^5plus$',
]
GERMAN_ORDER_RES = [re.compile(p) for p in GERMAN_ORDER]
SKY_RANK = 10000
REST_RANK = 20000
SORT_GERMAN = '0'
SORT_ALPHA = '1'
SORT_SOURCE = '2'

# Joyn-EPG: Free TV zeigt die Live-Sender von Joyn; deren Programmdaten kommen
# als JSON ueber die GraphQL-API des Joyn-Webclients (anonymer Token, persisted Query)
JOYN_AUTH_URL = 'https://auth.joyn.de/auth/anonymous'
JOYN_GRAPHQL_URL = 'https://api.joyn.de/graphql'
JOYN_API_KEY = '4f0fd9f18abbe3cf0e87fdb556bc39c8'
JOYN_CLIENT_VERSION = '5.1592.3'
JOYN_LIVE_QUERY = ('LiveChannelsAndEpg', 'b7703103ddd0516be6b49ed66186092a6c6f6d815ccc502a9f50800a8cc18dd2')
JOYN_TENANTS = {
    'DE': ('JOYN', 'https://www.joyn.de'),
    'AT': ('JOYN_AT', 'https://www.joyn.at'),
    'CH': ('JOYN_CH', 'https://www.joyn.ch'),
}
JOYN_USER_AGENT = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                   '(KHTML, like Gecko) Chrome/154.0.0.0 Safari/537.36')
JOYN_SESSION_FILE = os.path.join(PROFILE, 'joyn_session.json')
JOYN_EPG_FILE = os.path.join(PROFILE, 'epg_joyn_%s.xml')
# Joyn liefert rund 30 h Programm voraus; die Datei wird mit dem EPG-Intervall erneuert
# (hoechstens alle 24 h), bevorzugt zusammen mit dem Free-EPG, damit nur ein DB-Import anfaellt
JOYN_REFRESH_HOURS = 24
JOYN_EPG_HOURS = 36
JOYN_TIMEOUT = 30


def log(msg, level=xbmc.LOGINFO):
    xbmc.log('[%s][vavoo] %s' % (ADDON_ID, msg), level)


def _ensure_profile():
    if not xbmcvfs.exists(PROFILE):
        xbmcvfs.mkdirs(PROFILE)


def _jsonrpc(method, params=None):
    request = {'jsonrpc': '2.0', 'id': 1, 'method': method}
    if params:
        request['params'] = params
    try:
        response = json.loads(xbmc.executeJSONRPC(json.dumps(request)))
    except Exception as e:
        log('JSON-RPC %s fehlgeschlagen: %s' % (method, e), xbmc.LOGWARNING)
        return {}
    if 'error' in response:
        log('JSON-RPC %s Fehler: %s' % (method, response['error']), xbmc.LOGDEBUG)
        return {}
    return response.get('result') or {}


def _read_json(path, default):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def _write_json(path, data):
    _ensure_profile()
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(tmp, path)


def clean_label(label):
    label = FORMAT_RE.sub('', label or '')
    label = re.sub(r'\s*\(\d+\)\s*$', '', label)
    label = re.sub(r'\s+\.[a-z]\s*$', '', label, flags=re.I)
    label = re.sub(r'[|]+', ' ', label)
    return re.sub(r'\s+', ' ', label).strip()


def normalize(name):
    s = normalize_raw(name)
    return ALIASES.get(s, s)


def normalize_raw(name):
    """Wie normalize(), aber ohne Aufloesung der Aliase (fuer Index-Aufbau)."""
    s = clean_label(name).lower()
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss'), ('+', ' plus ')):
        s = s.replace(a, b)
    s = re.sub(r'\.(de|at|ch|tv)\b', ' ', s)
    s = re.sub(r'\b(fhd|uhd|hd|sd|4k|hevc|h265|raw|backup|austria|schweiz|germany|deutschland|de|at|ch)\b', ' ', s)
    s = re.sub(r'[^a-z0-9]', '', s)
    return re.sub(r'^skysport(bundesliga)', r'sky\1', s)


def _natural(text):
    """Sortierschluessel, der Zahlen numerisch vergleicht (Sky Sport 2 vor Sky Sport 10)."""
    return [int(part) if part.isdigit() else part for part in re.split(r'(\d+)', text.lower())]


def _custom_order():
    """Vom Nutzer vorgegebene Sender (Komma-getrennt), die vor allen anderen stehen."""
    names = [n.strip() for n in ADDON.getSetting('channel.sort.custom').replace(';', ',').split(',') if n.strip()]
    return [normalize(n) for n in names if normalize(n)]


def channel_rank(name, custom=None):
    key = normalize(name)
    if key.endswith('hd') and len(key) > 2:
        key = ALIASES.get(key[:-2], key[:-2])
    if custom:
        for i, c in enumerate(custom):
            if key == c:
                return i
    if key.startswith('sky'):
        return SKY_RANK
    for i, pattern in enumerate(GERMAN_ORDER_RES):
        if pattern.search(key):
            return len(custom or ()) + i
    return REST_RANK


def sort_mode():
    return ADDON.getSetting('channel.sort.mode') or SORT_GERMAN


def sort_channels(items, name_of=lambda item: item, mode=None):
    """Sortiert Sender nach Einstellung: deutsche Reihenfolge, alphabetisch oder wie geliefert."""
    mode = sort_mode() if mode is None else mode
    if mode == SORT_SOURCE:
        return list(items)
    if mode == SORT_ALPHA:
        return sorted(items, key=lambda item: _natural(clean_label(name_of(item))))
    custom = _custom_order()
    return sorted(items, key=lambda item: (channel_rank(name_of(item), custom), _natural(clean_label(name_of(item)))))


# ---------------------------------------------------------------- Joyn-EPG

def _joyn_headers(region):
    tenant, site = JOYN_TENANTS[region]
    return {'User-Agent': JOYN_USER_AGENT, 'Accept': 'application/json',
            'Origin': site, 'Referer': site + '/',
            'joyn-platform': 'web', 'joyn-country': region,
            'joyn-distribution-tenant': tenant, 'joyn-client-version': JOYN_CLIENT_VERSION}


def _joyn_token(region, renew=False):
    """Anonymer Bearer-Token je Region; wird mit Geraete-ID im Profil zwischengespeichert."""
    import requests
    import uuid
    sessions = _read_json(JOYN_SESSION_FILE, {})
    entry = sessions.get(region) or {}
    if not renew and entry.get('token') and entry.get('expires', 0) > time.time() + 600:
        return entry['token']
    device = entry.get('device') or str(uuid.uuid4())
    response = requests.post(JOYN_AUTH_URL, headers=_joyn_headers(region), timeout=JOYN_TIMEOUT,
                             json={'client_id': device, 'client_name': 'web', 'anon_device_id': device})
    if response.status_code != 200:
        raise ValueError('Joyn-Anmeldung fehlgeschlagen (HTTP %d)' % response.status_code)
    token = response.json()
    if not token.get('access_token'):
        raise ValueError('Joyn-Anmeldung ohne Token')
    sessions[region] = {'device': device, 'token': token['access_token'],
                        'expires': time.time() + int(token.get('expires_in') or 86400)}
    _write_json(JOYN_SESSION_FILE, sessions)
    return token['access_token']


def _joyn_live_streams(region, hours=JOYN_EPG_HOURS, retry=True):
    """Alle Live-Streams einer Region mit ihren Sendungen (ab einer Stunde zurueck)."""
    import requests
    operation, digest = JOYN_LIVE_QUERY
    now = int(time.time())
    params = {'operationName': operation, 'enable_user_location': 'true', 'watch_assistant_variant': 'true',
              'variables': json.dumps({'liveStreamGroupFilter': 'DEFAULT', 'first': 5000, 'offset': 0,
                                       'livestreamTypes': ['EVENT', 'LINEAR', 'ON_DEMAND'],
                                       'from': now - 3600, 'to': now + hours * 3600}, separators=(',', ':')),
              'extensions': json.dumps({'persistedQuery': {'version': 1, 'sha256Hash': digest}},
                                       separators=(',', ':'))}
    headers = _joyn_headers(region)
    headers.update({'x-api-key': JOYN_API_KEY, 'joyn-user-state': 'code=A_A',
                    'Authorization': 'Bearer ' + _joyn_token(region)})
    response = requests.get(JOYN_GRAPHQL_URL, params=params, headers=headers, timeout=JOYN_TIMEOUT)
    if response.status_code == 401 and retry:
        _joyn_token(region, renew=True)
        return _joyn_live_streams(region, hours, retry=False)
    if response.status_code != 200:
        raise ValueError('Joyn-EPG-Abfrage fehlgeschlagen (HTTP %d)' % response.status_code)
    data = response.json().get('data') or {}
    streams = data.get('liveStreams')
    if not isinstance(streams, list):
        raise ValueError('Joyn-EPG-Abfrage ohne Daten')
    return streams


def _xmltv_time(epoch):
    return time.strftime('%Y%m%d%H%M%S +0000', time.gmtime(epoch))


def _joyn_programme_xml(cid, event):
    program = event.get('program') or {}
    start, stop = event.get('startDate'), event.get('endDate')
    if not isinstance(start, int) or not isinstance(stop, int) or stop <= start:
        return ''
    title = (program.get('title') or '').strip()
    if not title:
        return ''
    series = (program.get('series') or {}).get('title') or ''
    parts = ['<programme start=%s stop=%s channel=%s>' % (quoteattr(_xmltv_time(start)), quoteattr(_xmltv_time(stop)),
                                                         quoteattr(cid))]
    if series and series != title:
        # Episode: Serientitel als Titel, Episodentitel als Untertitel
        parts.append('<title lang="de">%s</title><sub-title lang="de">%s</sub-title>' % (escape(series), escape(title)))
    else:
        parts.append('<title lang="de">%s</title>' % escape(title))
    for genre in program.get('genres') or []:
        name = (genre or {}).get('name')
        if name:
            parts.append('<category lang="de">%s</category>' % escape(name))
    parts.append('</programme>\n')
    return ''.join(parts)


def _write_joyn_xmltv(path, streams):
    """Schreibt Joyn-Live-Sender und -Sendungen als XMLTV; gibt (Sender, Sendungen) zurueck."""
    channels = []
    seen = set()
    for stream in streams:
        sid = stream.get('id')
        if not sid or sid in seen or stream.get('type') not in ('LINEAR', 'ON_DEMAND'):
            continue
        seen.add(sid)
        channels.append((sid, 'joyn.%s' % sid, clean_label(stream.get('title') or sid),
                         (stream.get('logo') or {}).get('url') or '', stream.get('epgEvents') or []))
    _ensure_profile()
    tmp = path + '.tmp'
    count = 0
    with open(tmp, 'w', encoding='utf-8') as out:
        out.write('<?xml version="1.0" encoding="UTF-8"?>\n<tv generator-info-name="Live TV+ (Joyn)">\n')
        for _, cid, name, logo, _ in channels:
            out.write(_channel_xml(cid, name, logo, ''))
        for _, cid, _, _, events in channels:
            for event in sorted(events, key=lambda e: e.get('startDate') or 0):
                xml = _joyn_programme_xml(cid, event)
                if xml:
                    out.write(xml)
                    count += 1
        out.write('</tv>\n')
    os.replace(tmp, path)
    return len(channels), count


def joyn_epg_files(regions, force=False, max_age_hours=JOYN_REFRESH_HOURS):
    """XMLTV-Dateien mit dem Joyn-EPG je Region (Datenquelle der Free-TV-Sender).

    Neu geladen wird bei force oder wenn die Datei aelter als max_age_hours ist;
    schlaegt das fehl, bleibt die letzte Kopie in Gebrauch.
    Gibt die Liste der vorhandenen Dateien zurueck.
    """
    files = []
    max_age = min(max_age_hours, JOYN_REFRESH_HOURS) * 3600
    for region in regions:
        if region not in JOYN_TENANTS:
            continue
        path = JOYN_EPG_FILE % region
        fresh = os.path.exists(path) and time.time() - os.path.getmtime(path) < max_age
        if force or not fresh:
            try:
                channels, programmes = _write_joyn_xmltv(path, _joyn_live_streams(region))
                log('Joyn-EPG %s: %d Sender, %d Sendungen' % (region, channels, programmes))
            except Exception as e:
                log('Joyn-EPG %s nicht ladbar: %s' % (region, e), xbmc.LOGWARNING)
        if os.path.exists(path) and os.path.getsize(path) > 0:
            files.append(path)
    return files


def freetv_epg_regions():
    """Regionen, fuer die das Joyn-EPG geladen wird (wie das Free-EPG).

    Unabhaengig von Free TV: das Joyn-EPG fuellt auch fuer Vavoo-Sender Luecken.
    """
    if ADDON.getSetting('epg.freetv') == 'false':
        return []
    try:
        return FREE_EPG_REGIONS[int(ADDON.getSetting('epg.builtin.region') or 0)]
    except (ValueError, IndexError):
        return FREE_EPG_REGIONS[0]


# ---------------------------------------------------------------- Erkennung

def _addon_has_vavoo_code(path):
    """Durchsucht die Python-Dateien eines Addons nach Vavoo-Bezug."""
    checked = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d not in ('__pycache__', 'vendor', 'site-packages', '.git')]
        for name in files:
            if not name.endswith('.py'):
                continue
            checked += 1
            if checked > 600:
                return False
            try:
                full = os.path.join(root, name)
                if os.path.getsize(full) > 3 * 1024 * 1024:
                    continue
                with open(full, 'rb') as f:
                    if b'vavoo' in f.read().lower():
                        return True
            except Exception:
                continue
    return False


def _setting_list(key):
    return [a.strip() for a in ADDON.getSetting(key).replace(';', ',').split(',') if a.strip()]


def _setting_paths():
    return [p.strip() for p in ADDON.getSetting('vavoo.paths').split(';') if p.strip().startswith('plugin://')]


def _path_addon(path):
    return path[len('plugin://'):].split('/')[0]


def _is_vavoo(addon, cache, new_cache):
    aid = addon.get('addonid', '')
    key = '%s@%s' % (aid, addon.get('version', ''))
    if key in cache:
        is_vavoo = cache[key]
    else:
        text = ' '.join([aid, addon.get('name', ''), addon.get('summary', ''), addon.get('description', '')])
        is_vavoo = 'vavoo' in text.lower() or _addon_has_vavoo_code(addon.get('path', ''))
    new_cache[key] = is_vavoo
    return is_vavoo


def detect_addons(force=False):
    """Liefert alle aktivierten Video-Plugins mit Vavoo-Funktion.

    Es werden keine festen Addon-IDs vorausgesetzt: entscheidend ist, ob Name,
    Beschreibung oder Programmcode des Addons Vavoo-Bezug haben.
    """
    result = _jsonrpc('Addons.GetAddons', {
        'type': 'xbmc.python.pluginsource', 'enabled': True,
        'properties': ['name', 'path', 'version', 'summary', 'description']})
    cache = {} if force else _read_json(DETECT_FILE, {})
    restrict = _setting_list('vavoo.addons')
    # Addons mit fest eingetragenem Senderordner werden immer genutzt
    forced = set(restrict) | set(_path_addon(p) for p in _setting_paths())
    found = []
    new_cache = {}
    for addon in result.get('addons', []):
        aid = addon.get('addonid', '')
        if aid == ADDON_ID or (restrict and aid not in forced):
            continue
        is_vavoo = aid == LIVETV_ID or _is_vavoo(addon, cache, new_cache)
        if is_vavoo or aid in forced:
            found.append({'id': aid, 'name': clean_label(addon.get('name', aid)), 'version': addon.get('version', '')})
    try:
        _write_json(DETECT_FILE, new_cache)
    except Exception:
        pass
    log('Erkannte Vavoo-Addons: %s' % ', '.join(a['id'] for a in found))
    return found


# ---------------------------------------------------------------- Crawling

def _list_dir(path):
    result = _jsonrpc('Files.GetDirectory', {
        'directory': path, 'media': 'video', 'properties': ['thumbnail', 'title']})
    return result.get('files') or []


def _region_re():
    try:
        regions = FREE_EPG_REGIONS[int(ADDON.getSetting('epg.builtin.region') or 0)]
    except (ValueError, IndexError):
        regions = FREE_EPG_REGIONS[0]
    return re.compile('|'.join(REGION_RES[r] for r in regions), re.I)


def _prefer(subfolders):
    """Waehlt aus einer Ordnerebene die relevanten Ordner aus.

    - gibt es einen Sammelordner ("Alles"), reicht dieser
    - gibt es Laenderordner der eingestellten Region, nur diese
    - sonst alle (Struktur des Addons unbekannt)
    """
    every = [(l, u) for l, u in subfolders if ALL_RE.search(l)]
    if every:
        return every[:1]
    if ADDON.getSetting('vavoo.region') != 'false':
        region_re = _region_re()
        regional = [(l, u) for l, u in subfolders if region_re.search(l)]
        if regional:
            return regional
    return subfolders


def _crawl_addon(addon, progress=None, explicit_paths=None, budget=ADDON_TIME_BUDGET):
    """Sammelt abspielbare Live-Eintraege eines Addons ueber JSON-RPC."""
    aid = addon['id']
    started = time.time()
    channels = []
    seen_urls = set()
    visited = set()
    queue = [(p, 1, True) for p in explicit_paths] if explicit_paths else [('plugin://%s/' % aid, 0, False)]
    folders = 0

    while queue:
        path, depth, matched = queue.pop(0)
        if path in visited or depth > MAX_DEPTH or folders >= MAX_FOLDERS:
            continue
        if time.time() - started > budget:
            log('%s: Zeitbudget erreicht, Abbruch nach %d Ordnern' % (aid, folders), xbmc.LOGWARNING)
            break
        if xbmc.Monitor().abortRequested():
            break
        visited.add(path)
        folders += 1
        if progress:
            progress(addon['name'], len(channels))
        items = _list_dir(path)

        subfolders = []
        for item in items:
            label = clean_label(item.get('label') or item.get('title') or '')
            url = item.get('file') or ''
            if not label or not url.startswith('plugin://'):
                continue
            if item.get('filetype') == 'directory':
                if EXCLUDE_RE.search(label):
                    continue
                subfolders.append((label, url))
            elif matched and url not in seen_urls:
                seen_urls.add(url)
                channels.append({'name': label, 'url': url, 'logo': item.get('thumbnail') or '', 'addon': aid})

        if matched:
            queue.extend((u, depth + 1, True) for l, u in _prefer(subfolders))
            continue
        vavoo = [(l, u) for l, u in subfolders if 'vavoo' in l.lower()]
        live = vavoo or [(l, u) for l, u in subfolders if LIVE_RE.search(l)]
        if live:
            queue.extend((u, depth + 1, True) for l, u in _prefer(live))
        else:
            queue.extend((u, depth + 1, False) for l, u in subfolders if NAV_RE.search(l))

    log('%s: %d Sender aus %d Ordnern' % (aid, len(channels), folders))
    return channels


def _freetv_addon():
    """Free TV (plugin.video.free.tv) als Senderquelle, sobald es installiert und aktiv ist.

    Keine Einstellung noetig: die Live-Sender werden direkt aus dessen Live-Bereich gelesen.
    """
    if not xbmc.getCondVisibility('System.AddonIsEnabled(%s)' % FREETV_ID):
        return None
    try:
        name = xbmcaddon.Addon(FREETV_ID).getAddonInfo('name')
    except Exception:
        name = FREETV_LABEL
    return {'id': FREETV_ID, 'name': name, 'version': '', 'paths': [FREETV_LIVE]}


def _livetv_module(name):
    root = xbmcaddon.Addon(LIVETV_ID).getAddonInfo('path')
    if not root:
        raise ImportError('liveTv-Add-on-Pfad fehlt')
    library = os.path.join(xbmcvfs.translatePath(root), 'lib')
    modules = {}

    def scoped_import(module_name, globals=None, locals=None, fromlist=(), level=0):
        if level == 0 and module_name in ('utils', 'tv_categories', 'tv_favorites', 'tv_model'):
            return load(module_name)
        return builtins.__import__(module_name, globals, locals, fromlist, level)

    def load(module_name):
        if module_name not in modules:
            path = os.path.join(library, module_name + '.py')
            module = ModuleType('_livetvplus_provider_' + module_name)
            module.__file__ = path
            # Das fremde utils ist nicht das LiveTV+-utils. Keine globalen Importpfade oder .pyc-Dateien aendern.
            module.__dict__['__builtins__'] = dict(vars(builtins), __import__=scoped_import)
            with open(path, 'rb') as f:
                exec(compile(f.read(), path, 'exec'), module.__dict__)
            modules[module_name] = module
        return modules[module_name]

    return load(name)


def _geil_call(operation, *args):
    module = _livetv_module('tv_geil')
    try:
        return getattr(module, operation)(*args)
    except module.GeilError as error:
        raise ValueError('Geil.to-Anfrage fehlgeschlagen') from error


def stream_provider(url):
    if url and url.startswith(LIVETV_STREAM_PREFIX):
        provider, _, _ = url[len(LIVETV_STREAM_PREFIX):].partition('/')
        return LIVETV_PROVIDERS.get(provider)
    return None


def is_freetv_live_stream(url):
    if not url.startswith('plugin://%s/' % FREETV_ID):
        return False
    params = parse_qs(urlsplit(url).query)
    return params.get('action') == ['play'] and params.get('kind') == ['live']


def stream_source_label(url):
    return FREETV_LABEL if is_freetv_live_stream(url) else stream_provider(url)


def resolve_for_playback(url):
    """Gibt Kodi-fertige URLs unveraendert zurueck; loest direkte Katalogeintraege auf."""
    if not url or not url.startswith(LIVETV_STREAM_PREFIX):
        return url
    provider, _, raw_url = url[len(LIVETV_STREAM_PREFIX):].partition('/')
    try:
        if not raw_url or provider not in LIVETV_PROVIDERS:
            raise ValueError('Ungueltige Stream-Referenz')
        if provider == 'vavoo':
            stream = _livetv_module('vjlive')._resolve_vavoo_url(unquote(raw_url))
        else:
            stream = _geil_call('resolve', unquote(raw_url), 10)
        if not isinstance(stream, str) or not stream.startswith(('https://', 'http://')):
            raise ValueError('Ungueltige Stream-Adresse')
        return stream
    except PROVIDER_ERRORS as error:
        label = LIVETV_PROVIDERS.get(provider, 'liveTv')
        log('%s: Stream konnte nicht aufgeloest werden (%s)' % (label, type(error).__name__), xbmc.LOGERROR)
        xbmcgui.Dialog().notification(HEADING, '%s: Stream konnte nicht aufgeloest werden' % label,
                                      xbmcgui.NOTIFICATION_ERROR)
        return None


def _livetv_channels(previous, progress):
    channels = []
    for provider, label in LIVETV_PROVIDERS.items():
        progress(label, 0)
        found = []
        seen = set()
        try:
            if provider == 'vavoo':
                module = _livetv_module('vjlive')
                module._fetch_vavoo_catalog()
                groups = module.groups
            else:
                groups = _geil_call('fetch')
            for _, group in _prefer([(g.split('Geil:', 1)[-1], g) for g in groups]):
                for name, items in groups[group].items():
                    name = clean_label(name)
                    for item in items:
                        raw_url = item.get('url')
                        if not name or not isinstance(raw_url, str) or not raw_url or raw_url in seen:
                            continue
                        seen.add(raw_url)
                        found.append({'name': name, 'url': LIVETV_STREAM_PREFIX + provider + '/' + quote(raw_url, safe=''),
                                      'logo': item.get('logo') or '', 'addon': LIVETV_ID})
        except PROVIDER_ERRORS as error:
            log('%s: Katalog konnte nicht gelesen werden (%s)' % (label, type(error).__name__), xbmc.LOGWARNING)
            found = []
        if not found:
            found = [ch for ch in previous if stream_provider(ch['url']) == label]
            if found:
                log('%s: behalte %d Sender aus dem Cache' % (label, len(found)), xbmc.LOGWARNING)
        channels.extend(found)
    return channels


def sync(force=False, silent=False):
    """Erkennt Vavoo-Addons und aktualisiert den Sender-Cache.

    Gibt (addons, channels) zurueck. Ohne kompatible Addons bleibt der Guide
    unveraendert lauffaehig.
    """
    _ensure_profile()
    addons = detect_addons(force=force)
    freetv = _freetv_addon()
    if freetv:
        addons.append(freetv)
    paths = _setting_paths()
    dialog = None
    if not silent:
        dialog = xbmcgui.DialogProgressBG()
        dialog.create(HEADING, 'Suche Vavoo-Sender ...')

    def progress(name, count):
        if dialog:
            dialog.update(0, HEADING, '%s: %d Sender' % (name, count))

    channels = []
    report = []
    budget = BACKGROUND_TIME_BUDGET if silent else ADDON_TIME_BUDGET
    old = {}
    for ch in _read_json(CACHE_FILE, {}).get('channels', []):
        old.setdefault(ch.get('addon'), []).append(ch)
    try:
        for addon in addons:
            own = addon.get('paths') or [p for p in paths if p.startswith('plugin://%s/' % addon['id'])]
            if addon['id'] == LIVETV_ID and not own:
                found = _livetv_channels(old.get(LIVETV_ID, []), progress)
            else:
                try:
                    found = _crawl_addon(addon, progress, own or None, budget)
                except Exception as e:
                    log('%s: Fehler beim Auslesen: %s' % (addon['id'], e), xbmc.LOGERROR)
                    found = []
                if not found and old.get(addon['id']):
                    # Zeitueberschreitung/Netzfehler: letzte funktionierende Liste behalten
                    found = old[addon['id']]
                    log('%s: keine Sender gelesen, behalte %d aus dem Cache' % (addon['id'], len(found)), xbmc.LOGWARNING)
            report.append({'id': addon['id'], 'name': addon['name'], 'count': len(found)})
            channels.extend(found)
    finally:
        if dialog:
            dialog.close()

    data = {'version': CACHE_VERSION, 'time': time.time(), 'addons': report, 'channels': channels}
    _write_json(CACHE_FILE, data)
    _write_ini(channels)
    if not silent:
        if channels:
            msg = '%d Sender aus %d Addon(s)' % (len(channels), len([r for r in report if r['count']]))
        elif addons:
            msg = 'Vavoo-Addon gefunden, aber keine Sender lesbar'
        else:
            msg = 'Kein Vavoo-Addon installiert'
        xbmcgui.Dialog().notification(HEADING, msg, xbmcgui.NOTIFICATION_INFO, 4000, False)
    return report, channels


def _write_ini(channels):
    """Alle Vavoo-Streams als Alternativen fuer 'Stream waehlen' bereitstellen."""
    sections = {}
    for ch in channels:
        name = re.sub(r'[\[\]=:]', ' ', ch['name']).strip()
        if not name:
            continue
        streams = sections.setdefault(ch['addon'], {})
        key, n = name, 2
        while key in streams:
            key = '%s #%d' % (name, n)
            n += 1
        streams[key] = ch['url']
    lines = ['# Automatisch erzeugt von Live TV+ (Vavoo-Erkennung). Nicht bearbeiten.', '']
    for aid in sorted(sections):
        lines.append('[%s]' % aid)
        lines.extend('%s=%s' % (k, v) for k, v in sections[aid].items())
        lines.append('')
    tmp = INI_FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    os.replace(tmp, INI_FILE)


def cached_channels(max_age_hours=None):
    data = _read_json(CACHE_FILE, {})
    if data.get('version') != CACHE_VERSION:
        return None, 0
    age = time.time() - data.get('time', 0)
    if max_age_hours is not None and age > max_age_hours * 3600:
        return None, data.get('time', 0)
    return data.get('channels', []), data.get('time', 0)


def ensure_cache():
    """Sender-Cache beim ersten Abspielen (oder wenn veraltet) still aufbauen."""
    channels, _ = cached_channels(refresh_hours())
    if channels is None:
        sync(silent=True)


def refresh_hours():
    try:
        return [6, 12, 24, 48][int(ADDON.getSetting('vavoo.refresh') or 1)]
    except (ValueError, IndexError):
        return 12


_MATCH_INDEX = {'mtime': None, 'channels': {}, 'names': {}}


def matching_streams(title, exclude=()):
    """Vavoo-Streams fuer einen Sendernamen, z.B. als Ersatz wenn m3u/MAC ausfaellt.

    Gibt [(addon_id, anzeige_label, stream_url), ...] zurueck. Nutzt nur den Cache
    (kein Netzwerk, kein Durchsuchen), damit die Wiedergabe nicht verzoegert wird.
    """
    if not title:
        return []
    try:
        mtime = os.path.getmtime(CACHE_FILE)
    except OSError:
        return []
    if _MATCH_INDEX['mtime'] != mtime:
        data = _read_json(CACHE_FILE, {})
        index = {}
        for ch in data.get('channels', []):
            key = normalize(ch.get('name', ''))
            if key and ch.get('url'):
                index.setdefault(key, []).append(ch)
        _MATCH_INDEX.update(mtime=mtime, channels=index,
                            names=dict((a['id'], a['name']) for a in data.get('addons', [])))
    key = normalize(title)
    found = _MATCH_INDEX['channels'].get(key) or []
    if not found and key.endswith('hd'):
        found = _MATCH_INDEX['channels'].get(key[:-2]) or []
    result = []
    seen = set(exclude)
    for ch in found:
        if ch['url'] in seen:
            continue
        seen.add(ch['url'])
        addon_name = stream_source_label(ch['url']) or _MATCH_INDEX['names'].get(ch['addon'], ch['addon'])
        result.append((ch['addon'], '%s - %s' % (addon_name, ch['name']), ch['url']))
    return result


def get_channels(force=False):
    """Sender aus Cache, bei Bedarf neu einlesen. Fehler fuehren nie zum Abbruch."""
    if ADDON.getSetting('vavoo.enabled') == 'false':
        return []
    try:
        channels, _ = cached_channels(None if not force else 0)
        if force or channels is None:
            _, channels = sync(force=force, silent=False)
        else:
            fresh, _ = cached_channels(refresh_hours())
            if fresh is None:
                _, channels = sync(silent=False)
        return channels or []
    except Exception as e:
        log('Vavoo-Sender konnten nicht geladen werden: %s' % e, xbmc.LOGERROR)
        return []


# ---------------------------------------------------------------- EPG

def _iter_epg(path):
    try:
        for event, elem in ElementTree.iterparse(path, events=('end',)):
            if elem.tag in ('channel', 'programme'):
                yield elem
    except ElementTree.ParseError as e:
        log('EPG-Datei fehlerhaft (%s): %s' % (path, e), xbmc.LOGWARNING)


def _channel_xml(cid, name, logo, stream):
    parts = ['<channel id=%s>' % quoteattr(cid), '<display-name>%s</display-name>' % escape(name)]
    if logo:
        parts.append('<icon src=%s/>' % quoteattr(logo))
    if stream:
        parts.append('<stream>%s</stream>' % escape(stream))
    parts.append('</channel>\n')
    return ''.join(parts)


def _read_epg_channels(paths):
    """Liest die <channel>-Eintraege (bis zum ersten <programme>) mehrerer XMLTV-Dateien."""
    entries = []
    for path in paths:
        if not path or not os.path.exists(path):
            continue
        for elem in _iter_epg(path):
            if elem.tag == 'programme':
                break
            cid = elem.get('id') or ''
            names = [n.text for n in elem.findall('display-name') if n.text]
            icon = elem.find('icon')
            entries.append({'id': cid, 'name': names[0] if names else cid,
                            'logo': icon.get('src') if icon is not None else '',
                            'keys': [k for k in [normalize(n) for n in names] +
                                     [normalize(re.sub(r'\.[a-z]{2}$', '', cid))] if k]})
            elem.clear()
    return entries


def build_combined_epg(epg_files, channels, vavoo_only=True):
    """Erzeugt die Zusatzquelle livetv_epg.xml (Grundeinstellung).

    - channels: Vavoo-/Free-TV-Sender, werden per Namen dem Free-/Joyn-EPG zugeordnet
      und mit <stream> (plugin://-URL) eingetragen
    - vavoo_only=False: zusaetzlich alle EPG-Sender ohne Stream auflisten
    Eigene XMLTV-Quellen und M3U-Listen spielen hier keine Rolle; sie kommen erst beim
    Import hinzu, ohne die hier erzeugten Sender zu veraendern.
    Gibt eine Signatur der Senderliste zurueck.
    """
    by_norm = {}
    epg_channels = []
    for entry in _read_epg_channels(epg_files):
        # Gleicher Sender in mehreren Quellen (z.B. Free-EPG und Joyn): die erste Quelle gewinnt
        if any(key in by_norm for key in entry['keys']):
            continue
        epg_channels.append(entry)
        for key in entry['keys']:
            by_norm.setdefault(key, entry)

    out_channels = []
    streams_by_id = {}
    unmatched = []
    for ch in channels or []:
        key = normalize(ch['name'])
        entry = by_norm.get(key) or (by_norm.get(key[:-2]) if key.endswith('hd') else None)
        if entry:
            streams_by_id.setdefault(entry['id'], (ch, entry))
        else:
            unmatched.append(ch)

    if channels and vavoo_only:
        for cid, (ch, entry) in streams_by_id.items():
            out_channels.append((cid, clean_label(ch['name']) or entry['name'], ch['logo'] or entry['logo'], ch['url']))
    else:
        seen_ids = set()
        for entry in epg_channels:
            if entry['id'] in seen_ids:
                continue
            seen_ids.add(entry['id'])
            match = streams_by_id.get(entry['id'])
            out_channels.append((entry['id'], entry['name'], entry['logo'], match[0]['url'] if match else ''))
    seen = set()
    for ch in unmatched:
        key = normalize(ch['name'])
        if key in seen:
            continue
        seen.add(key)
        cid = 'vavoo.%s' % (key or hashlib.md5(ch['url'].encode('utf-8')).hexdigest()[:10])
        out_channels.append((cid, ch['name'], ch['logo'], ch['url']))
    out_channels = sort_channels(out_channels, name_of=lambda c: c[1])
    used_ids = set(c[0] for c in out_channels)

    _ensure_profile()
    tmp = COMBINED_EPG + '.tmp'
    written = set()
    # Programmes that ended long ago only slow down the import; keep ~1 day for catch-up.
    # Compared as plain "YYYYmmddHHMMSS" strings, the 30 h margin covers any timezone offset.
    cutoff = (datetime.datetime.utcnow() - datetime.timedelta(hours=30)).strftime('%Y%m%d%H%M%S')
    with open(tmp, 'w', encoding='utf-8') as out:
        out.write('<?xml version="1.0" encoding="UTF-8"?>\n<tv generator-info-name="Live TV+">\n')
        for c in out_channels:
            out.write(_channel_xml(*c))
        for path in epg_files:
            if not path or not os.path.exists(path):
                continue
            for elem in _iter_epg(path):
                if elem.tag == 'programme':
                    cid = elem.get('channel')
                    sig = (cid, elem.get('start'))
                    stop = (elem.get('stop') or '')[:14]
                    if cid in used_ids and sig not in written and not (stop.isdigit() and stop < cutoff):
                        written.add(sig)
                        elem.tail = '\n'
                        out.write(ElementTree.tostring(elem, encoding='unicode'))
                elem.clear()
        out.write('</tv>\n')
    os.replace(tmp, COMBINED_EPG)
    signature = hashlib.md5('|'.join('%s=%s' % (c[0], c[3]) for c in out_channels).encode('utf-8')).hexdigest()
    log('Live TV+ Quelle: %d Sender, %d Sendungen' % (len(out_channels), len(written)))
    return signature


# ---------------------------------------------------------------- VOD

def find_vod_addons():
    """Installierte xStream/xStreamer-Addons (ohne feste ID-Annahme)."""
    custom = ADDON.getSetting('vod.addon').strip()
    result = _jsonrpc('Addons.GetAddons', {'type': 'xbmc.python.pluginsource', 'enabled': True,
                                           'properties': ['name']})
    found = []
    for addon in result.get('addons', []):
        aid = addon.get('addonid', '')
        name = clean_label(addon.get('name', aid))
        if (custom and aid == custom) or (not custom and re.search(r'xstream', aid + ' ' + name, re.I)):
            found.append((aid, name))
    return found


def open_vod():
    addons = find_vod_addons()
    if not addons:
        xbmcgui.Dialog().notification(HEADING, 'xStream / xStreamer ist nicht installiert oder deaktiviert',
                                      xbmcgui.NOTIFICATION_WARNING, 5000)
        return False
    if len(addons) > 1:
        idx = xbmcgui.Dialog().select('VOD-Addon waehlen', ['%s  (%s)' % (n, a) for a, n in addons])
        if idx < 0:
            return False
        aid = addons[idx][0]
    else:
        aid = addons[0][0]
    xbmc.executebuiltin('ActivateWindow(Videos,plugin://%s/,return)' % aid)
    return True


def show_report():
    data = _read_json(CACHE_FILE, {})
    addons = detect_addons()
    lines = ['[B]Erkannte Vavoo-Addons[/B]']
    if not addons:
        lines.append('Keine. Live TV+ nutzt nur das EPG und eigene Streams.')
    counts = dict((a['id'], a['count']) for a in data.get('addons', []))
    for a in addons:
        lines.append('- %s (%s, v%s): %s Sender' % (a['name'], a['id'], a['version'], counts.get(a['id'], 'noch nicht gelesen')))
    if data.get('time'):
        lines.append('')
        lines.append('Letzte Aktualisierung: %s' % time.strftime('%d.%m.%Y %H:%M', time.localtime(data['time'])))
    vod = find_vod_addons()
    lines.append('')
    lines.append('[B]VOD-Addons[/B]: %s' % (', '.join('%s (%s)' % (n, a) for a, n in vod) or 'keins gefunden'))
    if ADDON.getSetting('epg.freetv') != 'false':
        lines.append('')
        regions = freetv_epg_regions()
        if not regions:
            status = 'aus'
        else:
            status = []
            for region in regions:
                path = JOYN_EPG_FILE % region
                if os.path.exists(path):
                    status.append('%s (Stand %s)' % (region, time.strftime('%d.%m. %H:%M', time.localtime(os.path.getmtime(path)))))
                else:
                    status.append('%s (noch nicht geladen)' % region)
            status = ', '.join(status)
        lines.append('[B]Joyn-EPG[/B]: %s' % status)
    try:
        import online_logos
        lines.append('')
        lines.append('[B]Online-Logos[/B]: %d Sender im Index' % online_logos.index_size())
    except Exception:
        pass
    xbmcgui.Dialog().textviewer(HEADING, '\n'.join(lines))


THEME_COLORS = {
    'program.background.color': '[COLOR ff000000]livetvblack[/COLOR]',
    'timebar.color': '[COLOR ffd4af37]livetvgold[/COLOR]',
    'epg.focus.color': '[COLOR ffffffff]white[/COLOR]',
    'epg.nofocus.color': '[COLOR ffffffff]white[/COLOR]',
    'categories.background.color': '[COLOR ff1e1e1e]livetvdark[/COLOR]',
}


def apply_theme():
    """Setzt das Live TV+ Farbschema (fuer Installationen mit alten gespeicherten Farben)."""
    for key, value in THEME_COLORS.items():
        ADDON.setSetting(key, value)
    xbmcgui.Dialog().notification(HEADING, 'Farbschema Rot/Gold/Schwarz gesetzt',
                                  xbmcgui.NOTIFICATION_INFO, 3000, False)


def _browse_folder(aid, name):
    """Laesst den Nutzer im Addon zum Senderordner navigieren (nur Ordner, nichts wird abgespielt)."""
    stack = [('plugin://%s/' % aid, name)]
    while stack:
        path, title = stack[-1]
        xbmc.executebuiltin('ActivateWindow(busydialognocancel)')
        try:
            items = _list_dir(path)
        finally:
            xbmc.executebuiltin('Dialog.Close(busydialognocancel)')
        folders = []
        playable = 0
        for item in items:
            label = clean_label(item.get('label') or item.get('title') or '')
            url = item.get('file') or ''
            if not label or not url.startswith('plugin://'):
                continue
            if item.get('filetype') == 'directory':
                if not EXCLUDE_RE.search(label):
                    folders.append((label, url))
            else:
                playable += 1
        entries = ['[COLOR ffd4af37][B]>> Diesen Ordner verwenden (%d Sender)[/B][/COLOR]' % playable]
        entries += ['[ %s ]' % l for l, u in folders]
        entries.append('<< Zurueck' if len(stack) > 1 else '<< Abbrechen')
        choice = xbmcgui.Dialog().select('%s: %s' % (name, title), entries)
        if choice < 0 or choice == len(entries) - 1:
            stack.pop()
        elif choice == 0:
            return path
        else:
            stack.append((folders[choice - 1][1], folders[choice - 1][0]))
    return None


def choose_addon():
    """Einstellungen: Vavoo-Addon(s) und optional deren Senderordner selbst festlegen."""
    # offenen Einstellungsdialog schliessen, sonst ueberschreibt er die Aenderungen beim Verlassen
    xbmc.executebuiltin('Dialog.Close(addonsettings,true)')
    xbmc.sleep(300)
    dialog = xbmcgui.Dialog()
    result = _jsonrpc('Addons.GetAddons', {'type': 'xbmc.python.pluginsource', 'content': 'video', 'enabled': True,
                                           'properties': ['name', 'path', 'version', 'summary', 'description']})
    cache = _read_json(DETECT_FILE, {})
    addons = []
    for addon in result.get('addons', []):
        if addon.get('addonid') == ADDON_ID:
            continue
        addons.append((addon['addonid'], clean_label(addon.get('name', addon['addonid'])), _is_vavoo(addon, cache, {})))
    addons.sort(key=lambda a: (not a[2], a[1].lower()))
    current = _setting_list('vavoo.addons')
    paths = _setting_paths()

    mode = dialog.select('Vavoo-Addon fuer die TV-Liste', [
        'Automatisch erkennen (empfohlen)  [%s]' % (', '.join(n for a, n, v in addons if v) or 'keins gefunden'),
        'Addons selbst auswaehlen ...  [%s]' % (', '.join(current) or 'automatisch'),
        'Senderordner in einem Addon festlegen ...  [%d gesetzt]' % len(paths),
        'Feste Senderordner loeschen'])
    changed = False
    if mode == 0:
        ADDON.setSetting('vavoo.addons', '')
        changed = True
    elif mode == 1:
        if not addons:
            dialog.ok(HEADING, 'Es ist kein aktiviertes Video-Addon installiert.')
        else:
            labels = ['%s%s  (%s)' % (n, '  [COLOR ffd4af37][Vavoo][/COLOR]' if v else '', a) for a, n, v in addons]
            pre = [i for i, (a, n, v) in enumerate(addons) if (a in current if current else v)]
            sel = dialog.multiselect('Addons fuer die TV-Liste (Vavoo markiert)', labels, preselect=pre)
            if sel is not None:
                ADDON.setSetting('vavoo.addons', ','.join(addons[i][0] for i in sel))
                changed = True
    elif mode == 2 and addons:
        i = dialog.select('Addon mit dem Senderordner', ['%s%s' % (n, '  [Vavoo]' if v else '') for a, n, v in addons])
        if i >= 0:
            path = _browse_folder(addons[i][0], addons[i][1])
            if path:
                paths = [p for p in paths if p != path] + [path]
                ADDON.setSetting('vavoo.paths', ';'.join(paths))
                changed = True
    elif mode == 3 and paths:
        ADDON.setSetting('vavoo.paths', '')
        changed = True

    if changed and dialog.yesno(HEADING, 'Auswahl gespeichert. Sender jetzt neu einlesen?'):
        resync()
    xbmc.executebuiltin('Addon.OpenSettings(%s)' % ADDON_ID)


def resync():
    sync(force=True)
    try:
        os.remove(COMBINED_EPG)
    except OSError:
        pass
    xbmcgui.Dialog().notification(HEADING, 'Senderliste wird beim naechsten Start neu aufgebaut',
                                  xbmcgui.NOTIFICATION_INFO, 4000, False)


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'sync'
    if arg == 'report':
        show_report()
    elif arg == 'vod':
        open_vod()
    elif arg == 'theme':
        apply_theme()
    elif arg == 'choose':
        choose_addon()
    else:
        resync()
