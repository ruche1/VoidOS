// VoidOS 0.5: add the dark/light switch to the top bar of existing desktops (runs once per user)
var url = "file:///usr/share/applications/voidos-theme-toggle.desktop";
var all = panels();
for (var i = 0; i < all.length; i++) {
    var p = all[i];
    if (p.location !== "top") continue;
    var has = false;
    var ws = p.widgets("org.kde.plasma.icon");
    for (var j = 0; j < ws.length; j++) {
        ws[j].currentConfigGroup = ["General"];
        if (ws[j].readConfig("url", "") == url) has = true;
    }
    if (!has) {
        var b = p.addWidget("org.kde.plasma.icon");
        b.currentConfigGroup = ["General"];
        b.writeConfig("url", url);
    }
}
