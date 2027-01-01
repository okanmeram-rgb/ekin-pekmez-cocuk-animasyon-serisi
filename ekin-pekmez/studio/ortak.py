"""Proje dosyalarını okuma ve ffmpeg çalıştırma yardımcıları."""
import json
import subprocess
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent


class StudyoHatasi(Exception):
    """Kullanıcıya düz metin olarak gösterilecek hata."""


def json_oku(yol: Path) -> dict:
    try:
        return json.loads(yol.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise StudyoHatasi(f"Dosya yok: {yol}") from None
    except json.JSONDecodeError as e:
        raise StudyoHatasi(f"Bozuk JSON: {yol} (satır {e.lineno})") from None


def bolum_yukle(klasor: Path) -> dict:
    bolum = json_oku(klasor / "bolum.json")
    bolum["klasor"] = klasor
    t = 0.0
    for s in bolum["sahneler"]:
        s["baslangic"] = t
        t += s["sure"]
    bolum["toplam"] = t
    return bolum


def calistir(komut: list, girdi: bytes | None = None) -> subprocess.CompletedProcess:
    r = subprocess.run([str(k) for k in komut], input=girdi, capture_output=True)
    if r.returncode:
        raise StudyoHatasi(f"{komut[0]} başarısız:\n{r.stderr.decode(errors='replace')[-1500:]}")
    return r


def medya_bilgisi(yol: Path) -> dict:
    """Süre, görüntü ve ses akışı bilgisi."""
    r = calistir(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", yol])
    d = json.loads(r.stdout)
    akis = {s["codec_type"]: s for s in reversed(d["streams"])}
    return {"sure": float(d["format"]["duration"]), "video": akis.get("video"), "ses": akis.get("audio")}


def ses_izi_md5(yol: Path) -> str:
    """Sıkıştırılmış ses akışının, kapsayıcıdan bağımsız parmak izi."""
    return calistir(["ffmpeg", "-v", "error", "-i", yol, "-map", "0:a", "-c", "copy", "-f", "md5", "-"]).stdout.decode().strip()
