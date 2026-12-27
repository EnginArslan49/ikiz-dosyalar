<p align="center"><img src="assets/images/banner.svg" alt="İkiz Dosyalar" width="800"></p>

<p align="center">
  <a href="https://github.com/EnginArslan49?tab=repositories"><img src="assets/images/github.svg" alt="GitHub" title="GitHub" width="32" height="32"></a>&nbsp;&nbsp;
  <a href="mailto:arslanengin3175@gmail.com"><img src="assets/images/email.svg" alt="E-posta" title="E-posta" width="32" height="32"></a>&nbsp;&nbsp;
  <a href="https://www.instagram.com/49engn04"><img src="assets/images/instagram.svg" alt="Instagram" title="Instagram" width="32" height="32"></a>&nbsp;&nbsp;
  <a href="https://www.youtube.com/@ramkafe"><img src="assets/images/youtube.svg" alt="YouTube" title="YouTube" width="32" height="32"></a>&nbsp;&nbsp;
  <a href="https://www.linkedin.com/in/engin-arslan-49e04/"><img src="assets/images/linkedin.svg" alt="LinkedIn" title="LinkedIn" width="32" height="32"></a>&nbsp;&nbsp;
</p>

<p align="center"><a href="#türkçe">Türkçe</a> · <a href="#english">English</a></p>

## Türkçe

İkiz Dosyalar, iki klasörü veya iki dosyayı karşılaştıran çevrimdışı bir masaüstü uygulamasıdır. **Karşılaştırılan dosyalar yalnızca okunur; hiçbiri değiştirilmez.**

### Özellikler
- Klasör karşılaştırma ve tekil dosya karşılaştırma
- İçerik doğrulamalı (SHA-256) veya hızlı karşılaştırma
- Yüzdeli ilerleme, duraklatma, devam etme ve iptal
- Boyutu tutmayan dosyalar için ⚠ uyarısı
- Arama, filtre ve ağaç görünümlü TXT raporu
- Türkçe, İngilizce, Fransızca, İspanyolca; koyu ve açık tema

Ayrıntılı anlatım: [KULLANIM.md](KULLANIM.md)

### Ekran görüntüleri
![Ana sayfa](assets/images/welcome.png)
![Seçim ekranı](assets/images/compare.png)
![Sonuçlar](assets/images/results.png)

### Edinme ve çalıştırma
**[⬇ Windows için İkiz Dosyalar'ı indirin](https://github.com/EnginArslan49/ikiz-dosyalar/releases/tag/ikiz-dosyalar)**

Açılan sayfada **Assets** bölümünden `IkizDosyalar.exe` dosyasını indirip çift tıklayın. Kurulum gerekmez.

Kaynak koddan çalıştırmak için [proje sayfasını açın](https://github.com/EnginArslan49/ikiz-dosyalar), **Code → Download ZIP** ile indirip çıkarın. Ardından klasörde şu komutları çalıştırın (Python 3.10+):

```bash
pip install -r requirements.txt
python main.py
```

### Windows EXE oluşturma
```powershell
pip install pyinstaller
pyinstaller --onefile --windowed --name IkizDosyalar --icon assets/icons/logo.ico --add-data "assets;assets" main.py
```

Bu işlem `build`, `dist` klasörlerini ve bir `.spec` dosyasını oluşturur. EXE `dist` içindedir; diğerlerini silebilirsiniz.

## Proje yapısı
```text
ikiz-dosyalar/
├── main.py                      Uygulamayı başlatır
├── application.py               Qt uygulamasını kurar, pencereyi ortalar
├── config.py                    Sabitler, bağlantılar, kaynak yolları
├── requirements.txt             Gerekli Python paketi
├── README.md                    Proje tanıtımı
├── KULLANIM.md                  Ayrıntılı kullanım kılavuzu
├── LICENSE.md                   MIT lisansı
├── core/                        Karşılaştırma motoru
│   ├── __init__.py              Paket tanımı
│   ├── scanner.py               Klasörleri tarar
│   ├── file_hasher.py           SHA-256 özetini bloklar hâlinde hesaplar
│   ├── comparator.py            Klasör ve dosya karşılaştırır, yüzdeyi hesaplar
│   ├── tree_generator.py        Rapordaki dosya ağacını üretir
│   └── export_manager.py        TXT raporunu oluşturur (üzerine yazmaz)
├── models/                      Veri sınıfları
│   ├── __init__.py              Paket tanımı
│   ├── file_entry.py            Dosya ve tarama sonucu bilgileri
│   └── comparison_result.py     Sonuç durumları
├── services/                    Yardımcı hizmetler
│   ├── __init__.py              Paket tanımı
│   ├── settings_service.py      Tercihleri JSON olarak saklar
│   ├── language_service.py      Çevirileri yükler
│   ├── theme_service.py         Koyu ve açık temayı uygular
│   └── logging_service.py       Hata günlüğü tutar
├── ui/                          Arayüz
│   ├── __init__.py              Paket tanımı
│   ├── main_window.py           Ana pencere ve ilerleme paneli
│   ├── welcome_page.py          Ana sayfa, rehber ve SSS
│   ├── comparison_page.py       Klasör ve dosya seçimi
│   ├── result_page.py           Sonuç tablosu, arama, filtre
│   ├── settings_dialog.py       Ayarlar ve Hakkında pencereleri
│   └── components/              Ortak bileşenler
│       ├── __init__.py          Paket tanımı
│       ├── widgets.py           Etiket, düğme, kart
│       └── animated_logo.py     Hareketli logo
├── workers/
│   ├── __init__.py              Paket tanımı
│   └── task_worker.py           Arka plan işi, duraklatma ve iptal
└── assets/
    ├── icons/                   Uygulama logosu (SVG, ICO)
    ├── images/                  Başlık görseli, ekran görüntüleri, sosyal medya SVG'leri
    ├── styles/                  dark.qss ve light.qss
    └── translations/            tr, en, fr, es metinleri
```

## English

İkiz Dosyalar is an offline desktop app that compares two folders or two files. **Compared files are only read, never modified.** It offers SHA-256 or quick comparison, percentage progress with pause and cancel, size mismatch warnings, a TXT tree report, four languages and dark/light themes.

**[Download for Windows](https://github.com/EnginArslan49/ikiz-dosyalar/releases/tag/ikiz-dosyalar)**

**Run:** `pip install -r requirements.txt`, then `python main.py` (Python 3.10+).

## Lisans / License
Copyright 2026 Engin ARSLAN — [MIT License](LICENSE.md)

İkonlar / Icons: [Font Awesome Free](https://fontawesome.com/license/free) (CC BY 4.0)
