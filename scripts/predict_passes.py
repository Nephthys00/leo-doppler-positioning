"""Print the passes of the satellite over the observer in the next 24 hours."""
from skyfield.api import load, wgs84

from ldp.config import load_config
from ldp.orbit import fetch_tle, find_passes, observer_geometry

config = load_config()
sat = config["satellite"]
obs = config["observer"]

ts = load.timescale()
iss = fetch_tle(sat["norad_id"], "data/tle/iss.tle")
observer = wgs84.latlon(obs["lat_deg"], obs["lon_deg"], elevation_m=obs["alt_m"])

start = ts.now()
end = start + 1 #one day later
for rise, peak, setting in find_passes(iss, observer, start, end):
    peak_elevation_deg, _, _ =observer_geometry(iss, observer, peak)
    print("Rise:", rise.utc_strftime(), "| Peak:", peak.utc_strftime(),
        f"({peak_elevation_deg:.0f} deg)", "| Set:", setting.utc_strftime())