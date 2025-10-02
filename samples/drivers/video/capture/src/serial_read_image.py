import re
import numpy as np
import cv2

# Configuration
INPUT_FILE = "serial_output.bin"
WIDTH = 320
HEIGHT = 240
PIXEL_FORMAT = 'RGBP'  # RGB565
FRAME_SIZE = WIDTH * HEIGHT * 2  # 2 bytes per pixel
MAX_FRAMES = 300

import re

def clean_uart_data(input_file):
    hex_pair_pattern = re.compile(r'([0-9A-Fa-f]{2})')
    clean_bytes = bytearray()

    with open(input_file, 'r', errors='ignore') as f:
        text = f.read()

        # Find boundaries
        start_marker = "STARTING PRINTING BUFFER after da sleep"
        end_marker = "FINISHED PRINTING BUFFER"
        start = text.find(start_marker)
        end = text.find(end_marker)

        if start == -1 or end == -1:
            print("Start or end marker not found.")
            return b""

        # Extract only the relevant buffer portion
        buffer_text = text[start + len(start_marker):end]
        print(f"Extracted text between markers ({len(buffer_text)} characters)")

        # Strip non-hex characters
        buffer_text = re.sub(r'[^0-9A-Fa-f]', '', buffer_text)

        # Truncate to even length if needed
        if len(buffer_text) % 2 != 0:
            buffer_text = buffer_text[:-1]

        print(f"Cleaned buffer hex string length: {len(buffer_text)}")

        for i in range(0, len(buffer_text), 2):
            byte = int(buffer_text[i:i+2], 16)
            clean_bytes.append(byte)

    print(clean_bytes[:1000])  # To see what’s going on at the beginning

    print(f"Extracted {len(clean_bytes)} bytes of video data.")
    return bytes(clean_bytes)[:307200] # Limit to 320*240*2 bytes



def search_for_string(input_file, search_str):
    with open(input_file, 'r', errors='ignore') as f:
        text = f.read()
        index = text.find(search_str)
        if index != -1:
            print(f"Found '{search_str}' at index {index}")
        else:
            print(f"'{search_str}' not found in the file.")

def rgb565_to_rgb888(frame_bytes):
    arr = np.frombuffer(frame_bytes, dtype=np.uint16).reshape((HEIGHT, WIDTH))

    r = ((arr >> 11) & 0x1F) << 3
    g = ((arr >> 5) & 0x3F) << 2
    b = (arr & 0x1F) << 3

    rgb = np.stack([r, g, b], axis=-1).astype(np.uint8)
    return rgb

def display_frames(raw_data):
    total_frames = len(raw_data) // FRAME_SIZE
    print(f"Total valid bytes: {len(raw_data)}")
    print(f"Displaying up to {min(total_frames, MAX_FRAMES)} frame(s)...")

    for i in range(min(total_frames, MAX_FRAMES)):
        start = i * FRAME_SIZE
        end = start + FRAME_SIZE
        frame_bytes = raw_data[start:end]

        if len(frame_bytes) != FRAME_SIZE:
            print(f"Skipping incomplete frame at index {i}")
            continue

        rgb_frame = rgb565_to_rgb888(frame_bytes)

        cv2.imshow('Video Frame', rgb_frame)
        key = cv2.waitKey(30)  # ~33 fps
        if key == 27:  # ESC key
            break

    cv2.destroyAllWindows()

def display_partial_frame(raw_data):
    if len(raw_data) < 2:
        print("Not enough data to display even partial frame.")
        return

    partial_pixels = len(raw_data) // 2
    h = partial_pixels // WIDTH
    if h == 0:
        print("Not enough data for even one row.")
        return

    frame_bytes = raw_data[:h * WIDTH * 2]
    print(f"Displaying partial frame: {WIDTH}x{h}")

    arr = np.frombuffer(frame_bytes, dtype=np.uint16).reshape((h, WIDTH))
    r = ((arr >> 11) & 0x1F) << 3
    g = ((arr >> 5) & 0x3F) << 2
    b = (arr & 0x1F) << 3
    rgb = np.stack([r, g, b], axis=-1).astype(np.uint8)

    cv2.imshow("Partial Frame", rgb)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    raw_video_data = clean_uart_data(INPUT_FILE)
    display_partial_frame(raw_video_data)


