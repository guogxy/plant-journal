#!/usr/bin/env python3
"""Build complete static HTML. No network, package manager, or server required."""
from html import escape
from pathlib import Path
import argparse
import sys

from content import APP_STORE_URL, CONTACT, HOME, PAGES, UI, UPDATED

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://guogxy.github.io/plant-journal/"
PAGES_KEYS = ("privacy", "terms", "support", "licenses")
ICON = ROOT / "assets/app-icon.png"  # Add only the user-approved production icon here.

LANG_SELECT = (
    '<select class="lang-select" data-lang-select aria-label="Language">'
    '<option value="zh">简体中文</option>'
    '<option value="en">English</option>'
    '<option value="fr">Français</option>'
    '<option value="it">Italiano</option>'
    '<option value="es">Español</option>'
    '<option value="de">Deutsch</option>'
    '<option value="ru">Русский</option>'
    '<option value="ja">日本語</option>'
    '<option value="ko">한국어</option>'
    '</select>'
)


def url(locale, page=""):
    if not locale:
        return BASE
    return BASE + locale + "/" + (page + "/" if page else "")


def root_path(page, is_root=False):
    if is_root:
        return ""
    return "../../" if page else "../"


def link(locale, page="", current_page="", is_root=False):
    return root_path(current_page, is_root) + locale + "/" + (page + "/" if page else "")


def header(locale, page, is_root=False):
    t = UI[locale]
    prefix = root_path(page, is_root)
    home_href = "./" if is_root else link(locale, current_page=page)
    other = "zh" if locale == "en" else "en"
    icon = f'<img class="brand-icon" src="{prefix}assets/app-icon.png" width="34" height="34" alt="">' if ICON.exists() else ""
    nav = "".join(
        f'<a href="{("#" + key) if (is_root or not page) else (home_href + "#" + key)}" data-i18n="nav.{key}">{escape(label)}</a>'
        for key, label in t["nav"]
    )
    active = ' aria-current="page"' if page == "support" else ""
    sup_href = link(locale, "support", page, is_root)
    other_href = link(other, page, page, is_root)
    return f"""<a class="skip-link" href="#main">{t['skip']}</a>
<header class="site-header"><div class="wrap nav-inner">
<a class="wordmark" href="{home_href}" aria-label="{escape(t['name'])}">{icon}<span data-i18n="name">{t['name']}</span></a>
<nav class="nav-links" aria-label="{'Main navigation' if locale == 'en' else '主导航'}">{nav}<a href="{sup_href}" data-subpage="support" data-i18n="nav.support"{active}>{t['support']}</a></nav>
<a class="language" href="{other_href}" hreflang="{UI[other]['lang']}" lang="{UI[other]['lang']}" aria-label="{'切换到简体中文' if locale == 'en' else 'Switch to English'}">{t['other']}</a>
{LANG_SELECT}
</div></header>"""


def footer(locale, page, is_root=False):
    t = UI[locale]
    home_href = "./" if is_root else link(locale, current_page=page)
    nav = "".join(
        f'<a href="{link(locale, key, page, is_root)}" data-subpage="{key}" data-i18n="foot.{key}"'
        + (' aria-current="page"' if key == page else '')
        + f'>{t[key]}</a>'
        for key in PAGES_KEYS
    )
    return f"""<footer class="site-footer"><div class="wrap">
<div class="footer-top"><div><a class="wordmark" href="{home_href}" data-i18n="name">{t['name']}</a><p style="font-size:12px;color:var(--muted);margin-top:8px" data-i18n="foot.tagline">{t['footer']}</p></div><nav class="footer-links" aria-label="{'Information' if locale == 'en' else '网站信息'}">{nav}</nav></div>
<div class="footer-bottom"><p data-i18n="foot.copy">© 2026 {t['copyright']}</p><p data-i18n="foot.note">{t['site_note']}</p></div>
</div></footer>"""


def document(locale, page, title, description, body, is_root=False):
    title = escape(title)
    desc = escape(description, quote=True)
    prefix = root_path(page, is_root)
    icon = f'<link rel="icon" type="image/png" href="{prefix}assets/app-icon.png">\n<link rel="apple-touch-icon" href="{prefix}assets/app-icon.png">' if ICON.exists() else ""
    canon = BASE if is_root else url(locale, page)
    page_kind = page if page else "home"
    page_loc_attr = "" if is_root else locale
    return f"""<!doctype html>
<html lang="{UI[locale]['lang']}" data-page-kind="{page_kind}" data-page-locale="{page_loc_attr}" data-asset-prefix="{prefix}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<meta name="theme-color" content="#f7f8f1"><meta name="color-scheme" content="light">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="{url('en', page)}">
<link rel="alternate" hreflang="zh-Hans" href="{url('zh', page)}">
<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="website"><meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}">
<meta property="og:locale" content="{'en_US' if locale == 'en' else 'zh_CN'}">
<meta property="og:site_name" content="{UI[locale]['name']}">
<meta name="twitter:card" content="summary"><link rel="stylesheet" href="{prefix}assets/site.css">
{icon}
<script src="{prefix}assets/i18n.js" defer></script>
</head>
<body>{header(locale, page, is_root)}
{body}
{footer(locale, page, is_root)}
</body></html>
"""


