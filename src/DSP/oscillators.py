# import numpy as np


# def saw(freq,time) -> np.ndarray:


#     period = 1 / freq
#     currtime = np.array(((period - (time % period)) - period / 2) / (period / 2))
#     return currtime

# def sine(freq,time) -> np.ndarray:


#     return np.sin(2 * np.pi * freq * time)


# def square(freq,time) -> np.ndarray:

#     period = 1 / freq

#     halfperiod = period / 2
#     currtime = np.where((time % period) < halfperiod, 1, -1)
#     return currtime


# def triangle(freq,time) -> np.ndarray:


#     period = 1 / freq
#     halfperiod = period / 2

#     first = ((time % halfperiod) / (halfperiod / 2)) - 1
#     second = ((halfperiod - (time % halfperiod)) / (halfperiod / 2)) - 1
#     currtime = np.where((time % period) < halfperiod, first, second)
#     return currtime


import numpy as np
import src.globalVar as gbl


def generate_waveform(wave_type, freq, phase, gain, pastgain):
    """
    Generate audio samples for one block using a phase accumulator.

    :param wave_type: 'sine', 'square', 'saw', or 'triangle'
    :param freq: Frequency in Hz
    :param phase: Current phase in range [0.0, 1.0)
    :param blocksize: Number of samples in block
    :param samplerate: Samples per second
    :return: (signal: np.ndarray, new_phase: float)
    """

    gain_increment = (gain - pastgain) / gbl.chunksize

    gain_ramp = pastgain + np.arange(gbl.chunksize) * gain_increment

    phase_inc = freq / gbl.samplerate
    phases = (phase + np.arange(gbl.chunksize) * phase_inc) % 1.0
    new_phase = (phases[-1] + phase_inc) % 1.0

    if wave_type == "Sine":
        signal = gain_ramp * np.sin(2 * np.pi * phases)
    elif wave_type == "Square":
        signal = gain_ramp * np.where(phases < 0.5, 1.0, -1.0)
    elif wave_type == "Saw":
        signal = gain_ramp * (2.0 * phases - 1.0)
    elif wave_type == "Triangle":
        signal = gain_ramp * (2.0 * np.abs(2.0 * phases - 1.0) - 1.0)
    elif wave_type == "Noise":
        signal = gain_ramp * np.random.uniform(low=-1, high=1, size=(gbl.chunksize,))
    else:
        raise ValueError(f"Unsupported wave_type: {wave_type}")

    return signal.astype(np.float32), new_phase, gain
