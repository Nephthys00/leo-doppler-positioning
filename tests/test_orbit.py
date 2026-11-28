"""Tests for ldp.orbit."""
import numpy as np
import pytest
from skyfield.api import EarthSatellite, load, wgs84

from ldp.orbit import SPEED_OF_LIGHT_M_S, doppler_shift, observer_geometry

# Fixed inputs so the tests give the same answer every time (no internet, no clock).
TLE_LINE1 = "1 25544U 98067A   26327.91294507  .00005691  00000+0  10921-3 0  9993"
TLE_LINE2 = "2 25544  51.6322 229.6520 0007379  58.6021 301.5689 15.49568558596519"
ts = load.timescale()
satellite = EarthSatellite(TLE_LINE1, TLE_LINE2, "ISS (ZARYA)", ts)
observer = wgs84.latlon(41.01, 28.98, elevation_m=40.0)  # example observer
pass_times = ts.utc(2026, 11, 24, 11, 55, np.arange(0, 1200))  # 65 deg pass, peak 12:05:38 UTC

def test_doppler_shift_approaching_is_positive():
    """A satellite approaching at 7 km/s shifts a 437 MHz signal up by about 10.2 kHz."""
    shift_hz = doppler_shift(437e6, -7000.0)
    assert shift_hz == pytest.approx(10_204, abs=1)


def test_doppler_shift_is_zero_without_radial_motion():
    """No radial motion (closest approach) means no Doppler shift."""
    assert doppler_shift(437e6, 0.0) == 0.0


def test_doppler_shift_flips_sign_when_receding():
    """Receding gives the same shift as approaching, with the opposite sign."""
    assert doppler_shift(437e6, 7000.0) == -doppler_shift(437e6, -7000.0)

def test_range_rate_changes_sign_at_closest_approach():
    """Range rate is negative just before the closest approach and positive just after it."""
    _, range_m, range_rate_m_s = observer_geometry(satellite, observer, pass_times)
    closest = np.argmin(range_m)
    assert range_rate_m_s[closest - 1] < 0 #the second before the closest approach, the range rate should be negative
    assert range_rate_m_s[closest + 1] > 0 #the second after the closest approach, the range rate should be positive


def test_max_doppler_rate_matches_closest_approach_formula():
    """The steepest Doppler slope is close to (f0 / c) * v**2 / d_min."""
    f0_hz = 437e6
    speed_m_s = 7660.0  # ISS orbital speed
    _, range_m, range_rate_m_s = observer_geometry(satellite, observer, pass_times)
    shift_hz = doppler_shift(f0_hz, range_rate_m_s)

    max_rate_hz_s = np.max(np.abs(np.diff(shift_hz)))  # samples are 1 s apart
    expected_hz_s = f0_hz / SPEED_OF_LIGHT_M_S * speed_m_s**2 / np.min(range_m)

    assert 0.5 * expected_hz_s < max_rate_hz_s < 2 * expected_hz_s