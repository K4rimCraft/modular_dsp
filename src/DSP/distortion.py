import numpy as np
from numba import njit


# distortion by Hard Clipping


def hard_clipping(
    signal: np.ndarray, chunksize: int, gain: float = 5.0, threshold: float = 0.3
) -> np.ndarray:
    if len(signal) != chunksize:
        signal = (
            signal[:chunksize]
            if len(signal) > chunksize
            else np.pad(signal, (0, chunksize - len(signal)))
        )
    x = signal * gain
    return np.clip(x, -threshold, threshold)


# distortion by  Soft clipping


def soft_clipping(signal: np.ndarray, chunksize: int, gain: float = 5.0) -> np.ndarray:
    if len(signal) != chunksize:
        signal = (
            signal[:chunksize]
            if len(signal) > chunksize
            else np.pad(signal, (0, chunksize - len(signal)))
        )
    x = signal * gain
    return np.tanh(x)


# distortion by  FUZZ


def fuzz(signal: np.ndarray, chunksize: int, gain: float = 5.0) -> np.ndarray:
    if len(signal) != chunksize:
        signal = (
            signal[:chunksize]
            if len(signal) > chunksize
            else np.pad(signal, (0, chunksize - len(signal)))
        )
    x = signal * gain
    y = np.tanh(x)
    return np.tanh(2 * y)


def foldback(signal: np.ndarray, threshold: float = 0.8) -> np.ndarray:
    print(threshold)
    if threshold <= 0.0:
        raise ValueError("Threshold must be greater than 0.")


    over = np.abs(signal) > threshold

    # Fold back the signal
    folded = (
        np.abs(np.abs((signal[over] - threshold) % (4 * threshold)) - 2 * threshold)
        - threshold
    )
    signal[over] = folded

    return signal


def distortion(
    signal: np.ndarray,
    chunksize: int,
    effect: str = "hard",
    gain: float = 5.0,
    threshold: float = 0.3,
) -> np.ndarray:
    if effect == "hard":
        return hard_clipping(signal, chunksize, gain, threshold)
    elif effect == "soft":
        return soft_clipping(signal, chunksize, gain)
    elif effect == "fuzz":
        return fuzz(signal, chunksize, gain)
    else:
        raise ValueError(f"Unknown distortion effect: {effect}")


# Select Type of Distortion from user
def switch_effect(event):
    global effect
    if event.name == "1":
        effect = "hard"
        print("Switched to: HARD Clipping")
    elif event.name == "2":
        effect = "soft"
        print("Switched to: SOFT Clipping")
    elif event.name == "3":
        effect = "fuzz"
        print("Switched to: FUZZ")
    else:
        print(f"Ignored key: {event.name}")
