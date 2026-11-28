"""Plot the elevation and doppler shift of the ISS over one pass"""
"""Plot the elevation and Doppler shift of the highest pass in the next 24 hours."""
import matplotlib.pyplot as plt
import numpy as np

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

fig, (ax_el, ax_dop) = plt.subplots(2, 1, sharex=True, figsize=(8, 6))

ax_el.plot(minutes, elevation_deg)
ax_el.axhline(0, color="gray", linestyle="--")
ax_el.set_ylabel("Elevation (deg)")

ax_dop.plot(minutes, shift_hz / 1000)
ax_dop.axhline(0, color="gray", linestyle="--")
ax_dop.set_ylabel("Doppler shift (kHz)")
ax_dop.set_xlabel("Minutes from peak")

frequency_mhz = sat["downlink_freq_hz"] / 1e6
fig.suptitle(f"{sat['name']} pass, peak {best_peak.utc_strftime()} "
             f"({best_elevation_deg:.0f} deg), {frequency_mhz:.1f} MHz")
plt.show()