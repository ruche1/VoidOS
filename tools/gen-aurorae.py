#!/usr/bin/env python3
"""VoidOS window decoration for KWin (Aurorae): macOS-like titlebar, traffic-light buttons on the left."""
import os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'
D = os.path.join(ROOT, 'usr/share/aurorae/themes/VoidOS')
os.makedirs(D, exist_ok=True)

THEMES = {'': ('#1C1E40', '#15172F', '#34325E', '#24233F')}   # active title, inactive title, active border, inactive border
R, T = 12, 36   # corner radius, title height

def frame(prefix, title, border):
    # nine-slice pieces; client covers everything inside the 1px border
    p = []
    p.append(f'<g id="{prefix}-topleft"><path d="M0 {T} V{R} A{R} {R} 0 0 1 {R} 0 H{R} V{T} Z" fill="{title}"/>'
             f'<path d="M0.5 {T} V{R} A{R-0.5} {R-0.5} 0 0 1 {R} 0.5" fill="none" stroke="{border}"/></g>')
    p.append(f'<g id="{prefix}-top"><rect x="{R}" y="0" width="1" height="{T}" fill="{title}"/><rect x="{R}" y="0" width="1" height="1" fill="{border}"/></g>')
    p.append(f'<g id="{prefix}-topright" transform="translate({2*R+1},0) scale(-1,1)"><path d="M0 {T} V{R} A{R} {R} 0 0 1 {R} 0 H{R} V{T} Z" fill="{title}"/>'
             f'<path d="M0.5 {T} V{R} A{R-0.5} {R-0.5} 0 0 1 {R} 0.5" fill="none" stroke="{border}"/></g>')
    p.append(f'<g id="{prefix}-left"><rect x="0" y="{T}" width="{R}" height="1" fill="{title}" fill-opacity="0"/><rect x="0" y="{T}" width="1" height="1" fill="{border}"/></g>')
    p.append(f'<g id="{prefix}-center"><rect x="{R}" y="{T}" width="1" height="1" fill="{title}"/></g>')
    p.append(f'<g id="{prefix}-right"><rect x="{R+1}" y="{T}" width="{R}" height="1" fill="{title}" fill-opacity="0"/><rect x="{2*R}" y="{T}" width="1" height="1" fill="{border}"/></g>')
    p.append(f'<g id="{prefix}-bottomleft"><rect x="0" y="{T+1}" width="{R}" height="{R}" fill="{title}" fill-opacity="0"/><rect x="0" y="{T+1}" width="1" height="{R}" fill="{border}"/><rect x="0" y="{T+R}" width="{R}" height="1" fill="{border}"/></g>')
    p.append(f'<g id="{prefix}-bottom"><rect x="{R}" y="{T+1}" width="1" height="{R}" fill="{title}" fill-opacity="0"/><rect x="{R}" y="{T+R}" width="1" height="1" fill="{border}"/></g>')
    p.append(f'<g id="{prefix}-bottomright"><rect x="{R+1}" y="{T+1}" width="{R}" height="{R}" fill="{title}" fill-opacity="0"/><rect x="{2*R}" y="{T+1}" width="1" height="{R}" fill="{border}"/><rect x="{R+1}" y="{T+R}" width="{R}" height="1" fill="{border}"/></g>')
    return ''.join(p)

title_a, title_i, border_a, border_i = THEMES['']
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{2*R+1}" height="{T+R+1}">'
       + frame('decoration', title_a, border_a) + frame('decoration-inactive', title_i, border_i)
       # maximized: square, no border
       + ''.join(f'<g id="decoration-maximized-{e}"><rect x="0" y="0" width="1" height="{T}" fill="{title_a}"/></g>' for e in ('top', 'center'))
       + '</svg>')
open(f'{D}/decoration.svg', 'w').write(svg)

GLYPH = {'close': 'M5.2 5.2L10.8 10.8M10.8 5.2L5.2 10.8', 'minimize': 'M4.8 8H11.2',
         'maximize': 'M5.5 10.5L5.5 6.5L9.5 10.5ZM10.5 5.5L10.5 9.5L6.5 5.5Z', 'restore': 'M5.5 10.5L5.5 6.5L9.5 10.5ZM10.5 5.5L10.5 9.5L6.5 5.5Z'}
COL = {'close': ('#FF9A5C', '#FFB07A'), 'minimize': ('#8E7CFF', '#A99BFF'), 'maximize': ('#6A6790', '#8A87B0'), 'restore': ('#6A6790', '#8A87B0')}

def button(name):
    base, hover = COL[name]
    g = GLYPH[name]
    fill_glyph = 'fill="#2A1406" stroke="none"' if name in ('maximize', 'restore') else 'fill="none" stroke="#2A1406" stroke-width="1.4" stroke-linecap="round"'
    def circ(eid, color, glyph):
        gl = f'<path d="{g}" {fill_glyph} fill-opacity="0.75" stroke-opacity="0.75"/>' if glyph else ''
        return f'<g id="{eid}"><rect x="0" y="0" width="16" height="16" fill="none"/><circle cx="8" cy="8" r="6.5" fill="{color}"/>{gl}</g>'
    body = (circ('active-center', base, False) + circ('hover-center', hover, True) + circ('pressed-center', base, True)
            + circ('inactive-center', '#4A4870', False) + circ('deactivated-center', '#3A3858', False))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16">{body}</svg>'

for b in ('close', 'minimize', 'maximize', 'restore'):
    open(f'{D}/{b}.svg', 'w').write(button(b))

open(f'{D}/VoidOSrc', 'w').write(f"""[General]
ActiveTextColor=236,234,246,255
InactiveTextColor=138,133,173,255
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=150
UseTextShadow=false
Shadow=false
ActiveHighlightColor=255,154,92,255
InactiveHighlightColor=74,72,112,255

[Layout]
BorderLeft=1
BorderRight=1
BorderBottom=1
TitleEdgeTop=0
TitleEdgeBottom=0
TitleEdgeLeft=14
TitleEdgeRight=14
TitleBorderLeft=8
TitleBorderRight=8
TitleHeight={T}
ButtonWidth=16
ButtonHeight=16
ButtonSpacing=6
ButtonMarginTop=10
ExplicitButtonSpacer=10
PaddingTop=0
PaddingBottom=0
PaddingLeft=0
PaddingRight=0
TitleEdgeTopMaximized=0
TitleEdgeBottomMaximized=0
TitleEdgeLeftMaximized=14
TitleEdgeRightMaximized=14
""")
open(f'{D}/metadata.desktop', 'w').write("""[Desktop Entry]
Name=VoidOS
Comment=Рамка окон VoidOS
X-KDE-PluginInfo-Author=VoidOS
X-KDE-PluginInfo-Name=VoidOS
X-KDE-PluginInfo-Version=0.4
X-KDE-PluginInfo-License=GPL
X-Plasma-API=javascript
X-KDE-ServiceTypes=KWin/Decoration
""")
open(f'{D}/metadata.json', 'w').write('{"KPlugin": {"Id": "VoidOS", "Name": "VoidOS", "Description": "Рамка окон VoidOS", "License": "GPL", "Version": "0.4"}, "X-Plasma-API": "javascript"}\n')
print('aurorae theme in', D)
