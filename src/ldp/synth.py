"""Synthetic complex-baseband signals for testing the Doppler pipeline."""
import numpy as np


def tone_from_frequency(freq_hz: np.ndarray, fs_hz: float, amplitude: float = 1.0) -> np.ndarray:
    """Return a complex tone whose instantaneous frequency follows freq_hz (one value per sample)."""
    phase_rad = 2 * np.pi * np.cumsum(freq_hz) / fs_hz #cumsum is a func that integrates the frequency to get phase 2 pi int(f)
    return amplitude * np.exp(1j * phase_rad)