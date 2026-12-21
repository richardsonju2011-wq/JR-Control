#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ $EUID != 0 ]]; then echo "Run on a dedicated Debian 13 amd64 build host as root."; exit 1; fi
lb config --mode debian --distribution trixie --architectures amd64 --binary-images iso-hybrid --bootloaders grub-efi --archive-areas 'main contrib non-free-firmware' --bootappend-live 'boot=live components' --debian-installer none --apt-recommends false
mkdir -p config/includes.chroot/opt/jr-control config/package-lists
cp src/*.py config/includes.chroot/opt/jr-control/
cat > config/package-lists/jr-control.list.chroot <<'EOF'
linux-image-amd64
live-boot
live-config
systemd-sysv
bluez
rfkill
usbutils
libinput-tools
python3
python3-tk
xorg
xinit
openbox
firmware-amd-graphics
firmware-misc-nonfree
firmware-iwlwifi
firmware-realtek
firmware-atheros
EOF
lb build
