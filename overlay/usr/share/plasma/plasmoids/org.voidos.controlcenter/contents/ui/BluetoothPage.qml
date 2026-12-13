// Bluetooth page: switch and paired devices (click to connect or disconnect).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami
import org.kde.bluezqt as BluezQt

ColumnLayout {
    id: page
    spacing: 10

    PageHeader {
        title: "Bluetooth"
        checked: root.btOn
        showSwitch: root.hasBt
        onToggled: on => root.setBluetooth(on)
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
            boundsBehavior: Flickable.StopAtBounds
            model: root.btOn ? devices : null

            delegate: Item {
                id: row
                width: ListView.view.width
                height: model.Paired ? 44 : 0
                visible: model.Paired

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
                    onClicked: model.Connected ? model.Device.disconnectFromDevice() : model.Device.connectToDevice()
                }
                RowLayout {
                    x: 6
                    width: parent.width - 12
                    height: parent.height
                    spacing: 9
                    Circle {
                        size: 28
                        on: model.Connected
                        interactive: false
                        icon: model.Icon || "bluetooth-active-symbolic"
                    }
                    Column {
                        Layout.fillWidth: true
                        PC3.Label {
                            width: parent.width
                            text: model.Name
                            elide: Text.ElideRight
                            color: root.fg
                        }
                        PC3.Label {
                            width: parent.width
                            visible: text !== ""
                            text: model.Connecting ? "Подключение…" : model.Connected ? "Подключено" : ""
                            font.pointSize: Kirigami.Theme.smallFont.pointSize
                            color: root.fgDim
                        }
                    }
                }
            }
        }
        PC3.Label {
            anchors.centerIn: parent
            width: parent.width - 24
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            visible: list.contentHeight < 8
            text: !root.hasBt ? "На этом компьютере нет Bluetooth"
                : !root.btOn ? "Bluetooth выключен" : "Нет сопряжённых устройств"
            color: root.fgDim
        }
    }

    Tile {
        Layout.fillWidth: true
        Layout.preferredHeight: 40
        hoverable: true
        visible: root.hasBt
        onClicked: root.runAndClose("systemsettings kcm_bluetooth")
        PC3.Label {
            anchors.verticalCenter: parent.verticalCenter
            x: 16
            text: "Добавить устройство…"
            color: root.fg
        }
    }

    BluezQt.DevicesModel {
        id: devices
    }
}
