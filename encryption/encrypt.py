import os
import json
import base64
import hashlib
from Crypto.Cipher import AES
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Random import get_random_bytes
from dotenv import load_dotenv

load_dotenv()

KEY_SIZE = 32
BLOCK_SIZE = 16

def generate_keypair():
    """Generate RSA keypair (simulates Kyber post-quantum keypair)"""
    print("Generating keypair...")
    key = RSA.generate(2048)
    private_key = key.export_key()
    public_key = key.publickey().export_key()

    os.makedirs("keys", exist_ok=True)
    with open("keys/private_key.pem", "wb") as f:
        f.write(private_key)
    with open("keys/public_key.pem", "wb") as f:
        f.write(public_key)

    print("Keypair saved to keys/")
    return private_key, public_key


def encrypt_file(file_path):
    """
    Encrypt a file using AES-256 + RSA key encapsulation
    Returns: encrypted file path + encryption metadata
    """
    print(f"Encrypting: {file_path}")

    # Step 1 - Read the file
    with open(file_path, "rb") as f:
        plaintext = f.read()

    # Step 2 - Generate random AES session key
    aes_key = get_random_bytes(KEY_SIZE)
    iv = get_random_bytes(BLOCK_SIZE)

    # Step 3 - Encrypt file with AES-256-CBC
    cipher_aes = AES.new(aes_key, AES.MODE_CBC, iv)
    padded = _pad(plaintext)
    ciphertext = cipher_aes.encrypt(padded)

    # Step 4 - Load public key and encrypt the AES key with RSA
    with open("keys/public_key.pem", "rb") as f:
        public_key = RSA.import_key(f.read())
    cipher_rsa = PKCS1_OAEP.new(public_key)
    encrypted_aes_key = cipher_rsa.encrypt(aes_key)

    # Step 5 - Build metadata
    metadata = {
        "original_file": os.path.basename(file_path),
        "iv": base64.b64encode(iv).decode("utf-8"),
        "encrypted_key": base64.b64encode(encrypted_aes_key).decode("utf-8"),
        "file_hash": hashlib.sha256(plaintext).hexdigest(),
        "encryption": "AES-256-CBC + RSA-OAEP (Kyber-ready)"
    }

    # Step 6 - Save encrypted file
    os.makedirs("encrypted_files", exist_ok=True)
    encrypted_path = f"encrypted_files/{os.path.basename(file_path)}.enc"
    with open(encrypted_path, "wb") as f:
        f.write(ciphertext)

    # Step 7 - Save metadata
    meta_path = f"encrypted_files/{os.path.basename(file_path)}.meta.json"
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"Encrypted file saved: {encrypted_path}")
    print(f"Metadata saved:       {meta_path}")
    print(f"Original file hash:   {metadata['file_hash']}")
    return encrypted_path, meta_path, metadata


def decrypt_file(encrypted_path, meta_path):
    """
    Decrypt a file using stored metadata and private key
    """
    print(f"Decrypting: {encrypted_path}")

    # Step 1 - Load metadata
    with open(meta_path, "r") as f:
        metadata = json.load(f)

    iv = base64.b64decode(metadata["iv"])
    encrypted_aes_key = base64.b64decode(metadata["encrypted_key"])

    # Step 2 - Load private key and decrypt AES key
    with open("keys/private_key.pem", "rb") as f:
        private_key = RSA.import_key(f.read())
    cipher_rsa = PKCS1_OAEP.new(private_key)
    aes_key = cipher_rsa.decrypt(encrypted_aes_key)

    # Step 3 - Decrypt the file
    with open(encrypted_path, "rb") as f:
        ciphertext = f.read()
    cipher_aes = AES.new(aes_key, AES.MODE_CBC, iv)
    padded_plaintext = cipher_aes.decrypt(ciphertext)
    plaintext = _unpad(padded_plaintext)

    # Step 4 - Verify integrity
    file_hash = hashlib.sha256(plaintext).hexdigest()
    if file_hash != metadata["file_hash"]:
        raise ValueError("File integrity check FAILED - file may be tampered!")
    print("Integrity check passed ✅")

    # Step 5 - Save decrypted file
    os.makedirs("decrypted_files", exist_ok=True)
    output_path = f"decrypted_files/{metadata['original_file']}"
    with open(output_path, "wb") as f:
        f.write(plaintext)

    print(f"Decrypted file saved: {output_path}")
    return output_path


def _pad(data):
    """PKCS7 padding"""
    pad_len = BLOCK_SIZE - (len(data) % BLOCK_SIZE)
    return data + bytes([pad_len] * pad_len)


def _unpad(data):
    """Remove PKCS7 padding"""
    pad_len = data[-1]
    return data[:-pad_len]


if __name__ == "__main__":
    # Generate keys
    generate_keypair()

    # Create a test file
    os.makedirs("test_files", exist_ok=True)
    with open("test_files/test_document.txt", "w") as f:
        f.write("This is a secret medical record for BlockSecure testing.")

    # Encrypt it
    enc_path, meta_path, meta = encrypt_file("test_files/test_document.txt")

    # Decrypt it
    dec_path = decrypt_file(enc_path, meta_path)

    # Verify
    with open(dec_path, "r") as f:
        content = f.read()
    print(f"\nDecrypted content: {content}")
    print("\nPhase 2 Complete! Encryption module working ✅")