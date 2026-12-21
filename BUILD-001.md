# JR Control — Build 001
Experimental diagnostic prototype for BARLA. No Bluetooth HID transmission is implemented yet.
 
Build on a dedicated Debian 13 amd64 machine with live-build, debootstrap, xorriso, squashfs-tools, grub-efi-amd64-bin, mtools and dosfstools installed. Run sudo bash build.sh. No installer is included. UEFI boot compatibility is not verified.

After live boot, launch the diagnostic GUI from a local graphical session with python3 /opt/jr-control/jr_control.py, or run the inventory script directly. Some Bluetooth and input queries may require elevated permissions. Do not publish raw diagnostic output containing hardware identifiers.

Acceptance: boot from USB, detect Bluetooth controller and built-in input devices, inspect supported controller settings. Controller advertising support alone does not establish HID compatibility. No internal disk mounting or installation is required. Do not modify firmware or disable security protections.
