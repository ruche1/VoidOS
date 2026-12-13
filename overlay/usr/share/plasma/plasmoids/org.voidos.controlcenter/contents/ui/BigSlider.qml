// The macOS Control Center slider: a thick rounded track, a white fill with the icon at its
// start and a white knob. Drag or scroll to change; click the icon to (un)mute.
import QtQuick
import org.kde.kirigami as Kirigami

Item {
    id: s
    property real value: 0          // 0..1
    property string icon
    property bool dimmed: false     // e.g. muted
    signal moved(real v)
    signal iconClicked()

    implicitHeight: 26
    readonly property real knob: height
    readonly property real shown: Math.max(0, Math.min(1, value))

    Rectangle {
        id: track
        anchors.fill: parent
        radius: height / 2
        color: root.track
    }
    Rectangle {
        id: fill
        height: parent.height
        width: s.knob + s.shown * (s.width - s.knob)
        radius: height / 2
        color: s.dimmed ? root.fillDim : root.fill
        Behavior on width { enabled: !area.pressed; NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
    }
    Kirigami.Icon {
        x: 6
        anchors.verticalCenter: parent.verticalCenter
        width: 15
        height: 15
        source: s.icon
        isMask: true
        color: root.iconOnFill
    }
    // the knob: a white disc with a hairline and a soft shadow
    Rectangle {
        x: fill.width - s.knob + 1
        y: 1
        width: s.knob - 2
        height: s.knob - 2
        radius: width / 2
        color: "white"
        border.width: 1
        border.color: Qt.rgba(0, 0, 0, 0.10)
        Rectangle {
            z: -1
            anchors.fill: parent
            anchors.topMargin: 2
            anchors.bottomMargin: -2
            radius: width / 2
            color: Qt.rgba(0, 0, 0, 0.12)
        }
    }

    MouseArea {
        id: area
        anchors.fill: parent
        property bool pressOnIcon: false
        property real startX: 0
        cursorShape: Qt.PointingHandCursor

        function valueAt(x) {
            return Math.max(0, Math.min(1, (x - s.knob / 2) / Math.max(1, s.width - s.knob)));
        }
        onPressed: mouse => {
            startX = mouse.x;
            pressOnIcon = mouse.x < 26 && s.shown > 0.08;
            if (!pressOnIcon)
                s.moved(valueAt(mouse.x));
        }
        onPositionChanged: mouse => {
            if (pressOnIcon && Math.abs(mouse.x - startX) > 4)
                pressOnIcon = false;
            if (!pressOnIcon)
                s.moved(valueAt(mouse.x));
        }
        onReleased: mouse => {
            if (pressOnIcon)
                s.iconClicked();
            pressOnIcon = false;
        }
        onWheel: wheel => {
            const step = wheel.angleDelta.y > 0 ? 0.05 : -0.05;
            s.moved(Math.max(0, Math.min(1, s.value + step)));
        }
    }
}
