import json
from base64 import b64encode, b64decode
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Hash import SHA256
from Crypto.Signature import pss

# 1) Anahtarları yükleme
def load_keys():
    passphrase = input("🔑 Özel anahtar parolasını girin: ")

    with open("../keys/private_key.pem", "rb") as f:
        private_key = RSA.import_key(f.read(), passphrase=passphrase)

    with open("../keys/public_key.pem", "rb") as f:
        public_key = RSA.import_key(f.read())

    return private_key, public_key

# 2) Veriyi AES ile şifreleme + AES anahtarını RSA ile şifreleme
def encrypt_and_sign(patient_data: dict):
    private_key, public_key = load_keys()

    # Hasta verisini JSON stringe çevir
    plaintext = json.dumps(patient_data).encode("utf-8")

    # Rastgele AES anahtarı ve IV üret
    aes_key = get_random_bytes(32)  # 256 bit
    iv = get_random_bytes(16)

    # AES-CBC ile şifrele (PKCS7 padding)
    cipher_aes = AES.new(aes_key, AES.MODE_CBC, iv)
    # padding:
    pad_len = 16 - (len(plaintext) % 16)
    padded = plaintext + bytes([pad_len]) * pad_len
    ciphertext = cipher_aes.encrypt(padded)

    # AES anahtarını RSA açık anahtarla şifrele
    cipher_rsa = PKCS1_OAEP.new(public_key)
    encrypted_key = cipher_rsa.encrypt(aes_key)

    # Dijital imza (plaintext üzerinden)
    h = SHA256.new(plaintext)
    signer = pss.new(private_key)
    signature = signer.sign(h)

    # Hepsini base64 ile text hale getir
    result = {
        "encrypted_key": b64encode(encrypted_key).decode("utf-8"),
        "iv": b64encode(iv).decode("utf-8"),
        "ciphertext": b64encode(ciphertext).decode("utf-8"),
        "signature": b64encode(signature).decode("utf-8"),
    }

    return result

# 3) Çözme ve imza doğrulama
def decrypt_and_verify(data: dict):
    private_key, public_key = load_keys()

    encrypted_key = b64decode(data["encrypted_key"])
    iv = b64decode(data["iv"])
    ciphertext = b64decode(data["ciphertext"])
    signature = b64decode(data["signature"])

    # AES anahtarını RSA özel anahtarla çöz
    cipher_rsa = PKCS1_OAEP.new(private_key)
    aes_key = cipher_rsa.decrypt(encrypted_key)

    # AES ile çöz
    cipher_aes = AES.new(aes_key, AES.MODE_CBC, iv)
    padded = cipher_aes.decrypt(ciphertext)
    pad_len = padded[-1]
    plaintext = padded[:-pad_len]

    # İmza doğrulama
    h = SHA256.new(plaintext)
    verifier = pss.new(public_key)
    try:
        verifier.verify(h, signature)
        print("✅ İmza geçerli. Veri değiştirilmemiş ve doğru kişiden geliyor.")
        verified = True
    except (ValueError, TypeError):
        print("❌ İmza GEÇERSİZ! Veri değiştirilmiş olabilir.")
        verified = False

    patient_data = json.loads(plaintext.decode("utf-8"))
    return patient_data, verified
