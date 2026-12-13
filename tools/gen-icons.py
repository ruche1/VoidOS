#!/usr/bin/env python3
"""Generate VoidOS SVG icons into an overlay tree: line icons, folder icons, window buttons."""
import os, shutil, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'
ICONS = os.path.join(ROOT, 'usr/share/voidos/icons')
PLACES = os.path.join(ROOT, 'usr/share/icons/VoidOS/scalable/places')
OB = os.path.join(ROOT, 'usr/share/themes/VoidOS/openbox-3')
for d in (ICONS, PLACES, OB):
    os.makedirs(d, exist_ok=True)

I = {
    'files': 'M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z',
    'web': 'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M3 12h18M12 3a14 14 0 0 1 0 18a14 14 0 0 1 0-18',
    'pulse': 'M3 12h4l3-7 4 14 3-7h4',
    'calc': 'M5 3h14v18H5zM8 7h8M8 12h2M14 12h2M8 16h2M14 16h2',
    'gear': 'M9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9L7 7M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1',
    'term': 'M4 6l6 6-6 6M12 18h8',
    'notes': 'M6 3h9l4 4v14H6zM9 12h7M9 16h5',
    'store': 'M5 8h14l-1 12H6zM9 8a3 3 0 0 1 6 0',
    'wifi': 'M2 9a15 15 0 0 1 20 0M5 12.5a10 10 0 0 1 14 0M8.5 16a5 5 0 0 1 7 0M11 19a1 1 0 1 0 2 0a1 1 0 1 0-2 0',
    'power': 'M12 3v9M6.3 7a8 8 0 1 0 11.4 0',
    'search': 'M4 11a7 7 0 1 0 14 0a7 7 0 1 0-14 0M20 20l-4-4',
    'volume': 'M4 9h4l5-4v14l-5-4H4zM16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11',
    'chat': 'M4 5h11v8H9l-3 3v-3H4zM15 9h5v8h-2v3l-3-3h-5v-2',
    'arrow': 'M5 12h14M13 6l6 6-6 6',
    'moon': 'M20 14A8 8 0 1 1 10 4a6 6 0 0 0 10 10z',
    'reboot': 'M20 12a8 8 0 1 1-3-6.2M20 4v5h-5',
    'logout': 'M10 4H5v16h5M14 8l4 4-4 4M18 12H9',
    'download': 'M12 4v11M7 10l5 5 5-5M5 20h14',
    'home': 'M3 11l9-7 9 7v9h-6v-6H9v6H3z',
    'game': 'M6 9h12a4 4 0 0 1 0 8c-2 0-3-2-6-2s-4 2-6 2a4 4 0 0 1 0-8zM8 11v4M6 13h4',
    'music': 'M9 18V5l11-2v13M3 18a3 3 0 1 0 6 0a3 3 0 1 0-6 0M14 16a3 3 0 1 0 6 0a3 3 0 1 0-6 0',
    'work': 'M4 7h16v12H4zM9 7V4h6v3',
    'brush': 'M4 20l4-1 11-11-3-3L5 16zM14 6l3 3',
    'code': 'M8 7l-5 5 5 5M16 7l5 5-5 5',
    'plane': 'M21 4L3 11l6 2 2 6 3-4 5 4z',
    'record': 'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M8 12a4 4 0 1 0 8 0a4 4 0 1 0-8 0',
    'palette': 'M12 3a9 9 0 1 0 0 18c1.1 0 1.6-.8 1.6-1.6 0-.5-.2-.8-.5-1.2-.3-.3-.5-.7-.5-1.2 0-.9.7-1.6 1.6-1.6H16a5 5 0 0 0 5-5c0-4-4-7.4-9-7.4zM7.5 12a1 1 0 1 0 0.1 0M10 8a1 1 0 1 0 0.1 0M14.5 8a1 1 0 1 0 0.1 0',
    'display': 'M3 5h18v11H3zM9 20h6M12 16v4',
    'keyboard': 'M3 7h18v10H3zM7 11h.01M11 11h.01M15 11h.01M8 14h8',
    'user': 'M8 8a4 4 0 1 0 8 0a4 4 0 1 0-8 0M4 20a8 8 0 0 1 16 0',
    'clock': 'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M12 7v5l3 2',
    'info': 'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M12 11v5M12 8h.01',
    'camera': 'M4 8h3l2-3h6l2 3h3v11H4zM9 13a3 3 0 1 0 6 0a3 3 0 1 0-6 0',
    'image': 'M4 5h16v14H4zM4 16l5-5 4 4 3-3 4 4M15 9h.01',
    'box': 'M4 8l8-4 8 4v9l-8 4-8-4zM4 8l8 4 8-4M12 12v9',
    'bluetooth': 'M7 7l10 10-5 4V3l5 4L7 17',
    'smile': 'M3 12a9 9 0 1 0 18 0a9 9 0 1 0-18 0M8.5 14a4.5 4.5 0 0 0 7 0M9 9.5h.01M15 9.5h.01',
    'trash': 'M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13M10 11v6M14 11v6',
}
COLORS = {'w': '#ECEAF6', 'o': '#FF9A5C', 'v': '#8E7CFF', 'd': '#2A1406'}
for n, d in I.items():
    for ck, c in COLORS.items():
        with open(f'{ICONS}/{n}-{ck}.svg', 'w') as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{d}"/></svg>')

