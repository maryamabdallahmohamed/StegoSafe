import argparse
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

class FileDecryptor:
    def __init__(self, key: bytes):
        self.key = key

    def decrypt(self, data: bytes) -> bytes:
        """
        Decrypt AES-256-CBC data. Expects IV + ciphertext as input.
        """
        # Extract IV (first 16 bytes) and Ciphertext
        iv = data[:16]
        ciphertext = data[16:]
        
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()

        # Remove manual PKCS7 padding
        padding_length = padded_plaintext[-1]
        return padded_plaintext[:-padding_length]


def main():
    parser = argparse.ArgumentParser(description="Decrypt a file encrypted with AES-256.")
    parser.add_argument("--in", dest="input_file", required=True, help="Path to encrypted file (or extracted bytes)")
    parser.add_argument("--out", dest="output_file", required=True, help="Path to save decrypted output")
    parser.add_argument("--key", dest="key_file", required=True, help="Path to AES key file used for encryption")
    args = parser.parse_args()

    # Load encrypted file
    with open(args.input_file, "rb") as f:
        encrypted_data = f.read()

    # Load AES key
    with open(args.key_file, "rb") as f:
        key = f.read()

    try:
        # Decrypt
        decryptor = FileDecryptor(key)
        decrypted_bytes = decryptor.decrypt(encrypted_data)

        # Save decrypted file
        with open(args.output_file, "wb") as f:
            f.write(decrypted_bytes)
        print(f"✅ Decrypted file saved as: {args.output_file}")
        
    except Exception as e:
        print(f"❌ Decryption failed: {e}")


if __name__ == "__main__":
    main()