# KeremHan klasörünü MD'ye çeviren araç (düzeltilmiş sürüm)

1. `KeremHan_MD_Yap.zip` dosyasını indir, sağ tıklayıp **Tümünü ayıkla** de.
2. `KeremHan_MD_Yap.bat` dosyasına çift tıkla.
3. Masaüstünde `KeremHan_MD.zip` oluşur.

- Kod, not ve altyazıların içeriğini alır; video, ses, resim, 3B ve Office/PDF dosyalarını yalnız listeler. Bir klasörde aynı türden 30'dan fazla dosya varsa sayısını, ilk ve son adı yazar.
- KeremHan klasöründe hiçbir şeyi değiştirmez, internete bir şey göndermez.
- Bilinen API anahtarlarını içeren dosyaları ve 300 KB'tan büyük metinleri atlar, adlarını listeye yazar. `password: ...` gibi satırlarda değeri `[GIZLENDI]` yapar.
- Şifre taraması her şeyi yakalayamaz; çıktıyı paylaşmadan önce göz at.
- `node_modules`, `.git`, `venv` gibi klasörleri atlar.
- PowerShell 7 ile Linux'ta örnek klasörde denendi; Windows'ta denenmedi.
