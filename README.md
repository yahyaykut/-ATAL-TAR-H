# Ortak çalışma alanı

İki Claude hesabının birbirinden haberdar çalıştığı, birbirinin işini denetlediği depo.

## İkinci hesabı bağlama
1. İkinci Claude hesabında GitHub'ı bağla: https://claude.ai/connect-github (bu depoya yazma yetkisi olan GitHub hesabıyla).
2. claude.ai/code'da bu depoyu seçip yeni oturum aç.
3. "Ortak kayıtta ne var?" yaz.

Hesaplar kendiliğinden tanınır: ilk kayıt yapan A, ikincisi B olur.

## Günlük kullanım
Claude'la normal konuş:
- "Şu konuda bir yazı hazırla": önce kayda bakar, aynısı varsa sana sorar.
- "Bekleyen işleri denetle": diğer hesabın işlerini inceler, onaylar veya düzeltme ister.
- "Düzeltmeleri yap": diğer hesabın notlarını uygular.

## Sınırlar
- Hesaplar birbirini anında uyarmaz; kayıt oturum açılınca ve yeni işten önce okunur.
- Normal claude.ai sohbetleri otomatik kaydedilmez.
- Bir dalı ana dala birleştirmeden silersen, o daldaki kayıtlar da silinir.

Kurallar: [CLAUDE.md](CLAUDE.md) · Test: `python3 ortak/test_ortak.py`
