"""Tests for the STFT helpers."""
import numpy as np
import pytest

from ldp.spectro import compute_spectrogram
from ldp.synth import tone_from_frequency


def test_spectrogram_shape_times_and_peak():
    """A tone exactly on bin 85 peaks in that bin in every frame."""
    fs_hz = 48_000
    n_fft = 4096
    bin_hz = 85 * fs_hz / n_fft  # 996.09375 Hz, exactly on a bin
    tone = tone_from_frequency(np.full(48_000, bin_hz), fs_hz)

    time_s, freq_hz, power = compute_spectrogram(tone, fs_hz, n_fft)

    assert power.shape == (11, 4096)
    assert time_s[0] == pytest.approx(0.5 * n_fft / fs_hz)
    peak_hz = freq_hz[np.argmax(power, axis=1)]
    assert peak_hz == pytest.approx(np.full(11, bin_hz))