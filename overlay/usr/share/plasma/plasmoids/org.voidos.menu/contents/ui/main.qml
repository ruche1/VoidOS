// VoidOS menu: the logo in the top-left corner, like the Apple menu in macOS
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root
    preferredRepresentation: compactRepresentation
    toolTipMainText: "VoidOS"
    toolTipSubText: "Меню системы"

    P5Support.DataSource {
        id: exec
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => disconnectSource(source)
    }
    function run(cmd) {
        root.expanded = false
        exec.connectSource(cmd)
    }

    readonly property var items: [
        { t: "Об этой системе", c: "voidos-settings about" },
        { sep: true },
        { t: "Настройки…", c: "voidos-settings" },
        { t: "Магазин", c: "voidos-store" },
        { t: "Обновления", c: "voidos-updater" },
        { t: "Все программы", c: "voidos-launchpad" },
        { sep: true },
        { t: "Сменить тему", c: "voidos-theme toggle" },
        { sep: true },
        { t: "Заблокировать экран", c: "loginctl lock-session" },
        { t: "Перезагрузить…", c: "qdbus6 org.kde.LogoutPrompt /LogoutPrompt promptReboot" },
        { t: "Выключить…", c: "qdbus6 org.kde.LogoutPrompt /LogoutPrompt promptShutDown" },
        { sep: true },
        { t: "Выйти…", c: "qdbus6 org.kde.LogoutPrompt /LogoutPrompt promptLogout" }
    ]

    compactRepresentation: MouseArea {
        Layout.minimumWidth: Kirigami.Units.iconSizes.smallMedium + Kirigami.Units.smallSpacing * 2
        Layout.maximumWidth: Layout.minimumWidth
        hoverEnabled: true
        onClicked: root.expanded = !root.expanded
        Rectangle {
            anchors.fill: parent
            anchors.margins: 1
            radius: 6
            color: Kirigami.Theme.textColor
            opacity: parent.containsMouse || root.expanded ? 0.12 : 0
            Behavior on opacity { NumberAnimation { duration: 120 } }
        }
        Kirigami.Icon {
            anchors.centerIn: parent
            width: Kirigami.Units.iconSizes.smallMedium
            height: width
            source: "/usr/share/voidos/logo.svg"
        }
    }

    fullRepresentation: ColumnLayout {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 13
        Layout.preferredWidth: Kirigami.Units.gridUnit * 13
        spacing: 0
        Repeater {
            model: root.items
            delegate: Loader {
                Layout.fillWidth: true
                sourceComponent: modelData.sep ? sepComponent : itemComponent
                property var entry: modelData
            }
        }
        Component {
            id: sepComponent
            Item {
                implicitHeight: Kirigami.Units.smallSpacing * 2 + 1
                Rectangle {
                    anchors.verticalCenter: parent.verticalCenter
                    width: parent.width; height: 1
                    color: Kirigami.Theme.textColor
                    opacity: 0.12
                }
            }
        }
        Component {
            id: itemComponent
            PC3.ItemDelegate {
                text: entry.t
                onClicked: root.run(entry.c)
            }
        }
    }
}
