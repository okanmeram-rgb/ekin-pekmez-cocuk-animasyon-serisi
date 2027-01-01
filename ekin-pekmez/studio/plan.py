"""Senaryo doğrulama, prompt üretimi, iş listesi ve maliyet tahmini."""
import json
import math

from .ortak import KOK, json_oku

# Birim fiyatlar ikincil kaynaklardan, Ocak 2027. Ödeme yapmadan önce resmî sayfadan doğrulayın.
FIYATLAR = {
    "Wan 2.2 5B (Kaggle)": (0.0, 5.0),
    "Muse Video 2, 720p": (0.08, 30.0),
    "Kling 3.0, 1080p sessiz": (0.112, 15.0),
    "Seedance 2.0, 720p": (0.15, 15.0),
}


def dogrula(bolum: dict, kitap: dict) -> list[str]:
    sorun = []
    alt, ust = bolum["hedef_sure"]
    if not alt <= bolum["toplam"] <= ust:
        sorun.append(f"Toplam süre {bolum['toplam']:.0f} sn, hedef {alt}-{ust} sn")
    gorulen = set()
    for s in bolum["sahneler"]:
        if s["id"] in gorulen:
            sorun.append(f"{s['id']}: tekrar eden sahne kimliği")
        gorulen.add(s["id"])
        if s["mekan"] not in kitap["mekanlar"]:
            sorun.append(f"{s['id']}: tanımsız mekân {s['mekan']}")
        sorun += [f"{s['id']}: tanımsız karakter {k}" for k in s["karakterler"] if k not in kitap["karakterler"]]
        gereken = len(s["anlatim"]) / bolum["konusma_hizi_karakter_sn"]
        if gereken > s["sure"] - 0.3:
            sorun.append(f"{s['id']}: anlatım yaklaşık {gereken:.1f} sn, sahne {s['sure']} sn")
    return sorun


def parcalar(sure: float, azami: float) -> list[float]:
    n = math.ceil(sure / azami)
    return [sure / n] * n


def prompt(sahne: dict, kitap: dict) -> str:
    kimlik = ". ".join(kitap["karakterler"][k]["kimlik"] for k in sahne["karakterler"])
    sinir = ". ".join(f"{k} {kitap['karakterler'][k]['hareket_sinirlari']}" for k in sahne["karakterler"])
    return (f"{kitap['stil']}. Setting: {kitap['mekanlar'][sahne['mekan']]}. {kimlik}. "
            f"Camera: {sahne['kadraj']}. Action: {sahne['aksiyon']}. Motion rules: {sinir}. "
            "Keep every character identical to the reference image.")


def isler(bolum: dict, kitap: dict, azami: float) -> list[dict]:
    """Her üretim isteği bir iş. Uzun planlarda sonraki parça, öncekinin son karesinden başlar."""
    liste = []
    for s in bolum["sahneler"]:
        ps = parcalar(s["sure"], azami)
        for i, sure in enumerate(ps, 1):
            ad = s["id"] if len(ps) == 1 else f"{s['id']}_p{i}"
            liste.append({
                "cikti": f"klipler/{ad}.mp4",
                "ilk_kare": f"anakareler/{s['id']}.png" if i == 1 else f"son_kare:klipler/{s['id']}_p{i-1}.mp4",
                "sure": round(sure, 3),
                "seed": kitap["karakterler"][s["karakterler"][0]]["seed"],
                "prompt": prompt(s, kitap), "negatif": kitap["negatif"],
            })
    return liste


def plan_yaz(bolum: dict, azami: float) -> list[str]:
    """isler.json ve okunabilir senaryo.md dosyalarını yazar; sorunları döndürür."""
    kitap = json_oku(KOK / "karakterler" / "karakterler.json")
    sorun = dogrula(bolum, kitap)
    if any("tanımsız" in s for s in sorun):
        return sorun
    k = bolum["klasor"]
    (k / "isler.json").write_text(json.dumps(isler(bolum, kitap, azami), ensure_ascii=False, indent=1), encoding="utf-8")
    satir = [f"# {bolum['baslik']}", "", f"Toplam: {int(bolum['toplam'])//60}:{int(bolum['toplam'])%60:02d}, {len(bolum['sahneler'])} plan", ""]
    perde = None
    for s in bolum["sahneler"]:
        if s["perde"] != perde:
            perde = s["perde"]
            satir += [f"## {perde}", "", "| Plan | Zaman | Mekân | Kamera ve hareket | Brielle | Efekt | Gizli ayrıntı |", "|---|---|---|---|---|---|---|"]
        b = int(s["baslangic"])
        satir.append(f"| {s['id']} | {b//60}:{b%60:02d} ({s['sure']} sn) | {s['mekan']} | {s['kadraj']}. {s['aksiyon']} | {s['anlatim'] or '(ek metin yok)'} | {s['efekt']} | {s['gizli_detay']} |")
    (k / "senaryo.md").write_text("\n".join(satir) + "\n", encoding="utf-8")
    return sorun


def maliyet(bolum: dict, deneme: int) -> list[dict]:
    sonuc = []
    for ad, (fiyat, azami) in FIYATLAR.items():
        istek = sum(len(parcalar(s["sure"], azami)) for s in bolum["sahneler"]) * deneme
        sonuc.append({"model": ad, "istek": istek, "saniye": bolum["toplam"] * deneme, "usd": round(bolum["toplam"] * deneme * fiyat, 2)})
    return sonuc
