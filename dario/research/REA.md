# REA — darioamodei.com reverse-engineering analysis

Source fetched 2026-12-02 (CST) with curl; raw copies in `research/raw/` (HTML of home + 7 article pages + privacy-policy + subscribe, the 3 CSS chunks, `color-mode.js`). These raw copies are for analysis only and are **never deployed**.

## Stack
- Next.js (App Router, Turbopack build), server-rendered static HTML; CSS Modules with hashed class names
  (`PageShell-module-scss-module__nJv2pG__wrapper`, …). JS only for small behaviours (below). Analytics: Fathom (`cdn.usefathom.com/script.js`), cookieless.
- Stylesheets: `0b6rgrcmqc16g.css` (tokens + base elements), `1krb2tuyyslq5.css` (all components), `3cwyd7e6_g1p8.css` (404 page only), `3saa59vo8tjm1.css` (subscribe form only).
- `color-mode.js` runs synchronously in `<head>`: reads `localStorage.darkMode`, else `prefers-color-scheme`, sets `html[data-color-mode=light|dark]`.

## DOM structure
```
html.newsreadertext_…__variable  (lang="en")
 body
  div#top.PageShell__wrapper            (flex column, overflow:clip)
   header.SiteHeader__header
    div.SiteHeader__bar                 (flex, space-between)
     a.SiteHeader__name  "Dario Amodei"  → /
     [articles only] button.SiteHeader__contentsButton (hamburger / close SVGs, aria-controls=contents)
     span.ColorModeToggle__switch > input[type=checkbox] + label   (dark-mode pill)
   [articles only] nav#contents.SiteHeader__contents > div.contentsInner > h2 "Contents" + ul.contentsList > li > a.contentsLink (#h2-id)
   main.PageShell__main
    article > div.PageShell__container
     HOME:   h1.name (visually hidden) · section.HomeIntro__intro (p + "… More" toggle + div.biography > div.RichText) ·
             section.LinkList__section ×5 (h2.heading + ul.list > li.item > a.link [+ span.note "(NYT, 2025)"])
     ARTICLE: section > h1.ArticleTemplate__title · [p.subtitle italic] · p.date > time[datetime] · div#main-content.RichText
              section.Footnotes__footnotes > h2#footnotes "Footnotes" + ol.list > li#fn:N.item (sup.number + span.inlineBlock + a.back "↩︎")
              section.backToTop > div > a[href=#top] "Back to top"
              footer.PageShell__footer > a "/privacy-policy"
```
Home has no footer. Articles: `<hr class="dinkus">` renders "⁂".

## Design tokens (`:root`)
| token | value |
|---|---|
| ivory light / medium / dark | #faf9f5 / **#f0eee6 (page bg)** / #e8e6dc |
| cloud light / medium / dark | #d1cfc5 (borders) / #b0aea5 / #87867f |
| slate light / medium / dark | #5e5d59 (secondary text, link hover) / #3d3d3a / **#1f1e1d (text)** |
| footnote ref bg / hover | #00000014 / #00000026; tooltip bg ivory-light |
| dark mode | bg #1f1e1d, text #f0eee6, secondary #b0aea5, border #5e5d59, tooltip bg #3d3d3a |
| selection | #0064ff42 |
| font | `newsreaderText` (Newsreader 24pt optical size, 400/400i/500/600/700), fallback georgia, serif |
| body size / lh | 1.25rem (20px) / 1.6 |
| h1 | 3.1em (2.4em ≤767px), 700, lh 1.1, margin 0 0 .2em |
| h2 | 1.6em, 600, lh 1.2, margin 0 0 .5em |
| h3 | 1.2em, 600, lh 1.2, margin 0 0 .7em |
| p-lg / p-sm / eyebrow | 1.1em (lh 1.5) / .9em / .8em, letter-spacing .1em (eyebrow only) |
| widths | narrow column `--max-width-narrow: 38.75rem` (620px) + `padding-inline 1.25rem` |
| margins | xs .5em · sm 1.3em · md 2em · lg 3em |
| links | underline, offset .1em, thickness .08em; hover → secondary colour, .2s |

No other letter-spacing anywhere (only the 404 eyebrow).

