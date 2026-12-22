#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID == 0 ]] || { echo "Use a dedicated Debian 13 build container."; exit 1; }
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y live-build debootstrap xorriso squashfs-tools grub-efi-amd64-bin mtools dosfstools ca-certificates
install -d config/includes.chroot/opt/jr-control
install -m 644 src/*.py config/includes.chroot/opt/jr-control/
chmod +x config/hooks/live/*.hook.chroot config/includes.chroot/usr/local/bin/*
lb config --mode debian --distribution trixie --architectures amd64 --binary-images iso-hybrid --bootloaders grub-efi --archive-areas 'main contrib non-free-firmware' --bootappend-live 'boot=live components username=jr user-default-groups=audio,video,plugdev,netdev,bluetooth noswap systemd.gpt_auto=0 console=tty0 console=ttyS0,115200n8' --debian-installer none --apt-recommends false
lb build
mkdir -p dist
mv live-image-amd64.hybrid.iso dist/JR-Control-BARLA-001.iso
(cd dist && sha256sum JR-Control-BARLA-001.iso > SHA256SUMS)
