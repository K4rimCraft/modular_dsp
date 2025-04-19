import time
import numpy as np
import pyqtgraph as pg
from PyQt6.QtWidgets import QApplication, QMainWindow, QPushButton
from pyqtgraph.Qt import QtCore
from PyQt6.QtCore import QEvent, Qt,QThread, pyqtSignal, QObject, QTimer
import sounddevice

chunksize = 1024
pastOut1 = 0
pastIn1 = 0
pastOut2 = 0
pastIn2 = 0
chunkcount = 0


def map_value(value, from_min, from_max, to_min, to_max):

    normalized_value = (value - from_min) / (from_max - from_min)
    output_value = to_min + normalized_value * (to_max - to_min)
    return output_value



def saw(freq, time) -> np.ndarray:
    period = 1 / freq
    currtime = np.array(((period - (time % period)) - period / 2) / (period / 2))
    return currtime


def square(freq, time) -> np.ndarray:
    period = 1 / freq

    halfperiod = period / 2
    currtime = np.where((time % period) < halfperiod, 1, -1)
    return currtime


def triangle(freq, time) -> np.ndarray:
    period = 1 / freq
    halfperiod = period / 2

    first = ((time % halfperiod) / (halfperiod / 2)) - 1
    second = ((halfperiod - (time % halfperiod)) / (halfperiod / 2)) - 1
    currtime = np.where((time % period) < halfperiod, first, second)
    return currtime


TIME = (0 * chunksize + np.arange(chunksize)) / 44100
SQRE = square(3000, TIME)


def FFT(x) -> np.ndarray:
    """
    A recursive implementation of
    the 1D Cooley-Tukey FFT, the
    input should have a length of
    power of 2.
    """
    N = len(x)

    if N == 1:
        return x
    else:
        X_even = FFT(x[::2])
        X_odd = FFT(x[1::2])
        factor = np.exp(-2j * np.pi * np.arange(N) / N)

        X = np.concatenate(
            [
                X_even + factor[: int(N / 2)] * X_odd,
                X_even + factor[int(N / 2) :] * X_odd,
            ]
        )
        return X


def bellFilter(
    chunk: np.ndarray, bell_frequncy: int, bandwidth: int, gain
) -> np.ndarray:
    # b, a = scipy.signal.butter(2, 2000, "lowpass", fs=44100)

    k1 = -np.cos(2 * np.pi * bell_frequncy / 44100)
    k2 = (1 - np.tan(2 * np.pi * (bandwidth / 2) / 44100)) / (
        1 + np.tan(2 * np.pi * (bandwidth / 2) / 44100)
    )

    Pz = np.array([1, k1 * (1 + k2), k2])
    Qz = np.array([k2, k1 * (1 + k2), 1])
    Num = (Pz * (1 + gain) + Qz * (1 - gain)) / 2
    Den = Pz

    global pastIn1
    global pastOut1
    global pastIn2
    global pastOut2
    out = np.zeros(chunksize)
    for i in range(0, len(chunk)):

        out[i] = (
            Num[0] * chunk[i]
            + Num[1] * pastIn1
            + Num[2] * pastIn2
            - Den[1] * pastOut1
            - Den[2] * pastOut2
        )

        pastIn2 = pastIn1
        pastIn1 = chunk[i]
        pastOut2 = pastOut1
        pastOut1 = out[i]
    return out


def lowpassButterFilter(chunk: np.ndarray, cutoff_frequncy: int) -> np.ndarray:
    # b, a = scipy.signal.butter(2, 2000, "lowpass", fs=44100)
    ff = cutoff_frequncy / 44100
    ita = 1 / np.tan(np.pi * ff)
    q = np.sqrt(2)
    b0 = 1 / (1 + q * ita + ita * ita)
    b1 = 2 * b0
    b2 = b0
    a1 = 2 * (ita * ita - 1) * b0
    a2 = -(1 - q * ita + ita * ita) * b0

    global pastIn1
    global pastOut1
    global pastIn2
    global pastOut2
    out = np.zeros(chunksize)
    for i in range(0, len(chunk)):

        out[i] = (
            b0 * chunk[i] + b1 * pastIn1 + b2 * pastIn2 + a1 * pastOut1 + a2 * pastOut2
        )

        pastIn2 = pastIn1
        pastIn1 = chunk[i]
        pastOut2 = pastOut1
        pastOut1 = out[i]
    return out


def highpassButterFilter(chunk: np.ndarray, cutoff_frequncy: int) -> np.ndarray:
    # b, a = scipy.signal.butter(2, 2000, "lowpass", fs=44100)
    ff = cutoff_frequncy / 44100
    ita = 1 / np.tan(np.pi * ff)
    q = np.sqrt(2)
    b0 = 1 / (1 + q * ita + ita * ita)
    b1 = 2 * b0
    b2 = b0
    a1 = 2 * (ita * ita - 1) * b0
    a2 = -(1 - q * ita + ita * ita) * b0

    b0 = b0 * ita * ita
    b1 = -b1 * ita * ita
    b2 = b2 * ita * ita

    global pastIn1
    global pastOut1
    global pastIn2
    global pastOut2
    out = np.zeros(chunksize)
    for i in range(0, len(chunk)):

        out[i] = (
            b0 * chunk[i] + b1 * pastIn1 + b2 * pastIn2 + a1 * pastOut1 + a2 * pastOut2
        )

        pastIn2 = pastIn1
        pastIn1 = chunk[i]
        pastOut2 = pastOut1
        pastOut1 = out[i]
    return out


