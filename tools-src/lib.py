"""Shared layout helpers for the Luumiya Finance static site generator."""
import re, json, html

SITE = 'https://finance.luumiya.com'
TODAY = '2026-12-16'
TODAY_H = '16 December 2026'
BRAND = 'Luumiya Finance'
AUTHOR = 'Parveen Kumar'
EMAIL = 'vaniparveenhindi@gmail.com'

# ---- icons (stroke icons, 24x24 viewBox) -------------------------------------------------
ICONS = {
 'home': '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
 'chart': '<path d="M3 3v18h18"/><path d="M7 15l4-5 3 3 5-7"/>',
 'trend': '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
 'calc': '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 12h2M12 12h2M16 12h0M8 16h2M12 16h2M16 16h0"/>',
 'sip': '<path d="M4 20h16"/><rect x="5" y="12" width="3" height="8"/><rect x="10.5" y="8" width="3" height="12"/><rect x="16" y="4" width="3" height="16"/>',
 'stepup': '<path d="M3 20h5v-5h5v-5h5V5h3"/><path d="M18 5l3 0"/>',
 'lump': '<circle cx="12" cy="12" r="9"/><path d="M12 7v10M9.5 9.5C9.5 8.4 10.6 8 12 8s2.5.6 2.5 1.7S13.4 11.2 12 11.5s-2.5.7-2.5 1.8S10.6 15 12 15s2.5-.5 2.5-1.5"/>',
 'goal': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
 'emi': '<path d="M3 10l9-6 9 6"/><path d="M5 10v9h14v-9"/><path d="M9 19v-5h6v5"/>',
 'ppf': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 'fd': '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18"/><path d="M7 15h4"/>',
 'rd': '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18"/><path d="M8 14h3M13 14h3M8 17h3"/>',
 'nps': '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>',
 'tax': '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5"/><path d="M9 13l6 6M9.5 18.5h.01M14.5 13.5h.01"/>',
 'retire': '<path d="M12 3a8 8 0 0 1 8 8H4a8 8 0 0 1 8-8z"/><path d="M12 11v9a2 2 0 0 0 4 0"/>',
 'swp': '<path d="M4 7h16v12H4z"/><path d="M8 7V4h8v3"/><path d="M12 11v5M10 14l2 2 2-2"/>',
 'cagr': '<path d="M3 3v18h18"/><path d="M7 16c3 0 3-6 6-6s3-4 6-4"/>',
 'inflation': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/><path d="M16 4l3 1-1 3"/>',
 'search': '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
 'book': '<path d="M4 4h6a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H4z"/><path d="M20 4h-6a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h7z"/>',
 'news': '<path d="M4 5h13v14H5a1 1 0 0 1-1-1z"/><path d="M17 9h3v9a1 1 0 0 1-1 1h-2"/><path d="M7 9h7M7 13h7M7 16h4"/>',
 'fund': '<circle cx="12" cy="12" r="9"/><path d="M12 12V3"/><path d="M12 12l6.4 6.4"/>',
 'pie': '<path d="M12 3v9h9a9 9 0 1 1-9-9z"/><path d="M15 3.5A9 9 0 0 1 20.5 9H15z"/>',
 'shield': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
 'bolt': '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
 'info': '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
 'cookie': '<path d="M12 3a9 9 0 1 0 9 9 4 4 0 0 1-4-4 4 4 0 0 1-5-5z"/><path d="M8.5 11h.01M12 15h.01M15.5 13h.01M9 15.5h.01"/>',
 'file': '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
 'warn': '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18h.01"/>',
 'star': '<path d="M12 3l2.8 6 6.2.7-4.6 4.2 1.3 6.1L12 17l-5.7 3 1.3-6.1L3 9.7 9.2 9z"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5"/>',
 'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
 'up': '<path d="M12 19V5M5 12l7-7 7 7"/>',
 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.5 3-6 6.5-6s6.5 2.5 6.5 6"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14c2.2.6 3.5 2.6 3.5 5"/>',
 'compass': '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
}

def sprite():
    s = '<svg xmlns="http://www.w3.org/2000/svg" style="display:none">'
    for k, v in ICONS.items():
        s += f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>'
    return s + '</svg>'

def ic(name, cls=''):
    return f'<svg class="ico {cls}" aria-hidden="true" focusable="false"><use href="/icons.svg#i-{name}"/></svg>'

def esc(s):
    return html.escape(str(s), quote=True)

# ---- navigation ------------------------------------------------------------------------------
NAV = [('Home', '/', 'home'), ('Stock Insight', '/stock-insight', 'search'), ('Calculators', '/calculators', 'calc'),
       ('Markets', '/markets', 'chart'), ('Mutual Funds', '/mutual-funds', 'fund'), ('Guides', '/guides', 'book'),
       ('News', '/news', 'news')]

