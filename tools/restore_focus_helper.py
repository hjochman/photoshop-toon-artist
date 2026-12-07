#!/usr/bin/env python3
"""Put the action "Fokus ganze Fläche" back into the Hape set.

Photoshop drops every action except the one you save. "TOON ARTIST 2"
calls "Fokus ganze Fläche" when the document is only a locked background.
Saving that one action removes the helper, and the call then has nowhere
to go. This writes the helper back in front of the Photoshop sidecar and
does not change the steps of "TOON ARTIST 2".
"""

import base64
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atn_parse import parse_atn

ROOT = Path(__file__).resolve().parents[1]
HAPE = ROOT / "TOON ARTIST 2027 2.atn"
HELPER_NAME = "Fokus ganze Fläche"

# Descriptor bodies captured from a make-layer and a white fill that
# Photoshop 2027 executed on a locked background. The 4-byte descriptor
# version prefix is already removed.
MAKE_LAYER = (
    b"AAAACgBlAHIAcwB0AGUAbABsAGUAbgAAAAAAAE1rICAAAAABAAAAAG51bGxvYmog"
    b"AAAAAUNsc3MAAAABAAAAAAAATHlyIA=="
)
FILL_WHITE = (
    b"AAAADgBGAGwA5ABjAGgAZQAgAGYA/ABsAGwAZQBuAAAAAAAARmwgIAAAAAMAAAAA"
    b"VXNuZ2VudW0AAAAARmxDbgAAAABXaHQgAAAAAE9wY3RVbnRGI1ByY0BZAAAAAAAA"
    b"AAAAAE1kICBlbnVtAAAAAEJsbk0AAAAGbm9ybWFs"
)


def u32(n):
    return struct.pack(">I", n)


def unicode_z(s):
    raw = (s + "\x00").encode("utf-16-be")
    return u32(len(raw) // 2) + raw


def ascii_len(s):
    b = s.encode("ascii")
    return u32(len(b)) + b


def plain_item(event, dictionary, desc_body):
    # Dictionary labels in this file are MacRoman, same as the re-export.
    label = dictionary.encode("mac_roman")
    item = bytes([0, 1, 0, 2])
    item += b"TEXT" + ascii_len(event)
    item += u32(len(label)) + label
    item += struct.pack(">i", -1)
    item += desc_body
    return item


def action_block(name, item_bytes):
    blob = struct.pack(">H", 0) + bytes([0, 0]) + struct.pack(">H", 0)
    blob += unicode_z(name)
    blob += bytes([0])
    blob += u32(2)
    blob += item_bytes
    return blob


def helper_bytes():
    make = base64.b64decode(MAKE_LAYER)
    fill = base64.b64decode(FILL_WHITE)
    items = plain_item("make", "erstellen", make) + plain_item("fill", "Fläche füllen", fill)
    return action_block(HELPER_NAME, items)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HAPE
    data = path.read_bytes()
    tree = parse_atn(data)
    names = [action["name"] for action in tree["actions"]]
    if HELPER_NAME in names:
        print(f"{path.name}: {HELPER_NAME!r} ist schon enthalten")
        return
    if tree["trailing"]:
        raise SystemExit(f"{path.name}: unparsed trailing bytes, not inserting")
    block = helper_bytes()
    end = tree["actions_end"]
    updated = data[:end] + block + data[end:]
    count_at = tree["count_offset"]
    count = struct.unpack_from(">I", updated, count_at)[0]
    updated = updated[:count_at] + u32(count + 1) + updated[count_at + 4 :]
    path.write_bytes(updated)
    check = parse_atn(updated)
    got = [action["name"] for action in check["actions"]]
    if HELPER_NAME not in got or check["trailing"]:
        raise SystemExit(f"insert did not parse cleanly: {got} trailing={check['trailing']}")
    print(f"{path.name}: {HELPER_NAME!r} ergänzt, Aktionen jetzt {got}")


if __name__ == "__main__":
    main()
