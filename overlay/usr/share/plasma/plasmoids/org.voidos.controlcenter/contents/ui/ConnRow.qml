// One line of the connectivity module: toggle circle, name and state.
// The circle switches it on and off; the rest of the line opens its page (if it has one).
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami

Item {
    id: r
    property alias on: circ.on
    property alias icon: circ.icon
    property string title
    property string sub
    property bool hasPage: false
    signal toggled()
    signal opened()

    Layout.fillWidth: true
    Layout.fillHeight: true
    implicitHeight: 40

    Rectangle {
        anchors.fill: parent
        anchors.margins: -4
        radius: 12
        color: area.containsMouse && r.hasPage ? root.rowHover : "transparent"
        Behavior on color { ColorAnimation { duration: 120 } }
    }
    MouseArea {
        id: area
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: r.hasPage ? r.opened() : r.toggled()
    }
    Circle {
        id: circ
        anchors.verticalCenter: parent.verticalCenter
        onClicked: r.toggled()
    }
    Column {
        anchors.left: circ.right
        anchors.leftMargin: 9
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        spacing: 0
        PC3.Label {
            width: parent.width
            text: r.title
            font.weight: Font.DemiBold
            elide: Text.ElideRight
            color: root.fg
        }
        PC3.Label {
            width: parent.width
            text: r.sub
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            elide: Text.ElideRight
            color: root.fgDim
        }
    }
}
