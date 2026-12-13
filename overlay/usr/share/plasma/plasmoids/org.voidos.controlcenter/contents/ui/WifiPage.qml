// Wi-Fi page: switch, nearby networks (connect / disconnect, password right in the list).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami
import org.kde.plasma.networkmanagement as PlasmaNM

ColumnLayout {
    id: page
    spacing: 10

    PageHeader {
        title: "Wi-Fi"
        checked: nmEnabled.wirelessEnabled
        onToggled: on => nmHandler.enableWireless(on)
        onBack: root.page = "main"
    }

    Tile {
        Layout.fillWidth: true
        Layout.preferredHeight: Math.max(64, Math.min(list.contentHeight + 12, 330))

        ListView {
            id: list
            anchors.fill: parent
            anchors.margins: 6
            clip: true
            spacing: 0
            boundsBehavior: Flickable.StopAtBounds
            model: nmEnabled.wirelessEnabled ? nmProxy : null

            delegate: Item {
                id: row
                readonly property bool isWifi: model.Type === PlasmaNM.Enums.Wireless
                readonly property bool active: model.ConnectionState === PlasmaNM.Enums.Activated
                readonly property bool busy: model.ConnectionState === PlasmaNM.Enums.Activating
                readonly property bool secured: model.SecurityType > 0
                readonly property bool needsPassword: !model.Uuid
                    && (model.SecurityType === PlasmaNM.Enums.StaticWep || model.SecurityType === PlasmaNM.Enums.WpaPsk
                        || model.SecurityType === PlasmaNM.Enums.Wpa2Psk || model.SecurityType === PlasmaNM.Enums.SAE)
                property bool askPass: false

                width: ListView.view.width
                height: isWifi ? (askPass ? 82 : 40) : 0
                visible: isWifi
                Behavior on height { NumberAnimation { duration: 160; easing.type: Easing.OutCubic } }

                Rectangle {
                    anchors.fill: parent
                    radius: 12
                    color: hover.containsMouse ? root.rowHover : "transparent"
                }
                MouseArea {
                    id: hover
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        if (row.active) {
                            nmHandler.deactivateConnection(model.ConnectionPath, model.DevicePath);
                        } else if (model.Uuid) {
                            nmHandler.activateConnection(model.ConnectionPath, model.DevicePath, model.SpecificPath);
                        } else if (!row.needsPassword) {
                            nmHandler.addAndActivateConnection(model.DevicePath, model.SpecificPath);
                        } else {
                            row.askPass = !row.askPass;
                            if (row.askPass)
                                pass.forceActiveFocus();
                        }
                    }
                }
                RowLayout {
                    x: 6
                    width: parent.width - 12
                    height: 40
                    spacing: 9
                    Circle {
                        size: 26
                        on: row.active
                        interactive: false
                        icon: {
                            const s = model.Signal || 0;
                            const q = s > 75 ? "excellent" : s > 50 ? "good" : s > 25 ? "ok" : "weak";
                            return "network-wireless-signal-" + q + "-symbolic";
                        }
                    }
                    PC3.Label {
                        Layout.fillWidth: true
                        text: model.ItemUniqueName
                        elide: Text.ElideRight
                        font.weight: row.active ? Font.DemiBold : Font.Normal
                        color: root.fg
                    }
                    PC3.Label {
                        visible: row.busy
                        text: "Подключение…"
                        font.pointSize: Kirigami.Theme.smallFont.pointSize
                        color: root.fgDim
                    }
                    Kirigami.Icon {
                        visible: row.secured
                        Layout.preferredWidth: 14
                        Layout.preferredHeight: 14
                        source: "object-locked-symbolic"
                        isMask: true
                        color: root.fgDim
                    }
                }
                PC3.TextField {
                    id: pass
                    visible: row.askPass
                    x: 41
                    y: 42
                    width: parent.width - 49
                    echoMode: TextInput.Password
                    placeholderText: "Пароль сети, затем Enter"
                    onAccepted: {
                        if (text !== "") {
                            nmHandler.addAndActivateConnection(model.DevicePath, model.SpecificPath, text);
                            text = "";
                            row.askPass = false;
                        }
                    }
                    Keys.onEscapePressed: row.askPass = false
                }
            }
        }
        PC3.Label {
            anchors.centerIn: parent
            visible: list.contentHeight < 8
            text: nmEnabled.wirelessEnabled ? "Ищу сети…" : "Wi-Fi выключен"
            color: root.fgDim
        }
    }

    Tile {
        Layout.fillWidth: true
        Layout.preferredHeight: 40
        hoverable: true
        onClicked: root.runAndClose("voidos-settings network")
        PC3.Label {
            anchors.verticalCenter: parent.verticalCenter
            x: 16
            text: "Настройки сети…"
            color: root.fg
        }
    }

    Component.onCompleted: nmHandler.requestScan()
    onVisibleChanged: if (visible) nmHandler.requestScan()
}
