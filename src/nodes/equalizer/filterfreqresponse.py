import pyqtgraph as pg

from src.DSP.filters import lowpassButterFilter, highpassButterFilter, bellFilter
from src.globalVar  import chunksize, samplerate
import numpy as np


class filterFrequncyResponse(pg.PlotDataItem):
    def __init__(self):
        self.lowPass = lowpassButterFilter()
        self.highPass = highpassButterFilter()
        self.bell1 = bellFilter()
        self.bell2 = bellFilter()
        self.bell3 = bellFilter()
        self.impulse = [0] * chunksize
        self.impulse[0] = 1
        super().__init__()
        self.setPen(pg.mkPen(width=3, color="w"))

    def computation(self, parameters):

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

        output_signal = self.highPass.computation(self.impulse)
        output_signal = self.bell1.computation(output_signal)
        output_signal = self.bell2.computation(output_signal)
        output_signal = self.bell3.computation(output_signal)
        output_signal = self.lowPass.computation(output_signal)
 
        
        Y = np.abs(np.fft.fft(output_signal))[1 : int(chunksize / 2)]
        X = np.arange(len(Y)) * samplerate / chunksize
      
        self.setData(X, Y)

