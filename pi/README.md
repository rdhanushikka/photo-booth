# Raspberry Pi 5 camera preview

Run commands from the repository root on the Pi as your regular user. Keep the checkout in place, in a path without spaces. The service runs directly from this folder.

## Start the preview on the next boot

1. With power disconnected, fit the Hosyond 3.5-inch display and connect the USB webcam. The screen covers the Qwiic button's physical pins **1, 3, 5 and 6**. Leave the button disconnected until a suitable adapter clears the screen.
2. Run `./pi/setup.sh stage`. It installs missing packages, enables SPI, updates group access and enables `booth-preview.service`. It disables the recognised legacy `piscreen.service` for the next boot if previously enabled. Running services stay unchanged.
3. When ready, run `sudo reboot`. Expect a three-second title followed by the live view. Check startup with `journalctl -u booth-preview.service -b`.

The preview drives SPI0 CE0 directly. It needs no desktop or framebuffer driver. [booth.toml](booth.toml) sets a mirrored, full-screen **480 × 320** image with black and white dots. The booth decodes the 720p webcam feed in a separate FFmpeg process and displays the newest frame. The booth holds the grain pattern steady and updates 16 × 16 tiles when at least eight dots change. Adjacent tiles share a transfer. One band refreshes per frame to clear small differences within 18 frames. Broad motion triggers a full preview transfer. The countdown, review, and return to live view always redraw the entire screen. Captures and prints use the full-resolution, orientation-corrected frames.

### Orientation in the assembled booth

Both devices are mounted upside down. In [booth.toml](booth.toml), `[display]` rotation turns the entire interface and its touch target. The independent `[camera]` rotation corrects the webcam before preview, capture and strip layout. Both are set to 180. Set either to 0 if that device is mounted upright. Preview mirroring stays separate. Restart with `sudo systemctl restart photo-booth.service` when idle.

Check that the banner reads upright along the bottom and that the photos match the orientation of the strip title.

### Faces in backlit rooms

The booth uses grayscale even with a colour webcam. At startup, the camera requests backlight compensation and 60 Hz flicker reduction for US lighting. It leaves automatic exposure in control. Remove unsupported entries from `[camera.controls]` in [booth.toml](booth.toml) or check available values with `v4l2-ctl --list-ctrls-menus`. A rejected control is logged and the camera still starts.

The `[camera]` setting `shadow_lift = 0.95` brightens darker tones in the live view and saved booth photos. It applies globally and uses no face detection. Set it to 0 to disable it or lower it if faces look pale. Restart the booth service after editing. The standalone colour JPEG command skips this grayscale adjustment.

[Strip composition](../code/strip.py) applies a second, gentler lift and mild sharpening to each resized photo before the printer turns it into dots. The title and date bypass this step. If the background is bright, put a diffuse light near the lens facing the people in the shot.

## Check the camera or run the preview by hand

1. Release the webcam and display with `sudo systemctl stop booth-preview.service`.
2. Run `python3 pi/preview.py --check`. A pass reports 12 webcam frames. This check leaves the display untouched.
3. Run `python3 pi/preview.py` to check the picture. Press Ctrl+C to stop. For one unmirrored 1080p colour JPEG, run `python3 pi/camera.py`.
4. Resume the service with `sudo systemctl start booth-preview.service`.

## Use the on-screen shutter

The Hosyond display uses SPI0 CE0 for the picture and CE1 for the XPT2046 touch controller. The touch area is calibrated for this 480 × 320 panel. No separate button or jumper wires are needed.

1. Run `./pi/setup.sh app` once, then `sudo systemctl stop booth-preview.service` to release the webcam and screen.
2. Run `~/booth-venv/bin/python code/booth.py --spi --touch --no-printer`. Tap the **Press A for photos!** banner along the bottom. One press starts three countdowns, saves three photos and a strip in `captured_photos/`, then returns to the live view.
3. To print each strip automatically after configuring the printer below, restart the command without `--no-printer`.
4. Press Ctrl+C to exit. Run `sudo systemctl start booth-preview.service` to resume the preview. These steps leave the boot selection unchanged.

## Try one photo strip without a printer

1. Run `./pi/setup.sh app` to create or update `~/booth-venv`, install the [booth app](../code/README.md) dependencies and enable I²C. Log in again if group access changed.
2. Run `sudo systemctl stop booth-preview.service` so the app can use the webcam and display.
3. Run `~/booth-venv/bin/python code/booth.py --spi --no-printer --auto 1`. The app takes three photos without a button press, saves grayscale JPEGs and a PNG strip in `captured_photos/`, then exits.
4. Run `sudo systemctl start booth-preview.service` to resume the live view.

## Print on the MXW01

Run `./pi/setup.sh app` first. This Linux transport uses the Fun Print raster format and the MXW01's AE01 and AE03 handles 0x000a and 0x000f. Only use it on a matching printer.

