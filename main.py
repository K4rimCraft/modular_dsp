import sys
import time
import numpy
import scipy.fft
import scipy.signal
import sounddevice
import matplotlib.pyplot as plt
import keyboard
import scipy

frequency = 440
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


def calculate_frequency_response(b, a, num_points=512):
    """
    Calculates the frequency response of an IIR filter.

    Args:
        b (array-like): Numerator coefficients of the filter.
        a (array-like): Denominator coefficients of the filter.
        num_points (int): Number of frequency points to evaluate.

    Returns:
        tuple: A tuple containing:
            - w (ndarray): Array of angular frequencies.
            - h (ndarray): Array of complex frequency response values.
    """
    # Create an array of frequencies (from 0 to pi radians)
    w = numpy.linspace(0, numpy.pi, num_points, endpoint=False)

    # Initialize numerator and denominator of H(e^jw)
    numerator = numpy.zeros(num_points, dtype=complex)
    denominator = numpy.zeros(num_points, dtype=complex)

    # Calculate the numerator
    for i, b_coeff in enumerate(b):
        numerator += b_coeff * numpy.exp(-1j * i * w)

    # Calculate the denominator
    for i, a_coeff in enumerate(a):
        denominator += a_coeff * numpy.exp(-1j * i * w)

    # Calculate the frequency response
    h = numerator / denominator
    return w, h




def bellFilter(chunk: numpy.ndarray, bell_frequncy: int, bandwidth: int, gain) -> numpy.ndarray:
    # b, a = scipy.signal.butter(2, 2000, "lowpass", fs=44100)
     
    k1=-numpy.cos(2*numpy.pi*bell_frequncy/44100);
    k2=(1-numpy.tan( 2*numpy.pi*(bandwidth/2)/44100 ))/(1+numpy.tan(2*numpy.pi*(bandwidth/2)/44100))
        
    Pz = numpy.array([1,k1*(1+k2),k2]) ; 
    Qz = numpy.array([k2,k1*(1+k2),1]); 
    Num = (Pz*(1+gain) + Qz*(1-gain))/2;
    Den = Pz;
 
    global pastIn1
    global pastOut1
    global pastIn2
    global pastOut2
    out = numpy.zeros(chunksize)
    for i in range(0, len(chunk)):

        out[i] = (
            Num[0] * chunk[i] + Num[1] * pastIn1 + Num[2] * pastIn2 - Den[1] * pastOut1 - Den[2] * pastOut2
        )

        pastIn2 = pastIn1
        pastIn1 = chunk[i]
        pastOut2 = pastOut1
        pastOut1 = out[i]
    return out



def lowpassButterFilter(chunk: numpy.ndarray, cutoff_frequncy: int) -> numpy.ndarray:
    # b, a = scipy.signal.butter(2, 2000, "lowpass", fs=44100)
    ff = cutoff_frequncy / 44100
    ita = 1 / numpy.tan(numpy.pi * ff)
    q = numpy.sqrt(2)
    b0 = 1 / (1 + q * ita + ita * ita)
    b1 = 2 * b0
    b2 = b0
    a1 = 2 * (ita * ita - 1) * b0
    a2 = -(1 - q * ita + ita * ita) * b0

    global pastIn1
    global pastOut1
    global pastIn2
    global pastOut2
    out = numpy.zeros(chunksize)
    for i in range(0, len(chunk)):

        out[i] = (
            b0 * chunk[i] + b1 * pastIn1 + b2 * pastIn2 + a1 * pastOut1 + a2 * pastOut2
        )

        pastIn2 = pastIn1
        pastIn1 = chunk[i]
        pastOut2 = pastOut1
        pastOut1 = out[i]
    return out


def highpassButterFilter(chunk: numpy.ndarray, cutoff_frequncy: int) -> numpy.ndarray:
    # b, a = scipy.signal.butter(2, 2000, "lowpass", fs=44100)
    ff = cutoff_frequncy / 44100
    ita = 1 / numpy.tan(numpy.pi * ff)
    q = numpy.sqrt(2)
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
    out = numpy.zeros(chunksize)
    for i in range(0, len(chunk)):

        out[i] = (
            b0 * chunk[i] + b1 * pastIn1 + b2 * pastIn2 + a1 * pastOut1 + a2 * pastOut2
        )

        pastIn2 = pastIn1
        pastIn1 = chunk[i]
        pastOut2 = pastOut1
        pastOut1 = out[i]
    return out


def saw(freq, time) -> numpy.ndarray:
    period = 1 / freq
    currtime = numpy.array(((period - (time % period)) - period / 2) / (period / 2))
    return currtime


def square(freq, time) -> numpy.ndarray:
    period = 1 / freq

    halfperiod = period / 2
    currtime = numpy.where((time % period) < halfperiod, 1, -1)
    return currtime


