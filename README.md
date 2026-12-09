[🇹🇷 Türkçe için tıklayın](README.tr.md)

# Secure Medical Records: AES-256 + RSA-2048 + Digital Signature

A small command-line application that protects patient records with **hybrid encryption** and checks their integrity with a **digital signature**. Written in Python with PyCryptodome as a course project for Cryptology and Information Security (Bitlis Eren University).

> Educational demo, not a production or medical-grade system. See the limitations below.

## How it works

**Encrypt and sign**

1. The patient data (name, ID number, diagnosis) is converted to JSON.
2. A random 256-bit AES key and a 16-byte IV are generated for every record.
3. The JSON is encrypted with **AES-256-CBC** (PKCS#7 padding).
4. The AES key is encrypted with the **RSA-2048 public key** (OAEP).
5. The SHA-256 hash of the plaintext is signed with the RSA private key (**RSA-PSS**).
6. Everything is stored as base64 in one JSON file:

```json
{
  "encrypted_key": "<AES key encrypted with RSA, base64>",
  "iv": "<16-byte IV, base64>",
  "ciphertext": "<AES-256-CBC ciphertext, base64>",
  "signature": "<RSA-PSS signature of the plaintext hash, base64>"
}
```

**Decrypt and verify**

1. The private key passphrase is requested.
2. The AES key is decrypted with the RSA private key, then the record is decrypted with AES.
3. The signature is verified with the RSA public key. If it is invalid, the record is not shown or saved.

**Key protection**: the RSA private key is stored as PKCS#8 and encrypted with a passphrase (scrypt-based key derivation, `scryptAndAES128-CBC`).

## Project structure

```
src/
  keygen.py        creates the RSA-2048 key pair (asks for a passphrase)
  crypto_utils.py  AES / RSA encryption, signing, verification
  main.py          menu: 1) encrypt and sign a record  2) decrypt and verify
requirements.txt
```

`keys/` and `data/` are created when you run the scripts. **No keys or patient data are included in this repository.**

## Getting started

```bash
pip install -r requirements.txt
cd src
python keygen.py     # asks you to choose a passphrase, writes ../keys/
python main.py
```

Run the scripts from inside `src/`, because the file paths are relative (`../keys`, `../data`). Never commit the generated `keys/` folder (it is in `.gitignore`).

## Limitations

- **Plaintext is signed and the signature is stored next to the ciphertext.** Anyone with the public key can test a guessed plaintext against the signature, which leaks information for low-entropy data such as short names or diagnoses. Encrypt-then-sign, or an authenticated mode such as AES-GCM, would be better.
- **AES-CBC has no built-in authentication.** Integrity relies on the signature only. The padding is removed without being validated, so a tampered ciphertext can raise an error instead of a clean "invalid signature" message.
- **The private key is needed even for encryption**, because signing happens in the same step. The design assumes a single party (the doctor).
- The demo writes plaintext copies (`data/patient_plain.json`, `data/decrypted_patient.json`) to show the result. A real system should not store them.
- There is no user authentication, role-based access, audit log or timestamping.

## AI usage

AI assistants were used to help write this documentation.
