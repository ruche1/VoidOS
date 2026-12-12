// VoidOS desktop layout: menu bar on top, floating dock at the bottom, wallpaper and desktop icons
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/voidos/wallpapers/cosmos.svg");
    d.currentConfigGroup = ["General"];
    d.writeConfig("showToolbox", false);
    d.writeConfig("iconSize", 3);
    d.writeConfig("positions", "");
}

var bar = new Panel("org.kde.panel");
bar.location = "top";
bar.height = 30;
var menu = bar.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "/usr/share/voidos/logo.svg");
bar.addWidget("org.kde.plasma.appmenu");
bar.addWidget("org.kde.plasma.panelspacer");
bar.addWidget("org.kde.plasma.systemtray");
var themeBtn = bar.addWidget("org.kde.plasma.icon");
themeBtn.currentConfigGroup = ["General"];
themeBtn.writeConfig("url", "file:///usr/share/applications/voidos-theme-toggle.desktop");
var clock = bar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd, d MMM");

var dock = new Panel("org.kde.panel");
dock.location = "bottom";
dock.height = 64;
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
tasks.writeConfig("iconSpacing", 2);
dock.addWidget("org.kde.plasma.marginsseparator");
try { dock.addWidget("org.kde.plasma.trash"); } catch (e) {}
