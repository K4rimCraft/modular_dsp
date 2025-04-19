import sys
import time
import numpy
import scipy.fft
import scipy.signal
import sounddevice
import matplotlib.pyplot as plt
import keyboard
import scipy

frequency = 1000
amplitude = 0.4
chunkcount = 0
chunksize = 1024

device = None
samplerate = 44100
playing: bool = False
pastOut1 = 0
pastIn1 = 0
pastOut2 = 0
pastIn2 = 0


try:
    samplerate = sounddevice.query_devices(device, "output")["default_samplerate"]

    print(samplerate)

    def callback(outdata, _, __, status):
        if status:
            print(status, file=sys.stderr)
        global chunkcount

        time = (chunkcount * chunksize + numpy.arange(chunksize)) / samplerate
        time = time.reshape(-1, 1)  # For multiple Channels

        outdata[:] = amplitude * numpy.sin(2 * numpy.pi * frequency * time)

        chunkcount += 1


    with sounddevice.OutputStream(
        device=device,
        channels=1,
        callback=callback,
        samplerate=samplerate,
        blocksize=chunksize,
    ):
        print("#" * 80)
        print("press Return to quit")
        print("#" * 80)
        input()

except KeyboardInterrupt:
    print("Interrupt")
except Exception as e:
    print(e)
