# JR Control — BARLA
A standalone Debian 13 amd64 live USB project for turning BARLA's built-in keyboard and touchpad into a Bluetooth input accessory for devices you own or have explicit permission to control.

Build 001 currently provides a hardware diagnostic desktop. Bluetooth HID support remains experimental and must be validated on physical BARLA hardware.

## Build
Use Actions → Build and test JR Control, or run the build script within a dedicated Debian 13 amd64 build container. Successful CI uploads an ISO and checksum. No installer is included and no internal storage changes are required; do not modify firmware or bypass device management. Use only personally owned or authorized hardware.

## Test
Check that the interface launches at native display resolution, Bluetooth and input devices are discovered, and that the controller exposes the necessary GATT and LE advertising interfaces. A software build or virtual boot cannot verify a real Bluetooth adapter.
