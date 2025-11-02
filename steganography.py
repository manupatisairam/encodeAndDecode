import cv2
import numpy as np

def encode_message(img_path, secret_msg, output_path="stego_image.png"):
    img = cv2.imread(img_path)
    if img is None:
        raise ValueError("Image not found!")

    # prepare data: 4-byte magic + 32-bit length header (bytes) + message bytes
    MAGIC = b"STEG"  # 4 bytes to identify our payload
    msg_bytes = secret_msg.encode('utf-8')
    msg_len = len(msg_bytes)
    header_bytes = MAGIC + msg_len.to_bytes(4, "big")
    header_bits = ''.join(format(b, '08b') for b in header_bytes)
    binary_msg = ''.join(format(b, '08b') for b in msg_bytes)
    full_data = header_bits + binary_msg

    rows, cols, ch = img.shape
    capacity = rows * cols * 3
    if len(full_data) > capacity:
        raise ValueError(f"Message too large to hide, capacity {capacity} bits, need {len(full_data)} bits")

    data_index = 0
    for i in range(rows):
        for j in range(cols):
            pixel = list(img[i, j])
            for k in range(3):
                if data_index < len(full_data):
                    pixel[k] = (pixel[k] & 0xFE) | int(full_data[data_index])
                    data_index += 1
            img[i, j] = tuple(pixel)
            if data_index >= len(full_data):
                break
        if data_index >= len(full_data):
            break

    # ensure lossless PNG output
    cv2.imwrite(output_path, img, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    return output_path


def decode_message(stego_img_path):
    img = cv2.imread(stego_img_path)
    if img is None:
        raise ValueError("Image not found!")

    flat = img.flatten()
    if flat.size < 64:
        raise ValueError("Image too small or no hidden data")

    # read 64-bit header: 4-byte magic + 4-byte length
    header_bits = ''.join(str(int(b) & 1) for b in flat[:64])
    header_bytes = bytes(int(header_bits[i:i+8], 2) for i in range(0, 64, 8))
    MAGIC = b"STEG"
    if header_bytes[:4] != MAGIC:
        raise ValueError("No valid STEG header found — file not encoded by this tool or has been re-saved/compressed. Use the PNG produced by the encode route.")

    msg_len = int.from_bytes(header_bytes[4:8], "big")

    # sanity check: available capacity in bytes
    available_bytes = (flat.size - 64) // 8
    if msg_len > available_bytes:
        raise ValueError(f"Corrupted or incomplete hidden message: header says {msg_len} bytes but only {available_bytes} bytes available")

    total_bits = 64 + msg_len * 8
    data_bits = ''.join(str(int(b) & 1) for b in flat[64:total_bits])
    bytes_list = [int(data_bits[i:i+8], 2) for i in range(0, len(data_bits), 8)]
    message = bytes(bytes_list).decode('utf-8', errors='replace')
    return message
