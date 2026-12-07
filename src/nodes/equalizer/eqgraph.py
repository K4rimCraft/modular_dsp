import numpy as np
import pyqtgraph as pg

from pyqtgraph.Qt import QtCore


from Qt.QtCore import Signal
from Qt.QtCore import QTimer
class EQGraph(pg.GraphItem):
    pointsPositionsData = Signal(dict)

    def __init__(self):

        self.bandwidth = [1, 1, 1, 1, 1]
        self.dragPoint = None
        self.dragOffsetX = None
        self.dragOffsetY = None
        super().__init__()
        x = np.linspace(np.log10(50), np.log10(19000), 5)
        pos = np.column_stack((x, x**0))
        self.setData(pos=pos, size=10, pxMode=True)
        QTimer.singleShot(0, self.emitData)

    def emitData(self):
        flipped = np.transpose(self.data["pos"])
        self.pointsPositionsData.emit(
            {
                "Frequncy": 10 ** flipped[0],
                "Gains": flipped[1],
                "Bandwidth": self.bandwidth,
            }
        )

    def setData(self, **kwds):

        self.data = kwds
        if "pos" in self.data:
            npts = self.data["pos"].shape[0]
            self.data["adj"] = None
            self.data["size"] = [map_value(x, 1, 20, 15, 50) for x in self.bandwidth]
            self.data["data"] = np.empty(npts, dtype=[("index", int)])
            self.data["data"]["index"] = np.arange(npts)

        self.updateGraph()

    def updateGraph(self):
        pg.GraphItem.setData(self, **self.data)
        if "pos" in self.data:
            self.emitData()

    def wheelEvent(self, QWheelEvent):
        cursorPosition = QWheelEvent.pos()
        pointsAtCursor = self.scatter.pointsAt(cursorPosition)
        if len(pointsAtCursor) == 0:
            QWheelEvent.ignore()
            return
        self.dragPoint = pointsAtCursor[0]
        index = pointsAtCursor[0].data()[0]

        if QWheelEvent.delta() > 0:
            if self.bandwidth[index] < 20:
                self.bandwidth[index] += 1
            else:
                QWheelEvent.ignore()
                return
        else:
            if self.bandwidth[index] > 1:
                self.bandwidth[index] -= 1
            else:
                QWheelEvent.ignore()
                return

        self.data["size"] = [map_value(x, 1, 20, 25, 35) for x in self.bandwidth]
        self.updateGraph()
        QWheelEvent.accept()

    def mouseDragEvent(self, event):
       
        if event.button() != QtCore.Qt.MouseButton.LeftButton:
            event.ignore()
            return

        if event.isStart():
            cursorPosition = event.buttonDownPos()
            pointsAtCursor = self.scatter.pointsAt(cursorPosition)
            if len(pointsAtCursor) == 0:
                event.ignore()
                return
            self.dragPoint = pointsAtCursor[0]
            index = pointsAtCursor[0].data()[0]
            self.dragOffsetX = self.data["pos"][index][0] - cursorPosition.x()
            self.dragOffsetY = self.data["pos"][index][1] - cursorPosition.y()
            event.accept()
        elif event.isFinish():
            self.dragPoint = None
            return
        else:
            if self.dragPoint is None:
                event.ignore()
                return

        index = self.dragPoint.data()[0]

        posx = event.pos().x() + self.dragOffsetX
        posy = event.pos().y() + self.dragOffsetY

        # limit
        posx = max(np.log10(50), min(posx, np.log10(21000)))
        posy = max(0, min(posy, 2))
        
        # limit high and low pass in y because no gain
        if index == 0 or index == 4:
            posy = 1

        self.data["pos"][index][0] = posx
        self.data["pos"][index][1] = posy

        self.updateGraph()
        event.accept()
        

def map_value(value, from_min, from_max, to_min, to_max):

    normalized_value = (value - from_min) / (from_max - from_min)
    output_value = to_min + normalized_value * (to_max - to_min)
    return output_value
