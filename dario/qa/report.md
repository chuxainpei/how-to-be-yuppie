# QA report: zh-CN shell vs darioamodei.com

Run on 2026-12-02 (CST) with Playwright Chromium headless (159.0), DPR 1, light mode. The originals were fetched live. The localized
build was served from `site/` on 127.0.0.1:8765. Scripts: `qa/shoot.py` (viewport-clipped comparisons and metrics) and `qa/detail.py`
(full page, footnote tooltip, dark mode).

## Screenshots
- Side by side (left: original, right: localized), first 1500 px at 1440 wide and first 1700 px at 390 wide, in `qa/sbs/`:
  `home_{1440,390}.png`, `essay-the-adolescence-of-technology_*`, `essay-machines-of-loving-grace_*`,
  `post-we-must-pace-the-frontier-part-2_*`, `post-we-must-pace-the-frontier_*`, `post-policy-on-the-ai-exponential_*`,
  `post-the-urgency-of-interpretability_*`, `post-on-deepseek-and-export-controls_*`, and
  `preview-test-essay-vs-machines_{1440,390}.png` (the fictional test essay next to Machines of Loving Grace).
- Single captures are in `qa/raw/*_{orig,zh}.png`, with computed metrics in `qa/raw/metrics_*.json`.
- Test essay: `qa/test-essay_full_1440.png`, `qa/test-essay_full_390.png` (full page), `qa/test-essay_tooltip_1440.png`
  (footnote hover), `qa/test-essay_footnotes_dark_1440.png` (footnote list + TOC + footer, dark mode).
- These screenshots of the originals are internal QA material. They are not deployed.

## Measured parity (computed styles, every page pair)
| metric | original | localized |
|---|---|---|
| content column x / width @1440 | 410 / 620 px | 410 / 620 px ✔ |
| content column x / width @390 | 10 / 371 px | 10 / 371 px ✔ |
| header height | 54 px | 54 px ✔ |
| article h1 top @1440 / @390 | 131 / 123 px | 131 / 123 px ✔ (test essay lower by the banner height, as intended) |
| h1 size / weight @1440, @390 | 62 px / 700, 48 px / 700 | same ✔ |
| body size | 20 px | 20 px ✔ |
| body line-height | 32 px (1.6) | 36 px (1.8, the specified CJK leading) ✔ by design |
| h1 line-height | 1.1 | 1.3 for Han text (1.1 makes wrapped Han lines collide) ✔ by design |
| section heading (home) | 24 px / 600 | 24 px / 600 ✔ |
| background / text | #f0eee6 / #1f1e1d | same ✔ |
| fonts loaded | newsreaderText 400/600/700 | newsreaderText 400/600/700 + DA Serif SC (Noto Serif SC subset) 400/600/700 ✔ |

## Discrepancies found and fixed
1. **Footnote back-link orphaned** on multi-paragraph notes: "↩︎" wrapped onto a line of its own after the block-level second
   paragraph. The back-link now goes inside the note's last paragraph (`build.py`, footnote list).
2. **Author and date on one line** wrapped badly at 390 px ("2026年12月 · 作者：…" split mid-name). The author is now its own
   `.a-author` line under the date, in the same secondary style.
3. **Mixed Latin/Han font fallback:** with a plain `"Noto Serif SC", newsreaderText` stack, Latin letters inside Chinese text came
   from Noto. The Han face is now a `unicode-range`-limited `@font-face` ("DA Serif SC"), so Latin falls through to Newsreader
   and Chinese quotes, dashes and ellipses use the full-width CJK glyphs.
4. **Synthetic oblique on Han:** the original subtitle and blockquote are italic, and Chromium fakes italic for CJK. Chinese subtitles,
   blockquotes and `em` are now upright, with `em` shown as 着重号 (emphasis dots under the text). English runs keep italic.
5. **Local link checker went through the HTTP proxy** (false 404s). `scripts/check_links.py` now bypasses the proxy for
   localhost.
6. **Chromium could not reach the originals** without the sandbox proxy. `qa/shoot.py` now passes the proxy and ignores the
   proxy's TLS interception.

## Known, intentional differences
- No 目录 (TOC) column on the 7 pending pages: there is no body, so there are no sections. The original shows its TOC. The TOC appears
  automatically once a body is approved (verified on the test essay and on a temporary approved copy of a post).
- Each pending page has the summary, the notice "中文全文译本待授权核实后发布" and the original's own dark button style
  (from its 404 page) linking to the English original, where the original has its body.
- An attribution footer is on every page, including home (the original's home has no footer).
- Each localized homepage link title is followed by its English original in smaller secondary italic. On mobile this adds wrapped lines.
- No Fathom analytics, no subscribe form (the page links to the original's), no og:image (the originals' social cards are the author's images), and a neutral favicon.

## Link and pipeline checks
- `build.py` validation passed for every page: internal links and anchors, footnote refs equal notes, no duplicate ids, and the
  half-width punctuation lint. Result: 0 errors, 0 warnings.
- HTTP crawl of the local build (`qa/linkcheck_local.txt`): 19–20 URLs, all 200, including the CSS, JS, fonts, SVG figures,
  sitemap and robots.
- Approval gate test: a temporary content copy with `status: approved` and a fictional body on one post rendered the
  body with 3 footnote refs, a 6-item TOC, 2 figures and no pending notice, and the CSS was byte-identical. No frontend change is needed.
- Error path test: an undefined footnote and a broken internal link both fail the build (exit 1).

## Update 2026-12-02 (integration + similarity round)
Superseded in part: Han body line-height is now 1.6 (was 1.8) and Han h1 1.15 (was 1.3), to sit on the original's 32 px grid; see qa/score.md. The /_preview/ route and fixtures are no longer deployed; the pending notice now reads 中文译本即将发布.
