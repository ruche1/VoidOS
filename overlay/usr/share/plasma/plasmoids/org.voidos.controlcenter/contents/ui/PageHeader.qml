// Header of a detail page: back button, title and an on/off switch.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami

RowLayout {
    id: h
    property string title
    property bool checked: false
    property bool showSwitch: true
    signal back()
    signal toggled(bool on)

    Layout.fillWidth: true
    Layout.preferredHeight: 32
    spacing: 8

    Rectangle {
        Layout.preferredWidth: 28
        Layout.preferredHeight: 28
        radius: 14
        color: backArea.containsMouse ? root.rowHover : "transparent"
        Kirigami.Icon {
            anchors.centerIn: parent
            width: 16
            height: 16
            source: "go-previous-symbolic"
            isMask: true
            color: root.fg
        }
        MouseArea {
            id: backArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: h.back()
        }
    }
    PC3.Label {
        Layout.fillWidth: true
        text: h.title
        font.pointSize: Kirigami.Theme.defaultFont.pointSize * 1.3
        font.weight: Font.Bold
        color: root.fg
    }
    Switch {
        visible: h.showSwitch
        checked: h.checked
        onToggled: on => h.toggled(on)
    }
}