def home(locale, is_root=False):
    c, t = HOME[locale], UI[locale]
    prefix = root_path("", is_root)
    screenshot_file = "reference-screen-en.png" if locale == "en" and (ROOT / "assets/reference-screen-en.png").exists() else "reference-screen.png"
    screenshot_caption = c['screenshot_caption']
    if screenshot_file == "reference-screen-en.png":
        screenshot_caption = screenshot_caption.replace("Development screenshot in Chinese,", "Development screenshot,")
    bands = "".join(
        f'<div class="intro-item"><b data-i18n="band.{i}.t">{escape(a)}</b><span data-i18n="band.{i}.d">{escape(b)}</span></div>'
        for i, (a, b) in enumerate(c['bands'])
    )
    steps = "".join(
        f'<article class="step"><span class="number">0{i+1}</span><h3 data-i18n="step.{i}.t">{escape(a)}</h3><p data-i18n="step.{i}.d">{escape(b)}</p></article>'
        for i, (a, b) in enumerate(c['steps'])
    )
    features = "".join(
        f'<li><b data-i18n="af.{i}.t">{escape(a)}</b><span data-i18n="af.{i}.d">{escape(b)}</span></li>'
        for i, (a, b) in enumerate(c['alignment_features'])
    )
    cards = ""
    for ci, card in enumerate(c['edit_cards']):
        options = "".join(
            f'<li><span data-i18n="ec.{ci}.o{oi}">{escape(a)}</span><span class="control-tag" data-i18n="ec.{ci}.t{oi}">{escape(b)}</span></li>'
            for oi, (a, b) in enumerate(card['options'])
        )
        cards += (
            f'<article class="edit-card"><span class="small-label" data-i18n="ec.{ci}.l">{card["label"]}</span>'
            f'<h3 data-i18n-html="ec.{ci}.t">{card["title"]}</h3><p data-i18n="ec.{ci}.b">{card["body"]}</p>'
            f'<ul class="settings-list">{options}</ul></article>'
        )
    notes = "".join(
        f'<li><h3 data-i18n="dn.{i}.t">{escape(a)}</h3><p data-i18n="dn.{i}.d">{escape(b)}</p></li>'
        for i, (a, b) in enumerate(c['data_notes'])
    )
    sup_href = link(locale, "support", "", is_root)
    priv_href = link(locale, "privacy", "", is_root)
    body = f"""<main id="main">
<div class="wrap"><section class="hero" aria-labelledby="hero-title">
<div class="hero-copy"><p class="eyebrow" data-i18n="hero.eyebrow">{c['eyebrow']}</p><h1 id="hero-title" data-i18n-html="hero.h1">{c['headline']}</h1><p data-i18n="hero.intro">{c['intro']}</p>
<div class="actions"><a class="button" href="{APP_STORE_URL}" data-i18n="hero.cta">{c['cta']}</a><a class="button secondary" href="{sup_href}" data-subpage="support" data-i18n="hero.sec">{c['secondary']}</a></div><span class="status" data-i18n="status">{t['status']} · iPhone & iPad</span></div>
<figure class="hero-visual"><div class="photo-stage"><img src="{prefix}assets/reference-plant.jpg" width="900" height="676" alt="{c['photo_alt']}" fetchpriority="high"><div class="viewfinder" aria-hidden="true"></div><div class="frame-label" aria-hidden="true"><div><strong data-i18n="hero.frameT">{c['frame_title']}</strong><span data-i18n="hero.frameS">{c['frame_sub']}</span></div><i class="crosshair"></i></div></div><figcaption class="visual-caption" data-i18n="hero.cap">{c['photo_caption']}</figcaption></figure>
</section><div class="intro-band">{bands}</div>
<section class="workflow" id="workflow" aria-labelledby="workflow-title"><div class="section-heading"><div><p class="eyebrow" data-i18n="wf.label">{c['workflow_label']}</p><h2 id="workflow-title" data-i18n-html="wf.title">{c['workflow_title']}</h2></div><p data-i18n="wf.intro">{c['workflow_intro']}</p></div><div class="workflow-grid">{steps}</div></section></div>
<section class="dark-section" aria-labelledby="alignment-title"><div class="wrap detail-grid"><div class="detail-copy"><p class="eyebrow" data-i18n="al.label">{c['alignment_label']}</p><h2 id="alignment-title" data-i18n-html="al.title">{c['alignment_title']}</h2><p data-i18n="al.intro">{c['alignment_intro']}</p><ul class="feature-list">{features}</ul></div>
<figure class="screenshot-figure"><div class="phone-frame"><img id="pj-ref-shot" src="{prefix}assets/{screenshot_file}" width="1206" height="2622" loading="lazy" alt="{c['screenshot_alt']}"></div><figcaption data-i18n="shot.cap">{screenshot_caption}</figcaption></figure></div></section>
<div class="wrap"><section class="editing" id="editing" aria-labelledby="editing-title"><div class="section-heading"><div><p class="eyebrow" data-i18n="ed.label">{c['edit_label']}</p><h2 id="editing-title" data-i18n-html="ed.title">{c['edit_title']}</h2></div><p data-i18n="ed.intro">{c['edit_intro']}</p></div><div class="edit-grid">{cards}</div><p class="visual-caption" style="max-width:850px;margin-top:22px" data-i18n="ai.note">{c['ai_note']}</p></section>
<section class="data-section" id="data" aria-labelledby="data-title"><div class="data-grid"><div><p class="eyebrow" data-i18n="da.label">{c['data_label']}</p><h2 id="data-title" data-i18n-html="da.title">{c['data_title']}</h2><p data-i18n="da.intro">{c['data_intro']}</p><a class="text-link" href="{priv_href}" data-subpage="privacy" data-i18n="da.link">{c['data_link']} ↗</a></div><ul class="data-notes">{notes}</ul></div></section>
<section class="closing" aria-labelledby="closing-title"><div><p class="eyebrow" data-i18n="cl.label">{c['closing_label']}</p><h2 id="closing-title" data-i18n="cl.title">{c['closing_title']}</h2><p data-i18n="cl.body">{c['closing_body']}</p></div><a class="button" href="{sup_href}#contact" data-subpage="support" data-hash="#contact" data-i18n="cl.cta">{c['closing_cta']}</a></section></div>
</main>"""
    return document(locale, "", c['title'], c['description'], body, is_root=is_root)


