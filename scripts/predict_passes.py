"""Print the passes of the satellite over the observer in the next 24 hours."""
from ldp.config import load_config
from ldp.orbit import find_passes, observer_geometry, setup_from_config

config = load_config()
ts, satellite, observer = setup_from_config(config)

start = ts.now()
end = start + 1 #one day later
for rise, peak, setting in find_passes(satellite, observer, start, end):
    peak_elevation_deg, _, _ =observer_geometry(satellite, observer, peak)
    print("Rise:", rise.utc_strftime(), "| Peak:", peak.utc_strftime(),
        f"({peak_elevation_deg:.0f} deg)", "| Set:", setting.utc_strftime())