def triangle(freq, time) -> numpy.ndarray:
    period = 1 / freq
    halfperiod = period / 2

    first = ((time % halfperiod) / (halfperiod / 2)) - 1
    second = ((halfperiod - (time % halfperiod)) / (halfperiod / 2)) - 1
    currtime = numpy.where((time % period) < halfperiod, first, second)
    return currtime


def FFT(x) -> numpy.ndarray:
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
        factor = numpy.exp(-2j * numpy.pi * numpy.arange(N) / N)

        X = numpy.concatenate(
            [
                X_even + factor[: int(N / 2)] * X_odd,
                X_even + factor[int(N / 2) :] * X_odd,
            ]
        )
        return X


def IFFT(x) -> numpy.ndarray:
    """
    A recursive implementation of
    the 1D Cooley-Tukey IFFT, the
    input should have a length of
    power of 2.
    """
    N = len(x)

    if N == 1:
        return x
    else:
        X_even = IFFT(x[::2])
        X_odd = IFFT(x[1::2])
        factor = numpy.exp(+2j * numpy.pi * numpy.arange(N) / N)

        X = numpy.concatenate(
            [
                X_even + factor[: int(N / 2)] * X_odd,
                X_even + factor[int(N / 2) :] * X_odd,
            ]
        )
        return X


TIME = (chunkcount * chunksize + numpy.arange(chunksize)) / samplerate

SINE = numpy.sin(2 * numpy.pi * frequency * TIME)
SAW = saw(frequency, TIME)
SQRE = square(frequency, TIME)
TRIG = triangle(frequency, TIME)


# ______________TIME
# fig, ax = plt.subplots()
# ax.plot(TIME, TRIG)
# plt.show()



# ______________ Filters Frequency Responses

  
impulse = [0] * chunksize
impulse[0] = 1

output_signal = lowpassButterFilter(impulse, cutoff_frequncy=15000)
output_signal = highpassButterFilter(output_signal, cutoff_frequncy=100)
output_signal = bellFilter(output_signal, 5000, 6000, 2)
output_signal = bellFilter(output_signal, 8000, 500, 0.5)

Y = numpy.abs(FFT(output_signal))[1 : int(chunksize / 2)]
X = numpy.arange(len(Y)) * samplerate / chunksize

fig, ax = plt.subplots()
plt.grid(True, which="both", ls="-") # Add grid for better readability on log scale

ax.semilogx(X, Y)




# b, a = scipy.signal.butter(2, 10000, "highpass", fs=44100)

# output_signal = scipy.signal.lfilter(b, a, impulse)

# Y = numpy.abs(FFT(output_signal))[1 : int(chunksize / 2)]
# X = numpy.arange(len(Y)) * samplerate / chunksize

# fig, ax = plt.subplots()
# ax.plot(X, Y)


# w, h = numpy.abs( calculate_frequency_response(b, a))
# fig, ax = plt.subplots()
# ax.plot(w, h)



# ______________freq After filter
# FILTEREDSIGNAL = lowpassButterFilter(SQRE,cutoff_frequncy=15000)
# Y = (2 / chunksize) * numpy.abs(FFT(FILTEREDSIGNAL))[1 : int(chunksize/2)]
# X = numpy.arange(len(Y)) * samplerate / chunksize

# ax.plot(X, Y)


# # ______________FREQUNCY
# Y = (2 / chunksize) * numpy.abs(numpy.fft.fft(SQRE))[1 : int(chunksize / 2)]
# X = numpy.arange(len(Y)) * samplerate / chunksize
# fig, ax = plt.subplots()
# ax.plot(X, Y)

# plt.show()
# ______________TIME TO FREQUNCY TO TIME
# fig, ax = plt.subplots()
# ax.plot(TIME, (1 / chunksize) * IFFT(FFT(TRIG)))
# plt.show()


def play(i):
    global playing
    playing = True


def stop(i):
    global playing
    playing = False


keyboard.on_press_key("p", play)
keyboard.on_release_key("p", stop)

try:
    samplerate = sounddevice.query_devices(device, "output")["default_samplerate"]
    print(samplerate)

    def callback(outdata, _, __, status):
        if status:
            print(status, file=sys.stderr)
        global chunkcount
        if not playing:

            time = (chunkcount * chunksize + numpy.arange(chunksize)) / samplerate
            time = time.reshape(-1, 1)  # For multiple Channels

            # outdata[:] = amplitude * numpy.sin(2 * numpy.pi * frequency * time)
            outdata[:] = square(frequency, time)

            chunkcount += 1
        else:
            time = (chunkcount * chunksize + numpy.arange(chunksize)) / samplerate
       
            wdwd = highpassButterFilter(square(frequency, time), cutoff_frequncy=1500)
            wdwd = wdwd.reshape(-1, 1)
            outdata[:] = wdwd
            # outdata[:] = amplitude * triangle(frequency, time)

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


# start_time = time.time()
# result = FFT(SQRE)
# end_time = time.time()

# elapsed_time = (end_time - start_time) * 1000  # Convert to milli
# print(f"Execution time: {elapsed_time} milliseconds")
