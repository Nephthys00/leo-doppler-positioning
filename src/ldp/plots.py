"""Plotting helpers shared by the scripts."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure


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