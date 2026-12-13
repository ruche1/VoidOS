#!/usr/bin/env python3
"""VoidOS window frames for KWin (Aurorae): macOS-like titlebar, coloured buttons on the left.
Makes two frames: VoidOS (dark «Космос») and VoidOSLight (light «Рассвет»)."""
import json, os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'

# name: active title, inactive title, active border, inactive border, text, inactive text, sleeping button, glyph
THEMES = {
    'VoidOS':      ('#1C1E40', '#15172F', '#34325E', '#24233F', '236,234,246', '138,133,173', '#4A4870', '#2A1406'),
    'VoidOSLight': ('#ECEDF4', '#F4F5FA', '#D2D3E0', '#E0E1EA', '20,22,46', '120,118,150', '#C9C8D8', '#3A1A08'),
}
R, T = 12, 36   # corner radius, title height

GLYPH = {'close': 'M5.2 5.2L10.8 10.8M10.8 5.2L5.2 10.8', 'minimize': 'M4.8 8H11.2',
         'maximize': 'M5.5 10.5L5.5 6.5L9.5 10.5ZM10.5 5.5L10.5 9.5L6.5 5.5Z',
         'restore': 'M5.5 10.5L5.5 6.5L9.5 10.5ZM10.5 5.5L10.5 9.5L6.5 5.5Z'}
COL = {'close': ('#FF9A5C', '#FFB07A'), 'minimize': ('#8E7CFF', '#A99BFF'),
       'maximize': ('#6A6790', '#8A87B0'), 'restore': ('#6A6790', '#8A87B0')}


OP = 0.80   # title bar alpha (0.9.6): the desktop shows through a little, like macOS toolbars


def frame(prefix, title, border):
    # nine-slice pieces; the window content covers everything inside the 1px border
    tl = (f'<path d="M0 {T} V{R} A{R} {R} 0 0 1 {R} 0 H{R} V{T} Z" fill="{title}" fill-opacity="{OP}"/>'
          f'<path d="M0.5 {T} V{R} A{R-0.5} {R-0.5} 0 0 1 {R} 0.5" fill="none" stroke="{border}"/>')
    p = [
        f'<g id="{prefix}-topleft">{tl}</g>',
        f'<g id="{prefix}-top"><rect x="{R}" y="0" width="1" height="{T}" fill="{title}" fill-opacity="{OP}"/><rect x="{R}" y="0" width="1" height="1" fill="{border}"/></g>',
        f'<g id="{prefix}-topright" transform="translate({2*R+1},0) scale(-1,1)">{tl}</g>',
        f'<g id="{prefix}-left"><rect x="0" y="{T}" width="{R}" height="1" fill="{title}" /><rect x="0" y="{T}" width="1" height="1" fill="{border}"/></g>',
        f'<g id="{prefix}-center"><rect x="{R}" y="{T}" width="1" height="1" fill="{title}"/></g>',
        f'<g id="{prefix}-right"><rect x="{R+1}" y="{T}" width="{R}" height="1" fill="{title}" /><rect x="{2*R}" y="{T}" width="1" height="1" fill="{border}"/></g>',
        f'<g id="{prefix}-bottomleft"><rect x="0" y="{T+1}" width="{R}" height="{R}" fill="{title}" /><rect x="0" y="{T+1}" width="1" height="{R}" fill="{border}"/><rect x="0" y="{T+R}" width="{R}" height="1" fill="{border}"/></g>',
        f'<g id="{prefix}-bottom"><rect x="{R}" y="{T+1}" width="1" height="{R}" fill="{title}" /><rect x="{R}" y="{T+R}" width="1" height="1" fill="{border}"/></g>',
        f'<g id="{prefix}-bottomright"><rect x="{R+1}" y="{T+1}" width="{R}" height="{R}" fill="{title}" /><rect x="{2*R}" y="{T+1}" width="1" height="{R}" fill="{border}"/><rect x="{R+1}" y="{T+R}" width="{R}" height="1" fill="{border}"/></g>',
    ]
    return ''.join(p)


def button(name, sleeping, glyph):
    base, hover = COL[name]
    g = GLYPH[name]
    style = (f'fill="{glyph}" stroke="none"' if name in ('maximize', 'restore')
             else f'fill="none" stroke="{glyph}" stroke-width="1.4" stroke-linecap="round"')

    def circ(eid, color, with_glyph):
        gl = f'<path d="{g}" {style} fill-opacity="0.75" stroke-opacity="0.75"/>' if with_glyph else ''
        return (f'<g id="{eid}"><rect x="0" y="0" width="16" height="16" fill="none"/>'
                f'<circle cx="8" cy="8" r="6.5" fill="{color}"/>{gl}</g>')
    body = (circ('active-center', base, False) + circ('hover-center', hover, True) + circ('pressed-center', base, True)
            + circ('inactive-center', sleeping, False) + circ('deactivated-center', sleeping, False))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16">{body}</svg>'


def generate(name, title_a, title_i, border_a, border_i, text_a, text_i, sleeping, glyph):
    D = os.path.join(ROOT, 'usr/share/aurorae/themes', name)
    os.makedirs(D, exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{2*R+1}" height="{T+R+1}">'
           + frame('decoration', title_a, border_a) + frame('decoration-inactive', title_i, border_i)
           + ''.join(f'<g id="decoration-maximized-{e}"><rect x="0" y="0" width="1" height="{T}" fill="{title_a}" fill-opacity="{OP}"/></g>'
                     for e in ('top', 'center'))
           + '</svg>')
    open(f'{D}/decoration.svg', 'w').write(svg)
    for b in ('close', 'minimize', 'maximize', 'restore'):
        open(f'{D}/{b}.svg', 'w').write(button(b, sleeping, glyph))
    open(f'{D}/{name}rc', 'w').write(f"""[General]
ActiveTextColor={text_a},255
InactiveTextColor={text_i},255
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=150
UseTextShadow=false
Shadow=false
EnableBlurBehind=true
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
    label = 'VoidOS' if name == 'VoidOS' else 'VoidOS (светлая)'
    open(f'{D}/metadata.desktop', 'w').write(f"""[Desktop Entry]
Name={label}
Comment=Рамка окон VoidOS
X-KDE-PluginInfo-Author=VoidOS
X-KDE-PluginInfo-Name={name}
X-KDE-PluginInfo-Version=0.5
X-KDE-PluginInfo-License=GPL
X-Plasma-API=javascript
X-KDE-ServiceTypes=KWin/Decoration
""")
    json.dump({'KPlugin': {'Id': name, 'Name': label, 'Description': 'Рамка окон VoidOS', 'License': 'GPL',
                           'Version': '0.5'}, 'X-Plasma-API': 'javascript'},
              open(f'{D}/metadata.json', 'w'), ensure_ascii=False)
    print('aurorae theme in', D)


for n, cols in THEMES.items():
    generate(n, *cols)
