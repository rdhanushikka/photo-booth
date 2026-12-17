"""Direct Linux BLE transport for the MXW01 with AE01/AE03 handles 10/15."""

from contextlib import contextmanager
import ctypes
import fcntl
import os
import socket
import struct
import time

import config
from funprint.client import Command, make_command, prepare_image


def connect(sock, address):
    # Python 3.11's L2CAP tuple lacks the LE address type and fixed ATT channel.
    libc = ctypes.CDLL(None, use_errno=True)
    peer = bytes.fromhex(address.replace(":", ""))
    if len(peer) != 6 or not any(peer):
        raise ValueError("Invalid MXW01 Bluetooth address")
    for call, mac in [(libc.bind, bytes(6)), (libc.connect, peer[::-1])]:
        addr = struct.pack("<HH6sHBx", socket.AF_BLUETOOTH, 0, mac, 4, 1)
        if call(sock.fileno(), addr, len(addr)) != 0:
            err = ctypes.get_errno()
            raise OSError(err, os.strerror(err))

    sock.settimeout(6)
    sock.send(bytes([2, 123, 0]))
    reply = sock.recv(256)
    if len(reply) != 3 or reply[0] != 3 or int.from_bytes(reply[1:], "little") < 51:
        raise ConnectionError("MXW01 rejected the required packet size")
    # Subscribe to AE02 notifications through its client configuration descriptor.
    sock.send(struct.pack("<BHH", 0x12, 13, 1))
    if sock.recv(256) != b"\x13":
        raise ConnectionError("MXW01 did not enable print notifications")


def wait_for(sock, command, timeout):
    deadline = time.monotonic() + timeout
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError(f"Missing MXW01 {command.name} notification")
        sock.settimeout(remaining)
        try:
            packet = sock.recv(256)
        except TimeoutError as exc:
            raise TimeoutError(f"Missing MXW01 {command.name} notification") from exc
        if not packet:
            raise ConnectionError("MXW01 disconnected")
        if len(packet) >= 9 and packet.startswith(bytes([0x1B, 12, 0, 0x22, 0x21, command])):
            size = int.from_bytes(packet[7:9], "little")
            if len(packet) >= 9 + size:
                return packet[9:9 + size]


@contextmanager
def session(address, *, probe=False):
    with config.MXW01_FILE.open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | (fcntl.LOCK_NB if probe else 0))
        except BlockingIOError:
            yield None
            return
        with socket.socket(socket.AF_BLUETOOTH, socket.SOCK_SEQPACKET, socket.BTPROTO_L2CAP) as sock:
            if probe:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDTIMEO, struct.pack("@ll", 4, 0))
            connect(sock, address)
            yield sock


def check_status(address):
    with session(address, probe=True) as sock:
        if sock is None:
            return False
        sock.send(struct.pack("<BH", 0x52, 10) + bytes(make_command(Command.GET_STATUS, [0])))
        wait_for(sock, Command.GET_STATUS, 3)
        return True


def print_image(address, image):
    data, rows = prepare_image(image, feed_lines=100, dither="floyd", face_focus=False)
    with session(address) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4096)

        def write(handle, payload):
            sock.send(struct.pack("<BH", 0x52, handle) + bytes(payload))

        write(10, make_command(Command.INIT, [0]))
        time.sleep(0.1)
        write(10, make_command(Command.PRINT_REQUEST, [rows & 255, rows >> 8, 48, 0]))
        result = wait_for(sock, Command.PRINT_REQUEST, 6)
        if result[:1] != b"\x00":
            raise RuntimeError(f"MXW01 rejected print request ({result.hex()})")
        print(f"MXW01 accepted {rows} rows", flush=True)
        for i in range(0, len(data), 48):
            write(15, data[i:i + 48])
            time.sleep(0.016)
        write(10, make_command(Command.FLUSH, [0]))
        wait_for(sock, Command.PRINT_COMPLETE, 45)
        print("MXW01 reported print complete", flush=True)


if __name__ == "__main__":
    import argparse

    from PIL import Image, ImageOps

    parser = argparse.ArgumentParser(description="Print one photo on the configured MXW01")
    parser.add_argument("photo")
    parser.add_argument("--rotate", action="store_true", help="rotate 90 degrees clockwise before scaling to paper width")
    args = parser.parse_args()
    if config.PRINTER_KIND != "mxw01":
        parser.error("Configure ~/.config/photo-booth/mxw01 and unset BOOTH_PRINTER_ADDRESS")
    with Image.open(args.photo) as photo:
        frame = ImageOps.exif_transpose(photo).convert("L")
        if args.rotate:
            frame = frame.transpose(Image.Transpose.ROTATE_270)
        height = max(1, round(frame.height * 384 / frame.width))
        frame = frame.resize((384, height), Image.Resampling.LANCZOS)
        print(f"Printing {frame.width} x {frame.height} dots", flush=True)
        print_image(config.PRINTER_ADDRESS, ImageOps.autocontrast(frame, cutoff=1))
