import glob, json, os, shutil, sys

KINDS = ("machine", "process", "filament")


def _first_existing(paths):
    for path in paths:
        if path and os.path.exists(os.path.expanduser(path)):
            return os.path.expanduser(path)
    return None


def config_root():
    candidates = [os.environ.get("BAMBU_STUDIO_CONFIG")]
    if sys.platform == "darwin":
        candidates.append("~/Library/Application Support/BambuStudio")
    elif sys.platform == "win32":
        candidates.append(os.path.join(os.environ.get("APPDATA", ""), "BambuStudio"))
    else:
        candidates += ["~/.config/BambuStudio", "~/.var/app/com.bambulab.BambuStudio/config/BambuStudio"]
    root = _first_existing(candidates)
    if not root or not os.path.isdir(os.path.join(root, "system", "BBL")):
        sys.exit("Bambu Studio profiles not found. Start Bambu Studio once, or set BAMBU_STUDIO_CONFIG "
                 "to the folder that contains system/BBL.")
    return root


def binary():
    candidates = [os.environ.get("BAMBU_STUDIO_BIN")]
    if sys.platform == "darwin":
        candidates += ["/Applications/BambuStudio.app/Contents/MacOS/BambuStudio",
                       "~/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"]
    elif sys.platform == "win32":
        candidates.append(os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Bambu Studio", "bambu-studio.exe"))
    else:
        candidates += [shutil.which("bambu-studio"), shutil.which("BambuStudio"), "/usr/bin/bambu-studio"]
    found = _first_existing(candidates)
    if not found:
        sys.exit("Bambu Studio binary not found. Set BAMBU_STUDIO_BIN to its full path.")
    return found


def preset_dirs(kind):
    root = config_root()
    return [f"{root}/user/*/{kind}", f"{root}/user/*/{kind}/base", f"{root}/system/BBL/{kind}"]


def find(name, kind):
    for base in preset_dirs(kind):
        hits = glob.glob(f"{base}/{glob.escape(name)}.json")
        if hits:
            return hits[0]
    return None


def chain(name, kind):
    presets = []
    while name:
        path = find(name, kind)
        if not path:
            sys.exit(f"preset not found: {kind}/{name} (list the names with find_presets.py)")
        with open(path, encoding="utf-8") as f:
            presets.append(json.load(f))
        name = presets[-1].get("inherits")
    return presets


def flatten(name, kind):
    presets = chain(name, kind)
    merged = {}
    for preset in reversed(presets):
        for template in preset.get("include", []):
            merged.update(chain(template, kind)[0])
        merged.update(preset)
    for key in ("inherits", "include"):
        merged.pop(key, None)
    merged.update({"name": presets[0]["name"], "type": kind})
    return merged


def compatible_printers(name, kind):
    if not find(name, kind):
        return None
    for preset in chain(name, kind):
        if preset.get("compatible_printers"):
            return preset["compatible_printers"]
    return None


def instantiated(kind):
    seen = {}
    for base in preset_dirs(kind):
        for path in sorted(glob.glob(f"{base}/*.json")):
            with open(path, encoding="utf-8") as f:
                preset = json.load(f)
            is_user = f"{os.sep}user{os.sep}" in path
            if preset.get("instantiation") == "true" or (is_user and preset.get("inherits")):
                seen.setdefault(preset.get("name") or os.path.basename(path)[:-5], is_user)
    return seen


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) == 2 else ""
    if what == "binary":
        print(binary())
    elif what == "profiles":
        print(config_root())
    else:
        sys.exit("usage: studio.py binary|profiles")
