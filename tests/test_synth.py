"""Tests for the synthetic signal generator."""
import numpy as np
import pytest

from ldp.synth import add_frequency_error, add_noise, tone_from_frequency


def test_frequency_error_start_and_end():
    """The bias applies from the first second; the drift adds up over the track."""
    time_s = np.arange(-300, 301.0)
    zero_track_hz = np.zeros(len(time_s))
    result_hz = add_frequency_error(time_s, zero_track_hz, bias_hz=500.0, drift_hz_per_s=0.5)
    assert result_hz[0] == pytest.approx(500.0)
    assert result_hz[-1] == pytest.approx(800.0)


def test_noise_gives_requested_snr():
    """The measured signal-to-noise ratio matches the one we asked for."""
    rng = np.random.default_rng(42)
    signal = np.ones(100_000, dtype=complex)
    noisy = add_noise(signal, snr_db=-20.0, rng=rng) #add noise to the signal with a SNR of -20 dB

    noise = noisy - signal #we can get the noise by subtracting the original signal from the noisy signal
    signal_power = np.mean(np.abs(signal) ** 2)
    noise_power = np.mean(np.abs(noise) ** 2)
    measured_snr_db = 10 * np.log10(signal_power / noise_power)
    assert measured_snr_db == pytest.approx(-20.0, abs=0.1)


def test_tone_peak_at_requested_frequency():
    """A constant 1000 Hz tone has its FFT peak at 1000 Hz."""
    fs_hz = 48_000
    freq_hz = np.full(48_000, 1000.0)  # one second at 1000 Hz
    tone = tone_from_frequency(freq_hz, fs_hz)
    spectrum = np.abs(np.fft.fft(tone))
    bin_freq_hz = np.fft.fftfreq(len(tone), d=1 / fs_hz)
    peak_hz = bin_freq_hz[np.argmax(spectrum)]
    assert peak_hz == pytest.approx(1000.0)