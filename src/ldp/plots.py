"""Plotting helpers shared by the scripts."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from matplotlib.image import AxesImage


def plot_pass_curves(minutes: np.ndarray, elevation_deg: np.ndarray,
    shift_hz: np.ndarray, title: str) -> Figure:
    """Draw elevation and Doppler shift against minutes from the peak; return the figure."""
    fig, (ax_el, ax_dop) = plt.subplots(2, 1, sharex=True, figsize=(8, 6))
    ax_el.plot(minutes, elevation_deg)
    ax_el.axhline(0, color="gray", linestyle="--")
    ax_el.set_ylabel("Elevation (deg)")

    ax_dop.plot(minutes, shift_hz / 1000)
    ax_dop.axhline(0, color="gray", linestyle="--")
    ax_dop.set_ylabel("Doppler shift (kHz)")
    ax_dop.set_xlabel("Minutes from peak")

    fig.suptitle(title)
    return fig


def draw_spectrogram(ax: Axes, signal: np.ndarray, fs_hz: float, start_time_s: float) -> AxesImage:
    """Draw a spectrogram on the given axes; colours run from the noise floor to 20 dB above it."""
    duration_s = len(signal) / fs_hz
    power, _, _, image = ax.specgram(signal, NFFT=4096, Fs=fs_hz, noverlap=0,
                                     xextent=(start_time_s, start_time_s + duration_s),
                                     cmap="inferno")
    floor_db = np.median(10 * np.log10(power))  # typical noise level: most bins hold only noise
    image.set_clim(floor_db, floor_db + 20)
    ax.set_ylim(-5000, 5000)
    ax.set_xlabel("Seconds from peak")
    ax.set_ylabel("Frequency (Hz)")
    return image


def plot_spectrogram(signal: np.ndarray, fs_hz: float, start_time_s: float,
                     track_time_s: np.ndarray, track_freq_hz: np.ndarray, title: str,
                     show_track: bool = True) -> Figure:
    """Show the spectrogram of a complex signal with a predicted frequency track on top."""
    fig, ax = plt.subplots(figsize=(9, 5))
    image = draw_spectrogram(ax, signal, fs_hz, start_time_s)
    fig.colorbar(image, ax=ax, label="Power (dB)")

    if show_track:
        ax.plot(track_time_s, track_freq_hz, color="red", linestyle="--", linewidth=1,
                label="Predicted Doppler (Phase 1)")
        ax.legend(loc="upper right")

    ax.set_title(title)
    return fig