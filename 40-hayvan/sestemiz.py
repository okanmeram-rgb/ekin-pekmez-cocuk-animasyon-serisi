"""Kesit alma, bant süzgeci, gürültü azaltma, dengeleme."""
import subprocess, numpy as np
from scipy.signal import stft, istft, butter, sosfiltfilt, resample_poly
from scipy.ndimage import uniform_filter1d, gaussian_filter, percentile_filter
SR = 48000
def oku(f, b=0, t=60): return np.nan_to_num(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(b), '-t', str(t), '-i', f, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, '<f4')).astype(float)
def temizle(x, lo=90, hi=14000, guc=1.8, taban=.1, pr=20):
    x = sosfiltfilt(butter(4, [lo, hi], 'band', fs=SR, output='sos'), x); n = 2048; f, t, Z = stft(x, SR, nperseg=n, noverlap=n*3//4); M = np.abs(Z); g = np.percentile(M, pr, axis=1, keepdims=True); g = gaussian_filter(g, (2, 0)); k = np.clip(1-(guc*g/(M+1e-12))**2, 0, 1)**.5; k = np.clip(gaussian_filter(k, (1.2, 1.5)), taban, 1); _, y = istft(Z*k, SR, nperseg=n, noverlap=n*3//4); return y[:len(x)]
def duzey(x, hedef=.17):
    e = uniform_filter1d(x**2, int(.15*SR)); r = np.sqrt(np.percentile(e, 93))+1e-9; x = x/r*hedef; return np.tanh(x/.7)*.7
