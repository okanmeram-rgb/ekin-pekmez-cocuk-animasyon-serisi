# ekin-pekmez-cocuk-animasyon-serisi

"Ekin ve Pekmez" çocuk animasyon serisi. 1. bölüm: **Gizemli Işıklı Yıldız** (4:31).

| Klasör | İçerik |
|---|---|
| `ekin-pekmez-film/kaynak/` | Filmin 3D karakterleri, mekânları, 40 planı, müziği, montajı ve kalite denetimi |
| `ekin-pekmez/` | İlk üretim hattı: senaryo, sahne listesi, karakter tanımları, Kaggle defteri (GPU'da denenmedi) |

## Filmi üretmek
Python 3, `bpy`, `numpy`, `scipy`, `scikit-image`, `Pillow` ve `ffmpeg` gerekir. `ekin-pekmez-film/kaynak/` içinde:

1. `python3 ses.py ../ses/brielle_orijinal.m4a ../ses`: müzik, efekt ve karışım
2. `./render.sh`: 3.252 kare; kaldığı yerden devam eder, GPU'suz 4 çekirdekte saatler sürer
3. `./bitir.sh`: 1920x1080, 24 fps montaj ve kalite denetimi

## Depoda olmayanlar
- `brielle_orijinal.m4a` (anlatıcı kaydı) ve `sohbet_gorseli.webp` (referans fotoğraf) bilerek eklenmedi. Ses dosyası `ekin-pekmez-film/ses/` ve `ekin-pekmez/bolumler/bolum_01/ses/` içine konur; o olmadan ses karışımı ve bazı testler çalışmaz.
- Kareler, WAV ve MP4 dosyaları koddan üretildiği için eklenmedi.

Yazı tipi: Baloo 2, SIL Open Font License (`ekin-pekmez-film/kaynak/Baloo2-OFL.txt`).
