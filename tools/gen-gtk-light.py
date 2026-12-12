#!/usr/bin/env python3
"""Make the light GTK theme VoidOS-Light from the dark VoidOS theme."""
import os, sys
sys.dont_write_bytecode = True
ROOT = sys.argv[1] if len(sys.argv) > 1 else 'overlay'
sys.path.insert(0, os.path.join(ROOT, 'usr/lib/python3/dist-packages'))
import voidtheme
src = open(os.path.join(ROOT, 'usr/share/themes/VoidOS/gtk-3.0/gtk.css')).read()
out = voidtheme.to_light(src).replace('gtk-contained-dark.css', 'gtk-contained.css')
d = os.path.join(ROOT, 'usr/share/themes/VoidOS-Light/gtk-3.0')
os.makedirs(d, exist_ok=True)
open(os.path.join(d, 'gtk.css'), 'w').write(out)
open(os.path.join(ROOT, 'usr/share/themes/VoidOS-Light/index.theme'), 'w').write(
    '[Desktop Entry]\nType=X-GNOME-Metatheme\nName=VoidOS-Light\n\n[X-GNOME-Metatheme]\nGtkTheme=VoidOS-Light\n')
print('light gtk theme in', d)
