# -*- coding: utf-8 -*-
#
#  Live TV+ by Brummi (vmod-scripts) - Senderlogos aus Online-Quellen
#
#  Baut einen Index "normalisierter Sendername -> Logo-URL" aus
#  tv-logo/tv-logos (GitHub) und iptv-org auf. Der Index wird im Profil
#  zwischengespeichert und nur alle paar Tage neu geladen. Es werden keine
#  Bilder heruntergeladen; Kodi laedt die URLs selbst in seinen Bildcache.
#
#  This Program is free software; you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation; either version 2, or (at your option)
#  any later version.
#
import json
import os
import re
import time

import requests
import xbmc
import xbmcaddon
import xbmcvfs

ADDON_ID = 'script.tvguide.fullscreen'
ADDON = xbmcaddon.Addon(ADDON_ID)
PROFILE = xbmcvfs.translatePath('special://profile/addon_data/%s/' % ADDON_ID)
INDEX_FILE = os.path.join(PROFILE, 'online_logos.json')
INDEX_VERSION = 1
MAX_AGE = 7 * 24 * 3600
RETRY_AGE = 6 * 3600
TIMEOUT = 60

TVLOGOS_TREE = 'https://api.github.com/repos/tv-logo/tv-logos/git/trees/main?recursive=1'
TVLOGOS_RAW = 'https://raw.githubusercontent.com/tv-logo/tv-logos/main/'
IPTVORG_CHANNELS = 'https://iptv-org.github.io/api/channels.json'
IPTVORG_LOGOS = 'https://iptv-org.github.io/api/logos.json'

# Laender nach Vorrang; nicht gelistete Laender kommen danach
TVLOGOS_COUNTRIES = ['germany', 'austria', 'switzerland', 'international', 'world-europe',
                     'united-kingdom', 'united-states']
IPTVORG_COUNTRIES = ['DE', 'AT', 'CH']

MODE_OFF = '0'
MODE_TVLOGOS = '1'
MODE_ALL = '2'

_INDEX = {'mtime': None, 'data': {}}


def log(msg, level=xbmc.LOGINFO):
    xbmc.log('[%s][logos] %s' % (ADDON_ID, msg), level)


def _keys(name):
    """Normalisierte Schluessel eines Namens: roh und (falls abweichend) ueber Alias aufgeloest."""
    import vavoo
    raw = vavoo.normalize_raw(name)
    resolved = vavoo.ALIASES.get(raw, raw)
    return raw, resolved


def mode():
    return ADDON.getSetting('logos.online') or MODE_ALL


def enabled():
    return mode() != MODE_OFF


def _get_json(url):
    r = requests.get(url, timeout=TIMEOUT, headers={'User-Agent': 'LiveTVPlus/1.0'})
    r.raise_for_status()
    return r.json()


def _offer(index, key, url, score):
    """Traegt eine URL ein, wenn fuer den Schluessel noch nichts Besseres bekannt ist."""
    if not key or not url:
        return
    old = index.get(key)
    if old is None or score < old[0]:
        index[key] = (score, url)


VARIANT_RE = re.compile(r'(^|[-/])(hd|uhd|alt|custom|old|raw|white|black|dark|light)(?=[-/.]|$)')


def _tvlogos(index):
    tree = _get_json(TVLOGOS_TREE).get('tree') or []
    count = 0
    for node in tree:
        path = node.get('path') or ''
        if node.get('type') != 'blob' or not path.startswith('countries/') or not path.lower().endswith('.png'):
            continue
        parts = path.split('/')
        if len(parts) < 3:
            continue
        country = parts[1]
        # "sky-sport/hd/sky-sport-1-hd-alt-de.png": Laenderkuerzel abschneiden, Varianten zaehlen
        stem = re.sub(r'-[a-z]{2,3}$', '', parts[-1][:-4])
        variant = len(VARIANT_RE.findall('/'.join(parts[2:-1] + [stem])))
        try:
            rank = TVLOGOS_COUNTRIES.index(country)
        except ValueError:
            rank = len(TVLOGOS_COUNTRIES)
        score = rank * 10 + variant
        _offer_keys(index, stem.replace('-', ' '), TVLOGOS_RAW + path, score)
        count += 1
    log('tv-logos: %d Logos gelesen' % count)


def _offer_keys(index, name, url, score):
    raw, resolved = _keys(name)
    _offer(index, raw, url, score)
    if resolved != raw:
        _offer(index, resolved, url, score + 1)


