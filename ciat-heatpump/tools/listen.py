# /// script
# requires-python = ">=3.10"
# dependencies = ["pyserial>=3.5"]
# ///
"""Listen-only serial capture. This script never writes to the port."""
import argparse
import json
import time
from collections import Counter

import serial

BAUDS = [9600, 19200, 38400, 57600, 115200, 4800, 2400, 1200]
MODBUS_FUNCTIONS = {1, 2, 3, 4, 5, 6, 15, 16}


def crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def modbus_frames(data):
    """Find CRC-valid frames anywhere: USB latency makes inter-frame gaps unreliable."""
    frames, start = [], 0
    while start < len(data) - 3:
        length = 0
        if 1 <= data[start] <= 247 and data[start + 1] & 0x7F in MODBUS_FUNCTIONS:
            for end in range(start + 5, min(start + 256, len(data)) + 1):
                if crc16(data[start:end - 2]) == int.from_bytes(data[end - 2:end], "little"):
                    length = end - start
                    break
        if length:
            frames.append(data[start:start + length])
        start += length or 1
    return frames


def listen(port, baud, parity, seconds, out):
    received = bytearray()
    with serial.Serial(port, baud, parity=parity, timeout=0.05) as link:
        link.reset_input_buffer()
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            chunk = link.read(link.in_waiting or 1)
            if chunk:
                received += chunk
                out.write(json.dumps({"t": round(time.time(), 3), "baud": baud, "parity": parity, "hex": chunk.hex()}) + "\n")
    out.flush()
    return bytes(received)


def report(data, baud, parity):
    frames = modbus_frames(data)
    common = " ".join(f"{byte:02x}×{count}" for byte, count in Counter(data).most_common(4))
    print(f"{baud:>6} 8{parity}1  {len(data):>6} bytes  {len(frames):>4} Modbus frames  {common}")
    return frames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["scan", "record"])
    parser.add_argument("port")
    parser.add_argument("--baud", type=int, default=9600)
    parser.add_argument("--parity", choices=["N", "E", "O"], default="N")
    parser.add_argument("--seconds", type=float, help="per setting (default: 20 for scan, 600 for record)")
    parser.add_argument("--out", default=time.strftime("capture-%Y%m%d-%H%M%S.jsonl"))
    args = parser.parse_args()

    settings = [(args.baud, args.parity)]
    if args.mode == "scan":
        settings = [(baud, parity) for baud in BAUDS for parity in "NE"]
    seconds = args.seconds or (20 if args.mode == "scan" else 600)

    print(f"Listening only, about {len(settings) * seconds / 60:.0f} min, saving to {args.out}")
    with open(args.out, "w") as out:
        for baud, parity in settings:
            data = listen(args.port, baud, parity, seconds, out)
            frames = report(data, baud, parity)
            if args.mode == "record":
                for frame, count in Counter(frames).most_common(20):
                    print(f"  ×{count:<4} {frame.hex(' ')}")
    print("A few Modbus frames can be chance. The same ones repeating at a single setting are a real match.")


if __name__ == "__main__":
    main()
