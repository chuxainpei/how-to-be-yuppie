#!/usr/bin/env bash
# One-command build + deploy for https://pkusi.com/darioamodei/
#
#   scripts/publish.sh              build → validate → copy into chuxainpei/pkusi:darioamodei/ → commit → push main → poll live
#   scripts/publish.sh --dry-run    everything up to and including the local commit; no push, no live polling
#   (--no-preview is accepted for compatibility; it is the only mode now: fixtures and /_preview/ are never deployed)
#
# Only site/darioamodei/ (the production build) is ever copied. site-private/ (python3 build.py --render-drafts,
# full draft bodies for local QA) is never served, copied or committed.
#
# Safety rails (each one aborts; none of them is ever bypassed with --force):
#   * build.py validation errors (broken internal links, footnote mismatches, missing front matter), including its
#     leak check: no sentence of a draft (unapproved) body may appear anywhere in the production build
#   * a /_preview/ route or any banned internal word (测试 预览 test preview fixture draft placeholder TODO lorem …) in the build
#   * a served-link crawl of the local build that is not all 200
#   * any staged change outside darioamodei/ in the pkusi repo
#   * local main not a fast-forward of origin/main (no force-push, ever)
#   * the live root page differing from main's index.html (the server has content that main does not:
#     the cron pull might then overwrite or fail) — override only after checking with the owner:
#     PKUSI_ALLOW_DIVERGED=1 scripts/publish.sh
# Env: PKUSI_REPO (default https://github.com/chuxainpei/pkusi.git), PKUSI_LIVE (default https://pkusi.com),
#      PKUSI_WORKTREE (default .deploy/pkusi), POLL_SECONDS (default 300)
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$(pwd)
REPO_URL=${PKUSI_REPO:-https://github.com/chuxainpei/pkusi.git}
LIVE=${PKUSI_LIVE:-https://pkusi.com}
WT=${PKUSI_WORKTREE:-$ROOT/.deploy/pkusi}
POLL=${POLL_SECONDS:-300}
DRY=0
for a in "$@"; do case $a in --dry-run) DRY=1;; --no-preview) ;; *) echo "unknown arg $a"; exit 2;; esac; done
BANNED='测试|预览|待授权|test|preview|fixture|draft|placeholder|TODO|lorem|internal note'
log(){ printf '\n== %s\n' "$*"; }
GITCA=(); [ -n "${SSL_CERT_FILE:-}" ] && GITCA=(-c "http.sslCAInfo=$SSL_CERT_FILE")

log "1/7 build"
python3 build.py
[ -e site/darioamodei/_preview ] && { echo "refusing: site/darioamodei/_preview exists"; exit 1; }
HITS=$(grep -rniE "$BANNED" site/darioamodei --include='*.html' --include='*.xml' --include='*.json' --include='*.txt' --include='*.css' --include='*.js' || true)
[ -z "$HITS" ] || { echo "refusing: banned internal words in the production build:"; echo "$HITS" | cut -c1-200; exit 1; }
echo "banned-word scan: 0 hits"

log "2/7 serve locally and crawl every link"
PORT=${PORT:-8799}
( cd site && exec python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 ) & SRV=$!
trap 'kill $SRV 2>/dev/null || true' EXIT
sleep 1
SEEDS=$(python3 -c "import json;print(' '.join('http://127.0.0.1:$PORT'+r for r in json.load(open('site/darioamodei/routes.json'))))")
python3 scripts/check_links.py $SEEDS http://127.0.0.1:$PORT/darioamodei/sitemap.xml > "$ROOT/qa/linkcheck_local.txt" || { tail -20 "$ROOT/qa/linkcheck_local.txt"; echo "link check failed"; exit 1; }
tail -1 "$ROOT/qa/linkcheck_local.txt"

log "3/7 sync the pkusi repo (fast-forward only)"
if [ ! -d "$WT/.git" ]; then mkdir -p "$(dirname "$WT")"; git "${GITCA[@]}" clone -q "$REPO_URL" "$WT"; fi
git -C "$WT" "${GITCA[@]}" fetch -q origin main
git -C "$WT" checkout -q main
git -C "$WT" merge -q --ff-only origin/main || { echo "local main is not a fast-forward of origin/main — stop"; exit 1; }
if [ -n "$(git -C "$WT" status --porcelain)" ]; then echo "worktree $WT has uncommitted changes — stop"; exit 1; fi