def header(path):
    items = ''
    for label, href, icon in NAV:
        on = path == href or (href != '/' and path.startswith(href + '/')) or (href == '/guides' and path.startswith('/guide-')) \
            or (href == '/calculators' and path.startswith('/calculators')) or (href == '/stock-insight' and path == '/stock-analyzer')
        cur = ' aria-current="page"' if on else ''
        items += f'<li><a href="{href}"{cur}>{ic(icon)}<span>{label}</span></a></li>'
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="ticker" aria-hidden="true"><div class="ticker-track" id="ticker-track"><span>{ic('bolt')} <b>Stock Insight</b> <i>search any NSE/BSE stock</i></span><span>{ic('calc')} <b>14 calculators</b> <i>SIP, EMI, tax, PPF</i></span><span>{ic('shield')} <b>Educational only</b> <i>not investment advice</i></span><span>{ic('news')} <b>Official updates</b> <i>PIB headlines with credit</i></span><span>{ic('bolt')} <b>Stock Insight</b> <i>search any NSE/BSE stock</i></span><span>{ic('calc')} <b>14 calculators</b> <i>SIP, EMI, tax, PPF</i></span><span>{ic('shield')} <b>Educational only</b> <i>not investment advice</i></span><span>{ic('news')} <b>Official updates</b> <i>PIB headlines with credit</i></span></div></div>
<header class="site-header"><div class="container nav-row">
<a class="brand" href="/"><img src="/favicon-96x96.png" alt="Luumiya Finance logo" width="36" height="36"><span>Luumiya <span>Finance</span></span></a>
<nav class="site-nav" id="site-nav" aria-label="Main"><ul>{items}</ul></nav>
<div class="header-tools"><div class="search"><input id="site-search" type="search" placeholder="Search tools, guides" aria-label="Search the site" autocomplete="off"><div id="search-results"></div></div>
<button class="icon-btn" id="theme-toggle" type="button" aria-label="Switch light or dark theme">{ic('sun')}</button>
<button class="nav-toggle" type="button" aria-controls="site-nav" aria-expanded="false">Menu</button></div>
</div></header>'''

def footer():
    return f'''<footer class="site-footer"><div class="container"><div class="footer-grid">
