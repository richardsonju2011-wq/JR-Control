"""Read-only hardware inventory; never opens input event streams."""
import pathlib
import shutil
import subprocess

def run(*args):
    if not shutil.which(args[0]):
        return {"status": "unavailable", "output": ""}
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=8)
        return {"status": "ok" if p.returncode == 0 else "error",
                "output": p.stdout.strip(), "error": p.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "error", "output": "", "error": str(exc)}

def input_inventory(base=pathlib.Path("/sys/class/input")):
    devices = []
    for entry in sorted(base.glob("event*")):
        try:
            devices.append({"event": entry.name, "name": (entry/"device/name").read_text().strip()})
        except OSError:
            continue
    return devices

def inventory():
    return {
        "build": "001", "kernel": run("uname", "-srmo"),
        "bluetooth": run("bluetoothctl", "show"),
        "controller_settings": run("btmgmt", "info"),
        "radio": run("rfkill", "list", "bluetooth"),
        "controllers": sorted(p.name for p in pathlib.Path("/sys/class/bluetooth").glob("hci*")),
        "input_devices": input_inventory(),
        "hid_peripheral_verified": False
    }
