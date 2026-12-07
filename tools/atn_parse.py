#!/usr/bin/env python3
"""Read a Photoshop action file (.atn, version 16).

Photoshop 2027 appends a block named "Aktion-Sidecar" after the actions.
That block is not part of the action count. Dictionary labels are MacRoman.
"""

import struct
import sys
from pathlib import Path


class Reader:
    def __init__(self, data: bytes):
        self.data = data
        self.o = 0

    def remaining(self):
        return len(self.data) - self.o

    def u8(self):
        v = self.data[self.o]
        self.o += 1
        return v

    def u16(self):
        v = struct.unpack_from(">H", self.data, self.o)[0]
        self.o += 2
        return v

    def i32(self):
        v = struct.unpack_from(">i", self.data, self.o)[0]
        self.o += 4
        return v

    def u32(self):
        v = struct.unpack_from(">I", self.data, self.o)[0]
        self.o += 4
        return v

    def i64(self):
        v = struct.unpack_from(">q", self.data, self.o)[0]
        self.o += 8
        return v

    def f64(self):
        v = struct.unpack_from(">d", self.data, self.o)[0]
        self.o += 8
        return v

    def raw(self, n):
        b = self.data[self.o : self.o + n]
        if len(b) != n:
            raise EOFError(f"need {n} at {self.o}, have {len(b)}")
        self.o += n
        return b

    def unicode(self):
        n = self.u32()
        raw = self.raw(n * 2)
        s = raw.decode("utf-16-be", errors="replace")
        if s.endswith("\x00"):
            s = s[:-1]
        return s

    def ident(self):
        n = self.u32()
        if n == 0:
            return self.raw(4).decode("latin1")
        return self.raw(n).decode("latin1", errors="replace")

    def mac_roman(self):
        n = self.u32()
        return self.raw(n).decode("mac_roman", errors="replace")


def read_value(r: Reader, typ: str):
    if typ == "bool":
        return bool(r.u8())
    if typ == "long":
        return r.i32()
    if typ == "comp":
        return r.i64()
    if typ == "doub":
        return r.f64()
    if typ == "UntF":
        unit = r.raw(4).decode("latin1")
        return {"unit": unit, "value": r.f64()}
    if typ == "enum":
        return {"type": r.ident(), "value": r.ident()}
    if typ == "TEXT":
        return r.unicode()
    if typ in ("alis", "tdta", "Pth ", "objT"):
        n = r.u32()
        blob = r.raw(n)
        return {"len": n, "hex_head": blob[:48].hex()}
    if typ in ("Objc", "GlbO"):
        return read_descriptor(r)
    if typ in ("type", "GlbC"):
        return {"name": r.unicode(), "class": r.ident()}
    if typ == "ObAr":
        items_count = r.u32()
        body = read_descriptor(r)
        body["items_count"] = items_count
        return body
    if typ == "VlLs":
        n = r.u32()
        items = []
        for _ in range(n):
            it = r.raw(4).decode("latin1")
            items.append({"type": it, "value": read_value(r, it)})
        return items
    if typ == "obj ":
        return read_reference(r)
    raise NotImplementedError(f"unknown type {typ!r} at {r.o}")


def read_reference(r: Reader):
    n = r.u32()
    forms = []
    for _ in range(n):
        form = r.raw(4).decode("latin1")
        if form == "prop":
            forms.append(
                {"form": form, "name": r.unicode(), "class": r.ident(), "key": r.ident()}
            )
        elif form == "Clss":
            forms.append({"form": form, "name": r.unicode(), "class": r.ident()})
        elif form == "Enmr":
            forms.append(
                {
                    "form": form,
                    "name": r.unicode(),
                    "class": r.ident(),
                    "type": r.ident(),
                    "value": r.ident(),
                }
            )
        elif form == "rele":
            forms.append(
                {"form": form, "name": r.unicode(), "class": r.ident(), "offset": r.u32()}
            )
        elif form == "Idnt":
            forms.append(
                {"form": form, "name": r.unicode(), "class": r.ident(), "id": r.i32()}
            )
        elif form == "indx":
            forms.append(
                {"form": form, "name": r.unicode(), "class": r.ident(), "index": r.i32()}
            )
        elif form == "name":
            forms.append(
                {
                    "form": form,
                    "name": r.unicode(),
                    "class": r.ident(),
                    "value": r.unicode(),
                }
            )
        else:
            raise NotImplementedError(f"ref form {form!r} at {r.o}")
    return forms