## Breakpoints
- **≤991px**: header becomes `position:sticky; top:0`, hides on scroll-down (`[data-hidden]` → translateY(-5rem)); container/bar width 80%, padding 10px, no max-width; TOC becomes full-screen overlay opened by the hamburger (button moves to the right, `right: calc(10% + 60px)`); blockquote 1.25rem.
- **≤767px**: h1 2.4em; lists padding 1.5em (ul 1.25em); blockquote 1.1rem; footnote hover tooltips disabled; home bio collapses to first sentence + "… More".
- **≤479px**: container/bar width 95%.
- **992–1330px**: desktop TOC column 20% instead of 22% (max 23rem), fixed left, padding-top 130px.

## Header
margin 15px 0 25px, padding 15px 0 10px; name 1.44em/600/lh 1, no underline. Dark-mode switch 40×20 pill, 1px slate border, ivory-light fill, 14px knob, translateX(20px) when dark; shown only once `data-color-mode` is set (JS present).

## Home
- Intro paragraph (link to anthropic.com) + 2-paragraph biography (`RichText`, `text-wrap: pretty`).
- LinkList: section margin-top 1.3em, last section margin-bottom 3em; heading = h3 size; list is flex column gap .8em; items padded 1em with a "•" pseudo bullet (margin-left -.7em); external links `target=_blank rel=noopener noreferrer`; note "(Outlet, Year)" after link.
- Sections: Essays (2) · Short posts (5) · Research (Google Scholar) · Op-eds (NYT 2025, WSJ 2025) · Interviews (9 YouTube/NYT/TIME links).

## Article template
- Title `text-wrap: balance`, margin .6em 0 .1em; subtitle 1.1em italic (essays only); date secondary colour, .9em, margin 2em 0 1em, `<time>` with ISO date, displayed "Month YYYY".
- RichText: h2[id] padding-top 1em, scroll-margin-top calc(130px - 1em); h2–h4 `text-wrap: balance`; blockquote: 1px left border (cloud light), italic, 400, margin 2em 0, padding .25em 0 .1em 1.25em, lh 1.5em.
- **Footnote mechanism**: inline `sup#fnref:N.footnote > a.ref[href=#fn:N]` (pill: 0.75rem, 500, radius 4px, padding 3px 3px 1px, translucent bg) immediately followed by `span.tooltip` (copy of the note, 36vw max 350px, ivory-light bg, shadow 0 2px 8px #00000026, under the ref) shown on hover/focus ≥768px; a click sets `data-dismissed` to hide it. Footnote list: no bullets, li margin-bottom 1em, scroll-margin-top 130px, number medium weight, back-link "↩︎" .75em no underline.
- Images: none in any article body (0 `<img>`). Social images: `/social/default.png` (home) and per-article `/…/opengraph-image` (generated PNGs).
- Contents nav (TOC) lists every `h2[id]` except footnotes.

## Interactive elements
1. Dark-mode toggle (localStorage `darkMode`).
2. Home "More" expander on mobile (`data-expanded` on intro).
3. Article TOC: fixed left column on desktop; hamburger overlay ≤991px (`data-open`, body overflow hidden while open).
4. Sticky header hide-on-scroll ≤991px.
5. Footnote tooltips (hover/focus, `data-dismissed` on click).
6. Subscribe page: Google Forms POST (email field).

## Other pages
- `/privacy-policy` (133 words, Fathom analytics + subscribe email policy), `/subscribe` (Google Form). `/essay` and `/post` indexes return 404. No RSS. `robots.txt` allows all; `sitemap.xml` lists home, subscribe, privacy-policy, 4 posts, 2 essays (Part 2 not yet in sitemap).

## Localization decisions
- Latin: same Newsreader 24pt files (OFL 1.1, verified in the font `name` table) self-hosted. CJK: Noto Serif SC 400/600/700 (OFL 1.1), subset per build to the characters actually used, self-hosted woff2 → no Google Fonts / no third-party CDN.
- `font-family: newsreaderText, "Noto Serif SC zh", "Noto Serif SC", "Source Han Serif SC", "Songti SC", serif` so Latin glyphs come from Newsreader and Han from Noto.
- CJK body line-height 1.8 (original Latin 1.6), `line-break: strict`, `text-autospace` where supported, no letter-spacing. Chinese has no true italic: Chinese subtitle/blockquote use upright type; `em` in Chinese uses 着重号 (`text-emphasis: filled dot`, under). English originals keep italic.
- Fathom analytics not copied; subscribe form not mirrored (it is the author's mailing list) — the subscribe page points to the original.
