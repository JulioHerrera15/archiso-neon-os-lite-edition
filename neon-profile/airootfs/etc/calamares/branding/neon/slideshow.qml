import QtQuick 2.15

Rectangle {
    id: root
    anchors.fill: parent
    color: "#1A4D6D"  // Color de fondo coincidente con tu tema

    // Funciones requeridas por slideshowAPI 2
    function onActivate() {
        fadeIn.start()
    }
    
    function onLeave() {
        fadeOut.start()
    }

    Image {
        id: slideImage
        anchors.centerIn: parent
        source: "slideshow/alci.png"
        fillMode: Image.PreserveAspectFit
        width: Math.min(parent.width * 0.8, sourceSize.width)
        height: Math.min(parent.height * 0.8, sourceSize.height)
        smooth: true
        opacity: 0

        NumberAnimation on opacity {
            id: fadeIn
            from: 0
            to: 1
            duration: 1000
            easing.type: Easing.InOutQuad
        }

        NumberAnimation on opacity {
            id: fadeOut
            from: 1
            to: 0
            duration: 500
            easing.type: Easing.InOutQuad
        }
    }

    // Texto opcional debajo de la imagen
    Text {
        anchors {
            top: slideImage.bottom
            topMargin: 30
            horizontalCenter: parent.horizontalCenter
        }
        text: "Instalando neon OS Lite Edition..."
        font.pixelSize: 18
        font.family: "Sans Serif"
        color: "#FFFFFF"
        opacity: slideImage.opacity
    }
}