// VoidOS 0.7: put Launchpad first in the dock (runs once per user)
var all = panels();
for (var i = 0; i < all.length; i++) {
    var ws = all[i].widgets("org.kde.plasma.icontasks");
    for (var j = 0; j < ws.length; j++) {
        var w = ws[j];
        w.currentConfigGroup = ["General"];
        var l = w.readConfig("launchers", []);
        if (typeof l === "string") l = l.split(",");
        if (l.indexOf("applications:voidos-launchpad.desktop") < 0) {
            l.unshift("applications:voidos-launchpad.desktop");
            w.writeConfig("launchers", l);
        }
    }
}