class Graph(pg.GraphItem):
    def __init__(self):
        self.bandwidth = [1, 1, 1, 1, 1]
        self.dragPoint = None
        self.dragOffsetX = None
        self.dragOffsetY = None
        self.onUpdate = None
        super().__init__()

    def connect(self, func):
        self.onUpdate = func

    def setData(self, **kwds):
        self.data = kwds
        if "pos" in self.data:
            npts = self.data["pos"].shape[0]
            self.data["adj"] = None
            self.data["size"] = [map_value(x, 1, 20, 25, 35) for x in self.bandwidth]
            self.data["data"] = np.empty(npts, dtype=[("index", int)])
            self.data["data"]["index"] = np.arange(npts)
        self.updateGraph()

    def updateGraph(self):
        pg.GraphItem.setData(self, **self.data)
        if self.onUpdate != None:
            self.onUpdate(self.data["pos"], self.bandwidth)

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
        posx = max(300, min(posx, 21000))
        posy = max(0, min(posy, 2))

        # limit high and low pass in y because no gain
        if index == 0 or index == 4:
            posy = 1

        self.data["pos"][index][0] = posx
        self.data["pos"][index][1] = posy

        self.updateGraph()
        event.accept()


class freqRes(pg.PlotDataItem):
    def __init__(self):
        self.low = None
        self.high = None
        self.bell1 = None
        self.bell2 = None
        self.bell3 = None

        super().__init__()
        self.setPen(pg.mkPen(width=3, color="w"))

    def compute(self, arrIn, high, bell1, bell2, bell3, low):
        self.low = low
        self.high = high
        self.bell1 = bell1
        self.bell2 = bell2
        self.bell3 = bell3

        output_signal = lowpassButterFilter(arrIn, cutoff_frequncy=low)
        output_signal = highpassButterFilter(output_signal, cutoff_frequncy=high)
        output_signal = bellFilter(output_signal, bell1[0], bell1[1] * 150, bell1[2])
        output_signal = bellFilter(output_signal, bell2[0], bell2[1] * 150, bell2[2])
        output_signal = bellFilter(output_signal, bell3[0], bell3[1] * 150, bell3[2])
        Y = (2/ chunksize) *np.abs(np.fft.fft(output_signal))[1 : int(chunksize / 2)]
        X = np.arange(len(Y)) * 44100 / chunksize

        self.setData(X, Y)
        return output_signal




class SDRWorker(QObject):
    end_of_run = pyqtSignal()
    def __init__(self,compute):
        self.compute = compute
        super().__init__()
        
    
    def run(self):
        print("Starting run()")
        try:
            def callback(outdata, _, __, status):
                if status:
                    print(status)
                global chunkcount
                time = (chunkcount * chunksize + np.arange(chunksize)) / 44100
                  # For multiple Channels
                arrIn = triangle(1000, time)
                arrOut=   self.compute(arrIn)
                 
                arrOut = arrOut.reshape(-1, 1)
                # outdata[:] = amplitude * numpy.sin(2 * numpy.pi * frequency * time)
                outdata[:] = arrOut
                chunkcount += 1
            with sounddevice.OutputStream(
                device=None,
                channels=1,
                callback=callback,
                samplerate=44100,
                blocksize=chunksize,
            )  : 
                input()

        except KeyboardInterrupt:
            print("Interrupt")
        except Exception as e:
            print(e)
        self.end_of_run.emit() # let MainWindow know we're done


class MainWindow(QMainWindow):
    def __init__(self):
        self.freqResponse = freqRes()
        self.arg = None
        self.bandwidth = None
        # self.start_t = time.time() # used for benchmarking
        super().__init__()

        self.sdr_thread = QThread()
        worker = SDRWorker(compute=self.ccc)
        worker.moveToThread(self.sdr_thread)

        # This is what keeps the run() function repeating nonstop
      
        
        self.sdr_thread.started.connect(worker.run) # kicks off the first run() when the thread starts
        self.sdr_thread.start() # start thread
        
        myPlotITEM = pg.PlotItem()
        myPlotITEM.setMouseEnabled(x=False, y=False)
        myPlotITEM.hideButtons()
        myPlotITEM.showGrid(True, True)
        myPlotITEM.hideAxis("left")
        myPlotITEM.hideAxis("bottom")
        # myPlotITEM.setXRange(0, 200)
        myPlotITEM.setYRange(0, 2)
        # myPlotITEM.disableAutoRange(axis=None)

        myFloatingPoints = Graph()
        myFloatingPoints.connect(self.fefef)

        x = np.linspace(2000, 19000, 5)
        pos = np.column_stack((x, x**0))
        myFloatingPoints.setData(pos=pos, size=10, pxMode=True)

        myPlotITEM.addItem(myFloatingPoints)
        myPlotITEM.addItem(pg.GridItem())

        myPlotITEM.addItem(self.freqResponse)

        
        self.setCentralWidget(pg.PlotWidget(plotItem=myPlotITEM))

    def fefef(self, arg, bandwidth):
        self.arg = arg
        self.bandwidth = bandwidth
    
        # print('FPS:', 1/(time.time()-self.start_t))
        # self.start_t = time.time()
    def ccc(self, arrIn):
   
      return  self.freqResponse.compute(
                    arrIn,
                    self.arg[0][0],
                    [
                        self.arg[1][0],
                        self.bandwidth[1],
                        self.arg[1][1],
                    ],
                    [
                        self.arg[2][0],
                        self.bandwidth[2],
                        self.arg[2][1],
                    ],
                    [
                        self.arg[3][0],
                        self.bandwidth[3],
                        self.arg[3][1],
                    ],
                    self.arg[4][0],
                )

pg.setConfigOptions(antialias=True)
app = QApplication([])
window = MainWindow()
window.show()
app.exec()
