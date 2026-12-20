"""Print the satellite geometry and Doppler shift seen from the observer right now."""
from ldp.config import load_config
from ldp.orbit import doppler_shift, observer_geometry, setup_from_config

config = load_config()
sat = config["satellite"]
ts, satellite, observer = setup_from_config(config)

t=ts.now()
elevation_deg, range_m, range_rate_m_s=observer_geometry(satellite,observer,t)

print("Time (UTC):", t.utc_strftime())
print(f"Elevation:  {elevation_deg:.1f} deg")
print(f"Range:      {range_m / 1000:.0f} km")
print(f"Range rate: {range_rate_m_s:.0f} m/s")


shift_hz=doppler_shift(sat["downlink_freq_hz"], range_rate_m_s)
print(f"Doppler at {sat['downlink_freq_hz'] / 1e6:.3f} MHz: {shift_hz:.0f} Hz")
    