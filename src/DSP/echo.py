import numpy as np
from src.globalVar import samplerate, chunksize
from numba import njit


class Echo:
    def __init__(self, delay_time=500, feedback=0.1):

        self.delay_index = 0
        self.set_parameters(delay_time, feedback)

    def set_parameters(self, delay_time: float, feedback: float):
        """
        Set delay time and feedback factor.

        Parameters:
            delay_time_ms (float): Delay time in milliseconds.
            feedback (float): Feedback amount (0.0 to <1.0 recommended).
        """
        self.feedback = feedback
        self.delay_samples = int((delay_time) * samplerate)
        self.buffer = np.zeros(self.delay_samples, dtype=np.float32)
        self.delay_index = 0

    def process(self, audio_block: np.ndarray) -> np.ndarray:
        output, self.delay_index = process_delay_block(
            audio_block,
            self.buffer,
            self.delay_index,
            self.delay_samples,
            self.feedback,
        )
        return output


@njit(cache=True)
def process_delay_block(audio_block, buffer, delay_index, delay_samples, feedback):

    output = np.zeros_like(audio_block)

    for i in range(len(audio_block)):
        idx = delay_index % delay_samples
        delayed = buffer[idx]
        buffer[idx] = audio_block[i] + delayed * feedback
        output[i] = audio_block[i] + delayed
        delay_index += 1

    return output, delay_index
