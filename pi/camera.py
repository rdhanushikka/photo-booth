"""USB webcam preview and still capture for the Raspberry Pi photo booth."""

import argparse
import subprocess
import tomllib
from datetime import datetime
from pathlib import Path


def find_camera():
    cameras = [p for p in Path("/dev/v4l/by-id").glob("*web_cam_1080p*video-index0") if p.exists()]
    if not cameras:
        for node in Path("/sys/class/video4linux").glob("video*"):
            if (node / "device/driver").resolve().name != "uvcvideo":
                continue
            device = Path("/dev") / node.name
            if device.exists() and (node / "index").read_text().strip() == "0":
                cameras.append(device)
    if len(cameras) == 1:
        return str(cameras[0])
    if cameras:
        raise RuntimeError("Multiple webcams found. Select one with --device /dev/videoN.")
    raise RuntimeError("No USB webcam found. Connect it and check v4l2-ctl --list-devices.")


def _settings():
    return tomllib.loads(Path(__file__).with_name("booth.toml").read_text()).get("camera", {})


def _input(device, size):
    for name, value in _settings().get("controls", {}).items():
        try:
            subprocess.run(["v4l2-ctl", "-d", str(device), "-c", f"{name}={value}"],
                           check=True, timeout=3)
        except (OSError, subprocess.SubprocessError) as error:
            print(f"Skipping webcam control {name}: {error}", flush=True)
    return [
        "ffmpeg", "-nostdin", "-f", "v4l2", "-input_format", "mjpeg",
        "-video_size", size, "-framerate", "30", "-probesize", "32",
        "-analyzeduration", "1", "-threads", "1", "-i", str(device),
    ]


def _orientation():
    rotation = _settings().get("rotation", 0)
    if rotation not in (0, 180):
        raise ValueError("Camera rotation must be 0 or 180 degrees")
    return ["hflip", "vflip"] if rotation else []


def _gray_filters():
    lift = float(_settings().get("shadow_lift", 0))
    if not 0 <= lift <= 2:
        raise ValueError("Camera shadow_lift must be between 0 and 2")
    filters = ["format=gray", *_orientation()]
    if lift:
        filters.append(f"lut=y=val+{lift}*val*(1-val/255)^2")
    return filters


def gray_command(device, width, height):
    filters = ["settb=1/30", "setpts=N", *_gray_filters()]
    return _input(device, f"{width}x{height}") + [
        "-loglevel", "error", "-vf", ",".join(filters),
        "-pix_fmt", "gray", "-threads", "1",
        "-fps_mode", "passthrough", "-f", "rawvideo", "pipe:1",
    ]


def stream_command(device, width, height, fps, mirror=False):
    filters = [
        f"fps={fps}",
        f"crop='min(iw,ih*{width}/{height})':'min(ih,iw*{height}/{width})'",
        f"scale={width // 2}:{height // 2}:flags=area",
        *_gray_filters(),
    ]
    if mirror:
        filters.append("hflip")
    filters.extend([f"scale={width}:{height}:flags=neighbor", "noise=alls=12:allf=t+u"])
    return _input(device, "640x480") + [
        "-vf", ",".join(filters), "-pix_fmt", "gray", "-threads", "1",
        "-f", "rawvideo", "-flush_packets", "1", "pipe:1",
    ]


def capture(device, dest):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    command = _input(device, "1920x1080")
    if filters := _orientation():
        command.extend(["-vf", ",".join(filters)])
    command += [
        "-n", "-ss", "1.5", "-frames:v", "1", "-q:v", "2", "-update", "1", str(dest),
    ]
    subprocess.run(command, check=True, timeout=15)
    if not dest.is_file() or not dest.stat().st_size:
        raise RuntimeError("No image captured. Check the webcam and its 1920×1080 MJPEG mode.")
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Capture one full-resolution webcam photo.")
    parser.add_argument("dest", nargs="?", type=Path, default=Path(f"booth-{datetime.now():%Y%m%d-%H%M%S}.jpg"))
    parser.add_argument("--device", help="Override automatic webcam selection, e.g. /dev/video0")
    args = parser.parse_args()
    try:
        print(capture(args.device or find_camera(), args.dest))
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        raise SystemExit(str(error))
