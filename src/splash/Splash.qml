/*
    Brutal Pop splash screen.
    Four sticker blocks pop in as Plasma's startup stages advance, above a
    stroked progress bar with a hard shadow. Plain QML, no images.

    SPDX-License-Identifier: GPL-3.0-or-later
*/

import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    id: root
    color: "#15141a"

    // Plasma sets 1..6 while starting; 6 means done
    property int stage

    readonly property real u: Kirigami.Units.gridUnit
    readonly property color cream: "#f4efe6"
    readonly property color ink: "#15141a"
    readonly property var accents: ["#ff5fa2", "#ffe14d", "#4ff0b8", "#4dc9ff"]
    readonly property bool animate: Kirigami.Units.longDuration > 1

    // dot grid, same as the wallpaper
    Canvas {
        anchors.fill: parent
        opacity: 0.09
        onPaint: {
            const ctx = getContext("2d");
            const step = root.u * 2.2;
            ctx.fillStyle = "#ffffff";
            for (let y = step / 2; y < height; y += step)
                for (let x = step / 2; x < width; x += step) {
                    ctx.beginPath();
                    ctx.arc(x, y, Math.max(1, root.u * 0.08), 0, 2 * Math.PI);
                    ctx.fill();
                }
        }
    }

    Column {
        anchors.centerIn: parent
        spacing: root.u * 2.5

        Row {
            id: blocks
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: root.u * 1.2

            Repeater {
                model: 4
                delegate: Item {
                    id: block
                    required property int index
                    readonly property bool on: root.stage >= index + 2
                    width: root.u * 3.4
                    height: width

                    // hard shadow
                    Rectangle {
                        x: root.u * 0.35; y: root.u * 0.35
                        width: parent.width; height: parent.height
                        color: block.on ? root.cream : "transparent"
                    }
                    Rectangle {
                        id: face
                        width: parent.width; height: parent.height
                        color: block.on ? root.accents[block.index] : root.ink
                        border.color: block.on ? root.ink : "#3a3644"
                        border.width: Math.max(2, root.u * 0.18)
                        // pop: shift up-left a little when it lights up
                        x: block.on ? -root.u * 0.12 : root.u * 0.35
                        y: x
                        Behavior on x { enabled: root.animate; NumberAnimation { duration: 180; easing.type: Easing.OutBack } }
                        Behavior on color { enabled: root.animate; ColorAnimation { duration: 120 } }
                    }
                }
            }
        }

        // progress bar
        Item {
            anchors.horizontalCenter: parent.horizontalCenter
            width: blocks.width
            height: root.u * 1.1

            Rectangle {
                x: root.u * 0.3; y: root.u * 0.3
                width: parent.width; height: parent.height
                color: root.accents[0]
            }
            Rectangle {
                anchors.fill: parent
                color: root.ink
                border.color: root.cream
                border.width: Math.max(2, root.u * 0.15)

                Rectangle {
                    x: parent.border.width * 2
                    y: parent.border.width * 2
                    height: parent.height - parent.border.width * 4
                    width: (parent.width - parent.border.width * 4) * Math.min(1, Math.max(0, root.stage - 1) / 5)
                    color: root.accents[1]
                    Behavior on width { enabled: root.animate; NumberAnimation { duration: 250 } }
                }
            }
        }
    }

}
