# src/main.py
import json
import os
from crypto_utils import encrypt_and_sign, decrypt_and_verify

def yeni_hasta_ve_sifrele():
    # Burada konsoldan veri alabiliriz (şimdilik basit)
    ad = input("Hasta adı: ")
    tc = input("TC no: ")
    tani = input("Tanı: ")

    patient = {
        "ad": ad,
        "tc": tc,
        "tani": tani
    }

    os.makedirs("../data", exist_ok=True)

    # Düz veriyi dosyaya kaydet (isteğe bağlı)
    with open("../data/patient_plain.json", "w", encoding="utf-8") as f:
        json.dump(patient, f, ensure_ascii=False, indent=2)

    encrypted_package = encrypt_and_sign(patient)

    with open("../data/encrypted_record.json", "w", encoding="utf-8") as f:
        json.dump(encrypted_package, f, ensure_ascii=False, indent=2)

    print("Hasta verisi şifrelendi, imzalandı ve 'data/encrypted_record.json' dosyasına kaydedildi.")

def kaydi_coz_ve_dogrula():
    with open("../data/encrypted_record.json", "r", encoding="utf-8") as f:
        encrypted_package = json.load(f)

    patient, verified = decrypt_and_verify(encrypted_package)

    if not verified:
        print("İmza doğrulanamadığı için veri kaydedilmedi ve gösterilmedi.")
        return

    with open("../data/decrypted_patient.json", "w", encoding="utf-8") as f:
        json.dump(patient, f, ensure_ascii=False, indent=2)

    print("Çözülen hasta verisi:")
    print(patient)

def menu():
    while True:
        print("\n--- Hastaların Tıbbi Verilerini Şifreleme ve Dijital İmza Uygulaması ---")
        print("1) Yeni hasta verisi gir, şifrele ve imzala")
        print("2) Kayıt çöz ve imza doğrula")
        print("0) Çıkış")

        secim = input("Seçiminiz: ")

        if secim == "1":
            yeni_hasta_ve_sifrele()
        elif secim == "2":
            kaydi_coz_ve_dogrula()
        elif secim == "0":
            break
        else:
            print("Geçersiz seçim, tekrar deneyin.")

if __name__ == "__main__":
    menu()
