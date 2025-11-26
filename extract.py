import argparse
import sys
import os
from modules.lsb_embedder import LSBSteganography

def main():
    # --- 4.3 Build CLI for Extraction ---
    parser = argparse.ArgumentParser(description="Feature 4: LSB Image Extractor")
    
    parser.add_argument(
        "--image", 
        required=True, 
        help="Path to the stego-image (PNG)"
    )
    parser.add_argument(
        "--out", 
        required=True, 
        help="Path to save the extracted binary data"
    )

    args = parser.parse_args()

    if not os.path.exists(args.image):
        print(f"Error: Input image not found at {args.image}")
        sys.exit(1)

    try:
        print(f"[*] Loading stego-image: {args.image}")
        extractor = LSBSteganography(input_image_path=args.image)

        # --- 4.1 & 4.2 Execute Extraction ---
        print("[*] Extracting data (reading header first)...")
        extracted_data = extractor.extract_bytes()
        
        print(f"[*] Found {len(extracted_data)} bytes of hidden data.")
        
        # Write result
        with open(args.out, "wb") as f:
            f.write(extracted_data)
            
        print(f"[+] Success! Data saved to {args.out}")


    except Exception as e:
        print(f"[-] Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()