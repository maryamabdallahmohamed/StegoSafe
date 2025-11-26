import argparse
import sys
import os
from modules.lsb_embedder import LSBSteganography

def main():
    parser = argparse.ArgumentParser(description="Feature 3: LSB Image Embedder")
    
    parser.add_argument(
        "--image", 
        required=True, 
        help="Path to the source image (PNG recommended)"
    )
    parser.add_argument(
        "--data", 
        required=True, 
        help="Path to the binary data file to embed (e.g., encrypted.bin)"
    )
    parser.add_argument(
        "--out", 
        required=True, 
        help="Path to save the resulting stego-image"
    )

    args = parser.parse_args()

    # Basic File Validation
    if not os.path.exists(args.image):
        print(f"Error: Input image not found at {args.image}")
        sys.exit(1)
        
    if not os.path.exists(args.data):
        print(f"Error: Data file not found at {args.data}")
        sys.exit(1)

    try:
        print(f"[*] Loading data: {args.data}")
        with open(args.data, "rb") as f:
            binary_data = f.read()

        # --- Integration with Logic ---
        print(f"[*] Loading image: {args.image}")
        embedder = LSBSteganography(input_image_path=args.image)
        
        # --- 3.3 Ensure Image Capacity Check ---
        # The hide_bytes method in the module now performs this check internally
        # and raises a ValueError if it fails.
        
        # --- 3.2 Implement Binary-to-LSB Embedder ---
        print("[*] Embedding data...")
        embedder.hide_bytes(binary_data, args.out)
        
        print(f"[+] Success! Stego-image saved to {args.out}")

    except ValueError as ve:
        print(f"[-] Capacity Error: {ve}")
        sys.exit(1)
    except Exception as e:
        print(f"[-] An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()