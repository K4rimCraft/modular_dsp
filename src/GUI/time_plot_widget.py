from Qt import QtWidgets, QtCore

import numpy as np
import pyqtgraph as pg


import src.globalVar as gbl


class TimePlotWidget(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.soundTime = pg.PlotDataItem()
        self.soundTime.setPen(pg.mkPen(width=3, color="w"))

        TimePlot = pg.PlotItem()
        TimePlot.setMouseEnabled(x=False, y=False)
        TimePlot.hideButtons()

        TimePlot.hideAxis("left")
        TimePlot.hideAxis("bottom")
        TimePlot.setYRange(-2, 2)
        TimePlot.setXRange(0, (gbl.chunksize / 2))
        TimePlot.disableAutoRange(axis=pg.ViewBox.XAxis)
        TimePlot.addItem(self.soundTime)

        self.plotWidget = pg.PlotWidget(plotItem=TimePlot)

        self.freezeButton = QtWidgets.QPushButton("Freeze", self.plotWidget)

        self.bufferLabel = QtWidgets.QLabel("Buffer:                ", self.plotWidget)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.plotWidget)

        self.freeze = False
        self.freezeButton.clicked.connect(self.toggle_freeze)

        self.plotWidget.resizeEvent = self._on_resize
        self._buffer_value = 0
        self._buffer_label_timer = QtCore.QTimer()
        self._buffer_label_timer.timeout.connect(self._refresh_buffer_label)
        self._buffer_label_timer.start(100)

    def _on_resize(self, event):
        super(pg.PlotWidget, self.plotWidget).resizeEvent(event)
        plot_size = self.plotWidget.size()
        self.freezeButton.move(10, plot_size.height() - 40)
        self.bufferLabel.move(
            plot_size.width() - self.bufferLabel.width() - 15, plot_size.height() - 35
        )

    def toggle_freeze(self):
        self.freeze = not self.freeze
        self.freezeButton.setStyleSheet(
            "background-color: rgba(80,80,130,150);"
            if self.freeze
            else "background-color: rgba(80,80,130,0);"
        )

    def timeGraphUpdate(self, samples: np.ndarray):
        if self.freeze == False:
            trigger_point = find_trigger_rising(
                samples, threshold=0.1, hysteresis=0.05
            )  # Added hysteresis here
            Y = samples[trigger_point : trigger_point + int(gbl.chunksize / 2)]
            X = np.arange(len(Y))

            self.soundTime.setData(X, Y)

    def updateBufferLabel(self, value):
        self._buffer_value = value

    def _refresh_buffer_label(self):
        value = self._buffer_value
        self.bufferLabel.setText(
            "Buffer: " + "{0:.2f}".format(value / gbl.buffertime * 100) + " %"
        )
        if gbl.buffertime < value:
            self.bufferLabel.setStyleSheet("color: red;")
        else:
            self.bufferLabel.setStyleSheet("")


def find_trigger_rising(data, threshold, hysteresis=0.1):

    for i in range(1, len(data)):
        if data[i] > threshold and data[i - 1] <= threshold:
            return i

    return 0
