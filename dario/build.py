#!/usr/bin/env python3
"""Build the zh-CN localized shell of darioamodei.com.

    python3 build.py                     # -> site/darioamodei/  production build (the only thing publish.sh deploys)
    python3 build.py --render-drafts     # -> site-private/darioamodei/  LOCAL QA ONLY: renders draft bodies, noindex,
                                         #    refuses to write inside site/; site-private/ is never deployed
    python3 build.py --with-fixtures     # also render content/_fixtures/ demo pages under /_preview/ (local only)
    python3 build.py --out DIR --base /darioamodei/

Content layer (see template/README.md):
    content/home.zh.yaml                 homepage copy
    content/<type>/<slug>.zh.md          one file per essay/post; YAML front matter + Markdown body
    content/assets/                      images referenced from bodies as assets/<file>
Only files whose front matter says `status: approved` render their body; every other
status renders the "pending" notice with a link to the original.

Exit code 1 when validation fails (broken internal links, footnote errors, missing fields).
"""
import argparse, datetime, html, json, os, re, shutil, subprocess, sys
from pathlib import Path

import markdown
import yaml
from markdown.extensions.toc import slugify_unicode

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / 'content'
STATIC = ROOT / 'static'
FONTS_SRC = ROOT / 'fonts-src'
ORIGIN = 'https://darioamodei.com'
LIVE_ORIGIN = 'https://pkusi.com'
REQUIRED = ['title_zh', 'title_en', 'date', 'source_url', 'translator', 'status']
STATUSES = {'draft', 'approved'}
ATTRIBUTION = ('本站为 <a href="https://darioamodei.com/" lang="en" target="_blank" rel="noopener noreferrer">darioamodei.com</a> '
               '的非官方中文译本，由 pkusi.com 维护，并非 Dario Amodei 本人运营。原文版权归原作者所有。')
TYPE_LABEL = {'essay': '随笔', 'post': '短文'}
RENDER_DRAFTS = False

errors, warnings = [], []


