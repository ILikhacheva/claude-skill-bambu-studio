#!/bin/bash
# Usage: ./build.sh check   scan every file git would publish for personal data
#        ./build.sh         scan, then build the release ZIP into dist/
set -euo pipefail
cd "$(dirname "$0")"
# personal-data gate: extend personal-patterns.txt (local, gitignored), never weaken it
git ls-files -co --exclude-standard -z | python3 -c '
import re, sys
patterns = [p for p in open("personal-patterns.txt").read().splitlines() if p]
bad = []
for path in sys.stdin.read().split("\0"):
    if not path:
        continue
    text = open(path, errors="replace").read()
    for n, line in enumerate(text.splitlines(), 1):
        hits = [p for p in patterns if re.search(p, line, re.I)]
        if re.search("[\u0400-\u04FF]", line):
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
