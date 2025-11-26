from PIL import Image
import struct

class LSBSteganography:
    # 4 bytes (32 bits) reserved for storing the payload size
    HEADER_SIZE = 4 

    def __init__(self, input_image_path: str = None, image_object: Image.Image = None):
        if input_image_path:
            self.image = Image.open(input_image_path).convert("RGB")
        elif image_object:
            self.image = image_object.convert("RGB")
        else:
            raise ValueError("Must provide image path or image object")
            
        self.pixels = self.image.load()
        self.width, self.height = self.image.size

    def get_max_capacity(self) -> int:
        """Returns max capacity in bytes, excluding the header space."""
        total_slots = (self.width * self.height * 3) // 8
        return total_slots - self.HEADER_SIZE

    def _bytes_to_bits(self, data: bytes) -> list:
        """Helper: Converts bytes to a list of bits."""
        bits = []
        for byte in data:
            for i in range(8):
                bits.append((byte >> (7 - i)) & 1)
        return bits

    def _bits_to_bytes(self, bits: list) -> bytes:
        """Helper: Converts list of bits back to bytes."""
        byte_array = bytearray()
        for i in range(0, len(bits), 8):
            byte_chunk = bits[i:i+8]
            val = 0
            for bit in byte_chunk:
                val = (val << 1) | bit
            byte_array.append(val)
        return bytes(byte_array)

    def hide_bytes(self, data: bytes, output_image_path: str):
        """
        Embeds a 32-bit length header followed by the actual data.
        """
        # 1. Check Capacity
        if len(data) > self.get_max_capacity():
            raise ValueError(f"Payload too large. Max: {self.get_max_capacity()} bytes.")

        # 2. Prepare Payload: [Length Header (4 bytes)] + [Data]
        # pack('>I') means Big-Endian Unsigned Int (standard for network/storage)
        length_header = struct.pack('>I', len(data))
        full_payload = length_header + data
        
        payload_bits = self._bytes_to_bits(full_payload)
        total_bits_to_embed = len(payload_bits)
        bit_index = 0

        # 3. Embed bits
        for y in range(self.height):
            for x in range(self.width):
                if bit_index >= total_bits_to_embed:
                    break

                r, g, b = self.pixels[x, y]

                # Modifying channels sequentially
                channels = [r, g, b]
                new_channels = []
                
                for val in channels:
                    if bit_index < total_bits_to_embed:
                        # Clear LSB and OR with new bit
                        val = (val & 0xFE) | payload_bits[bit_index]
                        bit_index += 1
                    new_channels.append(val)
                
                self.pixels[x, y] = tuple(new_channels)

        self.image.save(output_image_path)
        return True

    def extract_bytes(self) -> bytes:
        """
        Extracts LSBs. Reads header first to determine length, then reads data.
        """
        bits = []
        
        # We need to read at least the header (32 bits)
        # Then we determine how many more bits to read.
        header_bits_count = self.HEADER_SIZE * 8
        target_bits_count = header_bits_count # Initially, just read header
        
        payload_length = None
        state = "READING_HEADER" # States: READING_HEADER, READING_PAYLOAD, DONE

        for y in range(self.height):
            if state == "DONE": break
            
            for x in range(self.width):
                if state == "DONE": break
                
                r, g, b = self.pixels[x, y]
                for val in [r, g, b]:
                    # Extract LSB
                    bits.append(val & 1)

                    # Check if we finished the Header
                    if state == "READING_HEADER" and len(bits) == header_bits_count:
                        # Convert first 32 bits to int to get length
                        header_bytes = self._bits_to_bytes(bits)
                        payload_length = struct.unpack('>I', header_bytes)[0]
                        
                        # Calculate total bits needed (Header + Payload)
                        target_bits_count = header_bits_count + (payload_length * 8)
                        state = "READING_PAYLOAD"

                    # Check if we finished the Payload
                    if state == "READING_PAYLOAD" and len(bits) >= target_bits_count:
                        state = "DONE"
                        break

        if state != "DONE" and payload_length is not None:
             # This happens if image ended before we read all expected data
             raise ValueError("Image appears corrupted or truncated (unexpected end of data).")

        # Convert bits to bytes
        all_bytes = self._bits_to_bytes(bits)
        
        # Return only the payload (slice off the header)
        return all_bytes[self.HEADER_SIZE:]