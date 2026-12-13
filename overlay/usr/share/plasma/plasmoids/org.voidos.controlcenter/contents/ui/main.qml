// VoidOS «Пункт управления» — macOS-style Control Center in the menu bar.
// One glass popup with modules: Wi-Fi / Bluetooth / Авиарежим, «Не беспокоить», тема,
// яркость, звук, музыка и быстрые кнопки. Wi-Fi and Bluetooth open their own pages.
// Everything talks to the same system services as KDE's own applets (NetworkManager, BlueZ,
// PipeWire, MPRIS, notification server, PowerDevil), so the state is always real.
import QtQuick
import QtQuick.Layouts
import QtQml
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami
import org.kde.plasma.networkmanagement as PlasmaNM
import org.kde.bluezqt as BluezQt
import org.kde.plasma.private.volume
import org.kde.plasma.private.mpris as Mpris
import org.kde.notificationmanager as NotificationManager
import org.kde.plasma.private.brightnesscontrolplugin

PlasmoidItem {
    id: root

    Plasmoid.icon: Qt.resolvedUrl("../icons/controlcenter.svg")
    toolTipMainText: "Пункт управления"
    toolTipSubText: "Wi-Fi, Bluetooth, звук, экран и музыка"
    preferredRepresentation: compactRepresentation
    hideOnWindowDeactivate: true

    // ------------------------------------------------------------------ look
    readonly property int gap: 10
    readonly property int popupWidth: Kirigami.Units.gridUnit * 18
    readonly property int half: (popupWidth - gap) / 2
    readonly property bool light: Kirigami.Theme.backgroundColor.hslLightness > 0.5
    readonly property color fg: Kirigami.Theme.textColor
    readonly property color fgDim: Qt.rgba(fg.r, fg.g, fg.b, 0.62)
    readonly property color accent: light ? "#F2803A" : "#FF9A5C"     // VoidOS orange, vivid in both themes
    readonly property color tileColor: light ? Qt.rgba(1, 1, 1, 0.42) : Qt.rgba(1, 1, 1, 0.08)
    readonly property color tileHover: light ? Qt.rgba(1, 1, 1, 0.60) : Qt.rgba(1, 1, 1, 0.13)
    readonly property color tileBorder: light ? Qt.rgba(1, 1, 1, 0.55) : Qt.rgba(1, 1, 1, 0.10)
    readonly property color rowHover: light ? Qt.rgba(0, 0, 0, 0.05) : Qt.rgba(1, 1, 1, 0.07)
    readonly property color offCircle: light ? Qt.rgba(0, 0, 0, 0.09) : Qt.rgba(1, 1, 1, 0.15)
    readonly property color track: light ? Qt.rgba(0, 0, 0, 0.10) : Qt.rgba(1, 1, 1, 0.14)
    readonly property color fill: light ? Qt.rgba(1, 1, 1, 0.92) : Qt.rgba(1, 1, 1, 0.92)
    readonly property color fillDim: light ? Qt.rgba(1, 1, 1, 0.55) : Qt.rgba(1, 1, 1, 0.35)
    readonly property color iconOnFill: "#6B6A78"

    property string page: "main"
    onExpandedChanged: {
        if (!expanded)
            page = "main";
        now = new Date();
        updateNet();
    }

    // ------------------------------------------------------------------ commands
    P5Support.DataSource {
        id: exec
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => disconnectSource(source)
    }
    function run(cmd) { exec.connectSource(cmd); }
    function runAndClose(cmd) { root.expanded = false; run(cmd); }

    property date now: new Date()
    Timer {
        interval: 20000
        running: root.expanded
        repeat: true
        onTriggered: root.now = new Date()
    }

    // ------------------------------------------------------------------ network
    PlasmaNM.Handler { id: nmHandler }
    PlasmaNM.EnabledConnections { id: nmEnabled }
    PlasmaNM.AvailableDevices { id: nmDevices }
    PlasmaNM.NetworkModel { id: nmModel }
    PlasmaNM.AppletProxyModel { id: nmProxy; sourceModel: nmModel }

    readonly property bool hasWifi: nmDevices.wirelessDeviceAvailable
    readonly property bool wifiOn: nmEnabled.wirelessEnabled
    readonly property bool airplane: PlasmaNM.Configuration.airplaneModeEnabled
    property string wifiName: ""
    property string wiredName: ""

    Instantiator {
        id: nmWatch
        model: nmProxy
        delegate: QtObject {
            readonly property int kind: model.Type
            readonly property int cstate: model.ConnectionState
            readonly property string name: model.ItemUniqueName
            onCstateChanged: root.updateNet()
        }
        onObjectAdded: root.updateNet()
        onObjectRemoved: root.updateNet()
    }
    function updateNet() {
        let wifi = "", wired = "";
        for (let i = 0; i < nmWatch.count; i++) {
            const o = nmWatch.objectAt(i);
            if (!o || o.cstate !== PlasmaNM.Enums.Activated)
                continue;
            if (o.kind === PlasmaNM.Enums.Wireless && !wifi)
                wifi = o.name;
            else if (o.kind === PlasmaNM.Enums.Wired && !wired)
                wired = o.name;
        }
        wifiName = wifi;
        wiredName = wired;
    }
    function setAirplane(on) {
        nmHandler.enableAirplaneMode(on);
        PlasmaNM.Configuration.airplaneModeEnabled = on;
    }

    // ------------------------------------------------------------------ bluetooth
    readonly property bool hasBt: BluezQt.Manager.adapters.length > 0
    readonly property bool btOn: BluezQt.Manager.bluetoothOperational
    readonly property string btDevice: {
        const d = BluezQt.Manager.connectedDevices;
        return d && d.length > 0 ? d[0].name : "";
    }
    function setBluetooth(on) {
        BluezQt.Manager.bluetoothBlocked = !on;
        BluezQt.Manager.adapters.forEach(a => { a.powered = on; });
    }

    // ------------------------------------------------------------------ do not disturb
    NotificationManager.Settings { id: notifSettings }
    readonly property bool dnd: {
        const u = notifSettings.notificationsInhibitedUntil;
        return !!u && !isNaN(u.getTime()) && u.getTime() > now.getTime();
    }
    function toggleDnd() {
        if (dnd) {
            notifSettings.notificationsInhibitedUntil = undefined;
            notifSettings.revokeApplicationInhibitions();
        } else {
            const d = new Date();
            d.setFullYear(d.getFullYear() + 1);      // "until turned off"
            notifSettings.notificationsInhibitedUntil = d;
        }
        notifSettings.save();
        now = new Date();
    }

    // ------------------------------------------------------------------ sound
    readonly property var sink: PreferredDevice.sink
    readonly property real volume: sink ? sink.volume / PulseAudio.NormalVolume : 0
    function setVolume(v) {
        if (!sink)
            return;
        sink.volume = Math.round(Math.max(0, Math.min(1, v)) * PulseAudio.NormalVolume);
        if (sink.muted && v > 0)
            sink.muted = false;
    }

    // ------------------------------------------------------------------ screen
    ScreenBrightnessControl {
        id: brightness
        isSilent: root.expanded
    }

    // ------------------------------------------------------------------ music
    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    readonly property bool playing: !!player && player.playbackStatus === Mpris.PlaybackStatus.Playing

    // ------------------------------------------------------------------ menu bar button
    compactRepresentation: MouseArea {
        id: button
        hoverEnabled: true
        acceptedButtons: Qt.LeftButton
        // the popup already closes when the click deactivates it: remember the state at press time
        property bool wasExpanded: false
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded
        Layout.minimumWidth: 26
        Layout.preferredWidth: 26
        Rectangle {
            anchors.centerIn: parent
            width: 26
            height: Math.min(parent.height, 22)
            radius: 6
            color: root.fg
            opacity: root.expanded ? 0.16 : (button.containsMouse ? 0.08 : 0)
            Behavior on opacity { NumberAnimation { duration: 120 } }
        }
        Kirigami.Icon {
            anchors.centerIn: parent
            width: 16
            height: 16
            source: Qt.resolvedUrl("../icons/controlcenter.svg")
            isMask: true
            color: root.fg
        }
    }

    // ------------------------------------------------------------------ the panel
    fullRepresentation: Item {
        id: full
        readonly property Item current: root.page === "wifi" ? wifiPage : root.page === "bt" ? btPage : mainPage
        Layout.minimumWidth: root.popupWidth
        Layout.preferredWidth: root.popupWidth
        Layout.maximumWidth: root.popupWidth
        Layout.minimumHeight: current.implicitHeight
        Layout.preferredHeight: current.implicitHeight
        Layout.maximumHeight: current.implicitHeight

        // ---- main page
        ColumnLayout {
            id: mainPage
            width: parent.width
            spacing: root.gap
            visible: opacity > 0
            opacity: root.page === "main" ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: 150 } }

            RowLayout {
                spacing: root.gap
                Layout.fillWidth: true

                // connectivity
                Tile {
                    Layout.preferredWidth: root.half
                    Layout.preferredHeight: 156
                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 4
                        ConnRow {
                            visible: root.hasWifi
                            icon: root.airplane ? "airplane-mode-symbolic" : "network-wireless-symbolic"
                            title: "Wi-Fi"
                            sub: !root.wifiOn ? "Выкл." : (root.wifiName || "Не подключено")
                            on: root.wifiOn
                            hasPage: true
                            onToggled: nmHandler.enableWireless(!root.wifiOn)
                            onOpened: root.page = "wifi"
                        }
                        ConnRow {
                            visible: !root.hasWifi
                            icon: "network-wired-symbolic"
                            title: "Сеть"
                            sub: root.wiredName ? "Подключено" : "Нет сети"
                            on: root.wiredName !== ""
                            onToggled: root.runAndClose("voidos-settings network")
                        }
                        ConnRow {
                            icon: root.btOn ? "bluetooth-active-symbolic" : "bluetooth-disabled-symbolic"
                            title: "Bluetooth"
                            sub: !root.hasBt ? "Нет адаптера" : !root.btOn ? "Выкл." : (root.btDevice || "Вкл.")
                            on: root.btOn
                            hasPage: true
                            onToggled: if (root.hasBt) root.setBluetooth(!root.btOn)
                            onOpened: root.page = "bt"
                        }
                        ConnRow {
                            visible: root.hasWifi
                            icon: "airplane-mode-symbolic"
                            title: "Авиарежим"
                            sub: root.airplane ? "Вкл." : "Выкл."
                            on: root.airplane
                            onToggled: root.setAirplane(!root.airplane)
                        }
                        ConnRow {
                            visible: !root.hasWifi
                            icon: "preferences-system-symbolic"
                            title: "Настройки"
                            sub: "Все параметры"
                            onToggled: root.runAndClose("voidos-settings")
                        }
                    }
                }

                ColumnLayout {
                    spacing: root.gap
                    ModuleTile {
                        Layout.preferredWidth: root.half
                        Layout.preferredHeight: 73
                        icon: "notifications-disabled-symbolic"
                        title: "Не беспокоить"
                        sub: root.dnd ? "Вкл." : ""
                        on: root.dnd
                        onClicked: root.toggleDnd()
                    }
                    ModuleTile {
                        Layout.preferredWidth: root.half
                        Layout.preferredHeight: 73
                        icon: root.light ? "weather-clear-symbolic" : "weather-clear-night-symbolic"
                        title: root.light ? "Светлая тема" : "Тёмная тема"
                        sub: "Сменить"
                        on: !root.light
                        onClicked: root.run("voidos-theme toggle")
                    }
                }
            }

            // display
            Tile {
                Layout.fillWidth: true
                Layout.preferredHeight: 72
                visible: brightness.isBrightnessAvailable
                PC3.Label {
                    x: 14
                    y: 10
                    text: "Экран"
                    font.weight: Font.DemiBold
                    color: root.fg
                }
                Repeater {
                    model: brightness.displays
                    delegate: BigSlider {
                        required property int index
                        required property string displayName
                        required property int brightness
                        required property int maxBrightness
                        visible: index === 0
                        x: 12
                        y: 36
                        width: parent.width - 24
                        height: 26
                        icon: "display-brightness-symbolic"
                        value: maxBrightness > 0 ? brightness / maxBrightness : 0
                        onMoved: v => root.setScreenBrightness(displayName, Math.max(1, Math.round(v * maxBrightness)))
                    }
                }
            }

            // sound
            Tile {
                Layout.fillWidth: true
                Layout.preferredHeight: 72
                PC3.Label {
                    id: soundTitle
                    x: 14
                    y: 10
                    text: "Звук"
                    font.weight: Font.DemiBold
                    color: root.fg
                }
                PC3.Label {
                    anchors.left: soundTitle.right
                    anchors.leftMargin: 8
                    anchors.right: parent.right
                    anchors.rightMargin: 14
                    anchors.baseline: soundTitle.baseline
                    horizontalAlignment: Text.AlignRight
                    text: root.sink ? root.sink.description : "Нет устройства вывода"
                    elide: Text.ElideRight
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    color: root.fgDim
                }
                BigSlider {
                    x: 12
                    y: 36
                    width: parent.width - 24
                    height: 26
                    icon: !root.sink || root.sink.muted || root.volume <= 0 ? "audio-volume-muted-symbolic" : "audio-volume-high-symbolic"
                    value: root.volume
                    dimmed: !!root.sink && root.sink.muted
                    onMoved: v => root.setVolume(v)
                    onIconClicked: if (root.sink) root.sink.muted = !root.sink.muted
                }
            }

            // music
            Tile {
                Layout.fillWidth: true
                Layout.preferredHeight: 72
                Rectangle {
                    id: artBox
                    x: 12
                    anchors.verticalCenter: parent.verticalCenter
                    width: 48
                    height: 48
                    radius: 11
                    color: root.offCircle
                    Kirigami.Icon {
                        anchors.centerIn: parent
                        width: 24
                        height: 24
                        visible: art.status !== Image.Ready
                        source: "audio-x-generic-symbolic"
                        isMask: true
                        color: root.fgDim
                    }
                    Kirigami.ShadowedImage {
                        id: art
                        anchors.fill: parent
                        radius: 11
                        source: root.player ? root.player.artUrl : ""
                        fillMode: Image.PreserveAspectCrop
                        sourceSize.width: 96
                        sourceSize.height: 96
                        visible: status === Image.Ready
                    }
                    MouseArea {
                        anchors.fill: parent
                        enabled: !!root.player
                        cursorShape: Qt.PointingHandCursor
                        onClicked: { root.player.Raise(); root.expanded = false; }
                    }
                }
                Column {
                    anchors.left: artBox.right
                    anchors.leftMargin: 11
                    anchors.right: controls.left
                    anchors.rightMargin: 6
                    anchors.verticalCenter: parent.verticalCenter
                    PC3.Label {
                        width: parent.width
                        text: root.player ? (root.player.track || root.player.identity) : "Ничего не играет"
                        font.weight: Font.DemiBold
                        elide: Text.ElideRight
                        color: root.fg
                    }
                    PC3.Label {
                        width: parent.width
                        text: root.player ? (root.player.artist || root.player.identity) : "Здесь появится музыка и видео"
                        font.pointSize: Kirigami.Theme.smallFont.pointSize
                        elide: Text.ElideRight
                        color: root.fgDim
                    }
                }
                Row {
                    id: controls
                    anchors.right: parent.right
                    anchors.rightMargin: 10
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 2
                    Repeater {
                        model: [
                            { icon: "media-skip-backward-symbolic", act: "prev", big: false },
                            { icon: root.playing ? "media-playback-pause-symbolic" : "media-playback-start-symbolic", act: "play", big: true },
                            { icon: "media-skip-forward-symbolic", act: "next", big: false }
                        ]
                        delegate: Rectangle {
                            required property var modelData
                            width: 30
                            height: 30
                            radius: 15
                            color: ctl.containsMouse && root.player ? root.rowHover : "transparent"
                            opacity: root.player ? 1 : 0.35
                            Kirigami.Icon {
                                anchors.centerIn: parent
                                width: modelData.big ? 20 : 16
                                height: width
                                source: modelData.icon
                                isMask: true
                                color: root.fg
                            }
                            MouseArea {
                                id: ctl
                                anchors.fill: parent
                                hoverEnabled: true
                                enabled: !!root.player
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    if (modelData.act === "prev")
                                        root.player.Previous();
                                    else if (modelData.act === "next")
                                        root.player.Next();
                                    else if (root.playing)
                                        root.player.Pause();
                                    else
                                        root.player.Play();
                                }
                            }
                        }
                    }
                }
            }

            // quick buttons
            RowLayout {
                spacing: root.gap
                Layout.fillWidth: true
                Repeater {
                    model: [
                        { icon: "camera-photo-symbolic", text: "Снимок", cmd: "spectacle -r" },
                        { icon: "preferences-desktop-wallpaper-symbolic", text: "Обои", cmd: "voidos-wallpapers" },
                        { icon: "preferences-system-symbolic", text: "Настройки", cmd: "voidos-settings" }
                    ]
                    delegate: Tile {
                        required property var modelData
                        Layout.fillWidth: true
                        Layout.preferredHeight: 66
                        hoverable: true
                        onClicked: root.runAndClose(modelData.cmd)
                        Column {
                            anchors.centerIn: parent
                            spacing: 5
                            Kirigami.Icon {
                                anchors.horizontalCenter: parent.horizontalCenter
                                width: 20
                                height: 20
                                source: modelData.icon
                                isMask: true
                                color: root.fg
                            }
                            PC3.Label {
                                anchors.horizontalCenter: parent.horizontalCenter
                                text: modelData.text
                                font.pointSize: Kirigami.Theme.smallFont.pointSize
                                color: root.fg
                            }
                        }
                    }
                }
            }
        }

        // ---- detail pages
        WifiPage {
            id: wifiPage
            width: parent.width
            visible: opacity > 0
            opacity: root.page === "wifi" ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: 150 } }
        }
        BluetoothPage {
            id: btPage
            width: parent.width
            visible: opacity > 0
            opacity: root.page === "bt" ? 1 : 0
            Behavior on opacity { NumberAnimation { duration: 150 } }
        }
    }

    function setScreenBrightness(name, value) {
        brightness.setBrightness(name, value);
    }
}
