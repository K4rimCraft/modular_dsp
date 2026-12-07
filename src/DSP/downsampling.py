import numpy as np

def downsample_in_time(signal, downsample_factor):
    """
    Downsamples a signal in time domain by taking every Nth sample and repeating it.
    
    Parameters:
    - signal: input signal (numpy array)
    - downsample_factor: factor by which to downsample (integer)
    
    Returns:
    - downsampled signal of the same length as the input
    """
    if downsample_factor <= 0:
        raise ValueError("Downsample factor must be greater than 0.")
    
    # Handle case where downsample_factor is 1 (no downsampling)
    if downsample_factor == 1:
        return signal
    
    # Take every Nth sample
    downsampled = signal[::downsample_factor]
    
    # Repeat each sample to maintain original length
    repeated = np.repeat(downsampled, downsample_factor)
    
    # Adjust the length to match the original signal
    if len(repeated) > len(signal):
        return repeated[:len(signal)]
    elif len(repeated) < len(signal):
        padding = np.zeros(len(signal) - len(repeated))
        return np.concatenate([repeated, padding])
    else:
        return repeated

def downsample_in_amplitude(signal, amplitude_levels):
    """
    Downsamples a signal in amplitude by quantizing to a specified number of levels.
    
    Parameters:
    - signal: input signal (numpy array)
    - amplitude_levels: number of discrete amplitude levels
    
    Returns:
    - amplitude-quantized signal
    """
    if amplitude_levels <= 0:
        raise ValueError("Amplitude levels must be greater than 0.")
    
    # Handle edge case where there's only one level
    if amplitude_levels == 1:
        return np.zeros_like(signal)
    
    # Find the maximum absolute value to determine range
    max_val = np.max(np.abs(signal)) or 1.0  # Use 1.0 if signal is all zeros
    
    # Calculate the step size between levels
    step = (2 * max_val) / amplitude_levels
    
    # Quantize the signal
    return np.round(signal / step) * step