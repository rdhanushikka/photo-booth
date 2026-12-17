"""A Qwiic switch on a second Pi, with one signed challenge per press."""
import argparse
import hmac
import secrets
import socket
import time
from pathlib import Path

PORT = 43592
KEY = Path.home() / ".config/photo-booth/shutter.key"


def key_bytes():
    key = KEY.read_bytes()
    if len(key) != 32:
        raise ValueError("Expected a 32-byte shutter.key")
    return key


class Receiver:
    def __init__(self, peer):
        self.key = key_bytes()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("", PORT))
        self.sock.connect((peer, PORT))
        self.sock.setblocking(False)
        self.expected = None
        self.deadline = 0

    def poll(self, ready):
        if not ready:
            self.expected = None
        for _ in range(8):
            try:
                packet = self.sock.recv(64)
                if not ready:
                    continue
                if packet == b"press":
                    challenge = secrets.token_bytes(16)
                    self.expected = hmac.digest(self.key, challenge, "sha256")
                    self.deadline = time.monotonic() + 1.5
                    self.sock.send(challenge)
                elif self.expected and time.monotonic() < self.deadline and hmac.compare_digest(packet, self.expected):
                    self.expected = None
                    print("Wireless shutter accepted", flush=True)
                    return True
            except BlockingIOError:
                break
            except OSError as exc:
                print("Shutter network:", exc)
                break
        return False


def send_press(sock, key):
    for _ in range(2):
        try:
            sock.send(b"press")
            challenge = sock.recv(64)
            if len(challenge) == 16:
                reply = hmac.digest(key, challenge, "sha256")
                sock.send(reply)
                sock.send(reply)
                print("Shutter reply sent", flush=True)
                return
        except OSError as exc:
            print("Booth busy or unavailable:", exc, flush=True)


def main():
    from smbus2 import SMBus

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("booth", help="camera Pi IPv4 address")
    args = parser.parse_args()
    key = key_bytes()
    with SMBus(1) as bus, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        if bus.read_byte_data(0x6F, 0) != 0x5D:
            raise RuntimeError("Unexpected Qwiic button ID")
        sock.bind(("", PORT))
        sock.connect((args.booth, PORT))
        sock.settimeout(0.6)
        released = 0
        print("Qwiic shutter ready", flush=True)
        try:
            bus.write_byte_data(0x6F, 0x19, 30)
            while True:
                if bus.read_byte_data(0x6F, 3) & 4:
                    if released >= 3:
                        bus.write_byte_data(0x6F, 0x19, 150)
                        send_press(sock, key)
                        bus.write_byte_data(0x6F, 0x19, 30)
                    released = 0
                else:
                    released += 1
                time.sleep(0.02)
        finally:
            bus.write_byte_data(0x6F, 0x19, 0)


if __name__ == "__main__":
    main()
