// VoidOS 0.8: VoidOS menu instead of the KDE start menu, clock moves to a glass pill
// at the bottom right (runs once per user)
var all = panels();
var hasClockPanel = false;
for (var i = 0; i < all.length; i++) {
    var p = all[i];
    if (p.location === "bottom" && p.widgets("org.kde.plasma.digitalclock").length > 0) hasClockPanel = true;
}
for (var i = 0; i < all.length; i++) {
    var p = all[i];
    if (p.location !== "top") continue;
    var gone = p.widgets("org.kde.plasma.kickoff").concat(p.widgets("org.kde.plasma.digitalclock"));
    for (var j = 0; j < gone.length; j++) gone[j].remove();
    if (p.widgets("org.voidos.menu").length === 0) {
        var m = p.addWidget("org.voidos.menu");
        // the menu goes first (left edge)
        var order = [m.id];
        var ids = p.widgetIds;
        for (var k = 0; k < ids.length; k++) if (ids[k] !== m.id) order.push(ids[k]);
        p.currentConfigGroup = ["General"];
        p.writeConfig("AppletOrder", order.join(";"));
    }
    p.height = 28;
    try { p.floating = false; } catch (e) {}
}
if (!hasClockPanel) {
    var cp = new Panel("org.kde.panel");
    cp.location = "bottom";
    cp.height = 64;
    cp.alignment = "right";
    cp.lengthMode = "fit";
    try { cp.floating = true; } catch (e) {}
    var c = cp.addWidget("org.kde.plasma.digitalclock");
    c.currentConfigGroup = ["Appearance"];
    c.writeConfig("showDate", true);
    c.writeConfig("dateDisplayFormat", "BelowTime");
    c.writeConfig("dateFormat", "custom");
    c.writeConfig("customDateFormat", "ddd, d MMM");
}
