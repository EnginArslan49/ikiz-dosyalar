# İkiz Dosyalar - Kullanım Kılavuzu

[Proje sayfasını aç](https://github.com/EnginArslan49/ikiz-dosyalar)

## 1. Uygulamayı açma
- **EXE ile:** [İndirme sayfasını açın](https://github.com/EnginArslan49/ikiz-dosyalar/releases/tag/ikiz-dosyalar), `IkizDosyalar.exe` dosyasını indirip çift tıklayın. Kurulum gerekmez.
- **Kaynak koddan:** Python 3.10+ kurun, `pip install -r requirements.txt` ve ardından `python main.py`.

Uygulama ilk açılışta Türkçe ve koyu temadadır. **Ayarlar** bölümünden dili (Türkçe, English, Français, Español) ve temayı (Koyu, Açık) değiştirebilirsiniz; seçiminiz hatırlanır.

## 2. Klasör karşılaştırma
1. Ana sayfada **Karşılaştırmaya Başla** düğmesine basın.
2. Üstteki listede **Klasör karşılaştırma** seçili olsun.
3. Kaynak ve hedef alanlarına klasör seçin. Boş alana tıklayabilir, **Gözat** kullanabilir veya sürükleyip bırakabilirsiniz.
4. **Alt klasörleri dahil et** kutusu açıksa bütün alt klasörler taranır.
5. Karşılaştırma türünü seçip **Karşılaştır** düğmesine (veya `Ctrl+Enter`) basın.

Aynı klasör veya iç içe iki klasör seçilemez.

## 3. Dosya karşılaştırma
1. Üstteki listeden **Dosya karşılaştırma** seçin.
2. Birinci ve ikinci dosyayı seçin. Adları farklı olabilir.
3. **Karşılaştır** düğmesine basın. Sonuç tek satırda gösterilir.

## 4. Karşılaştırma türleri
Ekrandaki **Bu türler ne demek?** düğmesi açıklamaları gösterir.

| Tür | Nasıl çalışır? | Ne zaman? |
|---|---|---|
| İçerik doğrulamalı (SHA-256) | Dosyaların içeriğini baştan sona okur | Kesin sonuç gerektiğinde |
| Hızlı (içerik doğrulanmadı) | Yalnızca boyut ve değiştirilme tarihine bakar | Kaba bir ön kontrol için |

## 5. İlerleme, duraklatma ve iptal
Karşılaştırma sırasında yüzde, işlenen/toplam sayısı ve geçen süre görünür. Tarama aşamasında toplam henüz bilinmediği için yalnızca bulunan dosya sayısı yazar.

- **Duraklat / Devam Et:** İşlemi bekletir ve kaldığı yerden sürdürür. Duraklama süresi sayaca eklenmez.
- **İptal:** İşlemi sonlandırır.

## 6. Sonuçları okuma
| Durum | Anlamı |
|---|---|
| AYNI | Seçilen türe göre eşleşiyor |
| FARKLI | İçerik veya tarih farklı |
| ⚠ DİKKAT: BOYUT FARKLI | İki tarafta da var ama boyutu tutmuyor |
| HEDEFTE YOK | Yalnızca kaynakta |
| KAYNAKTA YOK | Yalnızca hedefte |
| HATA | Okunamadı; açıklama sütununa bakın |
| ATLANDI | Güvenlik veya erişim nedeniyle karşılaştırılmadı |

Üstteki turuncu uyarıya tıklayınca yalnızca boyutu tutmayan dosyalar listelenir. Arama kutusu ve durum filtresiyle listeyi daraltabilirsiniz. Sütun başlığı sıralar; satıra çift tıklamak dosyanın konumunu açar.

## 7. Rapor kaydetme
**Raporu Kaydet** düğmesiyle tüm sonuçları veya yalnızca farklılıkları UTF-8 TXT olarak kaydedin. Var olan bir dosyanın üzerine yazılmaz ve rapor karşılaştırılan klasörlerin içine kaydedilemez.

## 8. Dosyalarınızın güvenliği
Uygulama karşılaştırdığınız dosyaları yalnızca okur. Değiştirmez, silmez, taşımaz, kopyalamaz. Kendi ayar ve günlük dosyalarını `%APPDATA%\IkizDosyalar` klasörüne yazar. Günlükte dosya adı veya içeriği tutulmaz.

## 9. Sık karşılaşılan durumlar
- **Erişilemedi:** İzniniz yok ya da dosya başka programda kilitli.
- **Bağlantı takip edilmedi:** Sembolik bağlantı ve junction'lar izlenmez.
- **Okuma sırasında değişti:** Dosyayı kullanan programı kapatıp yeniden karşılaştırın.
- **Büyük klasör yavaş:** Hızlı türü deneyin.

## 10. Destek
Bir sorunla karşılaşırsanız [buradan bildirebilirsiniz](https://github.com/EnginArslan49/ikiz-dosyalar/issues).
