import numpy as np
from numba import njit

@njit(cache=True)
def convolution(signal1: np.ndarray, signal2: np.ndarray, chunksize: int) -> np.ndarray:
    if len(signal1) != chunksize or len(signal2) != chunksize:
        raise ValueError("Both signals must be of length equal to chunksize")

    output_length = 2 * chunksize - 1
    result = np.zeros(output_length)

    for n in range(output_length):
        for k in range(chunksize):
            if 0 <= n - k < chunksize:
                result[n] += signal1[k] * signal2[n - k]

    # Trim to original length
    start = (output_length - chunksize) // 2
    result = result[start:start + chunksize]


    return result