// The bold name of the active app next to the VoidOS menu, like the app name in the macOS menu bar
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.taskmanager as TaskManager
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root
    preferredRepresentation: fullRepresentation
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground

    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        sortMode: TaskManager.TasksModel.SortDisabled
    }

    readonly property string appName: {
        const idx = tasks.activeTask
        if (idx && idx.valid) {
            const n = tasks.data(idx, TaskManager.AbstractTasksModel.AppName)
            if (n)
                return n
        }
        return "Рабочий стол"
    }

    fullRepresentation: Item {
        Layout.minimumWidth: label.implicitWidth + Kirigami.Units.smallSpacing * 2
        Layout.preferredWidth: Layout.minimumWidth
        Layout.fillHeight: true
        PC3.Label {
            id: label
            anchors.centerIn: parent
            text: root.appName
            font.weight: Font.Bold
            elide: Text.ElideRight
        }
    }
}
