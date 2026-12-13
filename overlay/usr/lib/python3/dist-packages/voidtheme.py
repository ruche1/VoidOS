"""VoidOS theme helper for our GTK apps: dark «Космос» / light «Рассвет».

Apps keep writing their CSS in the dark palette; in the light theme every colour is
mapped to its light counterpart. The app follows theme switches while it is open.
"""
import os, re

# dark colour -> light colour
LIGHT = {
    # 0.9.8: soft cool mist instead of pure white
    '#0F1128': '#DADBE4', '#14162E': '#E6E7EE', '#15172F': '#DFE0E8', '#181A36': '#E6E7EE',
    '#1C1E40': '#F0F1F5', '#1E1B4A': '#DFE0E8', '#2B2463': '#DCD7F4',
    '#ECEAF6': '#14162E', '#CFCBE6': '#3A3858', '#A9A4C8': '#5A5878', '#8A85AD': '#6E6B8C',
    '#FF9A5C': '#F2803A', '#FFB07A': '#FF9A5C', '#FFD2B0': '#B4561C', '#FF8A7A': '#D94558',
    '#2A1406': '#2A1406',
}


def _map_rgba(m):
    r, g, b, a = [x.strip() for x in m.group(1).split(',')]
    if (r, g, b) == ('255', '255', '255'):          # light veils on dark -> dark veils on light
        return f'rgba(20,22,46,{float(a) * 0.9:.3f})'
    if (r, g, b) == ('0', '0', '0'):                # dark wells (inputs) -> white wells
        return f'rgba(255,255,255,{min(0.75, 0.38 + float(a)):.2f})'
    if (r, g, b) == ('20', '22', '46'):             # see-through window glass
        return f'rgba(230,231,238,{a})'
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


GLASS_CSS = b"""
window.glass { background: rgba(20,22,46,0.58); border: none; padding: 0; margin: 0; box-shadow: none; }
window.glass decoration { border: none; margin: 0; box-shadow: none; }
window.glass .side { background: transparent; }
window.glass .main { background: rgba(20,22,46,0.74); }
"""


def _find_side(w, depth=0):
    """The first child with the .side style class (a sidebar), up to three levels down."""
    from gi.repository import Gtk
    if depth > 3 or not isinstance(w, Gtk.Container):
        return None
    for ch in w.get_children():
        if ch.get_style_context().has_class('side'):
            return ch
        found = _find_side(ch, depth + 1)
        if found:
            return found
    return None


def _auto_glass(*args):
    # an emission hook runs before the window's own realize handler, so the visual can still change
    from gi.repository import Gtk
    win = args[0] if args else None
    if isinstance(win, (list, tuple)):
        win = win[0] if win else None
    if isinstance(win, Gtk.Window) and win.get_window_type() == Gtk.WindowType.TOPLEVEL \
            and not win.get_style_context().has_class('glass'):
        side = _find_side(win)
        if side is not None:
            glass(win, side.get_parent(), side)
    return True


def glass(win, root=None, side=None):
    """macOS-style window: the sidebar lets the desktop show through, the content is denser.
    Call before the window is shown; root is the box holding side + content. Windows of our
    apps that have a .side sidebar get this automatically (see apply)."""
    vis = win.get_screen().get_rgba_visual()
    if vis is None:
        return
    win.set_visual(vis)
    win.get_style_context().add_class('glass')
    if root is not None:
        for ch in root.get_children():
            if ch is not side:
                ch.get_style_context().add_class('main')


def apply(css, priority=800):
    from gi.repository import GObject, Gtk
    css = (css.decode() if isinstance(css, bytes) else css) + GLASS_CSS.decode()
    try:
        GObject.add_emission_hook(Gtk.Window, 'realize', _auto_glass)
    except Exception:
        pass
    return Theme(css, priority)
