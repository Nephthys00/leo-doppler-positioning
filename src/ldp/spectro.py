"""Short-time Fourier transform (STFT) and noise-floor helpers."""
import numpy as np
from scipy.signal.windows import hann


def compute_spectrogram(signal: np.ndarray, fs_hz: float, n_fft: int,
                        start_time_s: float = 0.0) -> tuple:
    """Return (time_s, freq_hz, power) of a Hann-windowed STFT without overlap.

    power has one row per time frame and one column per frequency bin.
    """
    n_frames = len(signal) // n_fft
    frames = signal[:n_frames * n_fft].reshape(n_frames, n_fft)
    
    window = hann(n_fft, sym=False)
    spectrum = np.fft.fft(frames * window, axis=1)
    spectrum = np.fft.fftshift(spectrum, axes=1)
    power = np.abs(spectrum) ** 2
    
    freq_hz = np.fft.fftshift(np.fft.fftfreq(n_fft, d=1 / fs_hz))
    time_s = start_time_s + (np.arange(n_frames) + 0.5) * n_fft / fs_hz
    return time_s, freq_hz, power