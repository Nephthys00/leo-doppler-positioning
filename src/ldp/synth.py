"""Synthetic complex-baseband signals for testing the Doppler pipeline."""
import numpy as np


def tone_from_frequency(freq_hz: np.ndarray, fs_hz: float, amplitude: float = 1.0) -> np.ndarray:
    """Return a complex tone whose instantaneous frequency follows freq_hz (one value per sample)."""
    phase_rad = 2 * np.pi * np.cumsum(freq_hz) / fs_hz #cumsum is a func that integrates the frequency/sample rate to get phase 2 pi int(f)
    return amplitude * np.exp(1j * phase_rad) #return the complex exponential of the phase


def frequency_per_sample(track_time_s: np.ndarray, track_freq_hz: np.ndarray, fs_hz: float) -> np.ndarray:
    """Interpolate a frequency track (e.g. one value per second) to one value per sample"""
    n_samples = int(round((track_time_s[-1] - track_time_s[0]) * fs_hz)) #track_time_s[-1] - track_time_s[0] gives the total time of the track in seconds
    #multiplying by fs_hz gives the total number of samples in the track, like time * sample/time = samples
    sample_time_s = track_time_s[0] + np.arange(n_samples) / fs_hz #np.arange(n_samples) numbers n_samples like 0,1,2.. and dividing by fs_hz makes them seconcs fs_hz=4 0,0.25,0.5..
    return np.interp(sample_time_s, track_time_s, track_freq_hz)


def add_noise(signal: np.ndarray, snr_db: float, rng: np.random.Generator) -> np.ndarray:
    """Add complex white Gaussian noise so that the signal-to-noise ratio is snr_db."""
    signal_power = np.mean(np.abs(signal) ** 2)
    noise_power = signal_power / 10 ** (snr_db / 10)
    noise_std = np.sqrt(noise_power / 2)  # half of the noise power goes to I, half to Q
    noise = rng.normal(0, noise_std, len(signal)) + 1j * rng.normal(0, noise_std, len(signal))
    return signal + noise


def add_frequency_error(track_time_s: np.ndarray, track_freq_hz: np.ndarray,
                        bias_hz: float, drift_hz_per_s: float) -> np.ndarray:
    """Add a constant frequency bias and a linear drift to a frequency track in order to make closer to real-world conditions."""
    elapsed_s = track_time_s - track_time_s[0]
    return track_freq_hz + bias_hz + drift_hz_per_s * elapsed_s