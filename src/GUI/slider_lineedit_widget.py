import os
from Qt import QtWidgets, QtCore, QtGui


class SliderLineEditWidget(QtWidgets.QWidget):

    valueChanged = QtCore.Signal(float)

    def __init__(
        self,
        minimum,
        maximum,
        init,
        resolution=1,
        tooltip="",
        integer=False,
        parent=None,
    ):

        super().__init__(parent)
        self.integer = integer
        self.resolution = resolution
        self.minimum = minimum
        self.maximum = maximum
        hbox = QtWidgets.QHBoxLayout(self)

        self.slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal, self)
        self.slider.setMinimum(minimum * self.resolution)
        self.slider.setMaximum(maximum * self.resolution)
        self.slider.setValue(init * self.resolution)
        self.slider.setStyleSheet("background-color: rgba(0,0,0,0);")
        self.slider.setToolTip(tooltip)
        hbox.addWidget(self.slider, 4)

        self.lineedit = QtWidgets.QLineEdit(self)
        self.lineedit.setText(str(init))
        self.lineedit.setValidator(QtGui.QDoubleValidator())
        hbox.addWidget(self.lineedit, 1)

        self.slider.valueChanged.connect(self.emitValue)

        self.lineedit.editingFinished.connect(self.updateSlider)

        self.setWindowTitle("Slider and Line Edit Widget")
        self.setGeometry(300, 300, 350, 100)

    def updateALL(self, value):
        self.lineedit.setText(str(value))
        self.slider.setValue(value * self.resolution)

    def updateSlider(self):

        try:
            if self.integer == True:
                value = int(float(self.lineedit.text()))
            else:
                value = float(self.lineedit.text())

            if value < self.minimum:
                value = self.minimum
            elif value > self.maximum:
                value = self.maximum
            self.slider.setValue(value * self.resolution)
            self.emitValue(value * self.resolution)
        except ValueError as e:
            print(e)
            pass

    def emitValue(self, value):

        self.lineedit.setText(str(value / self.resolution))
        self.valueChanged.emit(value / self.resolution)
