import numpy as np
import matplotlib.pyplot as plt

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
    w = np.linspace(0, np.pi, num_points, endpoint=False)

    # Initialize numerator and denominator of H(e^jw)
    numerator = np.zeros(num_points, dtype=complex)
    denominator = np.zeros(num_points, dtype=complex)

    # Calculate the numerator
    for i, b_coeff in enumerate(b):
        numerator += b_coeff * np.exp(-1j * i * w)

    # Calculate the denominator
    for i, a_coeff in enumerate(a):
        denominator += a_coeff * np.exp(-1j * i * w)

    # Calculate the frequency response
    h = numerator / denominator
    return w, h

# --- Example Usage ---
# Define filter coefficients (e.g., a simple first-order IIR low-pass filter)
b = [0.2, 0.2]
a = [1, -0.6]

# Calculate the frequency response
frequencies, response = calculate_frequency_response(b, a)

# Convert angular frequency to Hz (assuming a sampling rate of 1 Hz for this example)
sampling_rate = 1.0
frequency_hz = (frequencies * sampling_rate) / (2 * np.pi)

# Calculate magnitude (in dB) and phase (in degrees)
magnitude_db = 20 * np.log10(np.abs(response))
phase_degrees = np.angle(response, deg=True)

# Plot the magnitude response
plt.figure(figsize=(10, 6))
plt.subplot(2, 1, 1)
plt.plot(frequency_hz, magnitude_db)
plt.title('Magnitude Response')
plt.xlabel('Frequency (Hz)')
plt.ylabel('Magnitude (dB)')
plt.grid(True)

# Plot the phase response
plt.subplot(2, 1, 2)
plt.plot(frequency_hz, phase_degrees)
plt.title('Phase Response')
plt.xlabel('Frequency (Hz)')
plt.ylabel('Phase (degrees)')
plt.grid(True)
plt.tight_layout()
plt.show()