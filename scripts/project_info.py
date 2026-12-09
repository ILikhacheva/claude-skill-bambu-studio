import json, sys, zipfile
import xml.etree.ElementTree as ET

SETTINGS = "Metadata/project_settings.config"
OBJECTS = "Metadata/model_settings.config"


def as_list(value):
    return value if isinstance(value, list) else [value]


def object_slots(archive):
    if OBJECTS not in archive.namelist():
        return []
    found = []
    for obj in ET.fromstring(archive.read(OBJECTS)).iter("object"):
        meta = {m.get("key"): m.get("value") for m in obj.findall("metadata")}
        found.append((meta.get("name", "?"), meta.get("extruder", "?")))
    return found


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: project_info.py /abs/project.3mf")
    with zipfile.ZipFile(sys.argv[1]) as archive:
        if SETTINGS not in archive.namelist():
            sys.exit("no project settings inside: this 3MF is a bare model, use recipe A")
        cfg = json.loads(archive.read(SETTINGS))
        objects = object_slots(archive)
    print(f"printer model:  {cfg.get('printer_model')}")
    print(f"machine preset: {cfg.get('printer_settings_id')}")
    print(f"process preset: {cfg.get('print_settings_id')}")
    print(f"bed type:       {cfg.get('curr_bed_type')}")
    changed = [group for group in as_list(cfg.get("different_settings_to_system", [])) if group]
    print(f"settings the author changed from stock: {' | '.join(changed) or 'none'}")
    slots = as_list(cfg.get("filament_settings_id", []))
    types = as_list(cfg.get("filament_type", []))
    print(f"filament slots: {len(slots)} (--load-filaments takes one entry per slot, in this order)")
    for i, name in enumerate(slots):
        print(f"  slot {i + 1}: {name} [{types[i] if i < len(types) else '?'}]")
    for name, slot in objects:
        print(f"object '{name}' is assigned to slot {slot} (painted colours and modifier parts are not listed)")
    print("recipe B if the printer model is the owner's, recipe C otherwise")
