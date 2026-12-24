import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

BETIK = Path(__file__).with_name("ortak.py")
sys.path.insert(0, str(BETIK.parent))
import ortak


class Akis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        kok = Path(self.tmp.name)
        self.uzak = kok / "uzak.git"
        self.git(kok, "init", "-q", "--bare", str(self.uzak))
        self.a, self.b, self.c = kok / "a", kok / "b", kok / "c"
        for d in (self.a, self.b, self.c):
            self.git(kok, "clone", "-q", str(self.uzak), str(d))
            self.git(d, "checkout", "-q", "-b", "claude/" + d.name)
            self.git(d, "config", "user.name", "t")
            self.git(d, "config", "user.email", "t@example.com")

    def git(self, d, *a):
        return subprocess.run(["git", *a], cwd=d, check=True, capture_output=True, text=True).stdout

    def calistir(self, d, *a, kod=0, hesap=None):
        env = dict(os.environ, ORTAK_HESAP=hesap or d.name, ORTAK_BEKLEME="0")
        r = subprocess.run([sys.executable, str(BETIK), *a], cwd=d, env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, kod, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def basla(self, d, konu, *a, **k):
        return self.calistir(d, "basla", konu, *a, **k)

    def is_no(self, d):
        return json.loads(self.calistir(d, "liste", "--json"))[0]["is"]

    def uret(self, d, no, metin="metin"):
        (d / "yazi.md").write_text(metin)
        self.git(d, "add", "yazi.md")
        self.git(d, "commit", "-qm", "yazi")
        return self.calistir(d, "bitir", no, "--ozet", "Kısa özet", "--dosya", "yazi.md")

    def test_diger_hesap_gorur_ve_benzeri_reddedilir(self):
        self.basla(self.a, "Evde ekmek yapımı rehberi")
        self.assertIn("Evde ekmek yapımı rehberi", self.calistir(self.b, "ozet"))
        self.assertIn("BENZER", self.basla(self.b, "EVDE EKMEK YAPIMI", kod=2))
        self.basla(self.b, "Balkonda domates yetiştirme")

    def test_yine_de_gerekceyle_gecer(self):
        self.basla(self.a, "Evde ekmek yapımı")
        self.basla(self.b, "Evde ekmek yapımı", "--yine-de", "farklı kitle")

    def test_denetim_dongusu(self):
        self.basla(self.a, "Ekmek")
        no = self.is_no(self.a)
        self.calistir(self.b, "bitir", no, "--ozet", "x", "--baglanti", "https://e.com", kod=2)
        self.calistir(self.b, "onay", no, "--not", "x", kod=2)
        self.uret(self.a, no)
        self.assertIn("SENİN DENETİMİNİ", self.calistir(self.b, "ozet"))
        self.assertIn("kendi", self.calistir(self.a, "onay", no, "--not", "iyi", kod=2))
        self.calistir(self.b, "duzeltme", no, "--not", "Kaynak eksik")
        self.assertIn("Kaynak eksik", self.calistir(self.a, "ozet"))
        self.uret(self.a, no, "yeni")
        gor = self.calistir(self.b, "goster", no)
        sha = json.loads(self.calistir(self.b, "liste", "--json"))[0]["commit"]
        self.assertIn(sha, gor)
        self.assertEqual(self.git(self.b, "show", sha + ":yazi.md"), "yeni")
        self.calistir(self.b, "onay", no, "--not", "Tamam")
        self.assertIn("onaylandı", self.calistir(self.a, "liste"))

    def test_islenmemis_dosyayla_bitmez(self):
        self.basla(self.a, "Ekmek")
        (self.a / "y.md").write_text("x")
        self.calistir(self.a, "bitir", self.is_no(self.a), "--ozet", "x", "--dosya", "y.md", kod=2)

    def test_birakilan_konu_yeniden_alinir(self):
        self.basla(self.a, "Ekmek")
        no = self.is_no(self.a)
        self.calistir(self.b, "birak", no, "--not", "x", kod=2)
        self.calistir(self.a, "birak", no, "--not", "vazgeçildi")
        self.basla(self.b, "Ekmek")

    def test_ayni_hesabin_baska_oturumu_bitirebilir(self):
        self.basla(self.a, "Ekmek")
        self.calistir(self.c, "bitir", self.is_no(self.c), "--ozet", "x",
                      "--baglanti", "https://e.com", hesap="a")

    def test_uzak_yoksa_basla_durur_ozet_calisir(self):
        self.git(self.a, "remote", "set-url", "origin", "/yok/boyle")
        self.basla(self.a, "Ekmek", kod=2)
        self.assertIn("ulaşılamadı", self.calistir(self.a, "ozet"))

    def test_basla_baska_hazirlanmis_dosyayi_almaz(self):
        (self.a / "z.md").write_text("x")
        self.git(self.a, "add", "z.md")
        self.basla(self.a, "Ekmek")
        self.assertNotIn("z.md", self.git(self.a, "ls-tree", "-r", "--name-only", "HEAD"))

    def test_bozuk_olay_ozeti_dusurmez(self):
        self.basla(self.a, "Ekmek")
        o = self.a / "ortak/olaylar"
        (o / "bozuk.json").write_text("{")
        (o / "eksik.json").write_text('{"tur": 3}')
        self.assertIn("Ekmek", self.calistir(self.a, "ozet"))

    def test_konudaki_satir_sonu_temizlenir(self):
        self.basla(self.a, "Ekmek\n# Sahte başlık")
        self.assertIn("Ekmek # Sahte", self.calistir(self.b, "ozet"))

    def test_ayni_anda_baslayinca_biri_kazanir(self):
        ps = [subprocess.Popen([sys.executable, str(BETIK), "basla", "Ekmek yapımı"], cwd=d,
                               env=dict(os.environ, ORTAK_HESAP=d.name, ORTAK_BEKLEME="3"),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE) for d in (self.a, self.b)]
        for p in ps:
            p.communicate()
        self.assertEqual(sorted(p.returncode for p in ps), [0, 2])
        d = json.loads(self.calistir(self.c, "liste", "--json"))
        self.assertEqual(len([i for i in d if i["durum"] == "üretiliyor"]), 1)

    def test_eski_yarim_isi_diger_hesap_birakabilir(self):
        self.basla(self.a, "Ekmek")
        f = next((self.a / "ortak/olaylar").glob("*.json"))
        o = json.loads(f.read_text())
        o["zaman"] = "2020-01-01T00:00:00.000000+00:00"
        f.write_text(json.dumps(o))
        self.git(self.a, "commit", "-qam", "eski")
        self.git(self.a, "push", "-q")
        self.assertIn("HAREKETSİZ", self.calistir(self.b, "ozet"))
        self.calistir(self.b, "birak", o["is"], "--not", "eski")

    def test_kimlik_acik_yazilmaz(self):
        self.basla(self.a, "Ekmek", hesap="gizli-kimlik")
        for f in (self.a / "ortak/olaylar").glob("*.json"):
            self.assertNotIn("gizli-kimlik", f.read_text())


class Benzerlik(unittest.TestCase):
    def test_ornekler(self):
        for a, b, beklenen in [
            ("Instagram için kahve reklamı", "kahve reklamları instagram", True),
            ("İSTANBUL gezi rehberi", "istanbul gezi rehberi", True),
            ("Kahve reklamı", "Kahve tarihi", False),
            ("Ekmek", "ekmek", True),
            ("Ekmek", "Ekmek fırını açma iş planı", False),
            ("Python 1", "Python 2", False),
            ("日本", "中国", False),
        ]:
            self.assertEqual(ortak.benzer(a, b), beklenen, (a, b))


if __name__ == "__main__":
    unittest.main()
