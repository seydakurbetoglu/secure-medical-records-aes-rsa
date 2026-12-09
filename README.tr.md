[🇬🇧 English version](README.md)

# Güvenli Tıbbi Kayıtlar: AES-256 + RSA-2048 + Dijital İmza

Hasta kayıtlarını **hibrit şifreleme** ile koruyan ve bütünlüğünü **dijital imza** ile doğrulayan küçük bir komut satırı uygulaması. Kriptoloji ve Bilgi Güvenliği dersi (Bitlis Eren Üniversitesi) projesi olarak Python ve PyCryptodome ile yazıldı.

> Eğitim amaçlı bir demodur; üretim ya da tıbbi kullanıma uygun bir sistem değildir. Aşağıdaki sınırlılıklara bakın.

## Nasıl çalışır

**Şifreleme ve imzalama**

1. Hasta verisi (ad, kimlik numarası, tanı) JSON'a çevrilir.
2. Her kayıt için rastgele 256 bitlik bir AES anahtarı ve 16 baytlık bir IV üretilir.
3. JSON, **AES-256-CBC** ile şifrelenir (PKCS#7 dolgu).
4. AES anahtarı, **RSA-2048 açık anahtarı** ile şifrelenir (OAEP).
5. Düz verinin SHA-256 özeti, RSA özel anahtarı ile imzalanır (**RSA-PSS**).
6. Hepsi base64 olarak tek bir JSON dosyasında saklanır:

```json
{
  "encrypted_key": "<RSA ile şifrelenmiş AES anahtarı, base64>",
  "iv": "<16 baytlık IV, base64>",
  "ciphertext": "<AES-256-CBC şifreli metin, base64>",
  "signature": "<düz veri özetinin RSA-PSS imzası, base64>"
}
```

**Çözme ve doğrulama**

1. Özel anahtar parolası istenir.
2. AES anahtarı RSA özel anahtarıyla, ardından kayıt AES ile çözülür.
3. İmza, RSA açık anahtarıyla doğrulanır. İmza geçersizse kayıt gösterilmez ve kaydedilmez.

**Anahtar koruması**: RSA özel anahtarı PKCS#8 olarak saklanır ve parola ile şifrelenir (scrypt tabanlı anahtar türetme, `scryptAndAES128-CBC`).

## Proje yapısı

```
src/
  keygen.py        RSA-2048 anahtar çiftini üretir (parola sorar)
  crypto_utils.py  AES / RSA şifreleme, imzalama, doğrulama
  main.py          menü: 1) kaydı şifrele ve imzala  2) kaydı çöz ve doğrula
requirements.txt
```

`keys/` ve `data/` klasörleri betikler çalıştırılınca oluşturulur. **Bu depoda anahtar ya da hasta verisi yoktur.**

## Kurulum

```bash
pip install -r requirements.txt
cd src
python keygen.py     # bir parola belirlemenizi ister, ../keys/ altına yazar
python main.py
```

Dosya yolları göreceli olduğu için (`../keys`, `../data`) betikleri `src/` klasörünün içinden çalıştırın. Oluşan `keys/` klasörünü asla depoya eklemeyin (`.gitignore` içinde).

## Sınırlılıklar

- **Düz veri imzalanıyor ve imza şifreli metnin yanında duruyor.** Açık anahtara sahip herkes tahmin ettiği bir düz metni imzaya karşı deneyebilir; bu, kısa isim ya da tanı gibi tahmin edilebilir veride bilgi sızdırır. Şifrele-sonra-imzala ya da AES-GCM gibi doğrulamalı bir mod daha iyi olurdu.
- **AES-CBC kendi başına doğrulama sağlamaz.** Bütünlük yalnızca imzaya dayanıyor. Dolgu doğrulanmadan kaldırılıyor; bu yüzden değiştirilmiş bir şifreli metin, temiz bir "geçersiz imza" mesajı yerine hata verebilir.
- **Şifreleme için bile özel anahtar gerekiyor**, çünkü imzalama aynı adımda yapılıyor. Tasarım tek bir tarafı (doktoru) varsayıyor.
- Demo, sonucu göstermek için düz metin kopyaları yazıyor (`data/patient_plain.json`, `data/decrypted_patient.json`). Gerçek bir sistemde bunlar saklanmamalı.
- Kullanıcı kimlik doğrulaması, rol tabanlı erişim, denetim kaydı ve zaman damgası yok.

## Yapay zeka kullanımı

Bu dokümantasyonun yazımında yapay zeka asistanlarından yararlanılmıştır.
