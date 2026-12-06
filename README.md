# Patient Zero · Fovea × HackDev

Participant kit for HackDev Convergence 1.0, Saturday 30 January 2027, Xsolla Curine Academy, Kuala Lumpur.

**Start here.** [Print the one-page quick start](quick-start.pdf) or [open the full participant handbook](handbook.pdf). For offline use, download the whole repository as a ZIP and extract it first. The event badge comes preloaded.

## Before you arrive

Bring a laptop and a USB-C data cable. A serial terminal is the window where you type commands and read the badge’s replies. Use PuTTY on Windows or Screen on macOS and Linux. Wireshark opens the Frames case. Surfer runs in your browser for Signal, and GTKWave works offline. Install Python only if you will generate case files or restore firmware. All these tools are free.

**[Laptop setup](SETUP.md)** has the official downloads, steps for Windows, macOS and Linux, and a quick check for each tool. At a prepared village workstation, go straight to **Connect your badge** on page 6 of the handbook.

## Play

1. Connect the Waveshare ESP32-S3-LCD-1.54 badge to your laptop with a USB-C **data** cable.
2. Open the new serial port at **115200, 8 data bits, no parity, 1 stop bit, flow control off**. On Windows use PuTTY in Serial mode. Press Enter, type `brief`, then press Enter again.
3. Use `hint` for a nudge or `status` to check your progress. The badge saves each accepted stage. Show the CURED screen to a judge when you finish.

## Get your case files

If your badge offers Frames or Signal, type `case` in the **badge terminal**. Open a **second laptop shell** in the extracted kit folder. Copy the command printed by the badge and substitute the Python launcher for your platform if needed. The ID is specific to your badge.

| Windows | macOS / Linux |
| --- | --- |
| `py -3 tools/evidence.py CASE_ID` | `python3 tools/evidence.py CASE_ID` |

Replace `CASE_ID` with the 12 characters printed by the badge. Inside `evidence/CASE_ID/`, open `relay.pcap` in Wireshark or `sensor.vcd` in Surfer or GTKWave. Return to the badge terminal to submit your result. Evidence generation uses Python 3.8+ and works offline. The village crew can also supply your matching files.

## Recover a badge

A wrong answer or a busy port does not require flashing. Reconnect the same badge with a known data cable, close any second serial monitor, reopen the new port and type `status`. If the game responds, continue playing.

**Reflashing clears the saved case and all its stamps.** If you have progress, show your status to the crew before writing. Use this image only for the event's Waveshare ESP32-S3-LCD-1.54, **16 MB flash and 8 MB octal PSRAM**. Close the badge terminal while the writer uses its port.

Run each line separately in a laptop shell inside the extracted kit. A prepared station can skip the first two lines if its virtual environment is already installed. Installing dependencies requires internet or the crew’s offline packages.

**Windows PowerShell**
```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe recover.py
```

**macOS / Linux**
```sh
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python recover.py
```

The helper checks the packaged image’s SHA-256, lists the ports and asks which one belongs to the badge. Select the port that appears when you plug it in. Type `FLASH` only when you are ready to reset your run. Leave USB connected until the helper reports that the write was verified. Reconnect with BOOT released, recheck the port and send `status` at 115200. Expect **Stage 1/7, Check-in, 0%**.

- **Connection timeout:** Close PuTTY and other serial monitors. With the badge powered off, hold BOOT as you reconnect USB. Release BOOT when the download port appears. Run the helper again and select that port. If battery power keeps the board running, ask the crew to restart the badge with BOOT held.
- **Write interrupted:** Keep the same firmware kit and repeat the complete write in BOOT mode. Reconnect normally after verification.
- **Checksum mismatch:** Extract a fresh copy of the kit. To verify the file on its own, run the same Python launcher with `recover.py --check`.
- **Still blank or failing verification:** Bring the badge, cable and last error to the Hardware Hacking Village crew. They can check the physical unit.

## Firmware details

Patient Zero event image PZ2 · MicroPython 1.26.1 · ESP32-S3 · merged image at offset `0x0`. The recovery tool uses esptool 4.8.1 and pyserial 3.5. The SHA-256 is:

```text
b2d0f7cfca4398bb0cff34d060c1cb9387e3d99491be9311eda1cf60cc2f2cb6
```

[MicroPython and third-party notices](third_party/MicroPython-LICENSE.txt) · [Espressif flashing reference](https://docs.espressif.com/projects/esptool/en/release-v4/esp32s3/esptool/basic-commands.html)
