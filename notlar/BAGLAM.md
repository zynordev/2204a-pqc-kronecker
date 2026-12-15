# Proje bağlamı ve kararlar (15 Aralık 2026 itibarıyla)

Bu klasör, Claude ile yürütülen proje sohbetindeki bağlam kaybolmasın diye eklendi. Kod dosyalarına dokunulmadı.

## Hedef
- **TÜBİTAK 2204-A rapor teslimi: 4 Ocak 2027, saat 17:30.**
- Ana teslim: `docs/08-proje-raporu-2204a.md` (PDF: `docs/build_08_rapor_pdf.py`).

## Temel sorun ve karar
- Rapor büyük ölçüde yapay zekâ ile yazıldı; öğrenci (9. sınıf) matematiği henüz kavramış değil.
- Karar: **rapor öğrencinin kendi sesiyle yeniden yazılacak.** Yapay zekâ yalnızca ders anlatır ve geri bildirim verir, rapor metnini yazmaz.
- İddialar daraltıldı: güvenlik iddiası "taşma olmaz" düzeyine indirildi; zor ispatlar (Lemma 1 ispatı, Önerme 2, T_k, Lemma 2, olasılık formülleri, Wilson, Karatsuba) eke taşınacak; Shor / Module-LWE / NTT yalnızca kaynakla anılacak; Hoeffding ileri çalışmada.
- Dürüstlük noktaları: katkı "sınırı ilk bulduk" değil (Albrecht ve ark. 2019); merkezlemenin kazancı yalnızca 1 bit (23 → 22); Kronecker uçtan uca ML-KEM'i hızlandırmıyor; H4 bir saldırı değil.
- Ayrıntılar ve iddia tablosu: [ogrenme-rehberi.md](ogrenme-rehberi.md).

## Takvim
- Eski plan (11 Ara): 11–17 Ara anlama, 18–24 yeniden yazım (taslak 22 Ara danışmana), 25–31 savunma, 1–4 Oca son.
- **Güncel öneri (henüz onaylanmadı):** 15–20 Ara öğrenme rehberi, 21–27 Ara yeniden yazım, **28 Ara taslak danışmana**, 29–31 Ara savunma provası, 1–4 Oca son düzeltmeler ve teslim.
- 15 Aralık itibarıyla öğrenmeye henüz başlanmadı: 15 Aralık = rehberin 1. günü.
- Günde yaklaşık 1,5 saat (en az 30 dakika). Danışman öğretmen var.

## Açık kararlar (öğrencide)
- GUI/TUI'deki **"KUANTUM KORUMALI"** yazısı raporun Sınırlılık 7'si ve E8 MITM bulgusuyla çelişiyor. Değiştirip değiştirmemek öğrencinin kararı; kod değiştirilmedi.
- İddia tablosunun son sütununu ("Ben anlatabilir miyim?") öğrenci kendisi dolduracak.

## Yapay zekâ beyanı
- Raporun "Yapay zekâ kullanımı" bölümü **dürüst** olmalı: kullanılan tüm araçlar (Claude, Devin ve diğerleri) ve neyin AI ile, neyin öğrenci tarafından yapıldığı yazılmalı. Jüride söylenenle raporda yazan aynı olmalı.

## Kodu yeniden yazma düşüncesi
- Öğrenci tüm kodu başka bir yapay zekâ ile yeniden yazmayı düşünüyor.
- Öneri: **mevcut kodu silme**, eski kodu bir dalda (ve main'de) tut; yeni kod ayrı dalda yazılsın, testler (1883 test) ve deney sonuçlarıyla karşılaştırılsın. Rapordaki tüm sayılar mevcut koda dayanıyor.

## Deponun durumu (14 Ara)
- PR #5 main'e birleşti: güncel çalışma planı (`docs/01-calisma-plani.md`), E7 ESP32 donanım MPI deneyi (`experiments/08-esp32-mpi-kronecker/`), E8 derin güvenlik analizi (`experiments/08-derin-guvenlik/`), rapor güncellemesi.
- Raporda ne değiştiği ve neden: [rapor-ne-degisti-ve-neden.md](rapor-ne-degisti-ve-neden.md).
- Proje belleğinin ham kopyası: [bellek/](bellek/).
