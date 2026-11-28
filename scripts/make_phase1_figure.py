"""Make the Phase 1 report figure: one real ISS pass over an example observer."""
import numpy as np
from skyfield.api import EarthSatellite, load, wgs84

from ldp.orbit import doppler_shift, observer_geometry
from ldp.plots import plot_pass_curves

# Fixed inputs so the figure is always the same: a TLE from 2026-11-23
# and a generic public location instead of the real observer.
TLE_LINE1 = "1 25544U 98067A   26327.91294507  .00005691  00000+0  10921-3 0  9993"
TLE_LINE2 = "2 25544  51.6322 229.6520 0007379  58.6021 301.5689 15.49568558596519"
DOWNLINK_FREQ_HZ = 145.8e6

ts = load.timescale()
satellite = EarthSatellite(TLE_LINE1, TLE_LINE2, "ISS (ZARYA)", ts)
observer = wgs84.latlon(41.01, 28.98, elevation_m=40.0)  # Istanbul city centre (example)

peak = ts.utc(2026, 11, 24, 12, 5, 38)
seconds = np.arange(-600, 601)
times = peak + seconds / 86400  # skyfield adds days, so convert seconds to days

elevation_deg, range_m, range_rate_m_s = observer_geometry(satellite, observer, times)
shift_hz = doppler_shift(DOWNLINK_FREQ_HZ, range_rate_m_s)

title = "ISS pass over an example observer (Istanbul), peak 2026-11-24 12:05:38 UTC, 145.8 MHz"
fig = plot_pass_curves(seconds / 60, elevation_deg, shift_hz, title)
fig.savefig("docs/figures/phase1_doppler_curve.png", dpi=150)
print("Saved docs/figures/phase1_doppler_curve.png")