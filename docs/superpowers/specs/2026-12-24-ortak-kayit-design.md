# Ortak kayıt: iki Claude hesabı arasında bağ

**Amaç:** İki hesap birbirinin ürettiğini görsün, aynı içeriği üretmesin, birbirinin işini denetlesin.

**Kapsam dışı:** Anlık bildirim; claude.ai sohbetlerinin otomatik kaydı.

## Kararlar
- Kayıt bu depoda, `ortak/olaylar/` altında durur. Her adım değişmeyen ayrı bir JSON dosyasıdır; dallar birleşince çakışmaz.
- Okurken uzaktaki **bütün dallar** taranır. Bulut oturumları ayrı dallarda çalışır; ortak bir dala yazma izni gerekmez.
- Hesap, hesap kimliğinin SHA-256 özetinden tanınır. İlk kayıt yapan A, sonraki B olarak görünür. E-posta ya da ham kimlik yazılmaz.
- Akış: `basla` → `bitir` → diğer hesaptan `onay` veya `duzeltme` (→ tekrar `bitir`). Kendi işini onaylama reddedilir.
- Benzer konu `basla` sırasında reddedilir; bilinçli geçiş için `--yine-de` gerekçe ister.
- Aynı anda başlanırsa itme sonrası yeniden bakılır, erken kaydeden kazanır. Olağan dışı gecikmede ikisi de geçebilir; özet bunu çakışma diye gösterir.
- 7 günden eski yarım işi diğer hesap bırakabilir.

## Yaklaşımlar
1. **Dallara dağılmış olay dosyaları (seçilen):** izin ve çakışma sorunu yok; aynı an yarışında küçük bir açık kalır.
2. Tek ortak dal: yarışta kesin sonuç verir, ama oturumların kendi dalı dışına yazmasını gerektirir.
3. GitHub Issues: gözle takibi kolay, ama ağ/API yetkisine bağlı ve içerikten ayrı yerde kalır.
