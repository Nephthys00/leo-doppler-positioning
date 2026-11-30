"""Orbit utilities: TLE loading, satellite geometry and Doppler prediction."""
from pathlib import Path

from skyfield.api import EarthSatellite, load, wgs84

from skyfield.timelib import Time
from skyfield.toposlib import GeographicPosition

CELESTRAK_URL = "https://celestrak.org/NORAD/elements/gp.php"
SPEED_OF_LIGHT_M_S = 299_792_458.0


def fetch_tle(norad_id: int, path: str, max_age_days:float=1.0) -> EarthSatellite: 
    """Load a satellite from a local TLE file, download it if it is not present or too old."""
    if not load.exists(path) or load.days_old(path) > max_age_days:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        url = f"{CELESTRAK_URL}?CATNR={norad_id}&FORMAT=TLE"

        try:
            load.download(url, filename=path)
        except Exception as error:
            print("Download failed, using the saved TLE:", error)

    return load.tle_file(path)[0]

def setup_from_config(config: dict) -> tuple:
    """Return (timescale, satellite, observer) built from the settings in config."""
    sat = config["satellite"]
    obs = config["observer"]
    tle = config["tle"]

    ts = load.timescale()
    tle_path = f"{tle['cache_dir']}/{sat['norad_id']}.tle" #implementing unique TLE file path for each sat
    satellite = fetch_tle(sat["norad_id"], tle_path, tle["max_age_days"])
    observer = wgs84.latlon(obs["lat_deg"], obs["lon_deg"], elevation_m=obs["alt_m"])
    return ts, satellite, observer



def observer_geometry(satellite: EarthSatellite, observer: GeographicPosition, times: Time) -> tuple:
    """Return elevation (deg), range (m) and range rate (m/s) of a satellite seen from an observer."""
    topocentric= (satellite-observer).at(times) #a vector from the observer to the satellite
    elevation, _, distance, _, _, range_rate = topocentric.frame_latlon_and_rates(observer) 
    #Returns (elevation, azimuth, distance, elevation rate, azimuth rate, range rate); we keep 3
    return elevation.degrees, distance.m, range_rate.m_per_s


def doppler_shift(frequency_hz: float, range_rate_m_s: float) -> float:
    shift=-(frequency_hz *range_rate_m_s / SPEED_OF_LIGHT_M_S)     # Minus sign: approaching (negative range rate) gives a positive shift
    return shift

def find_passes(satellite: EarthSatellite, observer: GeographicPosition, start: Time, end: Time,
                min_elevation_deg: float = 10.0) -> list:
    """Return (rise, peak , set) times of each complete pass above min elevation deg"""
    times, events = satellite.find_events(observer, start, end, altitude_degrees=min_elevation_deg)
    passes = []
    for i in range(len(events) - 2):
        if events[i] == 0 and events[i + 1] == 1 and events[i + 2] == 2:
           passes.append((times[i], times[i + 1], times[i + 2]))
    return passes

def find_highest_pass(satellite: EarthSatellite, observer: GeographicPosition,
                      start: Time, end: Time, min_elevation_deg: float = 10.0) -> tuple:
    """Return (peak time, peak elevation in deg) of the highest pass between start and end."""
    best_peak = None
    best_elevation_deg = -90.0
    for rise, peak, setting in find_passes(satellite, observer, start, end, min_elevation_deg):
        peak_elevation_deg, _, _ = observer_geometry(satellite, observer, peak)
        if peak_elevation_deg > best_elevation_deg:
            best_elevation_deg = peak_elevation_deg
            best_peak = peak
    return best_peak, best_elevation_deg

