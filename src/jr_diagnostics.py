#!/usr/bin/env python3
"""JR Control Build 001: read-only hardware inventory."""
import json
import pathlib
import subprocess
import shutil

def run(*args):
    if not shutil.which(args[0]):
        return {"status": "unavailable", "output": ""}
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=10)
        return {"status": "ok" if p.returncode == 0 else "error",
                "output": p.stdout.strip(), "error": p.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "error", "error": str(exc)}

def inventory():
    return {
        "build": "001",
        "kernel": run("uname", "-srmo"),
        "bluetooth": run("btmgmt", "info"),
        "radio": run("rfkill", "list", "bluetooth"),
        "usb": run("lsusb"),
        "input": run("libinput", "list-devices"),
        "controllers": sorted(p.name for p in pathlib.Path("/sys/class/bluetooth").glob("hci*")),
        "hid_peripheral_verified": False,
    }

if __name__ == "__main__":
    print(json.dumps(inventory(), indent=2))
