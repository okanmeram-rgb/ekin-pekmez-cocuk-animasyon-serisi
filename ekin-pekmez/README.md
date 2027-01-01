# Ekin ve Pekmez üretim hattı

Python 3, NumPy ve ffmpeg gerekir. Hiçbir komut ücretli servis çağırmaz.

| Komut | Ne yapar |
|---|---|
| `python3 -m studio durum` | Hangi ses, ana kare, klip ve efekt hazır, hangisi eksik |
| `python3 -m studio plan --azami-klip 5` | Senaryoyu doğrular; `senaryo.md` ve prompt listesi `isler.json` yazar |
| `python3 -m studio maliyet --deneme 3` | Modellere göre istek sayısı ve tahmini maliyet |
| `python3 -m studio kurgu` | Klipleri ve sesi 1920x1080 MP4'te birleştirir; eksik klip varsa durur |
| `python3 -m studio kalite` | Süre, çözünürlük, ses, siyah ekran, parlama ve sabit görsel kontrolü |
| `python3 -m unittest discover -s testler -t .` | Hattın testleri |

## Dosyalar nereye konur (`bolumler/bolum_01/`)
- `bolum.json`: düzenlenecek tek senaryo kaynağı
- `ses/brielle_orijinal.m4a`: orijinal kayıt, değiştirilmez
- `ses/S03.mp3`: ek Brielle kayıtları, sahne numarasıyla
- `ses/muzik.wav`: isteğe bağlı müzik; yoksa özgün sentez tema kullanılır
- `anakareler/S01.png`, `klipler/S01.mp4` (veya `S01_p1.mp4`, `S01_p2.mp4`), `efektler/S01.wav`

Yeni bölüm için klasörü `bolum_02` olarak çoğaltıp `--bolum bolumler/bolum_02` verin.
Karakter tanımları ve sabit seed değerleri `karakterler/karakterler.json` içindedir.

## Sınırlar
- Karakter benzerliği otomatik ölçülmez; `karakter_kontrol.png` gözle onaylanır.
- Hareket kontrolü sabit görseli yakalar, ama kaydırılan bir fotoğrafı gerçek animasyondan ayıramaz.
- Kaggle defteri henüz GPU'da çalıştırılmadı.
