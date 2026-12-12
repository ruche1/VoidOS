"""VoidOS theme helper for our GTK apps: dark «Космос» / light «Рассвет».

Apps keep writing their CSS in the dark palette; in the light theme every colour is
mapped to its light counterpart. The app follows theme switches while it is open.
"""
import os, re

# dark colour -> light colour
LIGHT = {
    '#0F1128': '#E6E7F0', '#14162E': '#F4F5FA', '#15172F': '#ECEDF4', '#181A36': '#F4F5FA',
    '#1C1E40': '#FFFFFF', '#1E1B4A': '#ECEDF4', '#2B2463': '#E4E0FF',
    '#ECEAF6': '#14162E', '#CFCBE6': '#3A3858', '#A9A4C8': '#5A5878', '#8A85AD': '#6E6B8C',
    '#FF9A5C': '#F2803A', '#FFB07A': '#FF9A5C', '#FFD2B0': '#B4561C', '#FF8A7A': '#D94558',
    '#2A1406': '#2A1406',
}


def _map_rgba(m):
    r, g, b, a = [x.strip() for x in m.group(1).split(',')]
    if (r, g, b) == ('255', '255', '255'):          # light veils on dark -> dark veils on light
        return f'rgba(20,22,46,{float(a) * 0.9:.3f})'
    if (r, g, b) == ('0', '0', '0'):                # dark wells (inputs) -> white wells
        return f'rgba(255,255,255,{min(1.0, 0.55 + float(a)):.2f})'
    return m.group(0)


def to_light(css):
    text = css.decode() if isinstance(css, bytes) else css
    text = re.sub(r'#[0-9A-Fa-f]{6}\b', lambda m: LIGHT.get(m.group(0).upper(), m.group(0)), text)
    return re.sub(r'rgba\(([^)]*)\)', _map_rgba, text)


def _scheme():
    for f in (os.path.expanduser('~/.config/kdeglobals'), '/etc/xdg/kdeglobals'):
        try:
            group = ''
            for line in open(f):
                line = line.strip()
                if line.startswith('['):
                    group = line
                elif group == '[General]' and line.startswith('ColorScheme='):
                    return line.split('=', 1)[1]
        except OSError:
            pass
    return 'VoidOSDark'


def _window_bg():
    try:
        group = ''
        for line in open(os.path.expanduser('~/.config/kdeglobals')):
            line = line.strip()
            if line.startswith('['):
                group = line
            elif group == '[Colors:Window]' and line.startswith('BackgroundNormal='):
                return [int(x) for x in line.split('=', 1)[1].split(',')[:3]]
    except (OSError, ValueError):
        pass
    return None


def is_light():
    # the window background colour is the most reliable sign; the ColorScheme key is not always written
    c = _window_bg()
    if c:
        return sum(c) > 384
    return 'light' in _scheme().lower()


class Theme:
    """theme = voidtheme.apply(CSS, priority) — keep the returned object alive."""

    def __init__(self, css, priority):
        from gi.repository import Gtk, Gdk, Gio
        self.css = css
        self.prov = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), self.prov, priority)
        self.light = None
        self.listeners = []     # called with is_light after every switch
        self.reload()
        self.mon = Gio.File.new_for_path(os.path.expanduser('~/.config/kdeglobals')).monitor_file(Gio.FileMonitorFlags.NONE, None)
        self.mon.connect('changed', lambda *a: self.reload())

    def reload(self):
        light = is_light()
        if light == self.light:
            return
        self.light = light
        from gi.repository import Gtk
        s = Gtk.Settings.get_default()
        s.set_property('gtk-theme-name', 'VoidOS-Light' if light else 'VoidOS')
        s.set_property('gtk-application-prefer-dark-theme', not light)
        data = to_light(self.css) if light else (self.css.decode() if isinstance(self.css, bytes) else self.css)
        self.prov.load_from_data(data.encode())
        for fn in getattr(self, 'listeners', []):
            fn(light)


def apply(css, priority=800):
    return Theme(css, priority)
