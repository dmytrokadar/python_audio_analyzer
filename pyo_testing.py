from pyo import *
import numpy as np
import matplotlib.pyplot as plt

s = Server().boot()
s.setInputDevice(2)
s.setSamplingRate(192000) 
s.setBufferSize(512)
s.start()

mic = Input(chnl=0)

# Visualize spectrum in real-time using pyo
sp = Spectrum(mic)

# delay = Delay(mic, delay=[0.1, 0.15], feedback=0.5).out()


# Record a short buffer for numpy FFT analysis
table_size = 4096  # Number of samples to record
samples = s.getSamplingRate()
tbl = NewTable(length=table_size / s.getSamplingRate())
rec = TableRec(mic, table=tbl, fadetime=0.01).play()
    

def analyze_table():
	rec.stop()
	rec.play()

	# Get audio buffer from table
	audio = np.array(tbl.getTable())
	# Apply windowing to reduce spectral leakage
	window = np.hanning(len(audio))
	print(len(window))
	print(len(audio))
	
	audio_win = audio * window
	# Compute FFT
	fft_data = np.fft.rfft(audio_win)
	freqs = np.fft.rfftfreq(len(audio_win), 1.0 / s.getSamplingRate())
	magnitude = np.abs(fft_data)
	# Print or process the magnitude and frequency arrays as needed
	print("Peak frequency:", freqs[np.argmax(magnitude)])

	# # using max freq val
	# peak_freq = 0
	# peak_freq_val = 0

	# print(len(fft_data))

	# for i in range(len(fft_data)):
	# 	if peak_freq_val < np.abs(fft_data[i]):
	# 		peak_freq = (i/(len(audio_win) * (1.0 / s.getSamplingRate())))
	# 		peak_freq_val = np.abs(fft_data[i])
	
	# print("Peak frequency first aproach:", peak_freq, peak_freq_val)

	# using autocorelation
	auto_corelation = np.zeros(len(audio_win))

	# for lag in range(len(auto_corelation)):
	# 	for i in range(lag, len(auto_corelation)):
	# 		auto_corelation[lag] += abs(audio_win[i] * audio_win[i - lag])

	n = len(audio_win)
	autocorr2 = []

	# for lag in range(n):
	# 	autocorr_sum = 0.0

	# 	for i in range(n - lag):
	# 		autocorr_sum += audio_win[i] * audio_win[i + lag]
		
	# 	autocorr2.append(autocorr_sum)
	
	
	for lag in range(-(n-1), n):
		autocorr_sum = 0.0

		for i in range(n):
			if 0 <= i + lag < n:
				autocorr_sum += audio_win[i] * audio_win[i + lag]
		
		autocorr2.append(autocorr_sum)

	autocorr2 = autocorr2[len(autocorr2) // 2:]


	peak_lag = 1
	peak_lag_val = 0

	# for lag in range(1, len(autocorr2)//2):
	# 	if(autocorr2[lag] > peak_lag_val):
	# 		peak_lag = lag
	# 		peak_lag_val = autocorr2[lag]

	min_period = int(s.getSamplingRate() / 2000)
	max_period = int(s.getSamplingRate() / 80)

	# if max_period < len(autocorr2):
	autocorr_section = autocorr2[min_period:max_period]
	peak_lag = np.argmax(autocorr_section) + min_period
	peak_lag_val = autocorr2[peak_lag]

	peak_freq = s.getSamplingRate() / peak_lag
	peak_freq_val = np.abs(audio_win[peak_lag])

	print("Peak frequency second aproach:", peak_freq, peak_freq_val)
	plt.plot(auto_corelation)
	plt.show()

	# using np autocor
	# def autocorr_fundamental(signal, sr, min_freq=80, max_freq=2000):
	# 	# Apply window to reduce edge effects
	# 	windowed = signal * np.hanning(len(signal))
		
	# 	# Autocorrelation
	# 	autocorr = np.correlate(windowed, windowed, mode='full')
	# 	autocorr = autocorr[autocorr.size // 2:]
		
	# 	# Find the peak in the autocorrelation
	# 	min_period = int(sr / max_freq)
	# 	max_period = int(sr / min_freq)
		
	# 	if max_period < len(autocorr):
	# 		autocorr_section = autocorr[min_period:max_period]
	# 		peak_idx = np.argmax(autocorr_section) + min_period
	# 		fundamental_freq = sr / peak_idx
	# 		return fundamental_freq
	# 	else:
	# 		return None
		
	# fund_freq_test = autocorr_fundamental(audio_win, s.getSamplingRate())
	# print("Peak frequency third aproach:", fund_freq_test)
	# plt.plot(auto_corelation)
	# plt.show()

			
		

# Call analyze_table() every second
pat = Pattern(analyze_table, time=1).play()

s.gui(locals())
