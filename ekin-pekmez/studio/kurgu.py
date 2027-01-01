"""Klipleri, anlatımı, müziği ve efektleri tek MP4'te birleştirir."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import muzik
from .ortak import StudyoHatasi, calistir, medya_bilgisi

RENK = {
    "SALON": "eq=saturation=1.05:contrast=1.02",
    "BAHCE": "eq=saturation=1.06:contrast=1.02,colorbalance=rm=.02:bm=-.02",
    "AKSAM": "eq=saturation=1.05,colorbalance=bs=.03:rh=.02",
    "ODA": "eq=saturation=1.02,colorbalance=bs=.02:rh=.03",
}
ERIME = 0.5  # mekân değişiminde kararma/açılma süresi
SES_LUFS = -17.0    # anlatıcı; daha yükseği kaydın tepelerini fazla bastırır
MUZIK_LUFS = -25.0  # anlatım yokken; konuşma sırasında ayrıca kısılır
EFEKT_LUFS = -26.0


def _kazanc(yol: Path, hedef: float) -> float:
    """Dosyayı hedef seviyeye getiren sabit kazanç (dB)."""
    r = calistir(["ffmpeg", "-hide_banner", "-nostats", "-i", yol, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr.decode()
    lufs = float(json.loads(r[r.rindex("{"):r.rindex("}") + 1])["input_i"])
    return hedef - lufs if lufs > -70 else 0.0


def klipleri_bul(bolum: dict) -> dict[str, list[Path]]:
    """Her sahnenin klip(ler)ini bulur; eksik veya kısa olanları topluca bildirir."""
    k, bulunan, sorun = bolum["klasor"] / "klipler", {}, []
    for s in bolum["sahneler"]:
        tek = k / f"{s['id']}.mp4"
        liste = [tek] if tek.exists() else sorted(k.glob(f"{s['id']}_p*.mp4"))
        if not liste:
            sorun.append(f"{s['id']}: klip yok")
            continue
        sure = sum(medya_bilgisi(p)["sure"] for p in liste)
        if sure < s["sure"] - 1 / bolum["fps"]:
            sorun.append(f"{s['id']}: klip {sure:.2f} sn, gereken {s['sure']} sn")
        bulunan[s["id"]] = liste
    if sorun:
        raise StudyoHatasi("Kurgu başlamadı, klipler tamam değil:\n  " + "\n  ".join(sorun))
    return bulunan


def _sahne(bolum: dict, i: int, klipler: list[Path], hedef: Path) -> None:
    s, hepsi = bolum["sahneler"][i], bolum["sahneler"]
    w, h, fps = bolum["genislik"], bolum["yukseklik"], bolum["fps"]
    suz = "".join(f"[{j}:v]fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1,format=yuv420p[v{j}];" for j in range(len(klipler)))
    suz += "".join(f"[v{j}]" for j in range(len(klipler))) + f"concat=n={len(klipler)}:v=1:a=0,{RENK.get(s['mekan'], 'null')}"
    if i == 0 or s["gecis"] == "erime":
        suz += f",fade=t=in:d={ERIME}"
    if i == len(hepsi) - 1 or hepsi[i + 1]["gecis"] == "erime":
        suz += f",fade=t=out:st={s['sure'] - ERIME}:d={ERIME}"
    calistir(["ffmpeg", "-v", "error", "-y", *sum((["-i", p] for p in klipler), []), "-filter_complex", suz + "[o]",
              "-map", "[o]", "-frames:v", round(s["sure"] * fps), "-c:v", "libx264", "-preset", "fast", "-crf", 14,
              "-threads", 2, "-video_track_timescale", 12800, hedef])


def _ses(bolum: dict, tmp: Path) -> Path:
    """Anlatım kayıtlarına yalnızca sabit kazanç uygulanır; hız ve perde değişmez."""
    k = bolum["klasor"]
    muz = next((p for p in (k / "ses/muzik.wav", k / "ses/muzik.mp3") if p.exists()), None) or muzik.uret(bolum, tmp / "muzik.wav")
    o = bolum["orijinal_anlatim"]
    anlatim = [(k / o["dosya"], o["baslangic"])]
    if not anlatim[0][0].exists():
        raise StudyoHatasi(f"Orijinal Brielle kaydı yok: {anlatim[0][0]}")
    efekt = []
    for s in bolum["sahneler"]:
        for klasor, liste, gecikme in (("ses", anlatim, .25), ("efektler", efekt, 0)):
            liste += [(p, s["baslangic"] + gecikme) for p in sorted((k / klasor).glob(f"{s['id']}.*"))[:1]]
    bitis = 0.0
    for p, b in sorted(anlatim, key=lambda x: x[1]):
        if b < bitis - .05:
            raise StudyoHatasi(f"Anlatım çakışıyor: {p.name} {b:.2f} sn'de başlıyor, önceki {bitis:.2f} sn'de bitiyor")
        bitis = b + medya_bilgisi(p)["sure"]
    if bitis > bolum["toplam"]:
        raise StudyoHatasi("Anlatım bölüm sonunu aşıyor")
    girdi = [p for p, _ in anlatim + efekt]
    kazanc = [_kazanc(p, SES_LUFS) for p, _ in anlatim] + [_kazanc(p, EFEKT_LUFS) for p, _ in efekt]
    f = "".join(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={kazanc[i]:.2f}dB,adelay={round(b*1000)}:all=1[a{i}];" for i, (_, b) in enumerate(anlatim + efekt))
    na, ne = len(anlatim), len(efekt)
    f += "".join(f"[a{i}]" for i in range(na)) + f"amix=inputs={na}:normalize=0:duration=longest,apad=whole_dur={bolum['toplam']},asplit[ses][anahtar];"
    f += f"[{na+ne}:a]aresample=48000,volume={_kazanc(muz, MUZIK_LUFS):.2f}dB,apad=whole_dur={bolum['toplam']}[m];[m][anahtar]sidechaincompress=threshold=.02:ratio=6:attack=60:release=700[md];"
    f += "[ses][md]" + "".join(f"[a{i}]" for i in range(na, na+ne)) + f"amix=inputs={2+ne}:normalize=0:duration=first[o]"
    f += ";[o]alimiter=limit=.84:level=false[son]"
    son = tmp / "son.wav"
    calistir(["ffmpeg", "-v", "error", "-y", *sum((["-i", p] for p in [*girdi, muz]), []), "-filter_complex", f, "-map", "[son]",
              "-t", bolum["toplam"], "-c:a", "pcm_s24le", son])
    return son


def birlestir(bolum: dict) -> Path:
    klipler = klipleri_bul(bolum)
    cikti = bolum["klasor"] / "cikti"
    tmp = cikti / "ara"
    tmp.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(2) as havuz:
        list(havuz.map(lambda i: _sahne(bolum, i, klipler[bolum["sahneler"][i]["id"]], tmp / f"{i:03d}.mp4"), range(len(klipler))))
    (tmp / "liste.txt").write_text("".join(f"file '{i:03d}.mp4'\n" for i in range(len(klipler))))
    ses = _ses(bolum, tmp)
    hedef = cikti / f"{bolum['klasor'].name}.mp4"
    calistir(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", tmp / "liste.txt", "-i", ses, "-map", "0:v", "-map", "1:a",
              "-c:v", "libx264", "-preset", "medium", "-crf", 17, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
              "-t", bolum["toplam"], "-movflags", "+faststart", hedef])
    return hedef
