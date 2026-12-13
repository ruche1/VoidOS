#!/usr/bin/env python3
"""VoidOS app icons, macOS style: a squircle with depth and a small illustration per app.

Only plain SVG (gradients, opacity, paths) so Qt, GTK and Plasma all draw them the same.
Writes usr/share/voidos/apps/<name>.svg, the Apps/Launchpad icon and the glass trash.
Usage: gen-appicons.py OVERLAY
"""
import math, os, shutil, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'
APPS = os.path.join(ROOT, 'usr/share/voidos/apps')
ICONS = os.path.join(ROOT, 'usr/share/voidos/icons')
PLACES = [os.path.join(ROOT, f'usr/share/icons/{t}/scalable/places') for t in ('VoidOS', 'VoidOS-Light')]
for d in [APPS, ICONS] + PLACES:
    os.makedirs(d, exist_ok=True)

# squircle (continuous-corner square) on the 128 grid, 8..120
def superellipse(cx, cy, r, n=5.0, steps=120, y_max=None):
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        c, s = math.cos(t), math.sin(t)
        x = cx + r * math.copysign(abs(c) ** (2 / n), c)
        y = cy + r * math.copysign(abs(s) ** (2 / n), s)
        if y_max is not None:
            y = min(y, y_max)
        pts.append(f'{x:.2f} {y:.2f}')
    return 'M' + ' L'.join(pts) + ' Z'


SQ = superellipse(64, 64, 56)                 # Apple-like continuous corners
TOP = superellipse(64, 64, 56, y_max=56)      # its upper part (gloss)


