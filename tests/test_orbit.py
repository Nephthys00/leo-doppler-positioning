"""Tests for ldp.orbit."""
import pytest

from ldp.orbit import doppler_shift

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