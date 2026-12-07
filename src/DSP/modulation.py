import numpy as np
from scipy.signal import hilbert, square, sawtooth,periodogram

import sys

# Angle Modulation Function
def angle_modulate(message, time, mod_type, delta_phi_max=None, delta_f_max=None, 
                   carrier_signal=None, carrier_amplitude=1.0):
  
    """
    Angle modulation using either PM or FM.
    
    Parameters:
    - message: input message signal
    - time: time array
    - mod_type: 'PM' or 'FM'
    - delta_phi_max: max phase deviation in radians (for PM)
    - delta_f_max: max frequency deviation in Hz (for FM)
    - carrier_signal: input carrier waveform
    - carrier_amplitude: amplitude of the carrier
    
    Returns:
    - modulated signal
    - instantaneous frequency
    """
    if carrier_signal is None:
        raise ValueError("carrier_signal must be provided.")
    
    if mod_type not in ['PM', 'FM']:
        raise ValueError("mod_type must be either 'PM' or 'FM'")
    
    Mmax = np.max(np.abs(message)) or 1.0
    
    if mod_type == 'PM':
        if delta_phi_max is None:
            raise ValueError("delta_phi_max must be provided for PM.")
        k = delta_phi_max / Mmax
    else:
        if delta_f_max is None:
            raise ValueError("delta_f_max must be provided for FM.")
        k = delta_f_max / Mmax
    
    analytic = hilbert(carrier_signal)
    carrier_phase = np.unwrap(np.angle(analytic))
    
    if mod_type == 'PM':
         theta = carrier_phase + k * message
         inst_freq = np.diff(theta) / (2 * np.pi * (time[1] - time[0]))
         
    else:
         integral = np.cumsum(message) * (time[1] - time[0])
         theta = carrier_phase + 2 * np.pi * k * integral
         inst_freq = np.diff(theta) / (2 * np.pi * (time[1] - time[0]))
         
    
    inst_freq = np.append(inst_freq, inst_freq[-1])
    
    return carrier_amplitude * np.cos(theta), inst_freq
    
    

# Amplitude Modulation Function
def am_modulate(message, carrier, mod_type, modulation_index, modulation_amplitude):

    """
    Amplitude modulation (DSB-TC or DSB-SC).
    
    Parameters:
    - message: input message signal
    - carrier: carrier signal
    - mod_type: 'DSB_TC' or 'DSB_SC'
    - modulation_index: modulation index
    - modulation_amplitude: amplitude of the modulated signal
    
    Returns:
    - modulated signal
    """
    if mod_type not in ['DSB-TC', 'DSB-SC']:
        raise ValueError("mod_type must be either 'DSB-TC' or 'DSB-SC'")
    
    message_norm = message / (np.max(np.abs(message)) or 1.0)
    
    if mod_type == 'DSB-TC':
        return modulation_amplitude * (1 + modulation_index * message_norm) * carrier
    elif mod_type == 'DSB-SC':
        return modulation_amplitude * (message * carrier)
    else :
        return ("not valid type ")


def estimate_dominant_freq(carrier_signal, fs):
    # Estimate dominant frequency using periodogram
    f, Pxx = periodogram(carrier_signal, fs)
    dominant_freq = f[np.argmax(Pxx)]
    return dominant_freq

def ssb_modulate_with_arbitrary_carrier(message, carrier_signal, t, fs, sideband='USB'):
    # Estimate the dominant frequency of the carrier
    carrier_freq = estimate_dominant_freq(carrier_signal, fs)
    
    # Generate clean cosine and sine waves from that frequency
    cos_carrier = np.cos(2 * np.pi * carrier_freq * t)
    sin_carrier = np.sin(2 * np.pi * carrier_freq * t)
    
    # Perform standard Hilbert-based SSB modulation
    analytic_signal = hilbert(message)
    if sideband.upper() == 'USB':
        modulated = message * cos_carrier - np.imag(analytic_signal) * sin_carrier
    else:  # LSB
        modulated = message * cos_carrier + np.imag(analytic_signal) * sin_carrier

    return modulated, carrier_freq
def ask_modulate(message, carrier, levels=2):
    """Amplitude Shift Keying modulation.
    
    message: numpy array, values in [-1, 1] (or scaled accordingly)
    carrier: carrier signal of same length
    levels: number of ASK levels (e.g., 2 for binary ASK)
    """
    # Convert message from [-1,1] to discrete levels between 0 and 1
    digital_message = np.round((levels - 1) * (message + 1) / 2).astype(int) / (levels - 1)
    
    # Modulate by scaling the carrier
    modulated = digital_message * carrier
    return modulated


def fsk_modulate(message, carrier_freq1, carrier_freq2, t):
    """Binary Frequency Shift Keying (BFSK) modulation."""
    digital_message = (message > 0).astype(int)  # Convert to binary (0 or 1)
    
    modulated = np.zeros_like(t)
    samples_per_bit = int(len(t) / len(message))
    
    for i, bit in enumerate(digital_message):
        freq = carrier_freq1 if bit == 1 else carrier_freq2
        start = i * samples_per_bit
        end = start + samples_per_bit if i < len(message) - 1 else len(t)
        modulated[start:end] = np.cos(2 * np.pi * freq * t[start:end])

    return modulated

def psk_modulate(message, carrier_freq, t, levels=2):
    """Phase Shift Keying: BPSK (2 levels) or QPSK (4 levels)."""
    if levels == 2:  # BPSK
        # Map message to 0 or π phase
        phases = np.where(message > 0, 0, np.pi)
    elif levels == 4:  # QPSK
        # Normalize message to 0–3, each representing a phase
        symbols = np.round((message + 1) * 1.5).astype(int)  # values: 0, 1, 2, 3
        phases = symbols * (np.pi / 2)
    else:
        raise ValueError("Only BPSK (2) and QPSK (4) supported.")

    modulated = np.zeros_like(t)
    samples_per_bit = int(len(t) / len(message))

    for i, phase in enumerate(phases):
        modulated[i * samples_per_bit : (i + 1) * samples_per_bit] = \
            np.cos(2 * np.pi * carrier_freq * t[i * samples_per_bit : (i + 1) * samples_per_bit] + phase)
    
    return modulated
