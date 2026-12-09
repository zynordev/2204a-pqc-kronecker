# Deney 05 · Yerel döngüde HTTP ve PQC-Drop akışı

[Pi 5–dizüstü Wi-Fi ölçümü](wifi-sonuc.md) ayrı bir deney kaydındadır.

Aynı 16.384 baytlık içerik, tek bilgisayarın yerel döngü arayüzünde TCP soketleriyle aktarıldı. Sayım, deney betiğinin kaydettiği uygulama baytlarını kapsar. PQC-Drop deney akışında ML-KEM-768 ve AES-GCM kullanıldı. Sunucunun iki baytlık `OK` yanıtı kayda alınmadığı için sayıma dahil edilmedi.

| Ölçüt | Şifresiz HTTP | PQC-Drop deney akışı |
|---|---:|---:|
| Uygulama düzeyinde kaydedilen bayt | 16.493 | 18.684 |
| Shannon entropisi (bit/bayt, en çok 8) | 4,130 | 7,992 |
| Aranan metin | bulundu | bulunamadı |
| Açık anahtar | 0 bayt | 1184 bayt |

[Ölçüm tablosundaki](veri.csv) değerler, kaydedilen iki akıştan hesaplanmıştır. Entropi, bayt dağılımını özetler ve tek başına güvenlik kanıtı değildir.

[HTTP](http_yeniden_olusturulmus.pcap) ve [PQC-Drop](pqcdrop_yeniden_olusturulmus.pcap) PCAP dosyaları, uygulamanın kaydettiği baytları gösterir. Ethernet, IP ve TCP başlıkları betik tarafından eklenmiştir. Bağımsız bir paket yakalama yapılmamıştır.

Önceki TLS satırındaki baytlar, TLS soketinden kaydedilmek yerine rastgele bir anahtarla ayrıca üretilmiştir. Satır ve ilgili dosya ölçüm kayıtlarından çıkarılmıştır.

Ölçümü tekrarlamak ve yeni veriden grafik üretmek için depo kökünden çalıştırın.

```bash
python experiments/05-ag-analizi/calistir.py --cikis /tmp/e5-yeni-olcum
python experiments/05-ag-analizi/grafik.py --cikis /tmp/e5-yeni-olcum
```

Şifreli baytlar ve entropi yeni anahtar üretimine bağlı olarak değişebilir.
