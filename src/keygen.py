import os
from getpass import getpass

from Crypto.PublicKey import RSA


def generate_keys():
    # Parola koda yazılmaz, her seferinde kullanıcıdan istenir
    passphrase = getpass("Özel anahtar için bir parola belirleyin: ")
    if not passphrase or passphrase != getpass("Parolayı tekrar girin: "):
        raise SystemExit("Parola boş olamaz ve iki giriş eşleşmelidir.")

    os.makedirs("../keys", exist_ok=True)

    # 2048 bit RSA anahtar çifti oluştur
    key = RSA.generate(2048)

    # Özel anahtar PAROLA ile şifreli (PKCS#8)
    private_key = key.export_key(
        passphrase=passphrase,
        pkcs=8,
        protection="scryptAndAES128-CBC"
    )
    with open("../keys/private_key.pem", "wb") as f:
        f.write(private_key)

    # Açık anahtar
    public_key = key.publickey().export_key()
    with open("../keys/public_key.pem", "wb") as f:
        f.write(public_key)

    print("Anahtarlar oluşturuldu ve 'keys' klasörüne kaydedildi. (private_key parola korumalı)")

if __name__ == "__main__":
    generate_keys()