def policy(locale, page):
    c, t = PAGES[locale][page], UI[locale]
    toc = "".join(f'<li><a href="#{key}">{escape(title)}</a></li>' for key, title, _ in c['sections'])
    parts = []
    for key, title, body in c['sections']:
        if body == "__MIT__":
            body = '<pre class="license-text">' + escape((ROOT / "assets/RIFE-LICENSE.txt").read_text()) + '</pre>'
            body += '<p><a href="../../assets/RIFE-LICENSE.txt">' + ('Download the license text' if locale == 'en' else '下载许可文本') + '</a></p>'
        parts.append(f'<section id="{key}"><h2>{escape(title)}</h2>{body}</section>')
    related = ('See also: ' if locale == 'en' else '另见：') + ' · '.join(f'<a href="{link(locale, key, page)}" data-subpage="{key}" data-i18n="foot.{key}">{t[key]}</a>' for key in PAGES_KEYS if key != page)
    body = f"""<main id="main"><div class="wrap">
<header class="document-header"><p class="eyebrow" data-i18n="name">{t['name']}</p><h1 data-i18n="doc.{page}">{c['title']}</h1><p>{c['intro']}</p><p class="date">{t['updated']} · {UPDATED[locale]}</p></header>
<div class="document-grid"><nav class="toc" aria-label="{t['toc']}"><p>{t['toc']}</p><ol>{toc}</ol></nav><div class="prose">{''.join(parts)}<p class="visual-caption">{related}</p></div></div>
</div></main>"""
    return document(locale, page, c['title'] + ' — ' + t['name'], c['intro'], body)


def build():
    outputs = {ROOT / "index.html": home("en", is_root=True)}
    for locale in UI:
        outputs[ROOT / locale / "index.html"] = home(locale, is_root=False)
        for page in PAGES_KEYS:
            outputs[ROOT / locale / page / "index.html"] = policy(locale, page)
    outputs[ROOT / ".nojekyll"] = ""
    outputs[ROOT / "robots.txt"] = f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n"
    urls = [BASE] + [url(locale, page) for locale in UI for page in ("", *PAGES_KEYS)]
    outputs[ROOT / "sitemap.xml"] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>2026-10-26</lastmod></url>\n' for u in urls) + '</urlset>\n'
    icon_link = '<link rel="icon" type="image/png" href="/plant-journal/assets/app-icon.png">' if ICON.exists() else ''
    outputs[ROOT / "404.html"] = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Page not found · Plant Journal</title><meta name="robots" content="noindex">'
        + icon_link
        + '<style>body{font:18px/1.7 -apple-system,BlinkMacSystemFont,sans-serif;background:#f7f8f1;color:#17362b;max-width:650px;padding:12vh 24px;margin:auto}a{color:inherit}h1{font-weight:550;letter-spacing:-.04em}</style>'
        '</head><body><main><p>Plant Journal · 植物记录</p><h1>This page hasn’t taken root.</h1>'
        '<p lang="zh-Hans">没有找到这个页面。</p><p><a href="/plant-journal/en/">English home</a> · <a href="/plant-journal/zh/" lang="zh-Hans">中文首页</a></p></main></body></html>\n'
    )
    return outputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if checked-in generated files are stale")
    args = parser.parse_args()
    stale = []
    for path, text in build().items():
        if args.check:
            if not path.exists() or path.read_text() != text:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    if stale:
        sys.exit("Stale generated files: " + ", ".join(stale))
    print("Static website is current." if args.check else "Built 11 instant 9-language pages, 404, sitemap and robots.txt.")
