import numpy as np
import src.globalVar as gbl


class Reverb:
    def __init__(self, sample_rate=gbl.samplerate, T=1, mix=0.5):
        self.sample_rate = sample_rate
        self.T = T
        self.mix = mix

        comb_delays = [0.030, 0.037, 0.041, 0.043]
        self.combs = []
        for delay in comb_delays:
            D = int(delay * sample_rate)
            g = 10 ** (-3 * (D / sample_rate) / T)
            self.combs.append(CombFilter(D, g))

        ap_delays = [0.005, 0.0017]
        ap_gains = [0.7, 0.7]
        self.aps = []
        for delay, g in zip(ap_delays, ap_gains):
            D = int(delay * sample_rate)
            self.aps.append(AllPassFilter(D, g))

    def set_T(self, new_T):
        self.T = max(0.1, min(5.0, new_T))
        for comb in self.combs:
            tau = comb.D / self.sample_rate
            comb.g = 10 ** (-3 * tau / self.T)

    def set_mix(self, new_mix):
        
        self.mix = max(0.0, min(1.0, new_mix))
       

    def reset(self):
        for comb in self.combs:
            comb.reset()
        for ap in self.aps:
            ap.reset()

    def process(self, x):
        comb_outputs = [comb.process(x) for comb in self.combs]
        sum_comb = np.sum(comb_outputs, axis=0) / len(self.combs)
        y = sum_comb
        for ap in self.aps:
            y = ap.process(y)
        return (1 - self.mix) * x + self.mix * y


class CombFilter:
    def __init__(self, D, g):
        self.D = D  # Delay in samples
        self.g = g  # Gain
        self.buffer = np.zeros(D)
        self.wp = 0  # Write pointer

    def reset(self):
        self.buffer = np.zeros(self.D)
        self.wp = 0

    def process(self, x):
        y = np.zeros(len(x))
        for n in range(len(x)):
            rp = (self.wp - self.D) % self.D
            y[n] = x[n] + self.g * self.buffer[rp]
            self.buffer[self.wp] = y[n]
            self.wp = (self.wp + 1) % self.D
        return y


class AllPassFilter:
    def __init__(self, D, g):
        self.D = D
        self.g = g
        self.buffer = np.zeros(D)
        self.wp = 0

    def reset(self):
        self.buffer = np.zeros(self.D)
        self.wp = 0

    def process(self, x):
        y = np.zeros(len(x))
        for n in range(len(x)):
            rp = (self.wp - self.D) % self.D
            y[n] = self.buffer[rp] + self.g * x[n]
            self.buffer[self.wp] = x[n] - self.g * y[n]
            self.wp = (self.wp + 1) % self.D
        return y


