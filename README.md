# JR Control — BARLA
A standalone Debian 13 amd64 live USB project for turning BARLA's built-in keyboard and touchpad into a Bluetooth input accessory for devices you own or have explicit permission to control.

Build 001 provides a hardware diagnostic desktop and experimental Bluetooth HID implementation. It must be validated on physical BARLA hardware.

## Build
Use Actions → Build and test JR Control, or run the build script within a dedicated Debian 13 amd64 build container. Successful CI uploads an ISO and checksum. No installer is included and no internal storage changes are required; do not modify firmware or bypass device management. Use only personally owned or authorized hardware.

## Test
Check that the interface launches at native display resolution, Bluetooth and input devices are discovered, and that the controller exposes the necessary GATT and LE advertising interfaces. A software build or virtual boot cannot verify a real Bluetooth adapter.

## Experimental Bluetooth input
Press Pair and accept the matching pairing code on your own device. Once it is connected and has subscribed to the HID characteristics, select Control. The local fullscreen window relays focused keyboard and mouse events; F12/Escape, loss of focus, disconnection, Stop, or a second connected peer terminates forwarding. Movement, three mouse buttons and vertical scrolling are supported; report-mode US keyboard mapping only. No global key capture or input logging. Pairing times out after two minutes. No automatic reconnect or multi-device support yet. Actual HOGP interoperability and local pointer behavior require physical testing.
