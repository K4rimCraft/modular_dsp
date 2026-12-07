

import os
# from Qt.QtWidgets import QApplication, QWidget, QVBoxLayout
# from Qt.QtSvg import QSvgWidget
# import sys

# app = QApplication(sys.argv)
# window = QWidget()
# layout = QVBoxLayout()

# # Create an QSvgWidget
# svg_widget = QSvgWidget(os.getcwd() + "/src/Assets/sigma.svg")  # Replace with your SVG file path

# layout.addWidget(svg_widget)
# window.setLayout(layout)
# window.show()
# sys.exit(app.exec_())

from Qt import QtWidgets, QtCore

class ScrollableHBox(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        # Main layout of this widget
        main_layout = QtWidgets.QVBoxLayout(self)

        # Create a scroll area
        scroll_area = QtWidgets.QScrollArea()
        scroll_area.setWidgetResizable(True)

        # Create a container widget and set an HBoxLayout to it
        container = QtWidgets.QWidget()
        hbox = QtWidgets.QHBoxLayout(container)
        hbox.setContentsMargins(0, 0, 0, 0)
        hbox.setSpacing(10)

        # Add widgets to the HBoxLayout
        for i in range(20):
            button = QtWidgets.QPushButton(f"Button {i+1}")
            hbox.addWidget(button)

        # Set the container as the widget of the scroll area
        scroll_area.setWidget(container)
        scroll_area.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        # scroll_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)

        # 👇 Remove the scroll area frame
        scroll_area.setFrameShape(QtWidgets.QFrame.NoFrame)
        # Add the scroll area to the main layout
        main_layout.addWidget(scroll_area)

# Run the app
if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    window = ScrollableHBox()
    window.resize(600, 100)
    window.show()
    sys.exit(app.exec_())
