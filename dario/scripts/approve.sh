#!/usr/bin/env bash
# Flip translations from `status: draft` to `status: approved` — run ONLY after the original author's permission
# to publish the Chinese full texts has been verified and recorded.
#
#   scripts/approve.sh all                                  # all 7 essays/posts
#   scripts/approve.sh machines-of-loving-grace [slug …]    # one or more by slug (or essay/<slug>, post/<slug>)
#   scripts/approve.sh all && scripts/publish.sh            # approve + deploy
#
# Edits only the `status:` line in the front matter of content/{essay,post}/<slug>.zh.md. Then runs a build to make
# sure every approved file renders (non-empty body, footnotes, anchors). Nothing is pushed by this script.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 1 ] || { sed -n '2,10p' "$0"; exit 2; }
files=()
if [ "$1" = all ]; then
  for f in content/essay/*.zh.md content/post/*.zh.md; do files+=("$f"); done
else
  for s in "$@"; do
    s=${s%.zh.md}; s=${s#content/}
    if [ -f "content/$s.zh.md" ]; then files+=("content/$s.zh.md")
    else
      m=$(ls content/essay/"$s".zh.md content/post/"$s".zh.md 2>/dev/null || true)
      [ -n "$m" ] || { echo "no content file for '$s'"; exit 1; }
      files+=($m)
    fi
  done
fi
for f in "${files[@]}"; do
  python3 - "$f" <<'PY'
import re, sys
p = sys.argv[1]; t = open(p, encoding='utf-8').read()
m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
if not m: sys.exit(f'{p}: no front matter')
fm = m.group(1)
if not re.search(r'(?m)^status:\s*\S+', fm): sys.exit(f'{p}: no status line')
old = re.search(r'(?m)^status:\s*(\S+)', fm).group(1)
fm2 = re.sub(r'(?m)^status:\s*\S+', 'status: approved', fm, count=1)
open(p, 'w', encoding='utf-8').write('---\n' + fm2 + '\n---\n' + t[m.end():])
print(f'{p}: status {old} -> approved')
PY
done
python3 build.py
