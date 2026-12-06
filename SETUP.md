# Set up your laptop for Patient Zero

The event badge comes ready to play. Bring a laptop and a USB-C cable that can transfer files. If your laptop needs a USB adapter, bring one that carries data. At a prepared village workstation, go straight to **Connect your badge** on page 5 of the [participant handbook](handbook.pdf).

All the software below is free. You need a serial terminal to start. This is the window where you type a command and read the badge’s reply. Wireshark and a waveform viewer come in later. Python is optional if the crew supplies your case files and handles recovery.

## 1. Open a serial terminal

### Windows

1. Download the MSI installer for your computer from the [official PuTTY downloads](https://www.chiark.greenend.org.uk/~sgtatham/putty/latest.html). Most Intel and AMD laptops use the 64-bit x86 installer. Windows on Arm uses Arm64. Run the installer, then open **PuTTY** from Start.
2. Open **Device Manager**, expand **Ports (COM & LPT)** and plug in the badge. Note the new port name, such as `COM5`. If the badge was already connected, compare the list with and without it.
3. In the PuTTY **Session** window, select **Serial** under **Connection type**. Enter your port in **Serial line** and `115200` in **Speed**. Under **Connection → Serial**, choose **8** data bits, **1** stop bit, **None** for parity and **None** for flow control. Choose **Open**.

### macOS

1. Open **Terminal** from Spotlight. Type `screen -v` and press Enter. A version number confirms that the Screen serial terminal is available.
2. Run `ls /dev/cu.*` with the badge unplugged, then again after connecting it. Copy the full path that appears. It often starts with `/dev/cu.usbmodem`.
3. Type `screen PORT 115200`, replacing `PORT` with that full path. Press Enter.

### Linux

1. Open **Terminal** and run `screen -v`. If the command is missing, install **screen** using your distribution’s package manager. On Ubuntu or Debian, run `sudo apt install screen`.
2. Run `ls /dev/ttyACM* /dev/ttyUSB*` before and after connecting the badge. A message about an unmatched name is normal. Use the full path that appears when you plug it in.
3. Run `screen PORT 115200`, replacing `PORT` with your badge’s path. If you get “Permission denied”, ask the crew or laptop administrator for serial port access.

**Check the connection.** In the badge window, press Enter, type `status`, then press Enter again. Look for your health and stage. A fresh badge shows **Check-in** and **0%**. Type `brief` to start. To release the port later, close PuTTY. In Screen, press Ctrl+A, release the keys, press K, then confirm with Y.

## 2. Get Wireshark for Frames

Wireshark lets you read the messages in a saved packet file. On Windows or macOS, choose the stable installer or disk image for your laptop on the [official Wireshark downloads page](https://www.wireshark.org/download.html). Run the Windows installer, or open the Mac disk image and drag Wireshark into Applications. On Linux, install **Wireshark** from your software manager. On Ubuntu or Debian you can run `sudo apt install wireshark`.

Open Wireshark and choose **File → Open**. Seeing the file chooser confirms it is ready. Later, choose your team’s `relay.pcap`. The saved file works without live capture. You can skip the optional Npcap driver on Windows. [Wireshark installation guide](https://www.wireshark.org/docs/wsug_html_chunked/ChBuildInstallWinInstall.html)

## 3. Choose one viewer for Signal

A waveform viewer draws a signal as a line that changes over time. The easiest option on any laptop is to [open Surfer in your browser](https://app.surfer-project.org/). Once the viewer loads, you are ready. When you have your case files, open `sensor.vcd` in the viewer. Select the `ward` group to find the signals named in the handbook. You need internet access to load the web app. [Surfer user guide](https://docs.surfer-project.org/book/)

For offline use, a laptop with **GTKWave** already installed can open the same file. On Ubuntu or Debian you can install it with `sudo apt install gtkwave`. The GTKWave project links to additional desktop options. [GTKWave downloads](https://gtkwave.sourceforge.net/)

## 4. Add Python only if you need it

Python runs the kit’s scripts to make your own case files or restore a badge. If the crew supplies your files and handles recovery, you can skip this step.

| Laptop | Install | Check in a fresh window |
| --- | --- | --- |
| Windows | Install Python 3 from the [Python downloads page](https://www.python.org/downloads/). If you chose the Python install manager, open PowerShell and run `py install 3` to add the runtime. | `py -3 --version` in PowerShell |
| macOS | Use the macOS installer from the [Python downloads page](https://www.python.org/downloads/) if needed. | `python3 --version` in Terminal |
| Linux | Use your distribution’s Python 3. On Ubuntu or Debian, install it with `sudo apt install python3`. For firmware recovery, also install `python3-venv`. | `python3 --version` in Terminal |

The evidence script needs Python **3.8 or later**. Type Python commands in a new laptop window. Keep the badge window for commands such as `brief`, `status` and `submit`. Page 15 of the handbook shows how to generate your files.

For Callsign, use the Hex column of an [ASCII table](https://man7.org/linux/man-pages/man7/ascii.7.html). For Parity, a calculator with programmer mode and XOR is handy. Both stages can be completed without writing code.
