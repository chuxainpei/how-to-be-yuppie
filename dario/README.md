# darioamodei.com: zh-CN localized shell (pkusi.com/darioamodei/)

An unofficial Chinese localization of https://darioamodei.com/, maintained by pkusi.com. It is not run by Dario Amodei.
Full Chinese translations of all 7 essays/posts are in `content/` with `status: draft`. Publishing them is **not yet
authorized**, so the live pages carry only a title, a short neutral summary (`description_pending`), the notice
"中文译本即将发布" and a link to the original. Draft bodies are rendered **locally only** (`--render-drafts` → `site-private/`).
Once permission is verified: `scripts/approve.sh all && scripts/publish.sh`.

```
build.py                 static site generator (Markdown + YAML → HTML, footnotes, font subsetting, validation)
content/home.zh.yaml     homepage copy (bio, section headings, link titles)
content/<type>/*.zh.md   one file per essay/post (front matter filled, body empty, status: draft)
content/_fixtures/       test-essay.zh.md: fictional demo essay, local only (build.py --render-drafts --with-fixtures); never deployed
site-private/            LOCAL QA ONLY: build.py --render-drafts (draft bodies, noindex). gitignored, never copied by publish.sh
scripts/approve.sh       flip status draft→approved for <slug|all> (run only after authorization is verified)
scripts/verify_live.py   live checks: routes 200, /_preview/ 404, banned words 0, no draft body sentence live, rest of pkusi intact
qa/score.py, score.md    objective similarity score vs the original (DOM layout/typography + SSIM + mid-article structure)
qa/integration.md        what was fixed when the translations were integrated
content/assets/          images, referenced from bodies as assets/<type>/<slug>/<file>
static/                  site.css (ported design system + Chinese typography), site.js (original behaviours), icon
fonts-src/               Newsreader 24pt woff2 + Noto Serif SC OTF sources (OFL 1.1), not deployed
scripts/publish.sh       one-command build → validate → push → live verify
scripts/check_links.py   HTTP link crawler (local or live)
qa/                      shoot.py / detail.py (Playwright), side-by-side screenshots (qa/sbs/), report.md
research/                REA.md (reverse-engineering analysis), inventory.md
template/README.md       how the article template and pipeline fit together
CONTENT_GUIDE.md         how to drop in a translation (schema, conventions, deploy)
site/darioamodei/        build output (this folder is what gets copied to chuxainpei/pkusi:darioamodei/)
```

## Quick start
```bash
pip install markdown pyyaml fonttools brotli      # + playwright for QA
python3 build.py                                  # → site/darioamodei/   (production: drafts show the pending notice)
python3 build.py --render-drafts                  # → site-private/darioamodei/  (local QA: full draft bodies, noindex)
(cd site && python3 -m http.server 8765)          # open http://127.0.0.1:8765/darioamodei/
scripts/publish.sh --dry-run                      # full pipeline without pushing
scripts/publish.sh                                # deploy (see the safety rails in the script header)
```

## Deploy model
GitHub repo `chuxainpei/pkusi`, branch `main`, path `darioamodei/` only. A cron job on the server is said to pull main into
`/var/www/pkusi` every minute. `publish.sh` refuses to push when the live root page differs from `main:index.html`,
because that means the server holds changes that main does not have.
No GitHub Action was added. Adding one would need `.github/workflows/` outside `darioamodei/`, so it waits for the owner's approval.

## Licences
Fonts: Newsreader (The Newsreader Project Authors) and Noto Serif SC (Adobe), both under SIL OFL 1.1 (`site/darioamodei/fonts/LICENSE.txt`).
The original texts are © Dario Amodei. This repository contains none of them, apart from titles, dates and the homepage bio (translated).
