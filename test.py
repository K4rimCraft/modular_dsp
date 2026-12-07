import numpy as np
import time
from numba import njit

# Simulate input signal
chunksize = 100_000
samplerate = 48000
chunk = np.random.rand(chunksize).astype(np.float32)

# --- Original class (non-Numba) ---
class HighpassButterFilterOriginal:
    def __init__(self, chunksize, samplerate):
        self.pastIn1 = 0.0
        self.pastOut1 = 0.0
        self.pastIn2 = 0.0
        self.pastOut2 = 0.0
        self.Num0 = 0.0
        self.Num1 = 0.0
        self.Num2 = 0.0
        self.Den0 = 0.0
        self.Den1 = 0.0
        self.out = np.empty(chunksize, dtype=np.float32)
        self.chunksize = chunksize
        self.samplerate = samplerate

    def coefficients(self, cutoff_frequency: float):
        ff = cutoff_frequency / self.samplerate
        ita = 1 / np.tan(np.pi * ff)
        q = np.sqrt(2)
        b0 = 1 / (1 + q * ita + ita * ita)
        b1 = 2 * b0

        Num = np.array([b0 * ita * ita, -b1 * ita * ita, b0 * ita * ita])
        Den = np.array([2 * (ita * ita - 1) * b0, -(1 - q * ita + ita * ita) * b0])
        self.Num0, self.Num1, self.Num2 = Num
        self.Den0, self.Den1 = Den

    def computation(self, chunk: np.ndarray) -> np.ndarray:
        out = self.out
        for i in range(len(chunk)):
            out[i] = (
                self.Num0 * chunk[i]
                + self.Num1 * self.pastIn1
                + self.Num2 * self.pastIn2
                + self.Den0 * self.pastOut1
                + self.Den1 * self.pastOut2
            )
            self.pastIn2 = self.pastIn1
            self.pastIn1 = chunk[i]
            self.pastOut2 = self.pastOut1
            self.pastOut1 = out[i]
        return out

# --- Numba-accelerated version ---
@njit
def highpass_filter_loop(chunk, pastIn1, pastIn2, pastOut1, pastOut2,
                         num0, num1, num2, den0, den1, out):
    for i in range(len(chunk)):
        out[i] = (
            num0 * chunk[i]
            + num1 * pastIn1
            + num2 * pastIn2
            + den0 * pastOut1
            + den1 * pastOut2
        )
        pastIn2 = pastIn1
        pastIn1 = chunk[i]
        pastOut2 = pastOut1
        pastOut1 = out[i]
    return out, pastIn1, pastIn2, pastOut1, pastOut2

class HighpassButterFilterNumba:
    def __init__(self, chunksize, samplerate):
        self.pastIn1 = 0.0
        self.pastOut1 = 0.0
        self.pastIn2 = 0.0
        self.pastOut2 = 0.0
        self.Num0 = 0.0
        self.Num1 = 0.0
        self.Num2 = 0.0
        self.Den0 = 0.0
        self.Den1 = 0.0
        self.out = np.empty(chunksize, dtype=np.float32)
        self.chunksize = chunksize
        self.samplerate = samplerate

    def coefficients(self, cutoff_frequency: float):
        ff = cutoff_frequency / self.samplerate
        ita = 1 / np.tan(np.pi * ff)
        q = np.sqrt(2)
        b0 = 1 / (1 + q * ita + ita * ita)
        b1 = 2 * b0

        Num = np.array([b0 * ita * ita, -b1 * ita * ita, b0 * ita * ita], dtype=np.float32)
        Den = np.array([2 * (ita * ita - 1) * b0, -(1 - q * ita + ita * ita) * b0], dtype=np.float32)
        self.Num0, self.Num1, self.Num2 = Num
        self.Den0, self.Den1 = Den

    def computation(self, chunk: np.ndarray) -> np.ndarray:
        self.out, self.pastIn1, self.pastIn2, self.pastOut1, self.pastOut2 = highpass_filter_loop(
            chunk, self.pastIn1, self.pastIn2, self.pastOut1, self.pastOut2,
            self.Num0, self.Num1, self.Num2, self.Den0, self.Den1, self.out
        )
        return self.out

# Instantiate and test both
original_filter = HighpassButterFilterOriginal(chunksize, samplerate)
original_filter.coefficients(5000)

numba_filter = HighpassButterFilterNumba(chunksize, samplerate)
numba_filter.coefficients(5000)

# Warm-up Numba
numba_filter.computation(chunk)

# Time original
start = time.time()
original_out = original_filter.computation(chunk)
original_time = time.time() - start

# Time Numba version
start = time.time()
numba_out = numba_filter.computation(chunk)
numba_time = time.time() - start
print(original_time, numba_time)


