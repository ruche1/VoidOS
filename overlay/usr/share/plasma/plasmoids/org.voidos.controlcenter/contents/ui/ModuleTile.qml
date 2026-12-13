// A square-ish module with one toggle (Не беспокоить, Тема): the whole tile is the button.
import QtQuick
import org.kde.plasma.components as PC3
import org.kde.kirigami as Kirigami

Tile {
    id: m
    property alias on: circ.on
    property alias icon: circ.icon
    property string title
    property string sub
    hoverable: true

    Circle {
        id: circ
        x: 12
        anchors.verticalCenter: parent.verticalCenter
        onClicked: m.clicked()
    }
    Column {
        anchors.left: circ.right
        anchors.leftMargin: 9
        anchors.right: parent.right
        anchors.rightMargin: 8
        anchors.verticalCenter: parent.verticalCenter
        PC3.Label {
            width: parent.width
            text: m.title
            font.weight: Font.DemiBold
            wrapMode: Text.WordWrap
            maximumLineCount: 2
            elide: Text.ElideRight
            lineHeight: 0.9
            color: root.fg
        }
        PC3.Label {
            width: parent.width
            visible: m.sub !== ""
            text: m.sub
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            elide: Text.ElideRight
            color: root.fgDim
        }
    }
}
