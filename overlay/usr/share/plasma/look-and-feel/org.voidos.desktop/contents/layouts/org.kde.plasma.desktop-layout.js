// VoidOS desktop layout (1.0, macOS style): a thin see-through menu bar with the VoidOS menu,
// the active app's name, tray and clock; a Liquid-Glass dock; silk wallpaper; desktop icons
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/voidos/wallpapers/Шёлк%20ночь.jpg");
    d.currentConfigGroup = ["General"];
    d.writeConfig("showToolbox", false);
    d.writeConfig("iconSize", 3);
    d.writeConfig("positions", "");
}

var bar = new Panel("org.kde.panel");
bar.location = "top";
bar.height = 26;
try { bar.floating = false; } catch (e) {}
bar.addWidget("org.voidos.menu");
bar.addWidget("org.voidos.apptitle");
bar.addWidget("org.kde.plasma.appmenu");
bar.addWidget("org.kde.plasma.panelspacer");
var tray = bar.addWidget("org.kde.plasma.systemtray");
// network, sound, Bluetooth, music, notifications live in the Control Center: keep them
// running in the tray (notification popups come from there) but out of sight
// (in Plasma 6 the tray widget carries its own containment config)
tray.currentConfigGroup = ["General"];
tray.writeConfig("hiddenItems", ["org.kde.plasma.networkmanagement", "org.kde.plasma.volume",
    "org.kde.plasma.bluetooth", "org.kde.plasma.mediacontroller", "org.kde.plasma.notifications",
    "org.kde.plasma.brightness", "org.kde.plasma.clipboard", "org.kde.plasma.manage-inputmethod",
    "org.kde.plasma.cameraindicator", "org.kde.kscreen"]);
bar.addWidget("org.voidos.controlcenter");
var clock = bar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd d MMM");
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontSize", 10);

var dock = new Panel("org.kde.panel");
dock.location = "bottom";
dock.height = 60;
dock.alignment = "center";
dock.lengthMode = "fit";
try { dock.floating = true; } catch (e) {}
var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:voidos-launchpad.desktop",
    "applications:org.kde.dolphin.desktop",
    "applications:voidos-browser.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:voidos-store.desktop",
    "applications:org.kde.kcalc.desktop",
    "applications:org.kde.plasma-systemmonitor.desktop",
    "applications:org.kde.kwrite.desktop",
    "applications:voidos-settings.desktop"
]);
tasks.writeConfig("showOnlyCurrentDesktop", false);
tasks.writeConfig("showOnlyCurrentScreen", false);
tasks.writeConfig("indicateAudioStreams", true);
tasks.writeConfig("iconSpacing", 1);
dock.addWidget("org.kde.plasma.marginsseparator");
try { dock.addWidget("org.kde.plasma.trash"); } catch (e) {}

