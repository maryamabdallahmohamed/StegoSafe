from PIL import Image
import os

class LSBSteganography:
    def __init__(self, input_image_path: str = None, image_object: Image.Image = None):
        """
        Initialize with either a file path or a PIL Image object (for testing).
        """
        if input_image_path:
            # Open and force conversion to RGB to ensure 3 channels (R, G, B)
            # This prevents crashes if the input is RGBA (PNG with transparency)
            self.image = Image.open(input_image_path).convert("RGB")
        elif image_object:
            self.image = image_object.convert("RGB")
        else:
            raise ValueError("Must provide image path or image object")
            
        self.pixels = self.image.load()
        self.width, self.height = self.image.size

    @staticmethod
    def bytes_to_bits(data: bytes) -> list:
        bits = []
        for byte in data:
            for i in range(8):
                # Extract bits from MSB to LSB
                bits.append((byte >> (7 - i)) & 1)
        return bits

    def get_max_capacity(self) -> int:
        # Width * Height * 3 channels // 8 bits per byte
        return (self.width * self.height * 3) // 8

    def check_capacity(self, encrypted_bytes: bytes) -> bool:
        payload_size = len(encrypted_bytes)
        max_capacity = self.get_max_capacity()
        if payload_size > max_capacity:
            return False
        return True

    def hide_bytes(self, encrypted_bytes: bytes, output_image_path: str):
        """
        Embeds bytes into the image and saves the result to output_image_path.
        """
        if not self.check_capacity(encrypted_bytes):
            max_cap = self.get_max_capacity()
            raise ValueError(f"Payload too large! Need {len(encrypted_bytes)} bytes, but image only holds {max_cap}.")

        message_bits = self.bytes_to_bits(encrypted_bytes)
        total_bits = len(message_bits)
        bit_index = 0

        # Iterate over pixels
        for y in range(self.height):
            for x in range(self.width):
                if bit_index >= total_bits:
                    break

                r, g, b = self.pixels[x, y]

                # Embed in Red
                if bit_index < total_bits:
                    r = (r & 0xFE) | message_bits[bit_index]
                    bit_index += 1
                
                # Embed in Green
                if bit_index < total_bits:
                    g = (g & 0xFE) | message_bits[bit_index]
                    bit_index += 1
                
                # Embed in Blue
                if bit_index < total_bits:
                    b = (b & 0xFE) | message_bits[bit_index]
                    bit_index += 1

                self.pixels[x, y] = (r, g, b)

        self.image.save(output_image_path)
        return True