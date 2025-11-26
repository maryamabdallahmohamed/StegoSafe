import argparse
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os

class FileEncryptor:
    def __init__(self, key: bytes = None):
        """
        Initialize encryptor with a 32-byte key (AES-256). Generates a random key if None.
        """
        self.key = key or os.urandom(32)

    def encrypt(self, data: bytes) -> bytes:
        """
        Encrypt data using AES-256-CBC. Returns IV + ciphertext.
        """
        iv = os.urandom(16)
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()

        # Pad data to 16 bytes (PKCS7 style manual padding)
        padding_length = 16 - (len(data) % 16)
        data += bytes([padding_length]) * padding_length

        ciphertext = encryptor.update(data) + encryptor.finalize()
        return iv + ciphertext  # prepend IV for decryption

    def save_key(self, key_path: str):
        with open(key_path, "wb") as f:
            f.write(self.key)


def main():
    parser = argparse.ArgumentParser(description="Encrypt a file or text using AES-256.")
    parser.add_argument("--in", dest="input_file", required=True, help="Path to input file (plaintext)")
    parser.add_argument("--out", dest="output_file", required=True, help="Path to save encrypted output")
    parser.add_argument("--key", dest="key_file", default=None, help="Optional key file to save AES key")
    args = parser.parse_args()

    # Read input file
    with open(args.input_file, "rb") as f:
        plaintext = f.read()

    # Encrypt
    encryptor = FileEncryptor()
    encrypted_bytes = encryptor.encrypt(plaintext)

    # Save encrypted file
    with open(args.output_file, "wb") as f:
        f.write(encrypted_bytes)
    print(f"✅ Encrypted file saved as: {args.output_file}")

    # Save key if requested
    if args.key_file:
        encryptor.save_key(args.key_file)
        print(f"🔑 AES key saved as: {args.key_file}")


if __name__ == "__main__":
    main()