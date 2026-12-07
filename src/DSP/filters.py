import numpy as np
from src.globalVar import samplerate, chunksize

from numba import njit


class bellFilter:
    def __init__(self):
        self.pastIn1 = 0
        self.pastOut1 = 0
        self.pastIn2 = 0
        self.pastOut2 = 0
        self.Num0 = 0
        self.Num1 = 0
        self.Num2 = 0
        self.Den1 = 0
        self.Den2 = 0

        self.out = np.empty(chunksize)

    def coefficents(self, bell_frequncy: int, bandwidth: int, gain):

        k1 = -np.cos(2 * np.pi * bell_frequncy / samplerate)
        k2 = (1 - np.tan(2 * np.pi * (bandwidth / 2) / samplerate)) / (
            1 + np.tan(2 * np.pi * (bandwidth / 2) / samplerate)
        )

        Pz = np.array([1, k1 * (1 + k2), k2])
        Qz = np.array([k2, k1 * (1 + k2), 1])
        Num = (Pz * (1 + gain) + Qz * (1 - gain)) / 2
        Den = Pz
        self.Num0 = Num[0]
        self.Num1 = Num[1]
        self.Num2 = Num[2]
        self.Den1 = Den[1]
        self.Den2 = Den[2]

    def computation(self, chunk: np.ndarray) -> np.ndarray:
        out, self.pastIn1, self.pastIn2, self.pastOut1, self.pastOut2 = (
            bell_filter_loop(
                chunk,
                self.pastIn1,
                self.pastIn2,
                self.pastOut1,
                self.pastOut2,
                self.Num0,
                self.Num1,
                self.Num2,
                self.Den1,
                self.Den2,
                self.out,
            )
        )

        return out


class lowpassButterFilter:
    def __init__(self):
        self.pastIn1 = 0
        self.pastOut1 = 0
        self.pastIn2 = 0
        self.pastOut2 = 0
        self.Num0 = 0
        self.Num1 = 0
        self.Num2 = 0
        self.Den0 = 0
        self.Den1 = 0
        self.out = np.empty(chunksize)

    def coefficents(self, cutoff_frequncy: int):

        ff = cutoff_frequncy / samplerate
        ita = 1 / np.tan(np.pi * ff)
        q = np.sqrt(2)
        b0 = 1 / (1 + q * ita + ita * ita)
        Num = np.array([b0, 2 * b0, b0])
        Den = np.array([2 * (ita * ita - 1) * b0, -(1 - q * ita + ita * ita) * b0])
        self.Num0 = Num[0]
        self.Num1 = Num[1]
        self.Num2 = Num[2]
        self.Den0 = Den[0]
        self.Den1 = Den[1]

    def computation(self, chunk: np.ndarray) -> np.ndarray:
        out, self.pastIn1, self.pastIn2, self.pastOut1, self.pastOut2 = (
            butter_filter_loop(
                chunk,
                self.pastIn1,
                self.pastIn2,
                self.pastOut1,
                self.pastOut2,
                self.Num0,
                self.Num1,
                self.Num2,
                self.Den0,
                self.Den1,
                self.out,
            )
        )
        return out


class highpassButterFilter:
    def __init__(self):
        self.pastIn1 = 0
        self.pastOut1 = 0
        self.pastIn2 = 0
        self.pastOut2 = 0
        self.Num0 = 0
        self.Num1 = 0
        self.Num2 = 0
        self.Den0 = 0
        self.Den1 = 0

        self.out = np.empty(chunksize)

    def coefficents(self, cutoff_frequncy: int):

        ff = cutoff_frequncy / samplerate
        ita = 1 / np.tan(np.pi * ff)
        q = np.sqrt(2)
        b0 = 1 / (1 + q * ita + ita * ita)
        b1 = 2 * b0

        Num = np.array([b0 * ita * ita, -b1 * ita * ita, b0 * ita * ita])
        Den = np.array([2 * (ita * ita - 1) * b0, -(1 - q * ita + ita * ita) * b0])
        self.Num0 = Num[0]
        self.Num1 = Num[1]
        self.Num2 = Num[2]
        self.Den0 = Den[0]
        self.Den1 = Den[1]

    def computation(self, chunk: np.ndarray) -> np.ndarray:
        out, self.pastIn1, self.pastIn2, self.pastOut1, self.pastOut2 = (
            butter_filter_loop(
                chunk,
                self.pastIn1,
                self.pastIn2,
                self.pastOut1,
                self.pastOut2,
                self.Num0,
                self.Num1,
                self.Num2,
                self.Den0,
                self.Den1,
                self.out,
            )
        )
        return out


@njit(cache=True)
def butter_filter_loop(
    chunk, pastIn1, pastIn2, pastOut1, pastOut2, num0, num1, num2, den0, den1, out
):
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


@njit(cache=True)
def bell_filter_loop(
    chunk, pastIn1, pastIn2, pastOut1, pastOut2, num0, num1, num2, den1, den2, out
):
    for i in range(len(chunk)):
        out[i] = (
            num0 * chunk[i]
            + num1 * pastIn1
            + num2 * pastIn2
            - den1 * pastOut1
            - den2 * pastOut2
        )
        pastIn2 = pastIn1
        pastIn1 = chunk[i]
        pastOut2 = pastOut1
        pastOut1 = out[i]
    return out, pastIn1, pastIn2, pastOut1, pastOut2


# TODO optimize this in numba

# TODO add the rest of the modules

# TODO sigma and file button tiles

# TODO make input and output nodes look cool

# TODO add icon of node type on each node
