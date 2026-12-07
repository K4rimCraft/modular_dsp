import queue
import traceback
import numpy as np
import time as tio


from Qt.QtCore import Signal
from Qt.QtCore import QObject
import sounddevice

import timeit


import src.globalVar as gbl


class OutputSoundWorker(QObject):
    samples = Signal(np.ndarray)
    processingTime = Signal(float)

    def __init__(self, lastNode):
        super().__init__()
        self.node = lastNode

        self.samplerate = gbl.samplerate
        self.chunksize = gbl.chunksize

        self.stream = sounddevice.OutputStream(
            device=None,
            channels=1,
            samplerate=self.samplerate,
            blocksize=self.chunksize,
            dtype="float32",
            callback=self.audio_callback,
        )
        self.stream.start()

    def audio_callback(self, outdata, _, __, status):
        if status:
            print("Output Sounddevice warning:", status)

        try:

            start = timeit.default_timer()
            output_signal = self.node.compute()
            stop = timeit.default_timer()
            
            self.processingTime.emit(stop - start)
            self.samples.emit(output_signal)
            output_signal = np.asarray(output_signal, dtype=np.float32).reshape(-1, 1)
            outdata[:] = output_signal

        except Exception as e:
            print("Output Audio callback error:", e)

            outdata[:] = np.zeros((self.chunksize, 1), dtype=np.float32)


class InputSoundWorker(QObject):

    def __init__(self):
        super().__init__()

        self.buffer = queue.Queue(maxsize=5)
        self.samplerate = gbl.samplerate
        self.chunksize = gbl.chunksize

        self.stream = sounddevice.InputStream(
            device=None,
            channels=1,
            samplerate=self.samplerate,
            blocksize=self.chunksize,
            dtype="float32",
            callback=self.audio_callback,
        )
        self.stream.start()

    def audio_callback(self, indata, _, __, status):
        if status:
            print("Input Sounddevice warning:", status)

        try:
            self.buffer.put_nowait(indata.copy())
        except queue.Full:
            self.buffer.get_nowait()
            self.buffer.put_nowait(indata.copy())
