import numpy as np

from src.globalVar import samplerate, chunksize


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
        

    def computation(
        self,
        chunk: np.ndarray,
    ) -> np.ndarray:
     
        pastIn1 = self.pastIn1
        pastIn2 = self.pastIn2
        pastOut1 = self.pastOut1
        pastOut2 = self.pastOut2
        out = self.out
        num0 = self.Num0
        num1 = self.Num1
        num2 = self.Num2
        den1 = self.Den1
        den2 = self.Den2

        for i in range(0, len(chunk)):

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

        self.pastIn1 = pastIn1
        self.pastIn2 = pastIn2
        self.pastOut1 = pastOut1
        self.pastOut2 = pastOut2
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

    def computation(
        self,
        chunk: np.ndarray,
    ) -> np.ndarray:
    
        pastIn1 = self.pastIn1
        pastIn2 = self.pastIn2
        pastOut1 = self.pastOut1
        pastOut2 = self.pastOut2
        out = self.out

        num0 = self.Num0
        num1 = self.Num1
        num2 = self.Num2
        den0 = self.Den0
        den1 = self.Den1

        for i in range(0, len(chunk)):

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

        self.pastIn1 = pastIn1
        self.pastIn2 = pastIn2
        self.pastOut1 = pastOut1
        self.pastOut2 = pastOut2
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
   
        self.out = np.empty(chunksize )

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

    def computation(
        self,
        chunk: np.ndarray,
    ) -> np.ndarray:
      
        pastIn1 = self.pastIn1
        pastIn2 = self.pastIn2
        pastOut1 = self.pastOut1
        pastOut2 = self.pastOut2
        out = self.out

        num0 = self.Num0
        num1 = self.Num1
        num2 = self.Num2
        den0 = self.Den0
        den1 = self.Den1

        for i in range(0, len(chunk)):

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

        self.pastIn1 = pastIn1
        self.pastIn2 = pastIn2
        self.pastOut1 = pastOut1
        self.pastOut2 = pastOut2
        return out