log "4/7 divergence check: live root vs main"
norm(){ python3 -c "
import re,sys;s=sys.stdin.read()
s=re.sub(r'<a [^>]*(?:/cdn-cgi/l/email-protection|mailto:)[^>]*>.*?</a>','',s,flags=re.S)   # Cloudflare e-mail obfuscation (any attr order)
s=re.sub(r'<span class=\"__cf_email__\"[^>]*>.*?</span>','',s,flags=re.S)
s=re.sub(r'<script[^>]*cloudflare[^>]*>.*?</script>','',s,flags=re.S)
s=re.sub(r'>[^<]*@[^<]*<','><',s)                                                    # plain addresses CF would rewrite
print(re.sub(r'\s+','',s))"; }
LIVE_H=$(curl -s -m 30 "$LIVE/" | norm | sha1sum | cut -c1-12)
MAIN_H=$(norm < "$WT/index.html" | sha1sum | cut -c1-12)
if [ "$LIVE_H" != "$MAIN_H" ]; then
  echo "live $LIVE/ ($LIVE_H) differs from main:index.html ($MAIN_H): the server has changes that are not on main."
  if [ "${PKUSI_ALLOW_DIVERGED:-0}" != 1 ]; then echo "stop (set PKUSI_ALLOW_DIVERGED=1 only after the owner confirms the server pull is safe)"; exit 3; fi
  echo "PKUSI_ALLOW_DIVERGED=1 set — continuing"
fi
if [ -e "$WT/darioamodei" ] && [ ! -f "$WT/darioamodei/routes.json" ]; then echo "$WT/darioamodei exists and is not ours — stop"; exit 1; fi

log "5/7 copy site/darioamodei → repo/darioamodei and commit"

rm -rf "$WT/darioamodei" && cp -a site/darioamodei "$WT/darioamodei"
git -C "$WT" add -A darioamodei
OUTSIDE=$(git -C "$WT" diff --cached --name-only | grep -v '^darioamodei/' || true)
[ -z "$OUTSIDE" ] || { echo "refusing: staged changes outside darioamodei/:"; echo "$OUTSIDE"; exit 1; }
if git -C "$WT" diff --cached --quiet; then echo "nothing changed in darioamodei/"; else
  LOGIN=${GIT_LOGIN:-chuxainpei}; UID_=${GIT_UID:-190349437}
  git -C "$WT" -c user.name="$LOGIN" -c user.email="$UID_+$LOGIN@users.noreply.github.com" \
      commit -q -m "darioamodei: zh-CN shell build $(date -u +%Y-%m-%dT%H:%MZ)"
fi
SHA=$(git -C "$WT" rev-parse HEAD); echo "commit $SHA"
[ $DRY = 1 ] && { echo "dry run: not pushing"; exit 0; }

log "6/7 push main (no force)"
BEFORE=$(for u in / /gift/ /human/; do printf '%s %s\n' "$u" "$(curl -s -o /dev/null -w '%{http_code}' -m 30 "$LIVE$u")"; done)
git -C "$WT" "${GITCA[@]}" push -q origin main

log "7/7 poll live routes (up to ${POLL}s)"
ROUTES=$(python3 -c "import json;print(' '.join(json.load(open('site/darioamodei/routes.json'))))")
ROUTES="$ROUTES /darioamodei/css/site.css /darioamodei/fonts/NotoSerifSC-Regular.subset.woff2 /darioamodei/fonts/Newsreader24pt-Regular.woff2"
deadline=$((SECONDS+POLL)); ok=0
# the routes already answer 200 before the server pulls, so first wait until the live home carries this build's asset hash
VER=$(grep -o 'site.css?v=[0-9a-f]*' site/darioamodei/index.html | head -1)
while [ $SECONDS -lt $deadline ] && ! curl -s -m 20 "$LIVE/darioamodei/?cb=$SECONDS" | grep -q "$VER"; do sleep 15; done
curl -s -m 20 "$LIVE/darioamodei/?cb=$SECONDS" | grep -q "$VER" && echo "server has pulled this build ($VER)" || echo "WARNING: live home does not carry $VER yet"
while [ $SECONDS -lt $deadline ]; do
  fail=0; for r in $ROUTES; do c=$(curl -s -o /dev/null -w '%{http_code}' -m 20 "$LIVE$r?cb=$SECONDS"); [ "$c" = 200 ] || fail=1; done
  [ $fail = 0 ] && { ok=1; break; }; sleep 20
done
for r in $ROUTES; do printf '%s %s\n' "$(curl -s -o /dev/null -w '%{http_code}' -m 20 "$LIVE$r")" "$LIVE$r"; done | tee "$ROOT/qa/live_status.txt"
AFTER=$(for u in / /gift/ /human/; do printf '%s %s\n' "$u" "$(curl -s -o /dev/null -w '%{http_code}' -m 30 "$LIVE$u")"; done)
printf 'other paths before push:\n%s\nafter:\n%s\n' "$BEFORE" "$AFTER" | tee -a "$ROOT/qa/live_status.txt"
[ "$BEFORE" = "$AFTER" ] || echo "WARNING: status of /, /gift/ or /human/ changed"

log "8/8 live content checks"
python3 scripts/verify_live.py "$LIVE" | tee -a "$ROOT/qa/live_status.txt"; VOK=${PIPESTATUS[0]}
[ $ok = 1 ] && [ "$VOK" = 0 ] && echo "LIVE OK — commit $SHA" || { echo "pushed $SHA but live checks failed (routes ok=$ok, content=$VOK)"; exit 4; }