def esc(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- content loading
def load_md(path):
    text = path.read_text('utf-8')
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', text, re.S)
    if not m:
        errors.append(f'{path}: missing YAML front matter')
        return None
    fm = yaml.safe_load(m.group(1)) or {}
    fm['body_md'] = m.group(2)
    fm['_path'] = path
    for k in REQUIRED:
        if k not in fm:
            errors.append(f'{path}: front matter missing `{k}`')
    if fm.get('status') not in STATUSES:
        errors.append(f'{path}: status must be one of {sorted(STATUSES)}, got {fm.get("status")!r}')
    fm['date'] = str(fm.get('date', ''))
    fm.setdefault('type', path.parent.name)
    fm.setdefault('slug', path.name[:-len('.zh.md')])
    if fm.get('status') == 'approved' and not fm['body_md'].strip():
        errors.append(f'{path}: status is approved but the body is empty')
    return fm


def zh_date(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        return f'{d.year}年{d.month}月'
    except ValueError:
        return iso


# ---------------------------------------------------------------- markdown -> html
FN_DEF = re.compile(r'^\[\^([^\]\s]+)\]:[ \t]?(.*(?:\n(?:[ \t]{2,}.*|[ \t]*$))*)', re.M)
FN_REF = re.compile(r'\[\^([^\]\s]+)\]')


def md_inline(text, base):
    """Render a footnote definition: returns a list of paragraph HTML fragments (no <p>)."""
    h = render_markdown(text, base, with_toc=False)[0]
    paras = re.findall(r'<p>(.*?)</p>', h, re.S)
    return paras or [h]


def render_markdown(src, base, with_toc=True, where=''):
    """Markdown -> (html, toc[list of (id, text)], footnotes[list]). Footnotes reshaped to the original markup."""
    defs = {}
    def take_def(m):
        d = re.sub(r'\n[ \t]+', '\n', m.group(2)).strip()
        # a footnote line that starts with an em-dash bullet is a line break in the original (<br/>— …), not a soft wrap
        d = re.sub(r'\n(?=— )', '<br>', d)
        defs[m.group(1)] = d
        return ''
    body = FN_DEF.sub(take_def, src)

    order = []
    def ref(m):
        key = m.group(1)
        if key not in defs:
            errors.append(f'{where}: footnote reference [^{key}] has no definition')
            return m.group(0)
        if key not in order:
            order.append(key)
        return f'\u0000FN{order.index(key) + 1}\u0000'
    body = FN_REF.sub(ref, body)
    for k in defs:
        if k not in order:
            errors.append(f'{where}: footnote [^{k}] is defined but never referenced')

    md = markdown.Markdown(extensions=['extra', 'toc', 'sane_lists'],
                           extension_configs={'toc': {'slugify': slugify_unicode, 'toc_depth': '2-4'},
                                              'extra': {}})
    out = md.convert(body)

    # headings: hover anchors (h2-h4)
    def anchor(m):
        lvl, hid, inner = m.group(1), m.group(2), m.group(3)
        return f'<h{lvl} id="{hid}">{inner}<a class="anchor" href="#{hid}" aria-label="本节链接">#</a></h{lvl}>'
    out = re.sub(r'<h([234]) id="([^"]+)">(.*?)</h\1>', anchor, out, flags=re.S)
    # thematic break -> the original "dinkus"
    out = re.sub(r'<hr\s*/?>', '<hr class="dinkus">', out)
    # images: assets/ -> site path; a lone image with a title becomes a figure
    out = re.sub(r'src="(?:\./)?assets/', f'src="{base}assets/', out)
    def fig(m):
        img = m.group(1)
        t = re.search(r'title="([^"]*)"', img)
        if not t:
            return m.group(0)
        img = re.sub(r'\s*title="[^"]*"', '', img)
        return f'<figure>{img}<figcaption>{t.group(1)}</figcaption></figure>'
    out = re.sub(r'<p>(<img [^>]+>)</p>', fig, out)
    out = re.sub(r'<img (?![^>]*loading=)', '<img loading="lazy" ', out)
    # external links open in a new tab like the original
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener noreferrer"', out)

    # footnotes in the original's markup
    notes = []
    for i, key in enumerate(order, 1):
        paras = md_inline(defs[key], base)
        inner = ''.join(f'<span class="inlineBlock">{p}</span>' for p in paras)
        notes.append((i, inner))
        tip = re.sub(r'<a [^>]*>(.*?)</a>', r'\1', inner)  # tooltip is aria-hidden: plain text, no nested links
        ref_html = (f'<sup id="fnref:{i}" class="footnote"><a href="#fn:{i}" aria-label="脚注 {i}" class="ref" '
                    f'data-footnote-ref="true">{i}</a><span class="tooltip" aria-hidden="true"><sup>{i}</sup> {tip}</span></sup>')
        out = out.replace(f'\u0000FN{i}\u0000', ref_html, 1)
        if f'\u0000FN{i}\u0000' in out:  # repeated reference to the same note: plain ref, no duplicate id
            out = out.replace(f'\u0000FN{i}\u0000',
                              f'<sup class="footnote"><a href="#fn:{i}" aria-label="脚注 {i}" class="ref">{i}</a></sup>')

    toc = []
    if with_toc:
        for tok in md.toc_tokens:
            toc.append((tok['id'], html.unescape(re.sub(r'<[^>]+>', '', tok['name']))))
    return out, toc, notes


# ---------------------------------------------------------------- templates
HEAD_JS = ("(function(){try{var s=localStorage.getItem('darkMode');var d=s===null?matchMedia('(prefers-color-scheme: dark)').matches:s==='true';"
           "document.documentElement.setAttribute('data-color-mode',d?'dark':'light')}catch(e){}})()")

MENU_SVG = ('<svg class="closeIcon" viewBox="0 0 24 24" aria-hidden="true"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>'
            '<svg class="menuIcon" viewBox="0 0 24 24" aria-hidden="true"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>')


def layout(*, base, title, description, path, source_url, body, toc=None, noindex=False, og_type='website', footer_class=''):
    url = LIVE_ORIGIN + base + path
    toc_btn = toc_nav = ''
    if toc:
        toc_btn = (f'<button type="button" class="contentsButton" aria-controls="contents" aria-expanded="true" '
                   f'aria-label="目录" data-open="true">{MENU_SVG}</button>')
        items = ''.join(f'<li><a href="#{esc(i)}" class="contentsLink">{esc(t)}</a></li>' for i, t in toc)
        toc_nav = (f'<nav id="contents" class="contents" aria-labelledby="contents-heading" data-open="true"><div class="contentsInner">'
                   f'<h2 id="contents-heading" class="contentsHeading">目录</h2><ul class="contentsList">{items}</ul></div></nav>')
    robots = '<meta name="robots" content="noindex,nofollow">\n' if noindex else ''
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{robots}<link rel="canonical" href="{esc(url)}">
<link rel="alternate" hreflang="zh-CN" href="{esc(url)}">
<link rel="alternate" hreflang="en" href="{esc(source_url)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:locale" content="zh_CN">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<link rel="icon" href="{base}assets/icon.png" sizes="32x32" type="image/png">
<link rel="preload" href="{base}fonts/Newsreader24pt-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{base}fonts/NotoSerifSC-Regular.subset.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}css/site.css?v={{ASSET_VERSION}}">
<script>{HEAD_JS}</script>
</head>
<body>
<div id="top" class="wrapper">
<header class="site-header"><div class="bar"><a class="site-name" href="{base}" lang="en">Dario Amodei</a>{toc_btn}<span class="switch"><input id="color-mode" type="checkbox" class="checkbox" aria-label="深色模式"><label for="color-mode" class="label"></label></span></div></header>
{toc_nav}<main class="main"><article><div class="container">
{body}
<footer class="site-footer {footer_class}"><a href="{base}privacy-policy/">隐私政策</a><p class="attribution">{ATTRIBUTION} <a href="{esc(source_url)}" target="_blank" rel="noopener noreferrer">查看原文</a></p></footer>
</div></article></main>
</div>
<script src="{base}js/site.js?v={{ASSET_VERSION}}" defer></script>
</body>
</html>
'''


def page_home(home, pages, base):
    intro = home['intro_html'].strip()
    bio = ''.join(f'<p>{p}</p>' for p in home['biography_html'])
    secs = []
    for s in home['sections']:
        lis = []
        for it in s['items']:
            if 'page' in it:
                p = pages[it['page']]
                lis.append(f'<li class="ll-item"><a href="{base}{p["type"]}/{p["slug"]}/" class="ll-link">{esc(p["title_zh"])}</a>'
                           f'<span class="en-orig" lang="en">{esc(p["title_en"])}</span></li>')
            else:
                note = f'<span class="ll-note">（{esc(it["note"])}）</span>' if it.get('note') else ''
                lis.append(f'<li class="ll-item"><a href="{esc(it["href"])}" target="_blank" rel="noopener noreferrer" class="ll-link">{esc(it["zh"])}</a>'
                           f'<span class="en-orig" lang="en">{esc(it["en"])}</span>{note}</li>')
        secs.append(f'<section class="ll-section"><h2 class="ll-heading">{esc(s["heading"])}</h2><ul class="ll-list">{"".join(lis)}</ul></section>')
    body = (f'<h1 class="visually-hidden">Dario Amodei</h1>'
            f'<section class="intro"><p>{intro}<span class="fullStop">。</span><span class="ellipsis">……</span>'
            f'<a href="#" role="button" class="more">更多</a></p><div class="biography"><div class="richText">{bio}</div></div></section>'
            + ''.join(secs))
    return layout(base=base, title=home['meta']['title'], description=home['meta']['description'], path='',
                  source_url=ORIGIN + '/', body=body, footer_class='home-footer')


def page_description(p):
    # an unpublished page uses the shell's own neutral summary (description_pending), never translator copy
    if p['status'] == 'approved' or RENDER_DRAFTS:
        return p.get('description_zh', '')
    return p.get('description_pending') or p.get('description_zh', '')


def page_article(p, base):
    approved = p['status'] == 'approved' or RENDER_DRAFTS
    where = str(p['_path'])
    sub = f'<p class="a-subtitle">{esc(p["subtitle_zh"])}</p>' if p.get('subtitle_zh') else ''
    en = esc(p['title_en']) + (f': {esc(p["subtitle_en"])}' if p.get('subtitle_en') else '')
    # English original title: essays (which have a subtitle block, like the original's italic subtitle) get it as its own
    # italic line under the subtitle; posts carry it inline after the date so the header keeps the original's height
    en_block = f'<p class="a-title-en a-title-en-line" lang="en">{en}</p>' if p.get('subtitle_zh') else ''
    en_inline = '' if p.get('subtitle_zh') else f'<span class="a-title-en" lang="en">{en}</span>'
    head = (f'<h1 class="a-title">{esc(p["title_zh"])}</h1>{sub}{en_block}'
            f'<p class="a-date"><time datetime="{esc(p["date"])}">{zh_date(p["date"])}</time>{en_inline}'
            '</p>' + (f'<p class="a-author">作者：{esc(p["author"])}</p>' if p.get('author') else ''))
    toc, notes = [], []
    if approved:
        html_body, toc, notes = render_markdown(p['body_md'], base, where=where)
        credit = []
        if p.get('translator') and p.get('translator') != p.get('author'):
            credit.append(f'译者：{esc(p["translator"])}')
        if p.get('reviewer'):
            credit.append(f'审校：{esc(p["reviewer"])}')
        credit_html = f'<p class="a-date">{"　".join(credit)}　·　<a href="{esc(p["source_url"])}" target="_blank" rel="noopener noreferrer">英文原文</a></p>' if credit else ''
        main = f'<div id="main-content" class="richText">{html_body}</div>{credit_html}'
    else:
        main = (f'<div id="main-content" class="richText"><p>{esc(page_description(p))}</p>'
                f'<section class="pending" aria-labelledby="pending-title"><p id="pending-title" class="pending-title">中文译本即将发布</p>'
                f'<p>中文全文正在准备中，现在可以先阅读英文原文。</p>'
                f'<a class="button" href="{esc(p["source_url"])}" target="_blank" rel="noopener noreferrer">阅读英文原文 ↗</a></section></div>')
    fn = ''
    if notes:
        def with_back(i, inner):  # back-link goes inside the last paragraph so it never wraps onto a line of its own
            back = f'<a href="#fnref:{i}" role="doc-backlink" aria-label="返回引用 {i}" class="back">↩︎</a>'
            k = inner.rfind('</span>')
            return inner[:k] + back + inner[k:]
        lis = ''.join(f'<li id="fn:{i}" class="fn-item"><sup class="fn-number">{i}</sup> {with_back(i, inner)}</li>' for i, inner in notes)
        fn = f'<section class="footnotes" aria-labelledby="footnotes"><h2 id="footnotes" class="fn-heading">脚注</h2><ol class="fn-list">{lis}</ol></section>'
    banner = ('<p role="note" style="border:1px solid var(--theme-border);border-radius:var(--br-8);color:var(--theme-text-secondary);'
              'font-size:var(--font-size-paragraph-sm);line-height:1.6;margin:0 0 .5em;padding:.6em .9em">'
              '<strong>预览 / 测试内容</strong>　本页为虚构的演示文章，仅用于测试排版与渲染管线，'
              '不是 Dario Amodei 的作品，也不是任何原文的译文。</p>') if p.get('preview') else ''
    body = (f'{banner}<section>{head}{main}</section>{fn}'
            f'<section class="backToTop"><div><a href="#top">返回顶部</a></div></section>')
    return layout(base=base, title=f'Dario Amodei — {p["title_zh"]}', description=page_description(p),
                  path=f'{p["type"]}/{p["slug"]}/', source_url=p['source_url'], body=body, toc=toc,
                  noindex=bool(p.get('noindex')) or RENDER_DRAFTS, og_type='article')


def page_simple(base, path, title, inner, source_url):
    body = f'<section><h1 class="p-title">{esc(title)}</h1><div class="richText">{inner}</div></section>'
    return layout(base=base, title=f'Dario Amodei — {title}', description=re.sub(r'<[^>]+>', '', inner)[:120],
                  path=path, source_url=source_url, body=body)


PRIVACY = ('<p>本站（pkusi.com/darioamodei/）为静态页面，不使用统计分析脚本，也不设置 Cookie。'
           '浏览器仅在本地保存深色模式偏好（localStorage，键名 <code lang="en">darkMode</code>），不会上传。</p>'
           '<p>与大多数网站一样，本站服务器及内容分发网络（Cloudflare）可能记录标准访问日志（如 IP 地址、访问时间、请求的页面），仅用于运行和安全维护。</p>'
           '<p>本站不收集电子邮件地址。原站的订阅与隐私政策请见 '
           '<a href="https://darioamodei.com/privacy-policy" target="_blank" rel="noopener noreferrer">darioamodei.com/privacy-policy</a>。</p>')
SUBSCRIBE = ('<p class="lead">新文章的邮件提醒由原站提供。本站不代收电子邮件地址。</p>'
             '<p style="margin-top:1.5em"><a class="button" href="https://darioamodei.com/subscribe" target="_blank" rel="noopener noreferrer">前往原站订阅 ↗</a></p>')


# ---------------------------------------------------------------- fonts
def subset_fonts(out, text):
    fonts = out / 'fonts'
    fonts.mkdir(parents=True, exist_ok=True)
    names = {'Regular': 'Regular-s.p.2v7hwyx73t94c', 'Italic': 'Italic-s.p.0iiy0lwbzsp80', 'Medium': 'Medium-s.p.0ooc-0sgiga5r',
             'SemiBold': 'SemiBold-s.p.3y7u0fjgyvsp7', 'Bold': 'Bold-s.p.0cb95efwu2u8h'}
    for k, v in names.items():
        src = FONTS_SRC / f'Newsreader24pt_{v}.woff2'
        if not src.exists():
            errors.append(f'missing font source {src}')
            continue
        shutil.copyfile(src, fonts / f'Newsreader24pt-{k}.woff2')
    # Chinese: subset to the characters that occur in the built pages (+ a fixed punctuation set)
    base_chars = '，。、；：？！“”‘’（）《》〈〉【】「」『』—…·￥％＋－＝／〔〕～　'
    chars = sorted({c for c in text + base_chars if ord(c) > 0x2000})
    (out / 'fonts' / 'subset-chars.txt').write_text(''.join(chars), 'utf-8')
    for w in ('Regular', 'SemiBold', 'Bold'):
        src = FONTS_SRC / f'NotoSerifSC-{w}.otf'
        if not src.exists():
            errors.append(f'missing font source {src} (download from github.com/notofonts/noto-cjk Serif/SubsetOTF/SC)')
            continue
        subprocess.run(['pyftsubset', str(src), f'--text-file={out / "fonts" / "subset-chars.txt"}', '--flavor=woff2',
                        '--layout-features=*', '--no-hinting', '--desubroutinize',
                        f'--output-file={fonts / f"NotoSerifSC-{w}.subset.woff2"}'], check=True)
    (out / 'fonts' / 'subset-chars.txt').unlink()
    lic = 'Newsreader (c) 2020 The Newsreader Project Authors; Noto Serif SC (c) 2017-2024 Adobe.\nBoth licensed under the SIL Open Font License 1.1: https://openfontlicense.org\n'
    (fonts / 'LICENSE.txt').write_text(lic, 'utf-8')


# ---------------------------------------------------------------- validation
def validate(out, base):
    pages = sorted(out.rglob('index.html'))
    ids_by_file = {}
    for f in pages:
        s = f.read_text('utf-8')
        ids_by_file[f] = set(re.findall(r'\sid="([^"]+)"', s))
    for f in pages:
        s = f.read_text('utf-8')
        rel = f.relative_to(out)
        for href in re.findall(r'(?:href|src)="([^"]+)"', s):
            if href.startswith(('http://', 'https://', 'mailto:')) or href == '#':
                continue
            path, _, frag = href.partition('#')
            path = path.split('?')[0]
            if not path:
                target = f
            elif path.startswith(base):
                target = out / path[len(base):]
            elif path.startswith('/'):
                errors.append(f'{rel}: link {href} leaves {base}')
                continue
            else:
                target = (f.parent / path)
            if target.is_dir() or path.endswith('/'):
                target = target / 'index.html'
            if not target.exists():
                errors.append(f'{rel}: broken internal link {href}')
                continue
            if frag and target.suffix == '.html':
                if frag not in ids_by_file.get(target, set()):
                    errors.append(f'{rel}: link {href} points at missing anchor #{frag}')
        # footnotes: every ref has a note and every note a back-link target
        refs = set(re.findall(r'id="fnref:(\d+)"', s))
        notes = set(re.findall(r'id="fn:(\d+)"', s))
        if refs != notes:
            errors.append(f'{rel}: footnote refs {sorted(refs)} != notes {sorted(notes)}')
        # duplicate ids
        all_ids = re.findall(r'\sid="([^"]+)"', s)
        dup = {i for i in all_ids if all_ids.count(i) > 1}
        if dup:
            errors.append(f'{rel}: duplicate ids {sorted(dup)}')
        # Chinese punctuation lint: half-width punctuation right after a Han character
        txt = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', s, flags=re.S)
        txt = re.sub(r'<[^>]+>', '', txt)
        for m in re.finditer(r'[\u4e00-\u9fff][,;:!?](?=\s|[\u4e00-\u9fff]|$)', txt):
            warnings.append(f'{rel}: half-width punctuation after Han character: “{m.group(0)}”')


# ---------------------------------------------------------------- main
def main():
    global CONTENT, RENDER_DRAFTS
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=None, help='default: site/darioamodei (production) or site-private/darioamodei (--render-drafts)')
    ap.add_argument('--render-drafts', action='store_true',
                    help='LOCAL QA ONLY: render draft bodies (noindex) into site-private/; refuses to write inside site/')
    ap.add_argument('--base', default='/darioamodei/')
    ap.add_argument('--content', default=str(CONTENT), help='content directory (default: content/)')
    ap.add_argument('--with-fixtures', action='store_true', help='also render content/_fixtures/ under /_preview/ (local only)')
    ap.add_argument('--no-preview', action='store_true', help='accepted for compatibility; fixtures are off by default')
    args = ap.parse_args()
    RENDER_DRAFTS = args.render_drafts
    out = Path(args.out or (ROOT / ('site-private' if RENDER_DRAFTS else 'site') / 'darioamodei')).resolve()
    base = args.base
    if RENDER_DRAFTS and (out == (ROOT / 'site').resolve() or (ROOT / 'site').resolve() in out.parents):
        print('ERROR --render-drafts must not write inside site/ (that folder is what publish.sh deploys)')
        return 1
    if args.with_fixtures and not RENDER_DRAFTS and not args.out:
        print('ERROR --with-fixtures needs --render-drafts or an explicit --out outside site/ (fixtures are never deployed)')
        return 1
    CONTENT = Path(args.content)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    pages = {}
    for t in ('essay', 'post'):
        for f in sorted((CONTENT / t).glob('*.zh.md')):
            p = load_md(f)
            if p:
                pages[f'{t}/{p["slug"]}'] = p
    home = yaml.safe_load((CONTENT / 'home.zh.yaml').read_text('utf-8'))
    for s in home['sections']:
        for it in s['items']:
            if 'page' in it and it['page'] not in pages:
                errors.append(f'home.zh.yaml: item page {it["page"]} has no content file')
    if errors:
        return finish(out)

    written = {}
    def write(rel, s):
        d = out / rel
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(s, 'utf-8')
        written[rel] = s

    write('', page_home(home, pages, base))
    for key, p in pages.items():
        write(key, page_article(p, base))
    write('privacy-policy', page_simple(base, 'privacy-policy/', '隐私政策', PRIVACY, ORIGIN + '/privacy-policy'))
    write('subscribe', page_simple(base, 'subscribe/', '订阅新文章提醒', SUBSCRIBE, ORIGIN + '/subscribe'))
    if args.with_fixtures:
        for f in sorted((CONTENT / '_fixtures').glob('*.zh.md')):
            p = load_md(f)
            if p:
                p['type'], p['noindex'], p['preview'] = '_preview', True, True
                write(f'_preview/{p["slug"]}', page_article(p, base))

    # static assets
    shutil.copytree(STATIC / 'css', out / 'css')
    shutil.copytree(STATIC / 'js', out / 'js')
    # deployed CSS/JS carry no source comments (they reference internal research notes)
    for f in (out / 'css').glob('*.css'):
        f.write_text(re.sub(r'\n{2,}', '\n', re.sub(r'/\*.*?\*/', '', f.read_text('utf-8'), flags=re.S)).strip() + '\n', 'utf-8')
    for f in (out / 'js').glob('*.js'):
        f.write_text(re.sub(r'\n{2,}', '\n', re.sub(r'(?m)^\s*//.*$', '', f.read_text('utf-8'))).strip() + '\n', 'utf-8')
    (out / 'assets').mkdir(exist_ok=True)
    for f in (CONTENT / 'assets').rglob('*'):
        rel = f.relative_to(CONTENT / 'assets')
        if f.is_dir() or (not args.with_fixtures and rel.parts[0] == '_preview'):
            continue
        (out / 'assets' / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, out / 'assets' / rel)
    shutil.copyfile(STATIC / 'icon.png', out / 'assets' / 'icon.png')
    subset_fonts(out, ''.join(re.sub(r'<[^>]+>', '', s) for s in written.values()) + (STATIC / 'css' / 'site.css').read_text('utf-8'))

    # cache-busting version = hash of css+js
    import hashlib
    ver = hashlib.sha1((STATIC / 'css' / 'site.css').read_bytes() + (STATIC / 'js' / 'site.js').read_bytes()).hexdigest()[:10]
    for f in out.rglob('index.html'):
        f.write_text(f.read_text('utf-8').replace('{ASSET_VERSION}', ver), 'utf-8')

    # sitemap (public pages only)
    urls = [LIVE_ORIGIN + base + k + ('/' if k else '') for k in written if not k.startswith('_preview')]
    (out / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + ''.join(f'<url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n', 'utf-8')
    if RENDER_DRAFTS:
        (out / 'robots.txt').write_text('User-agent: *\nDisallow: /\n', 'utf-8')
    else:
        (out / 'robots.txt').write_text(f'User-agent: *\nAllow: {base}\nSitemap: {LIVE_ORIGIN}{base}sitemap.xml\n', 'utf-8')
    (out / 'routes.json').write_text(json.dumps([base + k + ('/' if k else '') for k in written if not k.startswith('_preview')], indent=1), 'utf-8')

    validate(out, base)
    if not RENDER_DRAFTS:
        leak_check(out, pages)
    return finish(out)


def body_probes(md, n=12):
    """Distinctive plain-text snippets from a Markdown body (used to prove a draft body is not in the build)."""
    md = FN_DEF.sub('', md)
    out = []
    for para in re.split(r'\n\s*\n', md):
        t = re.sub(r'\[\^[^\]]+\]', '', para)
        t = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', t)
        t = re.sub(r'\{#[^}]*\}|[*_`#>]', '', t).strip()
        han = re.findall(r'[\u4e00-\u9fff]{14,}', t)
        if han:
            out.append(max(han, key=len)[:14])
    step = max(1, len(out) // n)
    return out[::step][:n]


def leak_check(out, pages):
    """Production build: no sentence of an unapproved body may appear in any output file (HTML, XML, JSON, txt)."""
    blob = ''
    for f in out.rglob('*'):
        if f.is_file() and f.suffix in ('.html', '.xml', '.json', '.txt', '.js', '.css'):
            blob += f.read_text('utf-8', 'ignore')
    blob = re.sub(r'<[^>]+>', '', blob)
    for key, p in pages.items():
        if p['status'] == 'approved':
            continue
        for probe in body_probes(p['body_md']):
            if probe in blob:
                errors.append(f'{key}: draft body text leaked into the production build: “{probe}”')


def finish(out):
    for w in warnings:
        print('WARN ', w)
    for e in errors:
        print('ERROR', e)
    n = len(list(out.rglob('index.html'))) if out.exists() else 0
    print(f'built {n} pages into {out} — {len(errors)} error(s), {len(warnings)} warning(s)')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
