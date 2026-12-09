import json, os, sys

import studio

SHOWN = ("printer_settings_id", "print_settings_id", "curr_bed_type", "layer_height", "wall_loops",
         "sparse_infill_density", "enable_support", "support_type", "support_style",
         "support_on_build_plate_only", "brim_type", "brim_width", "chamber_temperatures")
EPS = 0.01
PLATE_PITCH = 1.2
# the generic start G-code is 577 characters, the shortest real one (P1P) is 6467
MIN_START_GCODE = 2000


def read_gcode_config(path):
    cfg = {}
    with open(path, errors="replace") as f:
        for line in f:
            if line.startswith("; CONFIG_BLOCK_END"):
                break
            if line.startswith("; model printing time"):
                cfg["_time"] = line[2:].strip()
            elif line.startswith("; ") and " = " in line:
                key, value = line[2:].split(" = ", 1)
                cfg[key] = value.strip()
    return cfg


def quoted_list(value):
    return [item.strip().strip('"') for item in value.split(";")] if value else []


def bed_limits(cfg):
    points = [p.split("x") for p in cfg.get("printable_area", "").split(",") if "x" in p]
    if not points:
        return None
    return max(float(p[0]) for p in points), max(float(p[1]) for p in points), float(cfg.get("printable_height", 0))


def object_problems(obj, limits):
    b, name = obj["bbox"], obj["name"]
    problems = []
    if abs(b["z"]) > EPS:
        problems.append(f"{name}: bottom at z={b['z']:.2f}, not on the bed (add --ensure-on-bed)")
    if limits:
        max_x, max_y, max_z = limits
        # plates 2+ are reported in project coordinates, laid out on a grid with a 20% gap
        x = b["x"] - round((b["x"] + b["width"] / 2 - max_x / 2) / (PLATE_PITCH * max_x)) * PLATE_PITCH * max_x
        y = b["y"] - round((b["y"] + b["depth"] / 2 - max_y / 2) / (PLATE_PITCH * max_y)) * PLATE_PITCH * max_y
        if x < -EPS or y < -EPS or x + b["width"] > max_x + EPS or y + b["depth"] > max_y + EPS:
            problems.append(f"{name}: footprint {b['width']:.1f}x{b['depth']:.1f} at ({x:.1f},{y:.1f}) is outside the {max_x:g}x{max_y:g} bed")
        if b["height"] > max_z + EPS:
            problems.append(f"{name}: height {b['height']:.1f} exceeds {max_z:g}")
    return problems


def filament_verdict(preset, machines):
    made_for = studio.compatible_printers(preset, "filament")
    if made_for is None:
        return "not checked: preset is not among the installed ones"
    if machines & set(made_for):
        return "made for this printer"
    return None


def check_plate(out_dir, plate, want_printer):
    cfg = read_gcode_config(os.path.join(out_dir, f"plate_{plate['id']}.gcode"))
    grams = {f["id"]: f["total_used_g"] for f in plate["filaments"]}
    times = plate["feature_type_times"]
    support = times.get("Support", 0) + times.get("Support interface", 0)
    objects = plate.get("objects", [])
    presets = quoted_list(cfg.get("filament_settings_id", ""))
    machines = {cfg.get("printer_settings_id", "")} | set(quoted_list(cfg.get("inherits_group", ""))[-1:])
    problems = []
    if cfg.get("printer_model") != want_printer:
        problems.append(f"printer_model is '{cfg.get('printer_model', '')}', not '{want_printer}': wrong or missing printer preset")
    if len(cfg.get("machine_start_gcode", "")) < MIN_START_GCODE:
        problems.append("generic start G-code: machine preset lost its include templates, total time is short")
    if sum(grams.values()) <= 0:
        problems.append("filament weight is 0 g: filament preset has no density (inheritance not flattened)")
    if not objects:
        problems.append("result.json lists no objects, bed fit cannot be checked (do not pass --arrange 0)")
    for obj in objects:
        problems += object_problems(obj, bed_limits(cfg))

    print(f"plate {plate['id']}: {cfg.get('_time', 'time unknown')}")
    for slot, g in grams.items():
        preset = presets[slot - 1] if 0 < slot <= len(presets) and presets[slot - 1] else ""
        verdict = filament_verdict(preset, machines) if preset else "no filament preset"
        print(f"  slot {slot}: {g:.1f} g, {preset or '-'} ({verdict or 'MADE FOR ANOTHER PRINTER'})")
        if preset and verdict is None:
            problems.append(f"slot {slot} uses filament preset '{preset}', which is not made for {cfg.get('printer_settings_id')}: "
                            "pass a preset for this printer in that position of --load-filaments")
    print(f"  support lines: {support / 60:.0f} min (full cost of supports = difference against a slice without them)")
    for obj in objects:
        b = obj["bbox"]
        print(f"  placed footprint of {obj['name']}: {b['width']:.1f} x {b['depth']:.1f} x {b['height']:.1f} "
              "(differs from --info size when arrange rotated the part)")
    if cfg.get("extruder_printable_area"):
        print("  two-nozzle printer: each nozzle reaches less than the full bed, see references/printers.md")
    if plate.get("warning_message"):
        print(f"  slicer warning: {plate['warning_message']}")
    print("  " + "; ".join(f"{k}={cfg.get(k, '?')}" for k in SHOWN))
    for p in problems:
        print(f"  FAIL {p}")
    return not problems


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit('usage: slice_check.py <outputdir of the slice> "<printer model, e.g. Bambu Lab A1 mini>"')
    out_dir, want_printer = sys.argv[1:]
    result_path = os.path.join(out_dir, "result.json")
    if not os.path.exists(result_path):
        sys.exit(f"FAIL no result.json in {out_dir}: the slicer did not run there (check --outputdir and log.txt)")
    with open(result_path, encoding="utf-8") as f:
        result = json.load(f)
    if result["return_code"] != 0:
        sys.exit(f"FAIL slicer returned {result['return_code']}: {result['error_string']} (see references/cli-reference.md, return codes)")
    verdicts = [check_plate(out_dir, plate, want_printer) for plate in result.get("sliced_plates", [])]
    if not verdicts:
        sys.exit("FAIL result.json has no sliced plates: this was not a --slice run")
    print("PASS" if all(verdicts) else "FAIL: numbers above are not usable")
    sys.exit(0 if all(verdicts) else 1)