<div><h2>{BRAND}</h2><p>Free calculators, a stock research tool and plain-English education for Indian investors. Founded by {AUTHOR}.</p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<nav aria-label="Tools"><h2>Tools</h2><ul><li><a href="/stock-insight">Stock Insight</a></li><li><a href="/stock-analyzer">Stock Valuation Analyzer</a></li><li><a href="/portfolio-analyzer">Portfolio Analyzer</a></li><li><a href="/calculators">All Calculators</a></li><li><a href="/calculators/sip-calculator">SIP Calculator</a></li><li><a href="/calculators/emi-calculator">EMI Calculator</a></li><li><a href="/calculators/income-tax-calculator">Income Tax Calculator</a></li></ul></nav>
<nav aria-label="Learn"><h2>Learn</h2><ul><li><a href="/guides">Money Guides</a></li><li><a href="/glossary">Glossary</a></li><li><a href="/faq">FAQ</a></li><li><a href="/news">Official Updates</a></li><li><a href="/markets">Markets</a></li><li><a href="/mutual-funds">Mutual Funds</a></li><li><a href="/site-map">Site Map</a></li></ul></nav>
<nav aria-label="Company and legal"><h2>Company</h2><ul><li><a href="/about">About</a></li><li><a href="/editorial-policy">Editorial Policy</a></li><li><a href="/contact">Contact</a></li><li><a href="/privacy-policy">Privacy Policy</a></li><li><a href="/cookie-policy">Cookie Policy</a></li><li><a href="/terms">Terms</a></li><li><a href="/disclaimer">Disclaimer</a></li><li><button class="link-btn" type="button" data-cookie-settings>Cookie settings</button></li></ul></nav>
</div><p class="legal">&copy; 2026 {BRAND}. Information on this site is for education only and is not investment, tax or legal advice. {BRAND} is not registered with SEBI as an investment adviser or research analyst. Investments in securities markets are subject to market risks; read all related documents carefully. Market data may be delayed and can contain errors.</p><p class="legal">Site: <a href="{SITE}">{SITE.replace('https://', '')}</a> &middot; Author: {AUTHOR} &middot; <a href="mailto:{EMAIL}">{EMAIL}</a> &middot; Outputs are educational, illustrative mathematical estimates, not personalised advice. <a href="/disclaimer">Disclaimer</a> &middot; <a href="/privacy-policy">Privacy</a> &middot; <a href="/terms">Terms</a>.</p></div></footer>
<button id="totop" type="button" aria-label="Back to top">{ic('up')}</button>'''

def crumbs_ld(trail):
    items = []
    for i, (name, path) in enumerate(trail, 1):
        items.append({'@type': 'ListItem', 'position': i, 'name': name, 'item': SITE + path})
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': items}

def org_ld():
    return [
        {'@context': 'https://schema.org', '@type': 'Organization', '@id': SITE + '/#org', 'name': BRAND, 'alternateName': 'Luumiya', 'url': SITE + '/',
         'logo': {'@type': 'ImageObject', 'url': SITE + '/logo-512.png', 'width': 512, 'height': 512},
         'founder': {'@type': 'Person', 'name': AUTHOR}, 'email': EMAIL},
        {'@context': 'https://schema.org', '@type': 'WebSite', '@id': SITE + '/#site', 'name': BRAND, 'alternateName': ['Luumiya', 'Luumiya Finance India'], 'url': SITE + '/', 'inLanguage': 'en-IN',
         'publisher': {'@id': SITE + '/#org'},
         'potentialAction': {'@type': 'SearchAction', 'target': SITE + '/stock-insight?q={search_term_string}', 'query-input': 'required name=search_term_string'}},
    ]

def faq_from_html(body):
    qa = []
    for m in re.finditer(r'<details[^>]*><summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>', body, re.S):
        q = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        a = re.sub(r'<[^>]+>', '', m.group(2)).strip()
        qa.append((html.unescape(q), html.unescape(a)))
    return qa

def faq_ld(qa):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}

def faq_html(qa, heading='Common questions'):
    s = f'<h2 id="faq">{heading}</h2>'
    for q, a in qa:
        s += f'<details><summary>{esc(q)}</summary><p>{esc(a) if "<" not in a else a}</p></details>'
    return s

def jd(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '</script>'

ADSENSE = ''
def adsense_meta():
    return f'<meta name="google-adsense-account" content="{ADSENSE}">\n' if ADSENSE else ''

PAGES = []   # (path, lastmod, priority) of indexable pages for the sitemap

def page(path, title, desc, body, *, trail=None, ld=None, og='og-image.png', noindex=False, scripts=(), kind='WebPage', lastmod=TODAY,
         priority='0.6', modified=None, extra_head='', raw_title=False):
    """Assemble a full HTML document. `path` is the clean URL path (e.g. /guides)."""
    url = SITE + (path if path != '/' else '/')
    t = title if raw_title or title.endswith(BRAND) else f'{title} | {BRAND}'
    if len(t) > 66 and not raw_title: t = f'{title} | Luumiya'
    if len(t) > 66 and not raw_title: t = title
    assert len(desc) <= 175, (path, len(desc))
    trail = trail or [('Home', '/'), (title, path)]
    lds = (ld or []) + [crumbs_ld(trail)] if path != '/' else (ld or [])
    if path != '/':
        lds = [{'@context': 'https://schema.org', '@type': kind, 'name': title, 'url': url, 'description': desc, 'inLanguage': 'en-IN',
                'dateModified': modified or lastmod, 'isPartOf': {'@id': SITE + '/#site'}}] + lds
    else:
        lds = org_ld() + lds
    robots = 'noindex, follow' if noindex else 'index, follow, max-image-preview:large, max-snippet:-1'
    if not noindex:
        PAGES.append((path, lastmod, priority))
    sc = ''.join(f'<script src="{s}" defer></script>' for s in scripts)
    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>try{{var t=localStorage.getItem("lf-theme");if(t==="dark"||(!t&&matchMedia("(prefers-color-scheme: dark)").matches))document.documentElement.setAttribute("data-theme","dark")}}catch(e){{}}</script>
<title>{esc(t)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="{AUTHOR}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#07122b">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en-IN" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta property="og:type" content="{'article' if kind == 'Article' else 'website'}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="en_IN">
<meta property="og:title" content="{esc(t)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(title)} - {BRAND}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(t)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/{og}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon-48x48.png" type="image/png" sizes="48x48">
<link rel="icon" href="/favicon-96x96.png" type="image/png" sizes="96x96">
<link rel="icon" href="/favicon-144x144.png" type="image/png" sizes="144x144">
<link rel="icon" href="/favicon.svg" type="image/svg+xml" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="stylesheet" href="/style.css">
{"" if noindex else adsense_meta()}{extra_head}{''.join(jd(x) for x in lds)}
</head>
<body{' data-noads data-noconsent' if noindex else ''}>
{header(path)}
<main id="main">
{body}
</main>
{footer()}
<script src="/site-config.js" defer></script><script src="/consent.js" defer></script><script src="/search-index.js" defer></script><script src="/features.js" defer></script><script src="/site.js" defer></script>{sc}<script src="/chat.js" defer></script>
</body>
</html>
'''
