"""Özgün tema: müzik kutusu, yumuşak pedler ve bas. Örnek veya hazır kayıt kullanmaz."""
from pathlib import Path

import numpy as np

from .ortak import calistir

SR = 48000
VURUS = 60 / 84
AKOR = [(48, 52, 55, 59), (45, 48, 52, 55), (41, 45, 48, 52), (43, 47, 50, 53)]
TEMA = [[76, None, 79, 84, None, 83, 79, None], [81, None, 79, 76, None, 72, None, None],
        [77, None, 81, 84, None, 81, 79, None], [79, None, 74, 79, None, None, None, None]]
# Perde başına (melodi, ped, bas) yoğunluğu
YOGUNLUK = {"1": (.5, .4, 0), "2": (.9, .5, .6), "3": (.9, .6, .6), "4": (.7, .9, .3),
            "5": (1, .9, .8), "6": (.8, 1, .4), "7": (.6, .6, 0)}


def _nota(midi: float, sure: float, tur: str) -> np.ndarray:
    t = np.arange(int(sure * SR)) / SR
    f = 440 * 2 ** ((midi - 69) / 12)
    if tur == "kutu":
        x = np.sin(2*np.pi*f*t) * np.exp(-3*t) + .3*np.sin(2*np.pi*3.01*f*t) * np.exp(-9*t)
        giris, cikis = .004, .05
    elif tur == "ped":
        x = sum(np.sin(2*np.pi*f*d*t + d*50) + .25*np.sin(4*np.pi*f*d*t) for d in (.997, 1, 1.003)) / 3
        giris, cikis = .7, .8
    else:
        x = np.sin(2*np.pi*f*t) * np.exp(-2*t)
        giris, cikis = .01, .08
    return x * np.minimum(1, t/giris) * np.minimum(1, (t[-1]-t)/cikis).clip(0)


def uret(bolum: dict, hedef: Path) -> Path:
    n = int(bolum["toplam"] * SR)
    L, R = np.zeros(n + 6*SR), np.zeros(n + 6*SR)

    def ekle(x, t, g, pan=.5):
        i = int(t * SR)
        L[i:i+len(x)] += x * g * np.cos(pan*np.pi/2)
        R[i:i+len(x)] += x * g * np.sin(pan*np.pi/2)

    def perde(t):
        return next((s["perde"][0] for s in reversed(bolum["sahneler"]) if s["baslangic"] <= t), "1")

    olcu = 4 * VURUS
    for m in range(int(bolum["toplam"] / olcu) + 1):
        t0 = m * olcu
        if t0 >= bolum["toplam"]:
            break
        mel, ped, bas = YOGUNLUK[perde(t0)]
        for j, a in enumerate(AKOR[m % 4]):
            ekle(_nota(a + 12, olcu + .8, "ped"), t0, .035*ped, .3 + .13*j)
        if bas:
            for v in (0, 2):
                ekle(_nota(AKOR[m % 4][0] - 12, 1.2, "bas"), t0 + v*VURUS, .10*bas)
        if (m // 4) % 3 != 2:  # her 12 ölçüde 4 ölçü melodi susar, anlatıma yer açar
            for v, nota in enumerate(TEMA[m % 4]):
                if nota:
                    ekle(_nota(nota, 2.0, "kutu"), t0 + v*VURUS/2, .11*mel, .6)
    for kanal in (L, R):  # küçük oda yankısı
        kuru = kanal.copy()
        for ms, g in ((83, .22), (131, .16), (211, .11), (317, .07)):
            d = SR*ms//1000
            kanal[d:] += kuru[:-d] * g
    x = np.stack([L[:n], R[:n]], 1)
    son = min(n, 4*SR)
    x[-son:] *= np.linspace(1, 0, son)[:, None]
    x = (x / max(1e-9, np.abs(x).max()) * .5 * 32767).astype("<i2")
    calistir(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", SR, "-ac", 2, "-i", "-", hedef], x.tobytes())
    return hedef
