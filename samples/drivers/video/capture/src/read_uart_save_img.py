import serial
import base64
from PIL import Image
import io
import struct

PORT = '/dev/ttyUSB0'  # or COMx on Windows
BAUD = 115200
WIDTH = 320
HEIGHT = 240

def rgb565_to_rgb888(buf):
    pixels = []
    for i in range(0, len(buf), 2):
        pixel = struct.unpack_from('<H', buf, i)[0]
        r = ((pixel >> 11) & 0x1F) << 3
        g = ((pixel >> 5) & 0x3F) << 2
        b = (pixel & 0x1F) << 3
        pixels.append((r, g, b))
    return pixels

def main():
    ser = serial.Serial(PORT, BAUD, timeout=1)
    collecting = False
    b64_data = ""

    while True:
        line = ser.readline().decode(errors='ignore').strip()
        if line.startswith("BEGIN_FRAME"):
            b64_data = ""
            collecting = True
            print("Receiving frame...")
        elif line == "END_FRAME":
            collecting = False
            print("Decoding frame...")

            raw_bytes = base64.b64decode(b64_data)

            rgb_pixels = rgb565_to_rgb888(raw_bytes)

            img = Image.new("RGB", (WIDTH, HEIGHT))
            img.putdata(rgb_pixels)
            img.save("frame.png")
            print("Saved frame.png")
        elif collecting:
            b64_data += line

if __name__ == "__main__":
    main()
