"""A Qwiic switch on a second Pi, with one signed challenge per press."""
import argparse
import hmac
import os
import secrets
import subprocess
import threading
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


class Peer:
    """Resolve the other Pi without blocking the camera or the switch."""
    def __init__(self, fallback):
        self.address = None
        name = os.getenv("PEER_MDNS")
        if name:
            threading.Thread(target=self.resolve, args=(name, fallback), daemon=True).start()
        else:
            self.address = (socket.gethostbyname(fallback), PORT)

    def resolve(self, name, fallback):
        while True:
            address = None
            try:
                profile = subprocess.check_output(
                    ["nmcli", "-g", "GENERAL.CONNECTION", "dev", "show", "wlan0"],
                    text=True, timeout=4).strip()
                if profile == os.getenv("PEER_PROFILE"):
                    address = (fallback, PORT)
                elif profile and profile != "--":
                    address = (socket.gethostbyname(name), PORT)
            except (OSError, subprocess.SubprocessError):
                pass
            if address != self.address:
                self.address = address
                print("Wireless shutter peer:", address, flush=True)
            time.sleep(12 if address else 3)


class Receiver:
    def __init__(self, peer):
        self.key = key_bytes()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("", PORT))
        self.peer = Peer(peer)
        self.sock.setblocking(False)
        self.expected = None
        self.deadline = 0

    def poll(self, ready):
        if not ready:
            self.expected = None
        for _ in range(8):
            try:
                packet, sender = self.sock.recvfrom(64)
                if sender != self.peer.address or not ready:
                    continue
                if packet == b"press":
                    challenge = secrets.token_bytes(16)
                    self.expected = hmac.digest(self.key, challenge, "sha256")
                    self.deadline = time.monotonic() + 1.5
                    self.sock.sendto(challenge, sender)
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
        peer = Peer(args.booth)
        sock.settimeout(0.6)
        released = 0
        print("Qwiic shutter ready", flush=True)
        try:
            bus.write_byte_data(0x6F, 0x19, 30)
            while True:
                if bus.read_byte_data(0x6F, 3) & 4:
                    address = peer.address
                    if released >= 3 and address:
                        bus.write_byte_data(0x6F, 0x19, 150)
                        try:
                            sock.connect(address)
                            send_press(sock, key)
                        except OSError as exc:
                            print("Network unavailable:", exc)
                        bus.write_byte_data(0x6F, 0x19, 30)
                    released = 0
                else:
                    released += 1
                time.sleep(0.02)
        finally:
            bus.write_byte_data(0x6F, 0x19, 0)


if __name__ == "__main__":
    main()
