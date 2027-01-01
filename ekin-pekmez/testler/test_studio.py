"""Sentetik test görüntüleriyle hattın uçtan uca testi. Gerçek bölüm üretmez."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from studio import kalite, kurgu, plan
from studio.ortak import KOK, StudyoHatasi, bolum_yukle, json_oku, medya_bilgisi, ses_izi_md5

B1 = KOK / "bolumler" / "bolum_01"


def klip(yol, sure, kaynak="testsrc2=s=1280x704:r=24"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", kaynak, "-t", str(sure), "-pix_fmt", "yuv420p", "-preset", "ultrafast", str(yol)], check=True)


class Testler(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp()) / "deneme"
        for a in ("ses", "klipler", "efektler"):
            (self.d / a).mkdir(parents=True)
        self.addCleanup(shutil.rmtree, self.d.parent)

    def mini(self):
        d = json_oku(B1 / "bolum.json")
        d["sahneler"] = [dict(d["sahneler"][i]) for i in (0, 1, 7)]
        for i, (s, sure) in enumerate(zip(d["sahneler"], (5, 6, 3))):
            s.update(id=f"S{i+1:02d}", sure=sure)
        d["hedef_sure"] = [10, 20]
        (self.d / "bolum.json").write_text(json.dumps(d))
        shutil.copy(B1 / "ses/brielle_orijinal.m4a", self.d / "ses")
        return bolum_yukle(self.d)

    def test_bolum_plani_tutarli(self):
        b = bolum_yukle(B1)
        kitap = json_oku(KOK / "karakterler/karakterler.json")
        self.assertEqual(plan.dogrula(b, kitap), [])
        isler = plan.isler(b, kitap, 5)
        self.assertAlmostEqual(sum(i["sure"] for i in isler), b["toplam"], delta=.1)
        self.assertLessEqual(max(i["sure"] for i in isler), 5)

    def test_eksik_ve_kisa_klip_reddedilir(self):
        b = self.mini()
        klip(self.d / "klipler/S01.mp4", 2)
        with self.assertRaises(StudyoHatasi) as h:
            kurgu.birlestir(b)
        self.assertIn("S01: klip 2.00", str(h.exception))
        self.assertIn("S02: klip yok", str(h.exception))

    def test_uctan_uca(self):
        b = self.mini()
        once = ses_izi_md5(self.d / "ses/brielle_orijinal.m4a")
        klip(self.d / "klipler/S01.mp4", 5.04)
        klip(self.d / "klipler/S02_p1.mp4", 3.04)
        klip(self.d / "klipler/S02_p2.mp4", 3.04)
        klip(self.d / "klipler/S03.mp4", 3.04)
        son = kurgu.birlestir(b)
        for ad, ok, m in kalite.denetle(son, b):
            self.assertTrue(ok, f"{ad}: {m}")
        self.assertEqual(int(medya_bilgisi(son)["video"]["nb_frames"]), 14 * 24)
        self.assertEqual(once, ses_izi_md5(self.d / "ses/brielle_orijinal.m4a"))

    def test_anlatim_cakismasi_reddedilir(self):
        b = self.mini()
        shutil.copy(self.d / "ses/brielle_orijinal.m4a", self.d / "ses/S02.m4a")
        with self.assertRaisesRegex(StudyoHatasi, "çakışıyor"):
            kurgu._ses(b, self.d)

    def test_sabit_goruntu_ve_parlama_yakalanir(self):
        klip(self.d / "sabit.mp4", 2, "smptebars=s=320x180:r=24")
        klip(self.d / "parlak.mp4", 2, "color=s=320x180:r=24,geq=lum='if(mod(floor(N/2),2),235,16)':cb=128:cr=128")
        self.assertFalse(kalite.klip_denetle(self.d / "sabit.mp4")[0])
        self.assertGreater(kalite.parlama_sayisi(self.d / "parlak.mp4", 24), 3)


if __name__ == "__main__":
    unittest.main()
