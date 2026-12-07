from Qt import QtGui


import numpy as np
import pyqtgraph as pg

import src.globalVar as gbl


class FFTPlotWidget(pg.PlotWidget):
    def __init__(self):
        self.soundFFT = pg.PlotDataItem()

        self.soundFFT.setPen(pg.mkPen(width=1, color=QtGui.QColor(0, 255, 0, 200)))
        self.soundFFT.setFillLevel(-1)
        self.soundFFT.setFillBrush(pg.mkBrush(color=QtGui.QColor(0, 255, 0, 50)))

        FFTPlot = pg.PlotItem()
        FFTPlot.setMouseEnabled(x=False, y=False)
        FFTPlot.hideButtons()

        axisX: pg.AxisItem = FFTPlot.getAxis("bottom")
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

        axisY: pg.AxisItem = FFTPlot.getAxis("left")
        axisY.setGrid(50)
        axisY.setPen(pg.mkPen(width=1))
        axisY.setTickPen(pg.mkPen(width=1))
        axisY.setTickDensity(0.9)

        FFTPlot.setYRange(0, 2)
        FFTPlot.setLogMode(True, False)
        FFTPlot.disableAutoRange(axis=pg.ViewBox.YAxis)

        FFTPlot.vb.setLimits(xMin=np.log10(40), xMax=np.log10(30000), yMin=0, yMax=2)

        FFTPlot.addItem(self.soundFFT)
        FFTPlot.layout.setContentsMargins(5, 0, 0, 10)
        super().__init__(plotItem=FFTPlot)

    def fftGraphUpdate(self, samples: np.ndarray):
        Y = (4 / gbl.chunksize) * np.abs(np.fft.fft(samples))[
            1 : int(gbl.chunksize / 2)
        ]
        X = np.arange(len(Y)) * gbl.samplerate / gbl.chunksize

        self.soundFFT.setData(X, Y)
