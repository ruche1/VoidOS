// VoidOS 0.6: the dock opens VoidOS Settings instead of KDE System Settings (runs once per user)
var all = panels();
for (var i = 0; i < all.length; i++) {
    var ws = all[i].widgets("org.kde.plasma.icontasks");
    for (var j = 0; j < ws.length; j++) {
        var w = ws[j];
        w.currentConfigGroup = ["General"];
        var l = w.readConfig("launchers", []);
        if (typeof l === "string") l = l.split(",");
        var changed = false;
        for (var k = 0; k < l.length; k++) {
            if (l[k] == "applications:systemsettings.desktop") { l[k] = "applications:voidos-settings.desktop"; changed = true; }
        }
        if (changed) w.writeConfig("launchers", l);
    }
}
