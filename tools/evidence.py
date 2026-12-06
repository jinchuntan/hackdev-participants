"""Create two offline evidence files from a public badge case ID. Python 3, no dependencies."""
import argparse
import hashlib
import os
from pathlib import Path
import struct
from tempfile import NamedTemporaryFile


class LabCase:
    def __init__(self, case_id):
        self.id = case_id.upper()
        if len(self.id) != 12 or any(c not in "0123456789ABCDEF" for c in self.id):
            raise ValueError("Expected the 12 hex characters shown by the badge.")
        self.ward = self.id[:4]
        self.profile = hashlib.sha256(("PZ2/" + self.id).encode()).digest()

    def packets(self):
        """Synthetic recovery messages. Other wards share the same UDP channel."""
        salt = self.profile
        rows = []
        for ward, data, bad in (
                (self.ward, salt[:4], salt[4] % 4),
                ("%04X" % (int(self.ward, 16) ^ 0x5544), salt[8:12], salt[12] % 4)):
            for seq, value in enumerate(data):
                check = (seq + value) & 255
                rows.append((ward, seq, value, check))
                if seq == bad:
                    rows.append((ward, seq, value ^ (1 << (salt[5] % 8)), check))
        return [rows[i] for i in sorted(range(len(rows)), key=lambda i: (salt[16+i], i))]

    def min_setup(self):
        return 5 + self.profile[6] % 4

    def pulses(self):
        """(rising-edge time, enabled, setup ns, sampled bit). Every DATA event toggles."""
        p = self.profile
        bad_index = 3 + p[7] % 6
        idle_index = 1 + p[8] % 2
        start = 20 + p[9] % 8
        first_bit = p[10] & 1
        for i in range(12):
            if i in (bad_index, idle_index):
                setup = 1 + p[11 + i] % (self.min_setup() - 1)
            else:
                setup = self.min_setup() + p[11 + i] % 5
            yield start + i * 24, i != idle_index, setup, first_bit ^ (i & 1)


def checksum(data):
    if len(data) % 2:
        data += b"\0"
    total = sum(word[0] for word in struct.iter_unpack("!H", data))
    while total >> 16:
        total = (total & 65535) + (total >> 16)
    return (~total) & 65535


def packet_capture(case):
    # Ethernet II, IPv4 and UDP. All endpoints are fictional documentation addresses.
    buf = bytearray(struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
    src = bytes((192, 0, 2, 12))
    dst = bytes((198, 51, 100, 24))
    eth = bytes.fromhex("0200000000020200000000010800")
    for i, (ward, seq, value, check) in enumerate(case.packets()):
        payload = ("PZ/2 WARD=%s SEQ=%02X DATA=%02X CHECK=%02X" %
                   (ward, seq, value, check)).encode("ascii")
        udp_len = 8 + len(payload)
        udp = struct.pack("!HHHH", 49160, 49165, udp_len, 0)
        pseudo = src + dst + struct.pack("!BBH", 0, 17, udp_len)
        udp = udp[:6] + struct.pack("!H", checksum(pseudo + udp + payload) or 0xffff)
        ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + udp_len, i + 1, 0, 64, 17, 0, src, dst)
        ip = ip[:10] + struct.pack("!H", checksum(ip)) + ip[12:]
        frame = eth + ip + udp + payload
        buf.extend(struct.pack("<IIII", 1801274400, i * 2000, len(frame), len(frame)))
        buf.extend(frame)
    return bytes(buf)


def waveform(case):
    pulses = list(case.pulses())
    rows = ["$timescale 1 ns $end", "$scope module ward $end",
            "$var wire 1 ! CLK $end", "$var wire 1 \" EN $end",
            "$var wire 1 # DATA $end", "$upscope $end", "$enddefinitions $end",
            "#0", "$dumpvars", "0!", '0"', "%d#" % (1 - pulses[0][3]), "$end"]
    for rising, enabled, setup, bit in pulses:
        rows.extend(("#%d" % (rising - 14), '%d"' % enabled,
                     "#%d" % (rising - setup), "%d#" % bit,
                     "#%d" % rising, "1!", "#%d" % (rising + 6), "0!"))
    return ("\n".join(rows) + "\n").encode("ascii")


def write_case(case_id, root):
    case = LabCase(case_id)
    folder = Path(root) / case.id
    folder.mkdir(exist_ok=True, parents=True)
    for name, contents in (("relay.pcap", packet_capture(case)), ("sensor.vcd", waveform(case))):
        tmp = NamedTemporaryFile(dir=folder, delete=False)
        try:
            with tmp:
                tmp.write(contents)
            os.replace(tmp.name, folder / name)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_id")
    parser.add_argument("--out", type=Path, default=Path("evidence"))
    args = parser.parse_args()
    try:
        folder = write_case(args.case_id, args.out)
    except (ValueError, OSError) as exc:
        parser.exit(2, "Could not generate evidence: %s\n" % exc)
    print("Open these files on the station laptop:\n  Wireshark  %s\n  GTKWave    %s" %
          (folder / "relay.pcap", folder / "sensor.vcd"))


if __name__ == "__main__":
    main()