G = {'documents': 'M26 30h12M26 36h12M26 42h8', 'download': 'M32 28v14M26 36l6 6 6-6',
     'music': 'M29 44a3 3 0 1 1 0-1V30l10-2v12', 'pictures': 'M24 44l6-7 4 4 3-3 5 6zM36 32a2 2 0 1 0 0.1 0',
     'videos': 'M26 30h10v12H26zM36 34l6-3v10l-6-3', 'templates': 'M27 29h10v14H27zM30 34h4',
     'publicshare': 'M28 36a3 3 0 1 0 0.1 0M38 30a3 3 0 1 0 0.1 0M38 42a3 3 0 1 0 0.1 0M30 35l6-3M30 37l6 3',
     'desktop': 'M24 30h16v10H24zM29 44h6', 'remote': 'M24 36h16M32 28a10 10 0 0 1 0 16a10 10 0 0 1 0-16',
     'home': 'M24 36l8-7 8 7v8h-5v-5h-6v5h-5z'}


def folder(back, front, g):
    p = f'<path d="{g}" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>' if g else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f'<path d="M6 14a4 4 0 0 1 4-4h14l5 5h25a4 4 0 0 1 4 4v30a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="{back}"/>'
            f'<path d="M6 22a4 4 0 0 1 4-4h44a4 4 0 0 1 4 4v27a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="{front}"/>{p}</svg>')


V, O = ('#5B4BC4', '#8E7CFF'), ('#C9673A', '#FF9A5C')
FOLDERS = {'folder': (V, ''), 'inode-directory': (V, ''), 'folder-open': (V, ''), 'folder-documents': (V, G['documents']),
           'folder-download': (O, G['download']), 'folder-music': (V, G['music']), 'folder-pictures': (V, G['pictures']),
           'folder-videos': (V, G['videos']), 'folder-templates': (V, G['templates']), 'folder-publicshare': (V, G['publicshare']),
           'folder-desktop': (V, G['desktop']), 'user-desktop': (V, G['desktop']), 'folder-remote': (V, G['remote']),
           'user-home': (O, G['home']), 'folder-home': (O, G['home'])}
for n, (c, g) in FOLDERS.items():
    with open(f'{PLACES}/{n}.svg', 'w') as f:
        f.write(folder(c[0], c[1], g))

# VoidOS-Light: the same folders on top of Papirus-Light, whose tray and panel icons are dark,
# so they stay visible on the light «Рассвет» theme
LIGHT = os.path.join(ROOT, 'usr/share/icons/VoidOS-Light')
os.makedirs(f'{LIGHT}/scalable/places', exist_ok=True)
with open(f'{LIGHT}/index.theme', 'w') as f:
    f.write('[Icon Theme]\nName=VoidOS Light\nComment=VoidOS icons (folders) on top of Papirus Light\n'
            'Inherits=Papirus-Light,Adwaita,hicolor\nDirectories=scalable/places\n\n'
            '[scalable/places]\nSize=64\nMinSize=8\nMaxSize=512\nType=Scalable\nContext=Places\n')


def dot(name, color, r):
    with open(f'{OB}/{name}', 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"><circle cx="8" cy="8" r="{r}" fill="{color}"/></svg>\n')


for s in ('active', 'inactive'):
    c, v, g = ('#FF9A5C', '#8E7CFF', '#6A6790') if s == 'active' else ('#4A4870',) * 3
    dot(f'close-{s}.svg', c, 6.5); dot(f'iconify-{s}.svg', v, 6.5); dot(f'max-{s}.svg', g, 6.5); dot(f'max_toggled-{s}.svg', g, 6.5)
    dot(f'close_hover-{s}.svg', '#FFB07A', 7.5); dot(f'iconify_hover-{s}.svg', '#A99BFF', 7.5)
    dot(f'max_hover-{s}.svg', '#8A87B0', 7.5); dot(f'max_toggled_hover-{s}.svg', '#8A87B0', 7.5)
    shutil.copy(os.path.join(ROOT, 'usr/share/voidos/logo.svg'), f'{OB}/menu-{s}.svg')
# Launchpad icon: a glass tile with a 3x3 grid of coloured dots
dots = ''.join(f'<rect x="{14 + c * 13}" y="{14 + r * 13}" width="10" height="10" rx="3" fill="{col}"/>'
               for r in range(3) for c in range(3)
               for col in [('#FF9A5C', '#8E7CFF', '#5CE1C5', '#FFC15C', '#ECEAF6', '#FF6F7D', '#6FD3FF', '#A99BFF', '#FFB07A')[r * 3 + c]])
with open(f'{ICONS}/launchpad.svg', 'w') as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2B2463"/>'
            '<stop offset="1" stop-color="#14162E"/></linearGradient></defs>'
            '<rect x="4" y="4" width="56" height="56" rx="14" fill="url(#g)"/>'
            '<rect x="4.5" y="4.5" width="55" height="55" rx="13.5" fill="none" stroke="#FFFFFF" stroke-opacity="0.18"/>'
            + dots + '</svg>')
