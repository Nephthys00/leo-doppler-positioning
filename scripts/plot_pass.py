"""Plot the elevation and Doppler shift of the highest pass in the next 24 hours."""
import matplotlib.pyplot as plt
import numpy as np
from ldp.plots import plot_pass_curves
from ldp.config import load_config
from ldp.orbit import doppler_shift, find_passes, observer_geometry, setup_from_config

config = load_config()
sat = config["satellite"]
ts, satellite, observer = setup_from_config(config)

start=ts.now()
passes = find_passes(satellite, observer, start, start + 1)

best_peak = None
best_elevation_deg = -90.0

for rise, peak, setting in passes:
    peak_elevation_deg, _, _ = observer_geometry(satellite, observer, peak)
    if peak_elevation_deg > best_elevation_deg:
        best_elevation_deg = peak_elevation_deg
        best_peak = peak

seconds = np.arange(-600, 601)
times = best_peak + seconds / 86400  # skyfield adds days, so convert seconds to days

elevation_deg, range_m, range_rate_m_s=observer_geometry(satellite,observer,times)
shift_hz=doppler_shift(sat["downlink_freq_hz"], range_rate_m_s)
minutes=seconds/60

frequency_mhz = sat["downlink_freq_hz"] / 1e6
title = (f"{sat['name']} pass, peak {best_peak.utc_strftime()} "
         f"({best_elevation_deg:.0f} deg), {frequency_mhz:.1f} MHz")
plot_pass_curves(minutes, elevation_deg, shift_hz, title)
plt.show()