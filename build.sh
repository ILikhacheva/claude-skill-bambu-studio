#!/bin/bash
# usage: ./build.sh check (personal-data gate only) or ./build.sh (gate, then release ZIP)
set -euo pipefail
cd "$(dirname "$0")"
git ls-files -co --exclude-standard -z | python3 -c '
import os, re, sys
patterns = [p for p in open("personal-patterns.txt").read().splitlines() if p] if os.path.exists("personal-patterns.txt") else []
bad = []
for path in sys.stdin.read().split("\0"):
    if not path:
        continue
    raw = open(path, "rb").read()
    binary = b"\0" in raw[:8192]
    text = raw.decode("latin-1" if binary else "utf-8", errors="replace")
    for n, line in enumerate(text.splitlines(), 1):
        hits = [p for p in patterns if re.search(p, line, re.I)]
        if not binary and re.search("[\u0400-\u04FF]", line):
            hits.append("cyrillic")
        if hits:
            bad.append(f"{path}:{n}: {hits}")
print("\n".join(bad))
sys.exit(1 if bad else 0)
'
echo "gate OK"
[ "${1:-}" = check ] && exit 0
VERSION=$(sed -n 's/^## \([0-9][0-9.]*\).*/\1/p' CHANGELOG.md | head -1)
OUT="dist/bambu-studio-cli-skill-$VERSION.zip"
STAGE=$(mktemp -d)
trap 'rm -rf "$STAGE"' EXIT
mkdir "$STAGE/bambu-studio-cli"
cp -R SKILL.md references scripts sample README.md CHANGELOG.md LICENSE "$STAGE/bambu-studio-cli/"
find "$STAGE" \( -name __pycache__ -o -name .DS_Store \) -prune -exec rm -rf {} +
mkdir -p dist; rm -f "$OUT"
(cd "$STAGE" && zip -qr -X "$OLDPWD/$OUT" .)
unzip -l "$OUT"
echo "OK $OUT"
