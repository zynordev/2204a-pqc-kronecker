# Deney 05 · Raspberry Pi 5–dizüstü Wi-Fi ölçümü

9 Aralık 2026’da 16.384 baytlık test dosyası Raspberry Pi 5’ten (ARM64, Python 3.13.5) HP Victus dizüstüne (Intel Core i7-14700HX, Linux, Python 3.14.10) aynı Wi-Fi ağı üzerinden gönderildi. HTTP, TLS 1.3 ve PQC-Drop için üçer yeni TCP bağlantısı açıldı. Ölçümdeki PQC-Drop kaynakları iki uçta da `a274d18` sürümüyle eşleşti.

- HTTP ve TLS 1.3 ile aynı dosya HTTP/1.1 POST isteğinin gövdesinde gönderildi. TLS istemcisi deney sertifikasını doğruladı. ServerHello kayıtlarında her oturum için TLS 1.3, X25519MLKEM768 ve TLS_AES_256_GCM_SHA384 görüldü.
- PQC-Drop’un komut satırı gönderici ve alıcısı kullanıldı. Ayarlar ML-KEM-768, `isaretli24-bayt-negmod` ve AES-256-GCM idi.
- Dizüstünün `wlan0` arayüzünde `tcpdump` 4.99.7 ile yalnızca iki uç ve deney portu kaydedildi. Alınan dosyanın SHA-256 özeti Pi’deki kaynakla karşılaştırıldı. TShark 5.0.0 ile TCP veri yükü iki yönde yeniden birleştirildi ve bu baytlarda `TUBITAK-2204-A-E5-2026-TEST-METNI` dizisi arandı. Dokuz kayıtta çekirdek paket kaybı bildirmedi.

| Ölçüt | HTTP | TLS 1.3 | PQC-Drop |
|---|---:|---:|---:|
| SHA-256 özeti eşleşen aktarım | 3/3 | 3/3 | 3/3 |
| Test dizisinin görüldüğü akış | 3/3 | 0/3 | 0/3 |
| Yeniden birleştirilmiş TCP veri yükü (ortanca, bayt) | 16.599 | 21.190 | 18.854 |

[Ölçüm CSV’si](wifi-olcumleri.csv) her aktarım için TCP veri yükünü, kayıt boyutlarını ve PCAP SHA-256 özetini içerir. TCP veri yükü iki yöndeki el sıkışma ve uygulama baytlarını kapsar. `captured_frame_bytes`, paket yakalama aracının bildirdiği çerçeve uzunluklarının toplamıdır ve yeniden iletim varsa bunları da içerir. Sonuçlar bu dosya, ağ ve protokol ayarları için geçerlidir.