def read_descriptor(r: Reader):
    name = r.unicode()
    class_id = r.ident()
    count = r.u32()
    items = []
    for _ in range(count):
        key = r.ident()
        typ = r.raw(4).decode("latin1")
        try:
            val = read_value(r, typ)
        except NotImplementedError:
            raise NotImplementedError(
                f"type {typ!r} key {key!r} class {class_id!r} name {name!r} at {r.o}"
            )
        items.append({"key": key, "type": typ, "value": val})
    return {"name": name, "class": class_id, "items": items}


def _read_action(r: Reader):
    function_key = r.u16()
    shift = bool(r.u8())
    command = bool(r.u8())
    color = r.u16()
    name = r.unicode()
    expanded = bool(r.u8())
    n_items = r.u32()
    items = []
    for i in range(n_items):
        start = r.o
        expanded_i = bool(r.u8())
        enabled = bool(r.u8())
        with_dialog = bool(r.u8())
        dialog_options = r.u8()
        kind = r.raw(4).decode("latin1")
        if kind == "TEXT":
            event = r.ident()
        elif kind == "long":
            event = r.raw(4).decode("latin1")
        else:
            raise SystemExit(f"bad event kind {kind!r} at {start}")
        dictionary = r.mac_roman()
        flag = r.i32()
        descriptor = None
        if flag == -1:
            descriptor = read_descriptor(r)
        elif flag != 0:
            raise SystemExit(f"bad descriptor flag {flag} at {r.o}")
        items.append(
            {
                "index": i,
                "enabled": enabled,
                "expanded": expanded_i,
                "with_dialog": with_dialog,
                "dialog_options": dialog_options,
                "event": event,
                "event_kind": kind,
                "dictionary": dictionary,
                "descriptor": descriptor,
                "offset": start,
            }
        )
    return {
        "name": name,
        "function_key": function_key,
        "shift": shift,
        "command": command,
        "color": color,
        "expanded": expanded,
        "items": items,
    }


def parse_atn(data: bytes):
    r = Reader(data)
    version = r.u32()
    if version != 16:
        raise SystemExit(f"unsupported version {version}")
    set_name = r.unicode()
    expanded = bool(r.u8())
    count_offset = r.o
    n_actions = r.u32()
    actions = [_read_action(r) for _ in range(n_actions)]
    actions_end = r.o
    sidecar = None
    trailing = r.remaining()
    if trailing:
        mark = Reader(data)
        mark.o = actions_end
        try:
            label = mark.unicode()
        except (EOFError, UnicodeError):
            label = ""
        if label == "Aktion-Sidecar":
            sidecar = {
                "label": label,
                "offset": actions_end,
                "length": len(data) - actions_end,
            }
            trailing = 0
    return {
        "version": version,
        "set": set_name,
        "expanded": expanded,
        "count_offset": count_offset,
        "action_count": n_actions,
        "actions_end": actions_end,
        "trailing": trailing,
        "sidecar": sidecar,
        "actions": actions,
    }


def summarize(tree):
    side = tree["sidecar"]
    side_txt = (
        f"sidecar={side['label']!r} {side['length']} bytes"
        if side
        else "sidecar=none"
    )
    print(
        f"SET: {tree['set']!r}  actions={tree['action_count']}  "
        f"trailing={tree['trailing']}  {side_txt}"
    )
    for action in tree["actions"]:
        print(f"\n== ACTION: {action['name']!r}  steps={len(action['items'])}")
        for item in action["items"]:
            en = "ON " if item["enabled"] else "off"
            dlg = "DLG" if item["with_dialog"] else "   "
            print(
                f"  {item['index']:03d} {en} {dlg} "
                f"{item['dictionary']!r:30} event={item['event']!r}"
            )


def main():
    path = Path(sys.argv[1])
    summarize(parse_atn(path.read_bytes()))


if __name__ == "__main__":
    main()
