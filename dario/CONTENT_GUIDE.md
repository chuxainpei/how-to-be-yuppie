# CONTENT_GUIDE — adding Chinese translations to pkusi.com/darioamodei/

Written for a human or an agent who has an **authorized** translation and needs to publish it.
You edit **only** files under `content/`. You change no HTML, CSS, JS or `build.py`.

> **Gate:** a body is published only when its front matter says `status: approved`. Set it only after
> permission from the original author has been verified. Until then the page shows
> "中文译本即将发布" and links to the original. While a page is pending, its meta/og description and visible summary come
> from `description_pending` (a neutral shell summary), never from the translator's `description_zh`.
> After verification: `scripts/approve.sh <slug|all> && scripts/publish.sh`.

## 1. The originals and where each translation goes

| Original (source_url) | Drop the translation into | Published at |
|---|---|---|
| https://darioamodei.com/essay/the-adolescence-of-technology | `content/essay/the-adolescence-of-technology.zh.md` | https://pkusi.com/darioamodei/essay/the-adolescence-of-technology/ |
| https://darioamodei.com/essay/machines-of-loving-grace | `content/essay/machines-of-loving-grace.zh.md` | https://pkusi.com/darioamodei/essay/machines-of-loving-grace/ |
| https://darioamodei.com/post/we-must-pace-the-frontier-part-2 | `content/post/we-must-pace-the-frontier-part-2.zh.md` | https://pkusi.com/darioamodei/post/we-must-pace-the-frontier-part-2/ |
| https://darioamodei.com/post/we-must-pace-the-frontier | `content/post/we-must-pace-the-frontier.zh.md` | https://pkusi.com/darioamodei/post/we-must-pace-the-frontier/ |
| https://darioamodei.com/post/policy-on-the-ai-exponential | `content/post/policy-on-the-ai-exponential.zh.md` | https://pkusi.com/darioamodei/post/policy-on-the-ai-exponential/ |
| https://darioamodei.com/post/the-urgency-of-interpretability | `content/post/the-urgency-of-interpretability.zh.md` | https://pkusi.com/darioamodei/post/the-urgency-of-interpretability/ |
| https://darioamodei.com/post/on-deepseek-and-export-controls | `content/post/on-deepseek-and-export-controls.zh.md` | https://pkusi.com/darioamodei/post/on-deepseek-and-export-controls/ |

Every file already exists with front matter filled in and an empty body. **Keep the front matter. Paste the body below
the closing `---`, fill in `translator` (and `reviewer`), and set `status`.**

Rules for file names:
- The path is `content/<type>/<slug>.zh.md`. `<type>` is `essay` or `post`, and `<slug>` is the last part of the original URL.
- The output is `site/darioamodei/<type>/<slug>/index.html`. A directory index means a direct visit or a refresh works on nginx.
- A **new** essay or post: create `content/<type>/<new-slug>.zh.md` with the full front matter. Then add one line,
  `- page: <type>/<new-slug>`, in the right section of `content/home.zh.yaml`. That line is the only edit outside the new file.
  The homepage, sitemap and routes pick it up automatically.

## 2. Front matter schema (YAML between `---` lines)

| Field | Required | Type | Example | Notes |
|---|---|---|---|---|
| `title_zh` | yes | string | `慈爱的机器` | Chinese title (h1, `<title>`, homepage link) |
| `title_en` | yes | string | `Machines of Loving Grace` | the original title, shown smaller under the h1 and on the homepage |
| `date` | yes | string `YYYY-MM-DD` | `'2024-10-01'` | quote it. Shown as `2024年10月`, like the original's "October 2024" |
| `source_url` | yes | URL | `https://darioamodei.com/essay/machines-of-loving-grace` | the "阅读英文原文" link and `hreflang="en"` alternate |
| `translator` | yes | string (may be `''`) | `张三` | shown as 译者 when approved |
| `status` | yes | `draft` \| `approved` | `draft` | **only `approved` renders the body** |
| `subtitle_zh` | no | string | `AI 如何让世界变得更好` | essays have subtitles |
| `subtitle_en` | no | string | `How AI Could Transform the World for the Better` | appended to the English title line |
| `description_zh` | yes in practice | string, 2–3 sentences | `这篇长文描绘了……` | meta/og description. It is also the summary shown while the page is pending |
| `reviewer` | no | string | `李四` | shown as 审校 |
| `type` / `slug` | no | string | `essay` / `machines-of-loving-grace` | default to the folder name and the file name |
| `author` | no | string | `测试内容（非 Dario Amodei 作品）` | shown under the date. Leave it out for the real essays, since the original does not show it |
| `noindex` | no | bool | `true` | adds `<meta name="robots" content="noindex,nofollow">` |
| `description_pending` | no | string | `这篇文章……` | public summary used while `status: draft` (falls back to `description_zh`) |
| `preview` | no | bool | `true` | fixture-only banner (automatic for `_fixtures`; fixtures are never deployed) |

`build.py` fails the build if a required field is missing, if `status` is not `draft` or `approved`, or if
`status: approved` has an empty body.

## 3. Complete example file

