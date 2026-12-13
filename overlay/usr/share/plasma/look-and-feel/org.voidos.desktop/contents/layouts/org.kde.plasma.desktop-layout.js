// VoidOS desktop layout (0.8): frosted menu bar on top, Liquid-Glass dock in the middle,
// clock in a glass pill at the bottom right, wallpaper and desktop icons
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/voidos/wallpapers/Туманность.jpg");
    d.currentConfigGroup = ["General"];
    d.writeConfig("showToolbox", false);
    d.writeConfig("iconSize", 3);
    d.writeConfig("positions", "");
}

var bar = new Panel("org.kde.panel");
bar.location = "top";
bar.height = 28;
try { bar.floating = false; } catch (e) {}
bar.addWidget("org.voidos.menu");
bar.addWidget("org.kde.plasma.appmenu");
bar.addWidget("org.kde.plasma.panelspacer");
bar.addWidget("org.kde.plasma.systemtray");
var themeBtn = bar.addWidget("org.kde.plasma.icon");
themeBtn.currentConfigGroup = ["General"];
themeBtn.writeConfig("url", "file:///usr/share/applications/voidos-theme-toggle.desktop");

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

var clockPanel = new Panel("org.kde.panel");
clockPanel.location = "bottom";
clockPanel.height = 64;
clockPanel.alignment = "right";
clockPanel.lengthMode = "fit";
try { clockPanel.floating = true; } catch (e) {}
var clock = clockPanel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateDisplayFormat", "BelowTime");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd, d MMM");
