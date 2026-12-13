#!/usr/bin/env python3
"""VoidOS colour schemes for Qt/KDE apps (dark «Космос» and light «Рассвет»)."""
import os, sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'
D = os.path.join(ROOT, 'usr/share/color-schemes'); os.makedirs(D, exist_ok=True)

def rgb(h): h = h.lstrip('#'); return ','.join(str(int(h[i:i+2], 16)) for i in (0, 2, 4))

SCHEMES = {
 'VoidOSDark': dict(name='VoidOS Космос', win='#181A36', view='#14162E', alt='#1A1C38', button='#26284A', header='#1C1E40',
                    fg='#ECEAF6', inactive='#A9A4C8', accent='#FF9A5C', accent_fg='#2A1406', link='#8E7CFF', neg='#FF6F7D',
                    neutral='#FFC15C', pos='#5CE1C5', tooltip='#1C1E40', complementary='#0A0E1F'),
 # 0.9.8: a soft cool mist instead of pure white, easier on the eyes
 'VoidOSLight': dict(name='VoidOS Рассвет', win='#E6E7EE', view='#EEEFF4', alt='#E9EAF0', button='#F1F2F6', header='#DFE0E8',
                     fg='#14162E', inactive='#5A5878', accent='#F2803A', accent_fg='#FFFFFF', link='#6E5CE6', neg='#D94558',
                     neutral='#C98A1A', pos='#2FA88E', tooltip='#EEEFF4', complementary='#1C1E40'),
}

for key, c in SCHEMES.items():
    def group(name, bg, alt=None, fg=None):
        fg = fg or c['fg']
        return f"""[Colors:{name}]
BackgroundAlternate={rgb(alt or bg)}
BackgroundNormal={rgb(bg)}
DecorationFocus={rgb(c['accent'])}
DecorationHover={rgb(c['accent'])}
ForegroundActive={rgb(c['accent'])}
ForegroundInactive={rgb(c['inactive'])}
ForegroundLink={rgb(c['link'])}
ForegroundNegative={rgb(c['neg'])}
ForegroundNeutral={rgb(c['neutral'])}
ForegroundNormal={rgb(fg)}
ForegroundPositive={rgb(c['pos'])}
ForegroundVisited={rgb(c['link'])}

"""
    comp_fg = '#ECEAF6'
    text = (group('Button', c['button'], c['alt']) + group('Complementary', c['complementary'], fg=comp_fg)
            + group('Header', c['header']) + group('Header][Inactive', c['header'])
            + group('Selection', c['accent'], fg=c['accent_fg']) + group('Tooltip', c['tooltip'])
            + group('View', c['view'], c['alt']) + group('Window', c['win'], c['alt']))
    text += f"""[General]
ColorScheme={key}
Name={c['name']}
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={rgb(c['header'])}
activeBlend={rgb(c['header'])}
activeForeground={rgb(c['fg'])}
inactiveBackground={rgb(c['win'])}
inactiveBlend={rgb(c['win'])}
inactiveForeground={rgb(c['inactive'])}

[ColorEffects:Disabled]
Color=56,56,56
ColorAmount=0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2

[ColorEffects:Inactive]
ChangeSelectionColor=false
Enable=false
"""
    open(f'{D}/{key}.colors', 'w').write(text)
print('colour schemes in', D)