```markdown
---
title_zh: 慈爱的机器
title_en: Machines of Loving Grace
subtitle_zh: AI 如何让世界变得更好
subtitle_en: How AI Could Transform the World for the Better
type: essay
slug: machines-of-loving-grace
date: '2024-10-01'
source_url: https://darioamodei.com/essay/machines-of-loving-grace
description_zh: 这篇长文描绘了强大 AI 在顺利发展的情况下可能为世界带来的积极变化。……
translator: 译者姓名
reviewer: 审校姓名
status: approved
---

开篇段落（正文从这里开始，不要再写 h1 标题——标题来自 front matter）。

## 第一节标题 {#basic-assumptions}

段落里可以有**加粗**、*强调*（中文渲染为着重号）、[站内链接](/darioamodei/post/the-urgency-of-interpretability/)、
[外部链接](https://www.anthropic.com/)，以及脚注[^1]。

### 小节标题

#### 更小一级的标题

- 无序列表项
- 另一项

1. 有序列表项
2. 另一项

> 引文段落。中文引文保持正体，左侧有细线。

![图片的替代文字](assets/essay/machines-of-loving-grace/fig-1.png "图 1：图注文字（可选；有 title 才生成 figure 与图注）")

---

（上面的 `---` 渲染为原站的 ⁂ 分隔符。）

[^1]: 脚注内容，可以包含[链接](https://example.com/)和*强调*。

    缩进四个空格的第二段，属于同一条脚注。
```

The complete, working reference is `content/_fixtures/test-essay.zh.md`: about 3,000 characters of fictional text that uses every
feature. It is rendered only locally: `python3 build.py --render-drafts --with-fixtures` → `site-private/darioamodei/_preview/test-essay/`.

## 4. Markdown conventions

- **Headings:** start the body at `##`. `##` items are listed in the 目录 (TOC) column like the original. `###` and `####` are subsections.
  Each heading gets an id (Chinese text works as an id). To keep the original's anchors (for example `#basic-assumptions`), add
  `{#basic-assumptions}` after the heading text.
- **Emphasis:** `*text*` becomes 着重号 (emphasis dots) in Chinese and italic inside English runs. `**text**` is semibold.
- **Links:** internal links use the absolute form `/darioamodei/...` with a trailing slash. A link to the original site
  (`https://darioamodei.com/...`) is fine. External links open in a new tab automatically. The build fails on any broken internal
  link or anchor.
- **Punctuation:** use full-width Chinese punctuation (，。：；！？“”‘’（）《》——……). The build warns when a half-width
  `, ; : ! ?` follows a Han character. Use no letter-spacing tricks and no manual spaces between Chinese and Latin text
  (CSS `text-autospace` handles that).
- **Blockquote:** `> ` at the start of each line, with a blank `>` line between paragraphs.
- **Separator:** a line with `---` (with blank lines around it) renders as the original's "⁂".
- **Lists:** `-` and `1.` items. Nested lists use 4-space indents.
- **Raw HTML:** allowed but discouraged. Do not hand-write footnote markup.

## 5. Footnotes

- Reference: `[^key]` right after the text, with no space before it. Keys can be numbers or words (`[^1]`, `[^chips]`).
- Definition: `[^key]: text` anywhere in the file (by convention at the end). Indent continuation paragraphs 4 spaces.
- Numbering is automatic, 1…N in order of first reference, whatever the keys are.
- The output matches the original: an inline pill `<sup id="fnref:N" class="footnote"><a class="ref" href="#fn:N">N</a>`, then a
  hover tooltip at widths of 768px and up. The list sits under **脚注**: `<li id="fn:N">` with the number, the note and a "↩︎" back-link to `#fnref:N`.
- The build fails if a reference has no definition, a definition is never referenced, or the refs and notes do not match.

## 6. Images and assets

- Put image files in `content/assets/<type>/<slug>/` (for example `content/assets/essay/machines-of-loving-grace/fig-1.png`).
- Reference them **relatively** as `assets/<type>/<slug>/<file>`. The build rewrites that to `/darioamodei/assets/...` and copies the folder.
- Formats: SVG, PNG, JPG or WebP. Keep each file under about 300 KB and 1,200 px wide. Always write alt text.
- `![alt](path "caption")` becomes `<figure>` + `<figcaption>`. Without a title it is a plain inline image.
- Do not hotlink images from darioamodei.com. Only use images you have the right to publish.
- Fonts: the build re-subsets Noto Serif SC to exactly the characters used, so new text never shows missing glyphs.
  The source fonts are in `fonts-src/` (not deployed).

## 7. Build, check, deploy: one command

```bash
scripts/publish.sh            # build → validate → link crawl → copy into chuxainpei/pkusi:darioamodei/ → commit → push main → poll live
scripts/publish.sh --dry-run  # everything up to and including the local commit, without pushing
python3 build.py              # production build only → site/darioamodei/ (no fixtures, drafts pending)
python3 build.py --render-drafts   # local QA render with draft bodies → site-private/darioamodei/ (never deployed)
```

`publish.sh` stops without pushing in each of these cases:
- `build.py` reports errors, including its leak check (a draft body sentence found anywhere in the production build).
- The build contains `_preview/` or a banned internal word (测试 预览 待授权 test preview fixture draft placeholder TODO lorem).
- A local link crawl returns anything other than 200.
- Something outside `darioamodei/` would change in the repo.
- Main is not a fast-forward.
- The live `https://pkusi.com/` differs from `main:index.html`. This means the server has changes that are not on main. Use
  `PKUSI_ALLOW_DIVERGED=1` only after the site owner confirms the server's pull is safe.

After the push it polls every route plus a CSS file and a font file for up to 5 minutes. It writes `qa/live_status.txt` and compares the status codes of
`/`, `/gift/` and `/human/` from before and after the push.

## 8. Publishing checklist for one translation

1. Confirm that permission is verified, and record where the permission is documented.
2. Paste the body into the existing `.zh.md`. Fill in `translator` and `reviewer`, then set `status: approved`.
3. Run `python3 build.py`. Expect 0 errors, and fix every warning.
4. Look at the page locally at 1440 and 390 px: run `qa/shoot.py` or open `site/darioamodei/<type>/<slug>/` in a browser.
5. Run `scripts/publish.sh`.
