#!/usr/bin/env python3
"""Check both shipped action files without opening Photoshop.

Exit 0 when the files match the layout this repo publishes.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atn_parse import parse_atn

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "TOON ARTIST 2027.atn"
HAPE = ROOT / "TOON ARTIST 2027 2.atn"


def enums(obj, found=None):
    if found is None:
        found = []
    if isinstance(obj, dict):
        if "type" in obj and "value" in obj and not isinstance(obj["value"], (dict, list)):
            found.append((obj.get("type"), obj.get("value")))
        for value in obj.values():
            enums(value, found)
    elif isinstance(obj, list):
        for value in obj:
            enums(value, found)
    return found


def descriptor_text(obj, found=None):
    if found is None:
        found = []
    if isinstance(obj, dict):
        for value in obj.values():
            descriptor_text(value, found)
    elif isinstance(obj, list):
        for value in obj:
            descriptor_text(value, found)
    elif isinstance(obj, str):
        found.append(obj)
    return found


def require(errors, ok, message):
    if not ok:
        errors.append(message)


def check_stop(errors, items, label):
    dialogs = [item for item in items if item["with_dialog"]]
    require(
        errors,
        len(dialogs) == 1 and dialogs[0]["index"] == len(items) - 1,
        f"{label}: nur der letzte Schritt darf einen Dialog haben",
    )
    stop = items[-1]
    texts = descriptor_text(stop["descriptor"])
    require(
        errors,
        stop["event"] == "stop" and "Render Completed." in texts,
        f"{label}: letzter Schritt ist nicht Anhalten „Render Completed.“",
    )


def check_enabled(errors, items, label):
    off = [item["index"] for item in items if not item["enabled"]]
    require(errors, not off, f"{label}: ausgeschaltete Schritte {off[:12]}")


def action_named(tree, name):
    for action in tree["actions"]:
        if action["name"] == name:
            return action
    return None


def check_original(errors, tree):
    require(errors, tree["set"] == "Toon Artist - Photoshop Action", "Original: falscher Gruppenname")
    require(errors, tree["trailing"] == 0, "Original: Datei bricht mitten in einem Schritt ab")
    require(errors, tree["sidecar"] is not None, "Original: Photoshop-Sidecar fehlt")
    action = action_named(tree, "TOON ARTIST")
    require(errors, action is not None and len(tree["actions"]) == 1, "Original: Aktion „TOON ARTIST“ fehlt")
    if action is None:
        return None
    items = action["items"]
    require(errors, len(items) == 997, f"Original: {len(items)} Schritte, erwartet 997")
    check_enabled(errors, items, "Original")
    check_stop(errors, items, "Original")
    require(
        errors,
        items[3]["event"] == "selectAllLayers",
        "Original: Schritt 3 ist nicht „Alle Ebenen auswählen“",
    )
    require(
        errors,
        ("UsrM", "RvlS") in enums(items[512]["descriptor"]),
        "Original: Schritt 512 ist nicht mehr die Auswahl-Maske",
    )
    require(
        errors,
        sum(item["event"] == "oilPaint" for item in items) == 19,
        "Original: Ölfarbe-Schritte fehlen",
    )
    return items


def reference_name(forms, class_id):
    for form in forms:
        if form.get("form") == "name" and form.get("class") == class_id:
            return form.get("value")
    return None


def check_conditional(errors, item):
    require(errors, item["event"] == "conditional", "Hape: erster Schritt ist keine Bedingung")
    desc = item["descriptor"] or {}
    pairs = enums(desc)
    require(errors, ("Cndt", "Lyrs") in pairs, "Hape: Bedingung ist nicht „Dokument hat Ebenen“")
    else_ref = None
    for entry in desc.get("items", []):
        if entry.get("key") == "else":
            else_ref = entry.get("value")
    require(errors, isinstance(else_ref, list), "Hape: Sonst-Zweig fehlt")
    if isinstance(else_ref, list):
        require(
            errors,
            reference_name(else_ref, "Actn") == "Fokus ganze Fläche",
            "Hape: Sonst-Zweig ruft nicht „Fokus ganze Fläche“ auf",
        )
        require(
            errors,
            reference_name(else_ref, "ASet") == "Toon Artist - Hape",
            "Hape: Sonst-Zweig sucht die falsche Aktionsgruppe",
        )


def check_helper(errors, action):
    require(errors, action is not None, "Hape: Aktion „Fokus ganze Fläche“ fehlt in der Datei")
    if action is None:
        return
    items = action["items"]
    require(errors, len(items) == 2, f"Hape: Hilfsaktion hat {len(items)} Schritte, erwartet 2")
    if len(items) != 2:
        return
    check_enabled(errors, items, "Hilfsaktion")
    require(errors, items[0]["event"] == "make", "Hilfsaktion: erster Schritt erzeugt keine Ebene")
    require(errors, items[1]["event"] == "fill", "Hilfsaktion: zweiter Schritt ist keine Füllung")
    require(
        errors,
        ("FlCn", "Wht ") in enums(items[1]["descriptor"]),
        "Hilfsaktion: Füllung ist nicht Weiß",
    )


def check_splice(errors, items):
    if len(items) < 516:
        require(errors, False, "Hape: zu wenig Schritte für die Masken-Ersetzung")
        return
    require(
        errors,
        ("Ordn", "None") in enums(items[512]["descriptor"]),
        "Hape: vor der Linien-Maske wird die Auswahl nicht aufgehoben",
    )
    require(
        errors,
        ("UsrM", "RvlA") in enums(items[513]["descriptor"]),
        "Hape: die Linien-Maske wird nicht als alles einblenden angelegt",
    )
    require(
        errors,
        ("Chnl", "Msk ") in enums(items[514]["descriptor"]),
        "Hape: die Maske wird danach nicht ausgewählt",
    )
    require(errors, items[515]["event"] == "applyImageEvent", "Hape: Bildberechnungen fehlen")
    apply_pairs = enums(items[515]["descriptor"])
    require(errors, ("Clcn", "Nrml") in apply_pairs, "Hape: Bildberechnungen sind nicht Normal")
    # Preserve transparency must stay off, or black pixels stay white in the mask.
    prst = None
    for entry in items[515]["descriptor"]["items"]:
        if entry["key"] == "With":
            for inner in entry["value"]["items"]:
                if inner["key"] == "PrsT":
                    prst = inner["value"]
    require(errors, prst is False, "Hape: Bildberechnungen behalten Transparenz")


def layer_names(item):
    names = []

    def walk(obj):
        if isinstance(obj, dict):
            if obj.get("form") == "name" and isinstance(obj.get("value"), str):
                names.append(obj["value"])
            for value in obj.values():
                walk(value)
        elif isinstance(obj, list):
            for value in obj:
                walk(value)

    walk(item.get("descriptor"))
    return names


def check_alignment(errors, original_items, hape_items):
    original_events = [item["event"] for item in original_items]
    hape_events = [item["event"] for item in hape_items]
    # Four cleanup steps sit in front of the final stop.
    head_ok = hape_events[1:512] == original_events[0:511]
    tail_ok = hape_events[516:-5] == original_events[513:-1]
    require(
        errors,
        head_ok and tail_ok,
        "Hape: der Ablauf weicht außerhalb der Fokus-Bedingung, der Linien-Maske und des Abschlusses vom Original ab",
    )


def check_finish(errors, items):
    finish = items[-5:-1]
    require(errors, len(finish) == 4, "Hape: Abschluss-Schritte fehlen")
    if len(finish) != 4:
        return
    require(
        errors,
        finish[0]["event"] == "collapseAllGroupsEvent",
        "Hape: die Gruppen werden am Ende nicht geschlossen",
    )
    hidden = [layer_names(item) for item in finish[1:]]
    require(
        errors,
        [item["event"] for item in finish[1:]] == ["hide", "hide", "hide"],
        "Hape: am Ende werden nicht drei Ebenen ausgeblendet",
    )
    require(
        errors,
        hidden == [["Replace with your text"], ["Post FX"], ["FG FX"]],
        f"Hape: ausgeblendet wird {hidden}, erwartet Textebene, Post FX, FG FX",
    )


def check_hape(errors, tree, original_items):
    require(errors, tree["set"] == "Toon Artist - Hape", "Hape: falscher Gruppenname")
    require(errors, tree["trailing"] == 0, "Hape: Datei bricht mitten in einem Schritt ab")
    require(errors, tree["sidecar"] is not None, "Hape: Photoshop-Sidecar fehlt")
    main = action_named(tree, "TOON ARTIST 2")
    helper = action_named(tree, "Fokus ganze Fläche")
    require(errors, main is not None, "Hape: Aktion „TOON ARTIST 2“ fehlt")
    check_helper(errors, helper)
    if main is None:
        return
    items = main["items"]
    require(errors, len(items) == 1004, f"Hape: {len(items)} Schritte, erwartet 1004")
    check_enabled(errors, items, "Hape")
    check_stop(errors, items, "Hape")
    check_conditional(errors, items[0])
    check_splice(errors, items)
    check_finish(errors, items)
    require(
        errors,
        sum(item["event"] == "oilPaint" for item in items) == 19,
        "Hape: Ölfarbe-Schritte fehlen",
    )
    require(
        errors,
        "focus" in descriptor_text(items),
        "Hape: die Ebene „focus“ kommt im Ablauf nicht vor",
    )
    if original_items is not None and len(items) == 1004 and len(original_items) == 997:
        check_alignment(errors, original_items, items)


def report(path, tree):
    names = ", ".join(
        f"{action['name']} ({len(action['items'])} Schritte)" for action in tree["actions"]
    )
    side = tree["sidecar"]
    side_txt = f", Sidecar {side['length']} Bytes" if side else ""
    print(f"OK  {path.name}: Gruppe {tree['set']!r}, {names}{side_txt}")


def main():
    errors = []
    missing = [path.name for path in (ORIGINAL, HAPE) if not path.is_file()]
    if missing:
        print("Fehlt: " + ", ".join(missing))
        return 1
    original = parse_atn(ORIGINAL.read_bytes())
    hape = parse_atn(HAPE.read_bytes())
    original_items = check_original(errors, original)
    check_hape(errors, hape, original_items)
    if errors:
        print("Nicht vollständig:")
        for error in errors:
            print(f"- {error}")
        return 1
    report(ORIGINAL, original)
    report(HAPE, hape)
    print("Beide Aktionen sind vollständig.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
