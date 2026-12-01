# Similarity score: original vs zh-CN localization (`qa/score.py`)

Run 2026-12-02, Playwright Chromium 159 headless, DPR 1, light mode. Originals live from darioamodei.com; localized pages
from local servers: home from the production build (`site/`), articles from the **private full-body render**
(`site-private/`, `build.py --render-drafts`), since the full article is the eventual product.
Viewports: 1440×900 and 390×844. Raw data: `qa/score/{before,round1,round2,round3,final}.json`.

## Score = weighted mean of six groups (0–100)
| group | weight | what it measures |
|---|---|---|
| layout (DOM) | 0.35 | content column x/width, first-paragraph x/width, header height, h1 top, body start y, TOC column present/x/width |
| typography (DOM) | 0.25 | h1/h2 font size + weight, body font size, line-height ÷ font-size, median paragraph gap (em), date/footnote/TOC font sizes |
| structure (DOM) | 0.10 | number of h2, footnotes, TOC entries; footnote heading present; back-to-top present |
| colour (DOM) | 0.05 | body background, text, link and secondary-text colours (RGB distance, 0 at ≥60) |
| SSIM above the fold | 0.10 | SSIM (Gaussian, σ 1.5) on the grayscale viewport screenshot at ½ scale |
| mid-article structure | 0.15 | viewport aligned on the same landmark on both sides (the middle body h2, 120 px from the top); text mask (dark pixels, closed into lines) compared as 0.4·IoU of 16-px block grids + 0.3·column-occupancy profile + 0.3·ink-density ratio |

Home has no mid-article viewport; its weights are renormalised over the other five groups (home metrics: column, header,
intro top/size/leading, section-heading x/size/weight, list x/size/gap, heading and item counts, colours).
Inside a group each metric has its own weight (see `ARTICLE_METRICS` / `HOME_METRICS` in the script). Numeric similarity:
`rel` = 1 − |a−b| / (tol·max(a,b)) (tol 0.25 for sizes, 0.35 body start, 0.5 paragraph gap), `abs` = 1 − |a−b| / tol
(40 px for x positions, 60 px for h1 top), counts exact (partial credit by ratio), booleans exact. Clamped to [0,1].
Layout/typography/structure (DOM) carry 70 % because language legitimately changes the glyphs; pixel SSIM on text
compares glyph shapes, so it gets the smallest share.

## Results (before = shell CSS at the start of this task, same metric)
| page | width | before | after | layout | type | struct | colour | SSIM fold | mid struct |
|---|---|---|---|---|---|---|---|---|---|
| home | 1440 | 95.1 | **97.5** | 1.0 | 1.0 | 1.0 | 1.0 | 0.788 | – |
| home | 390 | 91.9 | **94.7** | 1.0 | 1.0 | 1.0 | 1.0 | 0.552 | – |
| essay/the-adolescence-of-technology | 1440 | 92.8 | **94.3** | 0.996 | 1.0 | 1.0 | 1.0 | 0.714 | 0.821 |
| essay/the-adolescence-of-technology | 390 | 89.9 | **91.3** | 0.984 | 1.0 | 1.0 | 1.0 | 0.404 | 0.857 |
| essay/machines-of-loving-grace | 1440 | 92.9 | **94.2** | 0.996 | 1.0 | 1.0 | 1.0 | 0.713 | 0.816 |
| essay/machines-of-loving-grace | 390 | 89.2 | **89.4** | 0.993 | 1.0 | 1.0 | 1.0 | 0.312 | 0.771 |
| post/we-must-pace-the-frontier-part-2 | 1440 | 92.2 | **94.3** | 0.997 | 1.0 | 1.0 | 1.0 | 0.708 | 0.824 |
| post/we-must-pace-the-frontier-part-2 | 390 | 89.0 | **89.7** | 0.988 | 1.0 | 1.0 | 1.0 | 0.277 | 0.821 |
| post/we-must-pace-the-frontier | 1440 | 93.1 | **92.8** | 0.965 | 1.0 | 1.0 | 1.0 | 0.682 | 0.813 |
| post/we-must-pace-the-frontier | 390 | 88.1 | **90.4** | 0.997 | 1.0 | 1.0 | 1.0 | 0.385 | 0.779 |
| post/policy-on-the-ai-exponential | 1440 | 91.8 | **93.5** | 0.997 | 1.0 | 1.0 | 1.0 | 0.701 | 0.776 |
| post/policy-on-the-ai-exponential | 390 | 88.2 | **90.9** | 0.997 | 1.0 | 1.0 | 1.0 | 0.367 | 0.824 |
| post/the-urgency-of-interpretability | 1440 | 92.4 | **92.2** | 0.965 | 1.0 | 1.0 | 1.0 | 0.677 | 0.781 |
| post/the-urgency-of-interpretability | 390 | 87.5 | **89.9** | 0.997 | 1.0 | 1.0 | 1.0 | 0.365 | 0.757 |
| post/on-deepseek-and-export-controls | 1440 | 92.6 | **94.2** | 0.997 | 1.0 | 1.0 | 1.0 | 0.725 | 0.802 |
| post/on-deepseek-and-export-controls | 390 | 90.3 | **90.2** | 0.971 | 1.0 | 1.0 | 1.0 | 0.341 | 0.851 |

Overall mean: before 91.1 (min 87.5), after **92.5** (min 89.4).
13 of 16 page-widths ≥ 90; all 8 pages ≥ 90 at 1440. Below 90: Machines of Loving Grace @390 (89.4),
We Must Pace the Frontier Part 2 @390 (89.7), The Urgency of Interpretability @390 (89.9; 90.1 in round 3, run-to-run noise ±0.2).

## Optimization rounds
1. Han line-height 1.8 → 1.7, Han h1 line-height 1.3 → 1.2; English original title moved from its own line into the date line.
2. Han line-height 1.7 → **1.6** (= the original's 32 px rhythm at 20 px), Han h1 1.15. Matching the original's baseline grid was
   the single biggest gain: at 1.65 the SSIM fell (lines drift off the original's grid); at 1.6 typography scores 1.0 on every page.
   (Tried and reverted: Noto Serif SC Light for body text, +0.1 at most.)
3. Essays (which have a subtitle block) carry the English title as its own italic line under the subtitle, like the original's italic
   subtitle; posts keep it inline after the date; date line `text-wrap: balance` (no orphaned “2” at 390).

## Why three 390-px pages stay just under 90
Every DOM group is 0.99–1.00 on those pages (layout 0.988–0.997, typography 1.00, structure 1.00, colour 1.00). The whole gap
is the two pixel groups at phone width, where text fills ~85 % of the viewport:
- **SSIM above the fold 0.28–0.37** (vs 0.68–0.73 at 1440, where margins dominate). It compares Han glyphs with Latin glyphs
  line by line. Each 0.1 of SSIM is worth 1 point. Tested: weight/leading changes move it by ≤ 0.05.
- **Mid-article structure 0.76–0.82**: Han text has no ragged right edge and runs fewer lines per paragraph (Chinese is ~35 %
  shorter), so ink density and block IoU differ even with identical column, font size and leading.
- Machines @390 also loses on body start (zh title is one line; the English title wraps over three).
Closing the gap would mean changing the measuring rule (e.g. SSIM on blurred images) or making Chinese text imitate Latin texture
(ragged edges, extra spacing). I did neither.
