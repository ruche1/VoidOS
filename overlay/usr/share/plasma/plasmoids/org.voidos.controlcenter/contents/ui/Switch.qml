// A macOS-style switch for the page headers.
import QtQuick

Rectangle {
    id: sw
    property bool checked: false
    signal toggled(bool on)

    implicitWidth: 40
    implicitHeight: 24
    radius: height / 2
    color: checked ? root.accent : root.track
    Behavior on color { ColorAnimation { duration: 160 } }

    Rectangle {
        width: parent.height - 4
        height: width
        radius: width / 2
        y: 2
        x: sw.checked ? sw.width - width - 2 : 2
        color: "white"
        border.width: 1
        border.color: Qt.rgba(0, 0, 0, 0.08)
        Behavior on x { NumberAnimation { duration: 180; easing.type: Easing.OutBack } }
    }
    MouseArea {
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        onClicked: sw.toggled(!sw.checked)
    }
}
