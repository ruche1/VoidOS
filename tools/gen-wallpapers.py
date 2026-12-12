#!/usr/bin/env python3
"""VoidOS wallpapers (SVG, scale to any screen): Космос, Рассвет, Закат, Глубина, Сияние."""
import os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'
D = os.path.join(ROOT, 'usr/share/voidos/wallpapers')
os.makedirs(D, exist_ok=True)

STARS = [(120, 420, 1.2), (340, 90, 1), (610, 130, 1.4), (760, 60, 1), (1400, 120, 1.2), (1300, 380, 1), (470, 300, 1),
         (80, 200, 1.2), (980, 40, 1), (220, 330, .8), (860, 210, .8), (540, 40, .9), (1100, 150, .8), (300, 240, 1.1)]

# name: sky top, sky bottom, moon, moon opacity, wave1, wave2, wave3, line, stars colour (None = no stars)
W = {
    'cosmos': ('#0A0E1F', '#0A0E1F', '#151A3A', 1, '#141B3D', '#1C2250', '#2A2156', '#FF9A5C', '#C9C4F0'),
    'dawn':   ('#F3E9F4', '#FBE3D2', '#FFD2B0', .9, '#E9DDF5', '#DCCDF0', '#CBB8EA', '#F2803A', None),
    'sunset': ('#1B1035', '#7A2E4A', '#FF9A5C', .85, '#3A1A4A', '#2B1640', '#1B1035', '#FFD2B0', '#F7D9C9'),
    'deep':   ('#061420', '#0B2233', '#0F3048', 1, '#0C2940', '#0A2236', '#081A2B', '#5CE1C5', '#BFE9F2'),
    'aurora': ('#08101F', '#101833', '#162040', 1, '#121C3A', '#18204A', '#20184A', '#8E7CFF', '#D9D2FF'),
}

for name, (top, bot, moon, mop, w1, w2, w3, line, star) in W.items():
    stars = ''
    if star:
        stars = f'<g fill="{star}">' + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in STARS) + '</g>'
    aurora = ''
    if name == 'aurora':
        aurora = ('<path d="M-50 330 C 250 180, 520 380, 820 230 S 1250 120, 1500 260" fill="none" stroke="#5CE1C5" '
                  'stroke-opacity="0.18" stroke-width="60"/><path d="M-50 380 C 260 250, 540 420, 840 290 S 1260 200, 1500 320" '
                  'fill="none" stroke="#8E7CFF" stroke-opacity="0.16" stroke-width="40"/>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="2560" height="1600" viewBox="0 0 1440 900">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs>
<rect width="1440" height="900" fill="url(#sky)"/>{aurora}
<circle cx="1180" cy="260" r="300" fill="{moon}" fill-opacity="{mop}"/>
<path d="M0 520 C 260 420, 460 640, 760 540 S 1200 360, 1440 470 L1440 900 L0 900 Z" fill="{w1}"/>
<path d="M0 600 C 300 520, 520 700, 820 610 S 1220 470, 1440 560" fill="none" stroke="{line}" stroke-opacity="0.45" stroke-width="2"/>
<path d="M0 640 C 320 560, 540 740, 860 650 S 1240 520, 1440 610 L1440 900 L0 900 Z" fill="{w2}"/>
<path d="M0 720 C 280 660, 600 800, 900 720 S 1260 640, 1440 700 L1440 900 L0 900 Z" fill="{w3}"/>
{stars}
</svg>
'''
    open(os.path.join(D, f'{name}.svg'), 'w').write(svg)
print('wallpapers in', D)
