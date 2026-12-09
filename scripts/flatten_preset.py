import json, os, sys

import studio

USAGE = """usage:
  flatten_preset.py printer  "<machine preset>" <out dir>   machine + its default process and filament
  flatten_preset.py machine|process|filament "<preset name>" <out dir>"""


def write(name, kind, out_dir):
    path = os.path.join(out_dir, f"{name}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(studio.flatten(name, kind), f, indent=1)
    return path


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in studio.KINDS + ("printer",) or not sys.argv[2].strip():
        sys.exit(USAGE)
    kind, name = sys.argv[1:3]
    out_dir = os.path.abspath(sys.argv[3])
    os.makedirs(out_dir, exist_ok=True)
    if kind != "printer":
        print(write(name, kind, out_dir))
        sys.exit(0)
    machine = studio.flatten(name, "machine")
    paths = [write(name, "machine", out_dir),
             write(machine["default_print_profile"], "process", out_dir),
             write(machine["default_filament_profile"][0], "filament", out_dir)]
    for label, path in zip(("machine: ", "process: ", "filament:"), paths):
        print(f"{label} {path}")
    print(f'paste into the slice command:\n  --load-settings "{paths[0]};{paths[1]}" --load-filaments "{paths[2]}"')