def _iptvorg(index):
    channels = _get_json(IPTVORG_CHANNELS)
    logos = _get_json(IPTVORG_LOGOS)
    best = {}
    for logo in logos:
        cid = logo.get('channel')
        url = logo.get('url')
        if not cid or not url or logo.get('feed'):
            continue
        # PNG/SVG bevorzugen, groessere Bilder bevorzugen
        fmt = (logo.get('format') or '').upper()
        score = (0 if fmt in ('PNG', 'SVG') else 1, -(logo.get('width') or 0))
        if cid not in best or score < best[cid][0]:
            best[cid] = (score, url)
    count = 0
    base = (len(TVLOGOS_COUNTRIES) + 1) * 10
    for ch in channels:
        cid = ch.get('id')
        if cid not in best or ch.get('closed') or ch.get('is_nsfw'):
            continue
        country = ch.get('country') or ''
        try:
            rank = IPTVORG_COUNTRIES.index(country)
        except ValueError:
            rank = len(IPTVORG_COUNTRIES)
        score = base + rank * 10
        url = best[cid][1]
        names = [ch.get('name') or ''] + list(ch.get('alt_names') or [])
        for n, name in enumerate(names):
            _offer_keys(index, name, url, score + (1 if n else 0))
        count += 1
    log('iptv-org: %d Sender mit Logo gelesen' % count)


def refresh(force=False):
    """Laedt den Logo-Index neu, wenn er fehlt oder veraltet ist. Fehler sind nie fatal."""
    if not enabled():
        return False
    data = _read()
    age = time.time() - data.get('time', 0)
    usable = data.get('version') == INDEX_VERSION and data.get('mode') == mode() and data.get('index')
    if not force and usable and age < (RETRY_AGE if data.get('failed') else MAX_AGE):
        return False
    index = {}
    failed = False
    try:
        _tvlogos(index)
    except Exception as e:
        log('tv-logos nicht erreichbar: %s' % e, xbmc.LOGWARNING)
        failed = True
    if mode() == MODE_ALL:
        try:
            _iptvorg(index)
        except Exception as e:
            log('iptv-org nicht erreichbar: %s' % e, xbmc.LOGWARNING)
            failed = True
    if not index:
        if data.get('index'):
            data['time'] = time.time()
            data['failed'] = True
            _write(data)
        return False
    _write({'version': INDEX_VERSION, 'mode': mode(), 'time': time.time(), 'failed': failed,
            'index': dict((k, v[1]) for k, v in index.items())})
    log('Logo-Index: %d Eintraege' % len(index))
    return True


def _read():
    try:
        with open(INDEX_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _write(data):
    if not xbmcvfs.exists(PROFILE):
        xbmcvfs.mkdirs(PROFILE)
    tmp = INDEX_FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(tmp, INDEX_FILE)


def _index():
    try:
        mtime = os.path.getmtime(INDEX_FILE)
    except OSError:
        mtime = None
    if mtime is None or _INDEX['mtime'] != mtime:
        _INDEX['mtime'] = mtime
        _INDEX['data'] = _read().get('index') or {}
    return _INDEX['data']


def index_size():
    return len(_index())


def lookup(name):
    """Logo-URL fuer einen Sendernamen oder '' wenn unbekannt. Nutzt nur den Cache."""
    if not name or not enabled():
        return ''
    index = _index()
    if not index:
        return ''
    import vavoo
    key = vavoo.normalize(name)
    candidates = [key]
    if key.endswith('hd'):
        candidates.append(key[:-2])
    # "RTL Television" / "ZDF HD Austria" usw.: zusaetzlich ohne Namenszusatz probieren
    stripped = re.sub(r'(television|fernsehen|channel|austria|deutschland|schweiz)$', '', key)
    if len(stripped) >= 3 and stripped != key:
        candidates.append(stripped)
    for c in candidates:
        url = index.get(c)
        if url:
            return url
    return ''


def ensure_index():
    """Index bei Bedarf laden (blockiert nur beim ersten Mal bzw. bei veraltetem Index)."""
    try:
        refresh()
    except Exception as e:
        log('Logo-Index konnte nicht aktualisiert werden: %s' % e, xbmc.LOGWARNING)
    return bool(_index())


if __name__ == '__main__':
    import xbmcgui
    ok = refresh(force=True)
    count = len(_index())
    xbmcgui.Dialog().notification('Live TV+', 'Logo-Index: %d Sender%s' % (count, '' if ok else ' (nicht aktualisiert)'),
                                  xbmcgui.NOTIFICATION_INFO, 4000, False)
