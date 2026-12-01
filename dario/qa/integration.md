# Integration of the 7 translated files (2026-12-02)

Source: `files/uploads/dario-amodei-zh-312a39316647.zip` → `content/essay/*.zh.md`, `content/post/*.zh.md`
(GLOSSARY / INVENTORY / TRANSLATION_REPORT copied to `research/`). The previous shell files are kept in
`qa/_backup_content_shell/` (local only).

**Status:** all 7 stay `status: draft`. No translation wording was changed. Every edit is listed below.

## Edits to the content files (structure only)
| file | edit | why |
|---|---|---|
| all 7 | added `description_pending:` (the neutral summary that was already live) right after `description_zh` | pending pages and their meta/og tags must not carry translator copy; `description_zh` is used once approved |
| all 7 | front matter otherwise unchanged (translator's `title_zh` / `subtitle_zh` / `description_zh` adopted; `reviewer` absent = optional) | — |
| `post/we-must-pace-the-frontier-part-2` | the 6 `- ` bullet lines after item “5. 为前沿定速” indented 4 spaces | they were swallowed into item 5 as one paragraph (Markdown lazy continuation); the original nests a 6-item `<ul>` inside that `<li>`. Rendered `<li>` count now 24 = original |
| `post/we-must-pace-the-frontier-part-2` | §1 “写了文章《我们必须为前沿定速》” → `[《我们必须为前沿定速》](/darioamodei/post/we-must-pace-the-frontier/)` | the original links “We Must Pace the Frontier” there (2 internal links in the original, 1 in the file); text unchanged |

## Edits to build.py (rendering)
| edit | why |
|---|---|
| footnote lines starting with “— ” are joined with `<br>` | Machines fn 14 is a dash list; the original uses `<br/>— …`. Before, the 6 lines ran together as one paragraph |
| `--render-drafts` (→ `site-private/`, noindex, robots Disallow /, refuses to write inside `site/`) | local full-body QA render |
| leak check in every production build | each draft body yields ~12 distinctive 14-character Han snippets; any of them found in any built HTML/XML/JSON/TXT/CSS/JS = build error |

## Checks after integration (private render vs the live originals, `qa/orig_html/`)
| page | h2/h3 anchors = original ids | footnotes | external links | internal links | `<li>` | blockquote | ⁂ |
|---|---|---|---|---|---|---|---|
| machines-of-loving-grace | 9/9 | 29/29 | 111/111 | 0/0 | 78/78 | 0/0 | 1/1 |
| the-adolescence-of-technology | 8/8 | 46/46 | 135/135 | 5/5 | 75/75 | 2/2 | 1/1 |
| on-deepseek-and-export-controls | 5/5 | 11/11 | 27/27 | 1/1 | 26/26 | 0 | 0 |
| policy-on-the-ai-exponential | 8/8 | 7/7 | 36/36 | 6/6 | 35/35 | 0 | 1/1 |
| the-urgency-of-interpretability | 6/6 | 11/11 | 39/39 | 4/4 | 11/11 | 0 | 1/1 |
| we-must-pace-the-frontier-part-2 | 5/5 | 8/8 | 29/29 | 2/2 (after fix) | 24/24 (after fix) | 0 | 0 |
| we-must-pace-the-frontier | 7/7 | 1/1 | 25/25 | 5/5 | 21/21 | 0 | 0 |

`build.py` and `build.py --render-drafts`: 0 errors, 0 warnings (internal links + anchors, footnote refs = notes,
no duplicate ids, half-width punctuation lint). No leftover Markdown syntax (`{#`, `[^`, `**`, `](`) in rendered text.

## Left as is (translator's choice, noted for review)
- Machines fn 1 (the title's Brautigan source) is attached to the end of the first paragraph; the original attaches it to the h1.
- Adolescence `## 1.“对不起，戴夫”` has no space after “1.” (the other numbered headings have one).
- Brackets such as “[训练]” inside quotes mirror the original's “[training]”.
