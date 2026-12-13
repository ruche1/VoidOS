// The round toggle of a module: accent-coloured when on, a quiet grey disc when off.
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: c
    property bool on: false
    property string icon
    property int size: 30
    property bool interactive: true
    signal clicked()

    width: size
    height: size
    radius: size / 2
    color: on ? root.accent : root.offCircle
    Behavior on color { ColorAnimation { duration: 180 } }
    scale: area.pressed ? 0.9 : 1.0
    Behavior on scale { NumberAnimation { duration: 160; easing.type: Easing.OutBack } }

    Kirigami.Icon {
        anchors.centerIn: parent
        width: Math.round(c.size * 0.54)
        height: width
        source: c.icon
        isMask: true
        color: c.on ? "white" : root.fg
    }
    MouseArea {
        id: area
        anchors.fill: parent
        enabled: c.interactive
        cursorShape: Qt.PointingHandCursor
        onClicked: c.clicked()
    }
}
