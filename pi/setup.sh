#!/usr/bin/env bash
set -euo pipefail

fail() { echo "$*" >&2; exit 1; }
[[ $EUID != 0 ]] || fail "Run as the Pi user. The installer calls sudo when needed."
user=$(id -un)
here=$(cd "$(dirname "$0")" && pwd -P)
[[ $here =~ ^/[a-zA-Z0-9._/-]+$ ]] || fail "Use a project path without spaces or special characters."
unit=booth-preview.service
target=/etc/systemd/system/$unit
state=${XDG_STATE_HOME:-$HOME/.local/state}/photo-booth
saved=$state/piscreen-enabled
old=piscreen.service
check_old() {
    [[ $(systemctl show -p FragmentPath --value "$old") == /etc/systemd/system/$old &&
       $(systemctl show -p ExecStart --value "$old") == *"/screen_boot_script.py "* ]] ||
        fail "Unrecognised $old. Leaving the current boot selection untouched."
}

install_missing() {
    local pkg missing=()
    for pkg in "$@"; do
        if [[ $(dpkg-query -W -f='${db:Status-Status}' "$pkg") != installed ]]; then
            missing+=("$pkg")
        fi
    done
    if ((${#missing[@]})); then
        sudo apt-get update
        sudo apt-get install -y --no-install-recommends "${missing[@]}"
    fi
}

ensure_groups() {
    local group
    for group in "$@"; do
        if [[ " $(id -nG "$user") " != *" $group "* ]]; then
            sudo usermod -aG "$group" "$user"
        fi
    done
}

packages=(ffmpeg v4l-utils python3-lgpio python3-spidev python3-pil python3-numpy bluez)
case ${1:-} in
    app)
        requirements=$here/../code/requirements.txt
        venv=$HOME/booth-venv
        [[ -f $requirements ]] || fail "Missing code/requirements.txt."
        [[ ! -e $venv || -f $venv/pyvenv.cfg ]] || fail "$venv exists and is not a virtual environment."
        install_missing "${packages[@]}" python3-venv git
        /usr/bin/python3 -m venv --system-site-packages "$venv"
        "$venv/bin/python" -m pip install -r "$requirements"
        case $(sudo raspi-config nonint get_i2c) in
            0) ;;
            1) sudo raspi-config nonint do_i2c 0 ;;
            *) fail "Could not determine I2C configuration." ;;
        esac
        ensure_groups gpio spi video i2c
        echo "Booth dependencies installed in $venv. Log in again if groups changed."
        exit 0
        ;;
    stage|restore) ;;
    *) fail "Usage: ./setup.sh stage | restore | app" ;;
esac

tmp=$(mktemp -d)
trap 'rm -f "$tmp/$unit"; rmdir "$tmp"' EXIT
cat > "$tmp/$unit" <<EOF
# Managed by photo-booth/pi/setup.sh
[Unit]
Description=Photo booth camera preview
After=local-fs.target

[Service]
User=$user
WorkingDirectory=$here
ExecStart=/usr/bin/python3 -u $here/preview.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

loaded=$(systemctl show -p FragmentPath --value "$unit")
[[ ! -L $target && ( -z $loaded || $loaded == "$target" ) ]] || fail "Conflicting unit: $loaded"
[[ -z $(systemctl show -p DropInPaths --value "$unit") ]] || fail "Review $unit drop-ins before installing."
if [[ -e $target ]]; then
    cmp "$tmp/$unit" "$target" || fail "Existing $target differs. Leaving it untouched."
fi

if [[ $1 == restore ]]; then
    if [[ -f $saved ]]; then
        check_old
        sudo systemctl enable "$old"
    fi
    if [[ -f $target ]]; then sudo systemctl disable "$unit"; fi
    if [[ -f $saved ]]; then rm "$saved"; fi
    echo "Restored boot selection. Running services are unchanged."
    exit 0
fi

[[ -f $here/preview.py && -f $here/camera.py ]] || fail "Missing Pi application files."
old_status=$(systemctl is-enabled "$old" || true)
if [[ $old_status == enabled ]]; then check_old; fi
for dev in /sys/bus/spi/devices/spi0.[01]; do
    [[ -e $dev ]] || continue
    [[ -L $dev/driver && $(basename "$(readlink "$dev/driver")") == spidev ]] ||
        fail "SPI device $dev is reserved by a kernel overlay. Review it before staging."
done

install_missing "${packages[@]}"
case $(sudo raspi-config nonint get_spi) in
    0) ;;
    1) sudo raspi-config nonint do_spi 0 ;;
    *) fail "Could not determine SPI configuration." ;;
esac
ensure_groups gpio spi video
if [[ ! -f $target ]]; then sudo install -m 0644 "$tmp/$unit" "$target"; fi
sudo systemctl daemon-reload
sudo systemctl enable "$unit"
if [[ $old_status == enabled ]]; then
    mkdir -p "$state"
    touch "$saved"
    sudo systemctl disable "$old"
fi
echo "Preview staged for next boot. Running services are unchanged."
