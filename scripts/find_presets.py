import sys

import studio

USAGE = """usage:
  find_presets.py                                   list machine presets
  find_presets.py "<machine preset>" [filter]       process and filament presets made for that machine
                                                    (filter: case-insensitive substring, e.g. PETG)"""


def machine_names(name):
    return {preset["name"] for preset in studio.chain(name, "machine") if preset.get("name")}


def list_machines():
    for name, is_user in sorted(studio.instantiated("machine").items()):
        model = studio.flatten(name, "machine").get("printer_model", "?")
        print(f"{name}{'  (user preset)' if is_user else ''}  [printer model: {model}]")


def list_compatible(machine, needle):
    preset = studio.flatten(machine, "machine")
    accepted = machine_names(machine)
    defaults = {"process": preset.get("default_print_profile"), "filament": (preset.get("default_filament_profile") or [None])[0]}
    print(f"printer model: {preset.get('printer_model')}")
    print(f"bed corners: {','.join(preset.get('printable_area', []))}; height: {preset.get('printable_height')}")
    for key in ("bed_exclude_area", "extruder_printable_area", "extruder_printable_height"):
        if preset.get(key):
            print(f"{key}: {'; '.join(preset[key])}")
    for kind in ("process", "filament"):
        names = [name for name in sorted(studio.instantiated(kind))
                 if accepted & set(studio.compatible_printers(name, kind) or [])
                 and needle.lower() in name.lower()]
        print(f"\n{kind} presets ({len(names)}):")
        for name in names:
            print(f"  {name}{'  (default)' if name == defaults[kind] else ''}")


if __name__ == "__main__":
    if len(sys.argv) > 3 or "-h" in sys.argv or "--help" in sys.argv:
        sys.exit(USAGE)
    if len(sys.argv) == 1:
        list_machines()
    else:
        list_compatible(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else "")
