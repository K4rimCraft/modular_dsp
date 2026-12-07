import os
from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode
import pyqtgraph as pg

import numpy as np
from NodeGraphQt import NodeBaseWidget
import pywinstyles
import src.DSP.filters as Filters
import src.DSP.oscillators as osc

from Qt import QtGui

import src.globalVar as gbl
from src.nodes.equalizer.eqgraph import EQGraph
from src.nodes.equalizer.filterfreqresponse import filterFrequncyResponse


class FreqResponsePlotWidget(pg.PlotWidget):
    def __init__(self):
        self.fitlerResponse = filterFrequncyResponse()

        FilterPlot = pg.PlotItem()
        FilterPlot.setMouseEnabled(x=False, y=False)
        FilterPlot.hideButtons()

        axisX: pg.AxisItem = FilterPlot.getAxis("bottom")
        axisX.setGrid(50)
        axisX.setPen(pg.mkPen(width=1))
        axisX.setTickPen(pg.mkPen(width=1))
        axisX.setTickDensity(0.9)
        majorticks = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000]
        minorticks = [
            20,
            30,
            40,
            70,
            80,
            90,
            300,
            400,
            600,
            700,
            800,
            900,
            3000,
            4000,
            6000,
            7000,
            8000,
            9000,
        ]

        axisX.setTicks(
            [
                [(np.log10(v), f"{v}Hz") for v in majorticks],
                [(np.log10(v), "") for v in minorticks],
            ]
        )

        axisY: pg.AxisItem = FilterPlot.getAxis("left")
        axisY.setGrid(50)
        axisY.setPen(pg.mkPen(width=1))
        axisY.setTickPen(pg.mkPen(width=1))
        axisY.setTickDensity(0.9)

        FilterPlot.setYRange(0, 2)
        FilterPlot.setLogMode(True, False)
        FilterPlot.disableAutoRange(axis=pg.ViewBox.YAxis)

        FilterPlot.vb.setLimits(xMin=np.log10(40), xMax=np.log10(30000), yMin=0, yMax=2)

        self.parametricEqualizerPoints = EQGraph()

        self.parametricEqualizerPoints.pointsPositionsData.connect(
            self.fitlerResponse.computation
        )

        FilterPlot.setDefaultPadding(10)

        FilterPlot.addItem(self.fitlerResponse)
        FilterPlot.addItem(self.parametricEqualizerPoints)
        FilterPlot.layout.setContentsMargins(15, 30, 30, 15)
        super().__init__(plotItem=FilterPlot)
        self.setStyleSheet(
            "background-color: transparent; border: 1px solid rgba(70,70,70,255)"
        )


class DummyFreqResponsePlotWidget(pg.PlotWidget):
    def __init__(self, parametricEqualizerPoints):
        self.fitlerResponse = filterFrequncyResponse()
        FilterPlot = pg.PlotItem()
        FilterPlot.setMouseEnabled(x=False, y=False)
        FilterPlot.hideButtons()

        FilterPlot.setYRange(0, 2)
        FilterPlot.setLogMode(True, False)
        FilterPlot.disableAutoRange(axis=pg.ViewBox.YAxis)
        FilterPlot.hideAxis("bottom")
        FilterPlot.hideAxis("left")
        FilterPlot.vb.setLimits(xMin=np.log10(40), xMax=np.log10(30000), yMin=0, yMax=2)

        parametricEqualizerPoints.pointsPositionsData.connect(
            self.fitlerResponse.computation
        )
        self.grid = pg.GridItem()
        self.grid.setTickSpacing(x=[0.5], y=[0.5])

        FilterPlot.addItem(self.grid)
        FilterPlot.addItem(self.fitlerResponse)

        super().__init__(plotItem=FilterPlot)
        self.setStyleSheet(
            "background-color: transparent; border: 1px solid rgba(70,70,70,255)"
        )
        self.setBackground(None)


class warper(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self._button = QtWidgets.QPushButton("Edit Filters")
        self._button.clicked.connect(self.open_popup)

        self._popup = FreqResponsePlotWidget()
        self.dummy = DummyFreqResponsePlotWidget(self._popup.parametricEqualizerPoints)

        self._popup.setFixedSize(650, 300)
        self.dummy.setFixedSize(300, 200)
        pywinstyles.apply_style(self._popup, "dark")

        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.dummy)
        layout.addWidget(self._button)

    def open_popup(self):
        if not self._popup.isVisible():
            self._popup.show()
        self._popup.raise_()
        self._popup.activateWindow()


class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("equalizer_node")
        self.set_custom_widget(warper())
        # self._popup.setAttribute(QtWidgets.Qt.WA_DeleteOnClose, False)  # Prevent auto-delete

    def get_value(self):
        return

    def set_value(self, value):
        return


class EqualizerNode(BaseNode):
    """
    Example node.
    """

    # set a unique node identifier.
    __identifier__ = "dsp"

    # set the initial default node name.
    NODE_NAME = "Equalizer Node"

    def __init__(self):
        super(EqualizerNode, self).__init__()

        self.lowPass = Filters.lowpassButterFilter()
        self.highPass = Filters.highpassButterFilter()
        self.bell1 = Filters.bellFilter()
        self.bell2 = Filters.bellFilter()
        self.bell3 = Filters.bellFilter()

        self.parameters = None
        self.set_color(43, 28, 16)
        # self.set_icon(os.getcwd() + "/src/Assets/reverb.svg")
        # create input and output port.

        self.add_input("in")
        self.add_output("out")
        self.node_widget = NodeWidgetWrapper(self.view)

        def updateParameters(parameters):
            self.highPass.coefficents(parameters["Frequncy"][0])
            self.bell1.coefficents(
                parameters["Frequncy"][1],
                parameters["Bandwidth"][1] * 150,
                parameters["Gains"][1],
            )
            self.bell2.coefficents(
                parameters["Frequncy"][2],
                parameters["Bandwidth"][2] * 150,
                parameters["Gains"][2],
            )
            self.bell3.coefficents(
                parameters["Frequncy"][3],
                parameters["Bandwidth"][3] * 150,
                parameters["Gains"][3],
            )
            self.lowPass.coefficents(parameters["Frequncy"][4])

        self.node_widget.get_custom_widget()._popup.parametricEqualizerPoints.pointsPositionsData.connect(
            updateParameters
        )

        self.add_custom_widget(self.node_widget)

    def compute(self):
        port = self.get_input("in")

        if not port:
            return np.zeros(gbl.chunksize)

        connections = port.connected_ports()
        if not connections:
            return np.zeros(gbl.chunksize)

        upstream_node = connections[0].node()

        output_signal = upstream_node.compute()

        output_signal = self.highPass.computation(output_signal)
        output_signal = self.bell1.computation(output_signal)
        output_signal = self.bell2.computation(output_signal)
        output_signal = self.bell3.computation(output_signal)
        output_signal = self.lowPass.computation(output_signal)

        return output_signal
