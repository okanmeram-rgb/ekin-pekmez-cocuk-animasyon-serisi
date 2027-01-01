"""Otomatik kalite kontrolü. Karakter benzerliği ve sesin doğallığı gözle/kulakla onaylanmalıdır."""
import json
import re
from pathlib import Path

import numpy as np

from .ortak import calistir, medya_bilgisi

HAREKET_ESIGI = 0.35  # ardışık karelerin ortalama farkı (0-255); sabit görsel bunun altında kalır
PARLAMA_ESIGI = 20.0  # kare ortalamasındaki ani değişim (0-255)


def _kareler(yol: Path) -> np.ndarray:
    ham = calistir(["ffmpeg", "-v", "error", "-i", yol, "-vf", "scale=96:54,format=gray", "-f", "rawvideo", "-"]).stdout
    return np.frombuffer(ham, np.uint8).reshape(-1, 54, 96).astype(np.float32)


def hareket(yol: Path) -> float:
    """Medyan kare farkı. Kaydırma/yakınlaştırma da hareket sayılır; gerçek karakter hareketini kanıtlamaz."""
    k = _kareler(yol)
    return float(np.median(np.abs(np.diff(k, axis=0)).mean((1, 2)))) if len(k) > 1 else 0.0


def parlama_sayisi(yol: Path, fps: float) -> int:
    """Herhangi bir 1 saniyelik pencerede görülen en yüksek ani parlaklık değişimi sayısı."""
    ani = np.abs(np.diff(_kareler(yol).mean((1, 2)))) > PARLAMA_ESIGI
    return int(np.convolve(ani, np.ones(round(fps)), "full").max()) if len(ani) else 0


def denetle(yol: Path, bolum: dict) -> list[tuple[str, bool, str]]:
    b = medya_bilgisi(yol)
    v, s = b["video"], b["ses"]
    r = [("Süre", abs(b["sure"] - bolum["toplam"]) < .2, f"{b['sure']:.2f} sn, plan {bolum['toplam']:.0f} sn"),
         ("Çözünürlük", (v["width"], v["height"]) == (bolum["genislik"], bolum["yukseklik"]), f"{v['width']}x{v['height']}"),
         ("Kare hızı", v["r_frame_rate"] == f"{bolum['fps']}/1", v["r_frame_rate"]),
         ("Ses akışı", s is not None, s["codec_name"] if s else "yok")]
    if s:
        c = calistir(["ffmpeg", "-hide_banner", "-nostats", "-i", yol, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr.decode()
        d = json.loads(c[c.rindex("{"):c.rindex("}") + 1])
        r += [("Ses seviyesi", -22 <= float(d["input_i"]) <= -14, f"{d['input_i']} LUFS"), ("Ses tepesi", float(d["input_tp"]) <= -1, f"{d['input_tp']} dBTP")]
    c = calistir(["ffmpeg", "-hide_banner", "-nostats", "-i", yol, "-an", "-vf", "blackdetect=d=1.2:pix_th=.05", "-f", "null", "-"]).stderr.decode()
    siyah = re.findall(r"black_start:([\d.]+)", c)
    r.append(("Uzun siyah ekran", not siyah, ", ".join(siyah) or "yok"))
    p = parlama_sayisi(yol, bolum["fps"])
    r.append(("Hızlı parlama", p <= 3, f"saniyede en çok {p}"))
    return r


def klip_denetle(yol: Path) -> tuple[bool, str]:
    h = hareket(yol)
    return h >= HAREKET_ESIGI, f"hareket {h:.3f}" + ("" if h >= HAREKET_ESIGI else " (sabit görsel gibi)")


def karsilastirma_sayfasi(bolum: dict, hedef: Path) -> Path | None:
    """Her sahneden bir kareyi yan yana koyar; karakter tutarlılığı buradan gözle kontrol edilir."""
    klip = sorted((bolum["klasor"] / "klipler").glob("S*.mp4"))
    if not klip:
        return None
    g = sum((["-ss", "1", "-i", p] for p in klip), [])
    f = "".join(f"[{i}:v]trim=end_frame=1,scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:-1:-1,setsar=1,setpts=PTS-STARTPTS[v{i}];" for i in range(len(klip)))
    f += "".join(f"[v{i}]" for i in range(len(klip))) + f"concat=n={len(klip)},tile=5x{-(-len(klip)//5)}[o]"
    calistir(["ffmpeg", "-v", "error", "-y", *g, "-filter_complex", f, "-map", "[o]", "-frames:v", 1, hedef])
    return hedef
