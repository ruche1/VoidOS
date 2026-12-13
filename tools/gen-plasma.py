#!/usr/bin/env python3
"""VoidOS Plasma style: glass top bar, dock, popups and tooltips.

Colours come from the active colour scheme (VoidOS Космос / Рассвет), so one style
works for both the dark and the light theme. Missing elements fall back to Breeze.
"""
import json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'
BASE = os.path.join(ROOT, 'usr/share/plasma/desktoptheme')

STYLE = '''<defs><style type="text/css" id="current-color-scheme">
.ColorScheme-Text { color:#ECEAF6; }
.ColorScheme-Background { color:#181A36; }
.ColorScheme-Highlight { color:#FF9A5C; }
</style>
<linearGradient id="sv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0.20"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity="0.20"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="1"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<radialGradient id="sc" cx="0" cy="0" r="1" gradientUnits="objectBoundingBox"><stop offset="0" stop-color="#000" stop-opacity="0.20"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
</defs>'''


class Svg:
    def __init__(self):
        self.parts = []
        self.y = 0          # pieces are stacked in rows so they never overlap

    def el(self, eid, w, h, body=''):
        x, y = 0, self.y
        self.y += h + 4
        self.parts.append(f'<g id="{eid}" transform="translate({x},{y})">'
                          f'<rect width="{w}" height="{h}" fill="#000" fill-opacity="0"/>{body}</g>')

    def write(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        W = 400
        open(path, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{self.y}">'
                              + STYLE + ''.join(self.parts) + '</svg>')


def frame(svg, R, fill_op, border_op, margin, prefix='', mask=False, shadow=0, inset=None, highlight=True, rim='text', sheen=0):
    """9-slice rounded glass frame. R corner radius, margins = content padding."""
    p = prefix
    bg = f'class="ColorScheme-Background" fill="currentColor" fill-opacity="{fill_op}"'
    # borders are drawn as filled shapes: strokes would grow the element bounds and make
    # the stretched 1px edge pieces render half-transparent
    if rim == 'white':   # Liquid-Glass rim: always a light edge, in both themes
        bd = f'fill="#FFFFFF" fill-opacity="{border_op}"'
        hl = f'fill="#FFFFFF" fill-opacity="{0.10 if highlight else 0}"'
    else:
        bd = f'class="ColorScheme-Text" fill="currentColor" fill-opacity="{border_op}"'
        hl = f'class="ColorScheme-Text" fill="currentColor" fill-opacity="{0.06 if highlight else 0}"'
    corner = f'M0 {R} A{R} {R} 0 0 1 {R} 0 L{R} {R} Z'
    ring = f'M0 {R} A{R} {R} 0 0 1 {R} 0 L{R} 1 A{R-1} {R-1} 0 0 0 1 {R} Z'
    rot = {'topleft': '', 'topright': f'translate({R},0) scale(-1,1)',
           'bottomleft': f'translate(0,{R}) scale(1,-1)', 'bottomright': f'translate({R},{R}) scale(-1,-1)'}
    # sheen: Liquid-Glass light that fades down from the top edge (top corners + top edge)
    sh = f'<path d="{corner}" fill="url(#sheen)" fill-opacity="{sheen}"/>' if sheen else ''
    for c, tr in rot.items():
        svg.el(p + c, R, R, f'<g transform="{tr}"><path d="{corner}" {bg}/>{sh if c.startswith("top") else ""}<path d="{ring}" {bd}/></g>')
    top_sheen = f'<rect width="1" height="{R}" fill="url(#sheen)" fill-opacity="{sheen}"/>' if sheen else ''
    svg.el(p + 'top', 1, R, f'<rect width="1" height="{R}" {bg}/>{top_sheen}<rect width="1" height="1" {bd}/><rect y="1" width="1" height="1" {hl}/>')
    svg.el(p + 'bottom', 1, R, f'<rect width="1" height="{R}" {bg}/><rect y="{R-1}" width="1" height="1" {bd}/>')
    svg.el(p + 'left', R, 1, f'<rect width="{R}" height="1" {bg}/><rect width="1" height="1" {bd}/>')
    svg.el(p + 'right', R, 1, f'<rect width="{R}" height="1" {bg}/><rect x="{R-1}" width="1" height="1" {bd}/>')
    svg.el(p + 'center', 1, 1, f'<rect width="1" height="1" {bg}/>')
    for side in ('top', 'bottom', 'left', 'right'):
        w, h = (1, margin) if side in ('top', 'bottom') else (margin, 1)
        svg.el(f'{p}hint-{side}-margin', w, h)
        if inset is not None:
            w, h = (1, inset) if side in ('top', 'bottom') else (inset, 1)
            svg.el(f'{p}hint-{side}-inset', w, h)
    if mask:   # where KWin blurs the wallpaper behind the glass
        solid = 'fill="#000"'
        for c, tr in rot.items():
            svg.el(f'{p}mask-{c}', R, R, f'<g transform="{tr}"><path d="{corner}" {solid}/></g>')
        for side, (w, h) in {'top': (1, R), 'bottom': (1, R), 'left': (R, 1), 'right': (R, 1), 'center': (1, 1)}.items():
            svg.el(f'{p}mask-{side}', w, h, f'<rect width="{w}" height="{h}" {solid}/>')
    if shadow:
        S = shadow
        svg.el(f'{p}shadow-top', 1, S, f'<rect width="1" height="{S}" fill="url(#sv)" transform="translate(0,{S}) scale(1,-1)" opacity="0.5"/>')
        svg.el(f'{p}shadow-bottom', 1, S, f'<rect width="1" height="{S}" fill="url(#sv)"/>')
        svg.el(f'{p}shadow-left', S, 1, f'<rect width="{S}" height="1" fill="url(#sh)" transform="translate({S},0) scale(-1,1)" opacity="0.7"/>')
        svg.el(f'{p}shadow-right', S, 1, f'<rect width="{S}" height="1" fill="url(#sh)" opacity="0.7"/>')
        svg.el(f'{p}shadow-center', 1, 1)
        for c, (sx, sy, op) in {'topleft': (-1, -1, .5), 'topright': (1, -1, .5), 'bottomleft': (-1, 1, .7), 'bottomright': (1, 1, .7)}.items():
            tx = S if sx < 0 else 0
            ty = S if sy < 0 else 0
            svg.el(f'{p}shadow-{c}', S, S, f'<rect width="{S}" height="{S}" fill="url(#sc)" opacity="{op}" transform="translate({tx},{ty}) scale({sx},{sy})"/>')
        for side in ('top', 'bottom', 'left', 'right'):
            w, h = (1, S) if side in ('top', 'bottom') else (S, 1)
            svg.el(f'{p}shadow-hint-{side}-margin', w, h)


def build(T, k=1.0, theme_id='voidos', theme_name='VoidOS'):
    """k scales the glass opacity: 1.0 for the dark theme, lower for the light one (0.9.8:
    the light theme is a soft, more see-through mist instead of bright white plates)."""
    # panels: default look, plus edge-specific looks that Plasma picks by panel position:
    #   north- = the top menu bar: almost see-through, no frame, no shadow (macOS Tahoe style)
    #   south- = the dock and the clock: Liquid Glass, big radius, light rim
    #   glass: blur behind is available (translucent/), solid: no blur, e.g. without 3D (plain
    #   widgets/: more opaque, so text stays readable), opaque: no compositing at all
    def panels(kind):
        s = Svg()

        def f(op):
            # 0.9.6: much more see-through, like macOS; without blur only a little denser
            return 1.0 if kind == 'opaque' else (min(0.9, op + 0.14) if kind == 'solid' else op)
        frame(s, R=18, fill_op=f(0.48 * k), border_op=0.16, margin=4, shadow=14, inset=8, sheen=0.10)
        frame(s, R=2, fill_op=1.0 if kind == 'opaque' else ((0.82 if k == 1.0 else 0.66) if kind == 'solid' else 0.0),   # solid: frosted backing, see voidos-menubar
              border_op=0.0, margin=2, prefix='north-', highlight=False, inset=0)
        frame(s, R=24, fill_op=f(0.24 * k), border_op=0.34, margin=5, prefix='south-', shadow=18, inset=8, rim='white', sheen=0.18)
        return s
    panels('solid').write(f'{T}/widgets/panel-background.svg')
    panels('solid').write(f'{T}/solid/widgets/panel-background.svg')   # shown when a window touches the panel
    panels('glass').write(f'{T}/translucent/widgets/panel-background.svg')
    panels('opaque').write(f'{T}/opaque/widgets/panel-background.svg')

    # popups: start menu, calendar, system tray
    # solid/: what Plasma uses when blur is unavailable (e.g. no 3D in a VM). Without our own
    # copy it fell back to Breeze's fully opaque one (0.9.8)
    for d, op in (('dialogs', 0.76 * k), ('translucent/dialogs', 0.58 * k), ('solid/dialogs', 0.88 if k == 1.0 else 0.70),
                  ('opaque/dialogs', 1.0)):
        s = Svg()
        frame(s, R=16, fill_op=op, border_op=0.16, margin=12, shadow=18, sheen=0.08)
        s.write(f'{T}/{d}/background.svg')
    # tooltips
    for d, op in (('widgets', 0.84 * k), ('translucent/widgets', 0.72 * k), ('solid/widgets', 0.92 if k == 1.0 else 0.78)):
        s = Svg()
        frame(s, R=10, fill_op=op, border_op=0.14, margin=8, shadow=10)
        s.write(f'{T}/{d}/tooltip.svg')

    # dock items: soft rounded highlight on hover / active window, short pill under running apps
    s = Svg()
    C, r = 18, 10       # piece size, highlight corner radius
    pill_y, pill_h = C - 5, 3
    states = {  # bg fill, pill class, pill opacity
        'normal':    (None, 'ColorScheme-Text', 0.55),
        'minimized': (None, 'ColorScheme-Text', 0.30),
        'hover':     (('ColorScheme-Text', 0.10), 'ColorScheme-Text', 0.55),
        'focus':     (('ColorScheme-Text', 0.15), 'ColorScheme-Highlight', 1.0),
        'attention': (('ColorScheme-Highlight', 0.28), 'ColorScheme-Highlight', 1.0),
    }
    for state, (bg, pcls, pop) in states.items():
        def bgshape(w, h, corner_tr=None):
            if not bg:
                return ''
            f = f'class="{bg[0]}" fill="currentColor" fill-opacity="{bg[1]}"'
            if corner_tr is None:
                return f'<rect width="{w}" height="{h}" {f}/>'
            path = f'M0 {C} V{r} A{r} {r} 0 0 1 {r} 0 H{C} V{C} Z'
            return f'<path d="{path}" {f} transform="{corner_tr}"/>'
        pill = f'class="{pcls}" fill="currentColor" fill-opacity="{pop}"'
        rot = {'topleft': '', 'topright': f'translate({C},0) scale(-1,1)',
               'bottomleft': f'translate(0,{C}) scale(1,-1)', 'bottomright': f'translate({C},{C}) scale(-1,-1)'}
        for c, tr in rot.items():
            body = bgshape(C, C, tr)
            if c == 'bottomleft':      # rounded left end of the pill
                body += f'<circle cx="{C - 0.01}" cy="{pill_y + pill_h / 2}" r="{pill_h / 2}" {pill}/>'
            if c == 'bottomright':
                body += f'<circle cx="0.01" cy="{pill_y + pill_h / 2}" r="{pill_h / 2}" {pill}/>'
            s.el(f'{state}-{c}', C, C, body)
        s.el(f'{state}-top', 1, C, bgshape(1, C))
        s.el(f'{state}-left', C, 1, bgshape(C, 1))
        s.el(f'{state}-right', C, 1, bgshape(C, 1))
        s.el(f'{state}-center', 1, 1, bgshape(1, 1))
        s.el(f'{state}-bottom', 1, C, bgshape(1, C) + f'<rect y="{pill_y}" width="1" height="{pill_h}" {pill}/>')
        for side in ('top', 'bottom', 'left', 'right'):
            w, h = (1, 4) if side in ('top', 'bottom') else (4, 1)
            s.el(f'{state}-hint-{side}-margin', w, h)
    s.write(f'{T}/widgets/tasks.svg')

    os.makedirs(T, exist_ok=True)
    json.dump({'KPlugin': {'Authors': [{'Name': 'VoidOS'}], 'Description': 'Стекло VoidOS',
                           'Id': theme_id, 'License': 'GPL', 'Name': theme_name, 'Version': '0.5'},
               'X-Plasma-API': '5.0'}, open(f'{T}/metadata.json', 'w'), ensure_ascii=False, indent=2)
    open(f'{T}/plasmarc', 'w').write('''[Wallpaper]
defaultWallpaperTheme=Next

[ContrastEffect]
enabled=false

[BlurBehindEffect]
enabled=true

[AdaptiveTransparency]
enabled=true
''')
    print('plasma style in', T)


build(os.path.join(BASE, 'voidos'))
build(os.path.join(BASE, 'voidos-light'), k=0.7, theme_id='voidos-light', theme_name='VoidOS (светлая)')
