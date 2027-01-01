import argparse
import sys
from pathlib import Path

from . import kalite, kurgu, plan
from .ortak import KOK, StudyoHatasi, bolum_yukle, medya_bilgisi


def main() -> int:
    a = argparse.ArgumentParser(prog="python3 -m studio", description="Ekin ve Pekmez üretim hattı")
    a.add_argument("komut", choices=["durum", "plan", "maliyet", "kurgu", "kalite"])
    a.add_argument("--bolum", type=Path, default=KOK / "bolumler" / "bolum_01")
    a.add_argument("--azami-klip", type=float, default=5.0, help="modelin üretebildiği en uzun klip (sn)")
    a.add_argument("--deneme", type=int, default=3, help="maliyet için plan başına deneme sayısı")
    n = a.parse_args()
    b = bolum_yukle(n.bolum)
    k = b["klasor"]
    if n.komut == "durum":
        o = k / b["orijinal_anlatim"]["dosya"]
        print(f"{b['baslik']}: {len(b['sahneler'])} plan, {b['toplam']:.0f} sn")
        print("Orijinal anlatım:", f"{medya_bilgisi(o)['sure']:.2f} sn" if o.exists() else "YOK")
        metin = [s for s in b["sahneler"] if s["anlatim"]]
        print(f"Ek anlatım: {sum(bool(list((k/'ses').glob(s['id']+'.*'))) for s in metin)}/{len(metin)} kayıt, {sum(len(s['anlatim']) for s in metin)} karakter metin")
        print(f"Ana kare: {sum((k/'anakareler'/(s['id']+'.png')).exists() for s in b['sahneler'])}/{len(b['sahneler'])}")
        print(f"Klip: {sum(bool(list((k/'klipler').glob(s['id']+'*.mp4'))) for s in b['sahneler'])}/{len(b['sahneler'])}")
        print(f"Efekt: {len(list((k/'efektler').glob('S*.*')))}/{len(b['sahneler'])}")
    elif n.komut == "plan":
        sorun = plan.plan_yaz(b, n.azami_klip)
        print("\n".join(sorun) or "Plan tutarlı; senaryo.md ve isler.json yazıldı")
        return bool(sorun)
    elif n.komut == "maliyet":
        for m in plan.maliyet(b, n.deneme):
            print(f"{m['model']:<26} {m['istek']:>4} istek  {m['saniye']:.0f} sn  {m['usd']:>7.2f} USD")
    elif n.komut == "kurgu":
        print("Yazıldı:", kurgu.birlestir(b))
    else:
        hata = 0
        for p in sorted((k / "klipler").glob("S*.mp4")):
            ok, m = kalite.klip_denetle(p)
            hata += not ok
            print("TAMAM" if ok else "HATA ", p.name, m)
        son = k / "cikti" / f"{k.name}.mp4"
        if not son.exists():
            raise StudyoHatasi(f"Denetlenecek bölüm yok: {son}")
        for ad, ok, m in kalite.denetle(son, b):
            hata += not ok
            print("TAMAM" if ok else "HATA ", ad, m)
        print("Gözle kontrol:", kalite.karsilastirma_sayfasi(b, k / "cikti" / "karakter_kontrol.png"))
        return bool(hata)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except StudyoHatasi as e:
        sys.exit(f"Hata: {e}")