def lin(id_, c1, c2, x1=0, y1=0, x2=0, y2=1, o1=1, o2=1):
    return (f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{c1}" stop-opacity="{o1}"/><stop offset="1" stop-color="{c2}" stop-opacity="{o2}"/></linearGradient>')


def rad(id_, c1, c2, cx=0.5, cy=0.5, r=0.5, o1=1, o2=1):
    return (f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">'
            f'<stop offset="0" stop-color="{c1}" stop-opacity="{o1}"/><stop offset="1" stop-color="{c2}" stop-opacity="{o2}"/></radialGradient>')


def icon(name, bg, art, defs='', plate=True):
    """bg: (top, bottom) colours of the squircle. art: SVG drawn on top."""
    d = (lin('bg', bg[0], bg[1]) + lin('gloss', '#FFFFFF', '#FFFFFF', o1=0.35, o2=0)
         + lin('edge', '#FFFFFF', '#FFFFFF', o1=0.55, o2=0.08) + defs)
    body = ''
    if plate:
        body = (f'<path d="{SQ}" fill="#000" fill-opacity="0.18" transform="translate(0 3)"/>'
                f'<path d="{SQ}" fill="url(#bg)"/>')
    body += art
    if plate:
        body += (f'<path d="{TOP}" fill="url(#gloss)"/>'
                 f'<path d="{SQ}" fill="none" stroke="url(#edge)" stroke-width="1.6"/>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
           f'<defs>{d}</defs>{body}</svg>')
    open(os.path.join(APPS, f'{name}.svg'), 'w').write(svg)


def gear(cx, cy, r_out, r_in, teeth, hole):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        r = r_out if i % 4 in (1, 2) else r_in
        pts.append(f'{cx + r * math.cos(a):.2f} {cy + r * math.sin(a):.2f}')
    p = 'M' + ' L'.join(pts) + ' Z'
    p += f' M{cx + hole} {cy} A{hole} {hole} 0 1 0 {cx - hole} {cy} A{hole} {hole} 0 1 0 {cx + hole} {cy} Z'
    return p


# ---------------------------------------------------------------- the icons
# Файлы: a light folder over a darker back, on blue
icon('files', ('#7CC4FF', '#2E7BEA'),
     '<path d="M26 44 C26 39 29 36 34 36 H52 L59 43 H94 C99 43 102 46 102 51 V88 C102 93 99 96 94 96 H34 C29 96 26 93 26 88 Z" fill="#1E5FC0" fill-opacity="0.55"/>'
     '<path d="M24 54 C24 49 27 47 32 47 H96 C101 47 104 49 104 54 V88 C104 94 101 97 96 97 H32 C27 97 24 94 24 88 Z" fill="url(#fo)"/>'
     '<path d="M24 54 C24 49 27 47 32 47 H96 C101 47 104 49 104 54 V58 H24 Z" fill="#FFFFFF" fill-opacity="0.45"/>',
     lin('fo', '#EAF5FF', '#B9DCFF'))

# Терминал: graphite window with a glowing prompt
icon('terminal', ('#3A3B44', '#121217'),
     '<rect x="18" y="20" width="92" height="14" rx="5" fill="#FFFFFF" fill-opacity="0.08"/>'
     '<circle cx="27" cy="27" r="2.6" fill="#FF6B5E"/><circle cx="35" cy="27" r="2.6" fill="#FFC14A"/><circle cx="43" cy="27" r="2.6" fill="#4CD964"/>'
     '<path d="M30 54 L46 66 L30 78" fill="none" stroke="#7CFFB2" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
     '<path d="M54 80 H78" stroke="#ECEAF6" stroke-width="6" stroke-linecap="round"/>')

# Калькулятор: dark body, display, grey keys and an orange column
keys = ''
for r in range(3):
    for c in range(4):
        col = '#FF9F0A' if c == 3 else ('#A5A5AA' if r == 0 else '#505057')
        keys += f'<circle cx="{34 + c * 20}" cy="{62 + r * 18}" r="7.5" fill="{col}"/>'
icon('calculator', ('#3C3C42', '#16161A'),
     '<rect x="24" y="24" width="80" height="22" rx="6" fill="#0B0B0E"/>'
     '<path d="M82 30 V40 M76 35 H88" stroke="#ECEAF6" stroke-width="3" stroke-linecap="round"/>' + keys)

# Текст: a sheet of paper with ruled lines and an orange pencil
icon('text', ('#FFFFFF', '#E9E6EF'),
     f'<path d="{superellipse(64, 64, 56, y_max=32)}" fill="#FFCC4D"/>'
     + ''.join(f'<path d="M28 {48 + i * 12} H100" stroke="#C9C4D6" stroke-width="2"/>' for i in range(5))
     + '<g transform="rotate(-38 80 74)"><rect x="52" y="68" width="52" height="12" rx="2" fill="#FF9A5C"/>'
     '<path d="M104 68 L116 74 L104 80 Z" fill="#F5D7B5"/><path d="M112 72 L116 74 L112 76 Z" fill="#3A3A40"/>'
     '<rect x="46" y="68" width="8" height="12" rx="2" fill="#E57373"/></g>')

# Мониторинг: dark screen with a grid and a bright activity line
grid = ''.join(f'<path d="M22 {40 + i * 14} H106" stroke="#FFFFFF" stroke-opacity="0.07" stroke-width="1.5"/>' for i in range(5))
icon('monitor', ('#1E2A2E', '#0A1012'),
     grid + '<path d="M22 86 L38 80 L48 88 L60 56 L72 74 L82 48 L94 64 L106 58 V100 H22 Z" fill="url(#mf)"/>'
     '<path d="M22 86 L38 80 L48 88 L60 56 L72 74 L82 48 L94 64 L106 58" fill="none" stroke="#4CF2C2" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>',
     lin('mf', '#4CF2C2', '#4CF2C2', o1=0.35, o2=0))

# Снимок экрана: viewfinder corners and a shutter dot on silver
icon('screenshot', ('#F4F4F8', '#C9C9D3'),
     '<path d="M30 46 V32 H44 M84 32 H98 V46 M98 82 V96 H84 M44 96 H30 V82" fill="none" stroke="#3A3A44" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
     '<circle cx="64" cy="64" r="15" fill="url(#lens)"/><circle cx="64" cy="64" r="15" fill="none" stroke="#2C2C34" stroke-width="3"/>'
     '<circle cx="59" cy="59" r="4" fill="#FFFFFF" fill-opacity="0.7"/>',
     rad('lens', '#6FA8FF', '#1E3C7A', 0.4, 0.35, 0.7))

# Фото: a rosette of six translucent colour petals on white
petals = ''
cols = ['#FF5E57', '#FF9F0A', '#FFD60A', '#34C759', '#32ADE6', '#AF52DE']
for i, c in enumerate(cols):
    a = math.radians(i * 60 - 90)
    petals += f'<ellipse cx="{64 + 17 * math.cos(a):.1f}" cy="{64 + 17 * math.sin(a):.1f}" rx="12" ry="22" fill="{c}" fill-opacity="0.78" transform="rotate({i * 60} {64 + 17 * math.cos(a):.1f} {64 + 17 * math.sin(a):.1f})"/>'
icon('photos', ('#FFFFFF', '#EDEBF2'), petals)

# Архивы: a cardboard box with tape
icon('archives', ('#F7EBDD', '#E2CDB4'),
     '<path d="M24 46 L64 30 L104 46 L64 62 Z" fill="#E0A96D"/>'
     '<path d="M24 46 V88 L64 104 V62 Z" fill="#C98A4B"/><path d="M104 46 V88 L64 104 V62 Z" fill="#B0743A"/>'
     '<path d="M44 38 L84 54 V66 L44 50 Z" fill="#F4E3C8" fill-opacity="0.9"/>')

# Браузер: a deep-blue sphere with a white globe and an orbiting spark
icon('browser', ('#5AC8FA', '#0A5AD6'),
     '<circle cx="64" cy="64" r="34" fill="url(#sph)"/>'
     '<circle cx="64" cy="64" r="34" fill="none" stroke="#FFFFFF" stroke-opacity="0.9" stroke-width="3"/>'
     '<path d="M30 64 H98 M64 30 C50 44 50 84 64 98 C78 84 78 44 64 30" fill="none" stroke="#FFFFFF" stroke-opacity="0.85" stroke-width="3"/>'
     '<ellipse cx="64" cy="64" rx="48" ry="16" fill="none" stroke="#FFB27A" stroke-width="3" transform="rotate(-24 64 64)"/>'
     '<circle cx="104" cy="46" r="5" fill="#FFE3C8"/>',
     rad('sph', '#7FD3FF', '#1450B8', 0.38, 0.32, 0.75))

# Магазин: a bag with a star, VoidOS violet-to-blue
icon('store', ('#7C8CFF', '#4A3FD6'),
     '<path d="M44 48 C44 34 52 28 64 28 C76 28 84 34 84 48" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round"/>'
     '<path d="M30 46 H98 L92 98 C91 102 88 104 84 104 H44 C40 104 37 102 36 98 Z" fill="#FFFFFF"/>'
     '<path d="M64 58 L69 69 L81 70 L72 78 L75 90 L64 84 L53 90 L56 78 L47 70 L59 69 Z" fill="url(#st)"/>',
     lin('st', '#FFB27A', '#FF5C7A'))

# Обои: a photo landscape — dusk sky, sun, two mountain ridges and a lake
icon('wallpapers', ('#FFB86B', '#7A5CFF'),
     '<circle cx="80" cy="50" r="13" fill="#FFF1C9"/>'
     '<circle cx="80" cy="50" r="20" fill="#FFF1C9" fill-opacity="0.25"/>'
     '<path d="M8 92 L38 56 L56 74 L74 52 L120 96 V120 H8 Z" fill="#3B2C8F" fill-opacity="0.75"/>'
     '<path d="M8 100 L30 80 L50 94 L80 70 L120 102 V120 H8 Z" fill="#241A5E"/>'
     '<path d="M8 104 H120 V120 H8 Z" fill="url(#lake)"/>'
     '<path d="M70 108 H90 M64 113 H96" stroke="#FFF1C9" stroke-opacity="0.6" stroke-width="2" stroke-linecap="round"/>',
     lin('lake', '#6C7BFF', '#2A1F6E'))

# Настройки: a machined silver gear
icon('settings', ('#D8DAE2', '#8E909C'),
     f'<path d="{gear(64, 64, 40, 32, 12, 13)}" fill="url(#gm)" fill-rule="evenodd"/>'
     f'<path d="{gear(64, 64, 24, 19, 8, 8)}" fill="#6E707C" fill-rule="evenodd"/>'
     '<circle cx="64" cy="64" r="34" fill="none" stroke="#FFFFFF" stroke-opacity="0.25" stroke-width="2"/>',
     lin('gm', '#5B5D69', '#2E3038'))

# Обновления: circular arrows on green
icon('updates', ('#5EE39A', '#16A34A'),
     '<path d="M92 56 A29 29 0 0 0 40 46" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round"/>'
     '<path d="M36 72 A29 29 0 0 0 88 82" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round"/>'
     '<path d="M30 34 L38 50 L54 42 Z" fill="#FFFFFF"/><path d="M98 94 L90 78 L74 86 Z" fill="#FFFFFF"/>')

# Установить VoidOS: a down arrow into a tray
icon('installer', ('#B9A6FF', '#FF9A5C'),
     '<path d="M64 26 V70 M48 56 L64 72 L80 56" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
     '<path d="M30 78 V92 C30 96 32 98 36 98 H92 C96 98 98 96 98 92 V78" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')

# Bluetooth
icon('bluetooth', ('#4FA3FF', '#1450D8'),
     '<path d="M48 44 L80 76 L64 92 V36 L80 52 L48 84" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>')

# Эмодзи
icon('emoji', ('#FFE680', '#FFB300'),
     '<circle cx="64" cy="64" r="34" fill="url(#face)"/>'
     '<ellipse cx="52" cy="56" rx="4.5" ry="7" fill="#5A3A10"/><ellipse cx="76" cy="56" rx="4.5" ry="7" fill="#5A3A10"/>'
     '<path d="M46 72 C52 86 76 86 82 72" fill="none" stroke="#5A3A10" stroke-width="5" stroke-linecap="round"/>',
     rad('face', '#FFF3B0', '#FFC53D', 0.4, 0.35, 0.7))

# Сменить тему: day and night halves
icon('theme', ('#3A3F7A', '#14162E'),
     '<path d="M64 34 A30 30 0 0 0 64 94 Z" fill="#FFD27A"/>'
     '<path d="M64 34 A30 30 0 0 1 64 94 Z" fill="#E9E6F7"/>'
     '<circle cx="76" cy="54" r="5" fill="#B9B4D6"/><circle cx="72" cy="76" r="3.5" fill="#B9B4D6"/>'
     + ''.join(f'<path d="M{64 + 36 * math.cos(math.radians(a)):.1f} {64 + 36 * math.sin(math.radians(a)):.1f} '
               f'L{64 + 44 * math.cos(math.radians(a)):.1f} {64 + 44 * math.sin(math.radians(a)):.1f}" '
               f'stroke="#FFD27A" stroke-width="4" stroke-linecap="round"/>' for a in (120, 150, 180, 210, 240)))

# Корзина: a frosted glass bin without a plate, like the macOS trash
trash = ('<path d="M34 34 H94 L88 110 C87.5 114 85 116 81 116 H47 C43 116 40.5 114 40 110 Z" fill="url(#tg)"/>'
         '<path d="M34 34 H94 L88 110 C87.5 114 85 116 81 116 H47 C43 116 40.5 114 40 110 Z" fill="none" stroke="#FFFFFF" stroke-opacity="0.7" stroke-width="2"/>'
         + ''.join(f'<path d="M{x} 44 L{x + (x - 64) * 0.06:.1f} 106" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="2.4"/>' for x in (48, 56, 64, 72, 80))
         + '<rect x="30" y="26" width="68" height="10" rx="5" fill="url(#tl)"/>')
icon('trash', ('#000000', '#000000'), trash,
     lin('tg', '#F2F4FA', '#B9BECC', o1=0.85, o2=0.75) + lin('tl', '#FFFFFF', '#C9CDD8'), plate=False)

# Приложения (Launchpad): nine coloured tiles on frosted glass
tiles = ''
tc = ['#FF5E57', '#FF9F0A', '#FFD60A', '#34C759', '#32ADE6', '#5856D6', '#AF52DE', '#FF2D55', '#8E8E93']
for i, c in enumerate(tc):
    tiles += f'<rect x="{30 + (i % 3) * 24}" y="{30 + (i // 3) * 24}" width="18" height="18" rx="5.5" fill="{c}"/>'
icon('launchpad', ('#F2F3F8', '#C4C7D4'), tiles)
shutil.copy(os.path.join(APPS, 'launchpad.svg'), os.path.join(ICONS, 'launchpad.svg'))

# the dock's trash comes from the icon theme
for d in PLACES:
    for n in ('user-trash', 'user-trash-full'):
        shutil.copy(os.path.join(APPS, 'trash.svg'), os.path.join(d, f'{n}.svg'))
print('app icons in', APPS)
