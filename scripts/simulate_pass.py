"""Simulate the baseband signal of the highest pass in the next 24 hours."""
import numpy as np
import matplotlib.pyplot as plt
from ldp.plots import plot_spectrogram

from ldp.config import load_config
from ldp.orbit import doppler_shift, find_highest_pass, observer_geometry, setup_from_config
from ldp.synth import add_frequency_error, add_noise, frequency_per_sample, tone_from_frequency

FS_HZ = 48_000  # sample rate of the synthetic signal
HALF_WINDOW_S = 300  # simulate 5 minutes before and after the peak
SNR_DB = -20.0  # per-sample signal-to-noise ratio
BIAS_HZ = 500.0  # transmitter + receiver frequency offset
DRIFT_HZ_PER_S = 0.5  # oscillator drift

config = load_config()
sat = config["satellite"]
ts, satellite, observer = setup_from_config(config)

start = ts.now()
peak, peak_elevation_deg = find_highest_pass(satellite, observer, start, start + 1)

# Doppler track: one value per second around the peak (Phase 1)
track_time_s = np.arange(-HALF_WINDOW_S, HALF_WINDOW_S + 1.0)
_, _, range_rate_m_s = observer_geometry(satellite, observer, peak + track_time_s / 86400)
track_freq_hz = doppler_shift(sat["downlink_freq_hz"], range_rate_m_s)
#now we have the doppler shift in Hz for each second around the peak, we need to interpolate it to match the sample rate of the synthetic signal
measured_freq_hz = add_frequency_error(track_time_s, track_freq_hz, BIAS_HZ, DRIFT_HZ_PER_S)
#as it shifts the frequency track by adding a constant bias and a linear drift to make it closer to real-world conditions. 10 seconds shift means 75km error for ISS

freq_hz = frequency_per_sample(track_time_s, measured_freq_hz, FS_HZ) #interpolates spaces
signal = tone_from_frequency(freq_hz, FS_HZ)

rng = np.random.default_rng(config["random_seed"])
noisy_signal = add_noise(signal, SNR_DB, rng)

print(f"Peak: {peak.utc_strftime()} ({peak_elevation_deg:.0f} deg)")
print(f"Samples: {len(signal):,}  ({len(signal) / FS_HZ:.0f} s at {FS_HZ} Hz)")
print(f"Memory: {signal.nbytes / 1e6:.0f} MB")
print("First samples:", np.round(signal[:4], 3))

title = (f"{sat['name']} synthetic signal, peak {peak.utc_strftime()} "
         f"({peak_elevation_deg:.0f} deg), SNR {SNR_DB:.0f} dB")
plot_spectrogram(noisy_signal, FS_HZ, track_time_s[0], track_time_s, track_freq_hz, title, show_track=True)
plt.show()

