// A Control Center module: a rounded glass plate. Children go inside it.
import QtQuick

Rectangle {
    id: tile
    property bool hoverable: false
    readonly property bool hovered: area.containsMouse
    signal clicked()
    default property alias content: inner.data

    radius: 18
    color: hoverable && area.containsMouse ? root.tileHover : root.tileColor
    border.width: 1
    border.color: root.tileBorder
    Behavior on color { ColorAnimation { duration: 140 } }

    // a soft press, like macOS modules
    scale: hoverable && area.pressed ? 0.965 : 1.0
    Behavior on scale { NumberAnimation { duration: 180; easing.type: Easing.OutBack } }

    MouseArea {
        id: area
        anchors.fill: parent
        hoverEnabled: tile.hoverable
        enabled: tile.hoverable
        cursorShape: tile.hoverable ? Qt.PointingHandCursor : Qt.ArrowCursor
        onClicked: tile.clicked()
    }
    Item {
        id: inner
        anchors.fill: parent
    }
}
