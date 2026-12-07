import numpy as np
import src.globalVar as gbl


class NoiseRemover:
    def __init__(self, sample_rate=gbl.samplerate, Th=1, NL=0.5):
        self.sample_rate = sample_rate
        self.Th = Th
        self.NL = NL

    def set_NL(self, new_NL):
        self.NL = new_NL

        
    def set_Th(self, new_Th):
        self.Th = max(0.0, min(1.0, new_Th))


    def add_noise(self,signal):
        noise = np.random.normal(0, self.NL, size=gbl.chunksize)
        return  signal + noise


    def get_fft(self, signal):
        fft_vals = np.fft.fft(signal)
        freqs = np.fft.fftfreq(len(signal), d=1/ self.sample_rate)
        return fft_vals
    

    def get_cutoff(self, fft_vals):
        max_value = np.max(np.abs(fft_vals))
        cutoff = self.Th * max_value
        return cutoff


    def get_cleaned_signal(self, filtered_fft):
        cleaned_signal = np.fft.ifft(np.array(filtered_fft))
        return np.real(cleaned_signal)

    def process(self, x):
        fft_vals = self.get_fft(x)
        cutoff = self.get_cutoff(fft_vals)
        filtered_fft = fft_vals * (np.abs(fft_vals) >= cutoff)
        cleaned_signal = self.get_cleaned_signal(filtered_fft)
        return cleaned_signal