1. Turn on the printer, close the phone app and run `~/booth-venv/bin/python code/find_printer.py`. Confirm the MXW01 address by switching the printer off and on between scans.
2. Save its address once outside the checkout, replacing the example below. The generic Fun Print driver takes precedence if `BOOTH_PRINTER_ADDRESS` is set.

   ```bash
   unset BOOTH_PRINTER_ADDRESS
   mkdir -p ~/.config/photo-booth
   (umask 077 && echo 'AA:BB:CC:DD:EE:FF' > ~/.config/photo-booth/mxw01)
   ```

3. Print one saved image with `~/booth-venv/bin/python code/mxw01.py path/to/photo.jpg`. Add `--rotate` to turn it 90° clockwise before scaling. A 16:9 photo then prints at 384 × 683 dots, with its long edge along the roll. The live preview can stay on.
4. To run the three-photo booth, stop the preview service as above and run `~/booth-venv/bin/python code/booth.py --spi`. Press Enter if the button is disconnected. Resume the preview service after exiting.

The booth requests MXW01 status over Bluetooth every 30 seconds while the preview is idle. This uses battery but sends no paper feed or print commands. If the printer powers off, turn it back on. The booth retries automatically.

## Restore the previous boot selection

Run `./pi/setup.sh restore` from the same checkout and account. It disables preview startup and re-enables the previous `piscreen.service` if staging disabled it. Running services stay unchanged until reboot. Installed packages, groups and interface settings remain in place.

## Wireless Qwiic shutter

Keep the touchscreen on the camera Pi. With the second Pi unplugged, align the Servo pHAT over the Pi with all 40 pins seated and clearance above the cooler. Connect the Qwiic Button to the pHAT's Qwiic socket. Leave the servo power input empty. Enable I²C on the second Pi, install `python3-smbus2` and ensure its user can access `/dev/i2c-1`.

Both Pis need direct UDP connectivity on port 43592. Generate one private key on the camera Pi and copy it once to the button Pi over verified SSH. Replace BUTTON_IP and CAMERA_IP below with the current IPv4 addresses. Keep the key outside the checkout.

```bash
mkdir -p ~/.config/photo-booth
(umask 077; set -C; openssl rand 32 > ~/.config/photo-booth/shutter.key)
ssh pi@BUTTON_IP 'umask 077; mkdir -p ~/.config/photo-booth; set -C; cat > ~/.config/photo-booth/shutter.key' < ~/.config/photo-booth/shutter.key
```

1. Run `python3 -u code/remote.py CAMERA_IP` on the button Pi.
2. Stop the existing preview or booth before starting `~/booth-venv/bin/python -u code/booth.py --spi --touch --remote BUTTON_IP --no-printer` on the camera Pi.
3. Click the green button once. Check for `Wireless shutter accepted` and `Strip saved`. Remove `--no-printer` to print on each session. A local Qwiic button is optional.

Each press signs a fresh challenge. Both processes must be running. Restart them with updated addresses if DHCP changes either address.

## Start both Pis automatically

The service files assume user `pi`, a checkout at `/home/pi/photo-booth`, and the camera virtual environment at `/home/pi/booth-venv`. Complete the pairing and printer setup above first. On the button Pi enable I²C, load `i2c-dev` at boot and install `python3-smbus2`. On each Pi, create `~/.config/photo-booth/peer.env` with these fields, replacing the example values.

```ini
PEER=OTHER_PI_LAB_IPV4
PEER_PROFILE=THIS_PI_LAB_CONNECTION_NAME
PEER_MDNS=OTHER_PI_HOSTNAME.local
```

Find the local lab profile with `nmcli -g GENERAL.CONNECTION device show wlan0`. Each Pi uses the other Pi's saved IPv4 address on that profile. Update it and restart the service if the lab address changes. On other networks, the peer is resolved periodically via its local hostname. Enable Avahi and mDNS resolution on both Pis and allow Wi-Fi clients to communicate. The touchscreen remains usable offline.

Run these commands from the project root on the camera Pi after stopping any manually launched booth.

```bash
sudo install -m 644 pi/photo-booth.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl disable --now booth-preview.service
sudo systemctl enable --now photo-booth.service
journalctl -u photo-booth -n 10
```

On the button Pi run the following.

```bash
sudo install -m 644 pi/photo-shutter.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now photo-shutter.service
journalctl -u photo-shutter -n 10
```

For another Wi-Fi network, run `sudo nmcli --ask device wifi connect "NETWORK_NAME"` locally on each Pi when in range. This prompts privately and switches the active connection. To restore preview-only boot, disable and stop `photo-shutter` on the button Pi and `photo-booth` on the camera Pi with `sudo systemctl disable --now UNIT`, then run `sudo systemctl enable --now booth-preview` on the camera Pi.
