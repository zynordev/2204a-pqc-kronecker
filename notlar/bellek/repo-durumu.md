---
name: repo-durumu
description: 2204a-pqc-kronecker deposunun ne olduğu ve 2026-12-11 itibarıyla durumu
---
# 2204a-pqc-kronecker durumu (2026-12-11 incelemesi)
- TÜBİTAK 2204-A lise yarışma projesi (Yazılım / Siber Güvenlik). Başvuru son tarihi 4 Ocak 2027, 17.30.
- İçerik: saf Python ML-KEM (FIPS 203) + merkezlenmiş Kronecker ikamesi, ℓ_min = bitlen(n·A·η)+1 ispatı,
  deneyler E0–E6 (Pi 5, x86, ESP32), PQC-Drop dosya aktarım uygulaması (v1.0.0 release, GUI/TUI).
- Ana teslim: docs/08-proje-raporu-2204a.md (+ build_08_rapor_pdf.py). Son PR'lar (#3, #4) rapor revizyonları, Devin dallarından.
- 2026-12-11: main'de ruff temiz, 1883 test geçti / 1 atlandı; açık PR ve issue yok.
- asama-1..4, stage-7-iot-benchmark, fix/ci-lint-ve-test dalları main ile ortak geçmiş paylaşmıyor (geçmiş yeniden yazılmış), bayat.
- ESP32 kurulumu: Arduino IDE (.ino), PlatformIO/ESP-IDF yok. Eski E6 kodu gerçek Kronecker değil.
- 2026-12-12: E7 opsiyonel deney (Kronecker + donanım MPI) yazıldı, dal claude/project-thread-7usmge (yerel commit);
  push 403 (Claude GitHub erişimi yok), dosyalar project-files/esp32-mpi-deneyi/ içinde. Kart sonucu bekleniyor.
- 2026-12-12: E8 derin güvenlik analizi (zamanlama, tam Decaps/H4, PQC-Drop MITM) yazıldı; dal
  claude/project-thread-p6q6yf (yerel commit, push yine 403). Dosyalar project-files/guvenlik-derin-e8/.
  Bulgular: paket(s) uzunluğu s'e bağlı (≤~5 bit/anahtar, Decaps'ta ölçülemedi, PQC-Drop anahtarı her
  bağlantıda yeniler); elle kurulmuş c'de örtük reddetme → oracle yok; MITM gerçek, taahhütlü SAS önerildi.
  GUI/TUI "KUANTUM KORUMALI" ifadesi sınırlılık 7 ile çelişiyor.
- 2026-12-12: Kullanıcı rapor düzeltme izni verdi. Rapor güncellendi (E8 yaması + rapor commit'i, dal
  claude/project-thread-y3vnrh, push 403). Dosyalar project-files/rapor-guncelleme/ (md, patch, ne-degisti-ve-neden.md).
  Güvenlik iddiası "taşma olmaz"a daraltıldı, yeni 4.5 (zamanlama+MITM), Tablo 14 Decaps, E5/E6 Ek A'ya, E7 yer tutucu A.3.
  gui.py/tui.py "KUANTUM KORUMALI" yazıları değiştirilmedi (karar öğrencide). Raporda ayrı iddia tablosu yok.
- PDF betiği font yolu /usr/share/fonts/TTF (Arch); Ubuntu'da truetype/dejavu, Oblique yok.
- docs/01-calisma-plani.md ve 06-acik-sorular.md güncel değil (son güncelleme Eki/Kas).
- 2026-12-13: 01-calisma-plani.md güncel planla yenilendi (eski plan arşiv bölümü), dal claude/project-thread-6kmlze
  yerel commit, push yine 403. Dosyalar project-files/calisma-plani/ (md + patch).
- 2026-12-14: GitHub erişimi kuruldu, push çalışıyor. Plan + E7 + E8 + rapor tek PR'da: #5 (dal claude/project-thread-8bsl5l,
  4 commit, ruff temiz, 1883 test geçti). CI yeşil, 14 Ara'da main'e birleştirildi. Eski yerel dallar artık gereksiz.
