"""Check and restore the Fovea × HackDev Patient Zero badge."""
import argparse
import hashlib
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import subprocess
import sys

IMAGE = Path(__file__).resolve().parent / "firmware" / "patient-zero-s3.bin"
EXPECTED = "b2d0f7cfca4398bb0cff34d060c1cb9387e3d99491be9311eda1cf60cc2f2cb6"


def restore():
    try:
        if version("esptool") != "4.8.1" or version("pyserial") != "3.5":
            raise ValueError("Recovery tool versions differ from this kit.")
        from serial.tools.list_ports import comports
    except (PackageNotFoundError, ImportError, ValueError):
        print("Install requirements.txt in the same Python environment as this script.", file=sys.stderr)
        return 1

    ports = sorted(comports(), key=lambda port: port.device)
    if not ports:
        print("No serial ports found. Reconnect the badge with a USB data cable and try again.")
        return 1
    print("Use only the Waveshare ESP32-S3-LCD-1.54 event badge (16 MB flash / 8 MB octal PSRAM).")
    for i, port in enumerate(ports, 1):
        print(f"{i}. {port.device}  {port.description}")
    choice = input("Enter the number of the port that appeared when you plugged in the badge, or Enter to cancel: ").strip()
    if not choice:
        return 0
    if not choice.isascii() or not choice.isdigit() or len(choice) > 6 or not 1 <= int(choice) <= len(ports):
        print("No valid port selected. No firmware was written.")
        return 1
    port = ports[int(choice) - 1].device
    print(f"Writing to {port} replaces the firmware and clears this team's saved case.")
    if input("Type FLASH to continue: ").strip() != "FLASH":
        print("Cancelled. No firmware was written.")
        return 0
    command = [sys.executable, "-m", "esptool", "--chip", "esp32s3", "--port", port,
               "write_flash", "--flash_size", "16MB", "0x0", str(IMAGE)]
    status = subprocess.run(command).returncode
    if status:
        print("Write did not finish. Close other serial apps. See Firmware recovery in the handbook.")
        return status
    print("Write verified. Reconnect with BOOT released. Open the badge port at 115200 and type status.")
    print("A fresh badge should show Check-in and 0% health.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check only the local firmware file, without opening any port")
    args = parser.parse_args()
    try:
        actual = hashlib.sha256(IMAGE.read_bytes()).hexdigest()
    except OSError as exc:
        parser.exit(1, f"Cannot read the firmware: {exc}\nExtract the whole participant ZIP and try again.\n")
    if actual != EXPECTED:
        parser.exit(1, "Firmware checksum mismatch. Download or obtain a fresh participant kit. No firmware was written.\n")
    print("Firmware SHA-256 verified:", actual)
    return 0 if args.check else restore()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nInterrupted. If writing had begun, reconnect in BOOT mode and repeat recovery.")