# App icons: VoidOS squircle tiles with a gradient and a white line glyph
APPS = os.path.join(ROOT, 'usr/share/voidos/apps')
os.makedirs(APPS, exist_ok=True)
TILES = {   # name: (glyph, top colour, bottom colour)
    'files': ('files', '#7C6CFF', '#4B3CC4'), 'terminal': ('term', '#2B2463', '#0F1128'),
    'calculator': ('calc', '#FFB07A', '#F2803A'), 'text': ('notes', '#FFD27A', '#F2A93A'),
    'monitor': ('pulse', '#5CE1C5', '#2FA88E'), 'screenshot': ('camera', '#B4A6FF', '#7C6CFF'),
    'photos': ('image', '#FF8E99', '#F2803A'), 'archives': ('box', '#D9B47F', '#9A6A38'),
    'browser': ('web', '#6FD3FF', '#2F7FD8'), 'store': ('store', '#FF9A5C', '#FF5C7A'),
    'settings': ('gear', '#8A87B0', '#4A4870'), 'updates': ('reboot', '#7FEAD4', '#2FA88E'),
    'installer': ('download', '#A99BFF', '#FF9A5C'), 'bluetooth': ('bluetooth', '#6FB8FF', '#2F6BC4'),
    'emoji': ('smile', '#FFE07A', '#FFB03A'), 'theme': ('moon', '#4A4870', '#14162E'),
    'trash': ('trash', '#9A97C0', '#5A5878'),
}


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02X}' for x, y in zip(a, b))


for name, (g, top, bot) in TILES.items():
    # Liquid-glass tile: deep gradient body, a light bloom in the upper left, a glossy cap,
    # a bright rim that fades downwards, and a white glyph floating over a soft drop shadow
    hi = mix(top, '#FFFFFF', 0.35)
    with open(f'{APPS}/{name}.svg', 'w') as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
                '<defs>'
                f'<linearGradient id="g" x1="0" y1="0" x2="0.25" y2="1"><stop offset="0" stop-color="{top}"/>'
                f'<stop offset="1" stop-color="{bot}"/></linearGradient>'
                f'<radialGradient id="b" cx="0.28" cy="0.18" r="0.75"><stop offset="0" stop-color="{hi}" stop-opacity="0.95"/>'
                f'<stop offset="1" stop-color="{hi}" stop-opacity="0"/></radialGradient>'
                '<linearGradient id="cap" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.42"/>'
                '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>'
                '<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.75"/>'
                '<stop offset="0.45" stop-color="#FFFFFF" stop-opacity="0.12"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.30"/></linearGradient>'
                '<linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
                '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0.82"/></linearGradient>'
                '<linearGradient id="base" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000000" stop-opacity="0"/>'
                '<stop offset="1" stop-color="#000000" stop-opacity="0.22"/></linearGradient>'
                '</defs>'
                # soft contact shadow under the tile
                '<rect x="10" y="14" width="108" height="108" rx="30" fill="#000000" fill-opacity="0.16"/>'
                '<rect x="8" y="8" width="112" height="112" rx="30" fill="url(#g)"/>'
                '<rect x="8" y="8" width="112" height="112" rx="30" fill="url(#b)"/>'
                '<rect x="8" y="64" width="112" height="56" rx="30" fill="url(#base)"/>'
                # glossy cap over the upper half
                '<path d="M8 38 A30 30 0 0 1 38 8 H90 A30 30 0 0 1 120 38 V52 C 96 62, 32 62, 8 52 Z" fill="url(#cap)"/>'
                '<rect x="9" y="9" width="110" height="110" rx="29" fill="none" stroke="url(#rim)" stroke-width="2"/>'
                # glyph: drop shadow, then the glyph itself
                f'<g transform="translate(34 37.5) scale(2.5)" fill="none" stroke="#000000" stroke-opacity="0.22" '
                f'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="{I[g]}"/></g>'
                f'<g transform="translate(34 34) scale(2.5)" fill="none" stroke="url(#gl)" stroke-width="1.9" '
                f'stroke-linecap="round" stroke-linejoin="round"><path d="{I[g]}"/></g></svg>')
# the dock's trash uses the icon theme: give it the VoidOS tile (empty and full look the same)
for n in ('user-trash', 'user-trash-full'):
    shutil.copy(f'{APPS}/trash.svg', f'{PLACES}/{n}.svg')
for n in os.listdir(PLACES):
    shutil.copy(f'{PLACES}/{n}', f'{LIGHT}/scalable/places/{n}')
print('icons generated in', ROOT)
