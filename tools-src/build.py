"""Luumiya Finance site generator. Run: python3 build.py  (writes into the project root)."""
import os, re, json, glob, shutil, hashlib, html as H
from lib import *
import lib
from calcs import CALCS, BY_SLUG
import pages_core as core
import extras as X
import extras2 as X2
import currency as CUR
import compliance as CP
import glossary as GL
from more_content import MORE

B = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(B)  # project root (tools-src is inside it)
ORIG = OUT  # root holds the last generated index.html and style.css
os.chdir(OUT)
_m = re.search(r'adsenseClient:\s*"([^"]*)"', open(f'{B}/site-config.js').read())
lib.ADSENSE = _m.group(1) if _m else ''
meta = json.load(open(f'{B}/content/_meta.json', encoding='utf-8'))
if os.path.exists(f'{B}/content/_meta_extra.json'):   # newer guides keep their metadata here; merged at build time
    meta.update(json.load(open(f'{B}/content/_meta_extra.json', encoding='utf-8')))
rd = lambda p: open(p, encoding='utf-8').read()


# cache-busting version: changes whenever any CSS/JS source changes, so browsers and the CDN never serve a stale style.css or chat.js
ASSET_V = hashlib.sha1(b''.join(open(f'{B}/{n}', 'rb').read() for n in sorted(os.listdir(B)) if n.endswith(('.js', '.css', '.json')))).hexdigest()[:8]


def fix_html(html):
    # 0. Every form field needs an id and a name (browser autofill / accessibility audits)
    field_seq = 0

    def _name(m):
        nonlocal field_seq
        tag, attrs = m.group(1), m.group(2)
        t_match = re.search(r'\btype\s*=\s*["\']?([a-zA-Z0-9_-]+)', attrs, re.I)
        ftype = t_match.group(1).lower() if t_match else ''
        if tag.lower() == 'input' and ftype in ('hidden', 'submit', 'button', 'reset', 'image'):
            return m.group(0)

        has_id = bool(re.search(r'\bid\s*=', attrs, re.I))
        has_name = bool(re.search(r'\bname\s*=', attrs, re.I))
        if has_id and has_name:
            return m.group(0)

        field_seq += 1
        base = ''
        for key, fmt in (('data-f', 'f-{}-range'), ('data-link', 'tick-{}'), ('aria-label', '{}')):
            k = re.search(r'\b' + re.escape(key) + r'\s*=\s*["\']([^"\']*)["\']', attrs, re.I)
            if k and k.group(1).strip():
                base = re.sub(r'[^a-z0-9]+', '-', fmt.format(k.group(1)).lower()).strip('-')[:36]
                break
        if not base:
            base = f'lf-{tag.lower()}-{field_seq}'
        else:
            base = f'{base}-{field_seq}'

        out_attrs = attrs
        if not has_id:
            out_attrs += f' id="{base}"'
        if not has_name:
            out_attrs += f' name="{base}"'
        return f'<{tag}{out_attrs}>'

    html = re.sub(r'<(input|select|textarea)\b([^>]*)>', _name, html, flags=re.I)
    html = re.sub(
        r'(src|href)=(["\'])(/(?:style\.css|[a-z0-9\-]+\.js))\2',
        lambda m: f'{m.group(1)}={m.group(2)}{m.group(3)}?v={ASSET_V}{m.group(2)}',
        html,
        flags=re.I,
    )

    # 1. Ensure <div> with aria-label also has a valid role
    html = re.sub(
        r'<div\b(?![^>]*\brole=)([^>]*\baria-label=)',
        r'<div role="group"\1',
        html,
        flags=re.I,
    )

    # 2. Convert <section> lacking any direct/non-article heading (h1-h6) into <div> (nested-safe)
    def _clean_sections(text):
        sec_open_re = re.compile(r'<section\b([^>]*)>', re.I)
        heading_re = re.compile(r'<h[1-6]\b', re.I)
        article_re = re.compile(r'<article\b.*?</article\s*>', re.I | re.S)

        tokens = []
        pos = 0
        for m in re.finditer(r'<(?:section\b[^>]*>|/section\s*>)', text, re.I):
            if m.start() > pos:
                tokens.append(('text', text[pos:m.start()], None))
            raw = m.group(0)
            if raw.startswith('</'):
                tokens.append(('close', raw, None))
            else:
                attrs = sec_open_re.match(raw).group(1)
                tokens.append(('open', raw, attrs))
            pos = m.end()
        if pos < len(text):
            tokens.append(('text', text[pos:], None))

        close_for = {}
        stack = []
        for idx, tok in enumerate(tokens):
            if tok[0] == 'open':
                stack.append(idx)
            elif tok[0] == 'close' and stack:
                open_idx = stack.pop()
                close_for[open_idx] = idx

        drop_section = set()
        for open_idx, close_idx in close_for.items():
            inner = ''.join(t[1] for t in tokens[open_idx + 1:close_idx])
            inner_no_article = article_re.sub('', inner)
            if not heading_re.search(inner_no_article):
                drop_section.add(open_idx)
                drop_section.add(close_idx)

        out = []
        for idx, tok in enumerate(tokens):
            if tok[0] == 'open':
                out.append(f'<div{tok[2]}>' if idx in drop_section else tok[1])
            elif tok[0] == 'close':
                out.append('</div>' if idx in drop_section else '</section>')
            else:
                out.append(tok[1])
        return ''.join(out)

    html = _clean_sections(html)

    # 3. Prevent heading level jumps (e.g., h1 -> h3 without h2)
    def _fix_headings(text):
        seen_h1 = False
        seen_h2 = False

        def _repl(m):
            nonlocal seen_h1, seen_h2
            slash, lvl, attrs = m.group(1), int(m.group(2)), m.group(3)
            if lvl == 1:
                if not slash:
                    seen_h1 = True
                    seen_h2 = False
                return m.group(0)
            if lvl == 2:
                if not slash:
                    seen_h2 = True
                return m.group(0)
            if lvl == 3 and seen_h1 and not seen_h2:
                return f'<{slash}h2{attrs}>'
            return m.group(0)

        return re.sub(r'<(/?)h([1-6])\b([^>]*)>', _repl, text, flags=re.I)

    html = _fix_headings(html)
    return html


def wr(p, s, mode='w'):
    if 'b' not in mode and p.endswith('.html'):
        s = fix_html(s)
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    open(p, mode, encoding='utf-8' if 'b' not in mode else None).write(s)


# ------------------------------------------------------------------ clean old output
for f in glob.glob('*.html'):
    if not f.startswith('google'): os.remove(f)
for d in ('calculators',):
    shutil.rmtree(d, ignore_errors=True)
for f in ('CNAME', '.nojekyll'):
    if os.path.exists(f): os.remove(f)

TOOLN = {c['slug']: c['name'] for c in CALCS}
NEWS_FEED_BLOCK = '<section class="section"><div class="container"><h2>Official updates</h2><p id="news-status" class="muted">Loading official updates…</p><div id="news-list" class="stack"></div></div></section>'

# ------------------------------------------------------------------ helpers
def clean_title(t):
    t = re.sub(r'\s*\|\s*Luumiya.*$', '', t)
    return t.strip()

def add_crumbs(body, name):
    if 'class="crumbs"' in body: return body
    return body.replace('<h1', f'<p class="crumbs"><a href="/">Home</a> › {name}</p><h1', 1)

def trunc(d, n=170):
    d = re.sub(r'\s+', ' ', H.unescape(d)).strip()
    return d if len(d) <= n else d[:n - 1].rsplit(' ', 1)[0] + '…'

def wrap_existing(slug, path, name=None, kind='WebPage', scripts=(), priority='0.6', og='og-image.png'):
    mt = meta[slug]
    body = GL.body() if slug == 'glossary' else rd(f'{B}/content/{slug}.html')   # glossary is generated from glossary.py
    name = name or clean_title(mt['title'])
    extra = ''
    if slug in X.EXTRA and (X.EXTRA[slug] or X2.X2.get(slug)):
        extra = f'<section class="section alt"><div class="container prose card">{X.EXTRA[slug]}{X2.X2.get(slug, "")}</div></section>'
    if slug.startswith('guide-') and slug in X.GUIDE_X:
        extra = f'<section class="section alt"><div class="container prose card">{X.guide_extra(slug, TOOLN)}</div></section>'
    body = body.replace('<!--CURBAR-->', CUR.currency_bar(False, 'tool'))
    if slug == 'guides':   # new guide appears on the index without touching the long hand-written card list
        card = ('<a class="card" href="/guide-multi-currency-financial-planning"><span class="badge good">Planning</span><h3>Multi-Currency Financial Planning</h3>'
                '<p>Plan goals, loans and investments in USD, AUD, NZD, CAD, INR, EUR, GBP, SGD, AED or JPY and avoid the common comparison mistakes.</p></a>')
        body = body.replace('<div class="grid cols-3">', '<div class="grid cols-3">' + card, 1)
    body = add_crumbs(body, name) + extra
    if MORE.get(slug):
        body += f'<section class="section alt"><div class="container prose card">{MORE[slug]}</div></section>'
    if slug in ('disclaimer', 'privacy-policy', 'terms', 'about', 'contact'):
        body += CP.policy_extra(slug)
    if slug in ('portfolio-analyzer', 'stock-analyzer'):
        body += CP.tool_declaration(False)
    if slug == 'faq':
        # append extra Q&A inside the page as visible details
        body += '<section class="section alt"><div class="container prose card"><h2>More answers about this site</h2>' + ''.join(f'<details class="faq-item"><summary>{q}</summary><p>{a}</p></details>' for q, a in X.NEW_FAQ) + '</div></section>'
    qa = faq_from_html(body)
    ld = [faq_ld(qa)] if qa else []
    if slug == 'glossary': ld.append(GL.ld())
    if kind == 'Article':
        ld.append({'@context': 'https://schema.org', '@type': 'Article', 'headline': name, 'author': {'@type': 'Person', 'name': AUTHOR}, 'publisher': {'@id': SITE + '/#org'},
                   'datePublished': '2026-11-01', 'dateModified': TODAY, 'mainEntityOfPage': SITE + path, 'image': SITE + '/og-image.png', 'inLanguage': 'en-IN'})
    DESC = {'guide-emergency-fund': 'How big an emergency fund should be, where to keep it in India, how to build it step by step and when it is right to use it, with a simple checklist.', 'terms': 'Terms of use for Luumiya Finance: acceptable use, no-advice notice, third-party data, intellectual property, liability limits and governing law in India.'}
    return page(path, name, trunc(DESC.get(slug, mt['desc'])), body, ld=ld, kind=kind, scripts=scripts, priority=priority, og=og,
                trail=[('Home', '/')] + ([('Guides', '/guides')] if slug.startswith('guide-') else []) + [(name, path)])

pages = {}
def emit(path, html):
    fn = ('index' if path == '/' else path.strip('/')) + '.html'
    wr(fn, html)

# ------------------------------------------------------------------ build pages
emit('/', core.home(NEWS_FEED_BLOCK))  # news is filled at runtime by features.js from data/news.json
emit('/calculators', core.hub())
for c in CALCS:
    emit('/calculators/' + c['slug'], core.calc_page(c))
emit('/stock-insight', core.stock_insight())
emit('/cookie-policy', X.policy_from_content('cookie-policy', '/cookie-policy', 'Cookie Policy', 'How Luumiya Finance uses cookies and local storage, Google AdSense advertising choices, and how to change your consent at any time.'))
emit('/editorial-policy', X.policy_from_content('editorial-policy', '/editorial-policy', 'Editorial Policy', 'How Luumiya Finance writes, sources, checks and corrects its guides, calculators and news, and how advertising stays separate from editorial content.'))

APP = ('/app.js',)
CAPP = ('/currency.js', '/app.js')   # tools that show money amounts load the shared currency module first
for slug, kind, sc, pr in [('about', 'AboutPage', (), '0.5'), ('contact', 'ContactPage', APP, '0.5'), ('faq', 'WebPage', (), '0.6'), ('glossary', 'WebPage', (), '0.6'),
                           ('disclaimer', 'WebPage', (), '0.3'), ('privacy-policy', 'WebPage', (), '0.3'), ('terms', 'WebPage', (), '0.3'),
                           ('markets', 'WebPage', APP, '0.8'), ('mutual-funds', 'WebPage', APP, '0.7'), ('portfolio-analyzer', 'WebApplication', CAPP, '0.8'), ('stock-analyzer', 'WebApplication', CAPP, '0.8'),
                           ('guides', 'CollectionPage', (), '0.8')]:
    emit('/' + slug, wrap_existing(slug, '/' + slug, kind=kind if kind not in ('WebApplication',) else 'WebPage', scripts=sc, priority=pr))
for slug in meta:
    if slug.startswith('guide-'):
        emit('/' + slug, wrap_existing(slug, '/' + slug, kind='Article', scripts=(), priority='0.7'))

# news page
news_body = f'''<section class="hero small"><div class="container"><p class="crumbs"><a href="/">Home</a> › Official Updates</p><span class="eyebrow">{ic('news')} Updated automatically</span><h1>Official economy and finance updates</h1><p>Headlines from the Press Information Bureau, Government of India, shown with source credit. We do not add opinion; use them to know what changed, then read the full notification at the official source.</p></div></section>
{NEWS_FEED_BLOCK}
<section class="section"><div class="container prose card"><h2>How to use official updates</h2><p>Government and regulator announcements, such as RBI policy decisions, tax notifications, trade agreements and budget measures, can change interest rates, tax rules and market direction. Reading them at the source helps you separate facts from rumours. Our news feed lists the headline and a short summary with the source named, and refreshes automatically.</p><p>When an update affects your money, follow it up with the relevant guide: <a href="/guide-new-tax-regime">tax regime choices</a>, <a href="/guide-capital-gains-tax">capital gains rules</a>, <a href="/guide-home-loan">home loan rates</a> or <a href="/guide-geopolitics">global events and Indian markets</a>. Headlines are informational only and not investment advice.</p></div></section>'''
emit('/news', page('/news', 'Official Economy and Finance Updates', 'Latest Press Information Bureau headlines on the economy, tax, savings and trade, shown with source credit and refreshed automatically.',
                   news_body, trail=[('Home', '/'), ('News', '/news')], scripts=APP, priority='0.7', kind='CollectionPage'))

# site map (human)
def li(p, n): return f'<li><a href="{p}">{n}</a></li>'
sm = '<h2>Tools</h2><ul>' + li('/stock-insight', 'Stock Insight') + li('/stock-analyzer', 'Stock Valuation Analyzer') + li('/portfolio-analyzer', 'Portfolio Analyzer') + li('/markets', 'Markets') + li('/mutual-funds', 'Mutual Funds') + '</ul>'
sm += '<h2>Calculators</h2><ul>' + li('/calculators', 'All calculators') + ''.join(li('/calculators/' + c['slug'], c['name']) for c in CALCS) + '</ul>'
sm += '<h2>Guides</h2><ul>' + li('/guides', 'All guides') + ''.join(li('/' + s, clean_title(meta[s]['title'])) for s in sorted(meta) if s.startswith('guide-')) + '</ul>'
sm += '<h2>Learn and company</h2><ul>' + ''.join(li(p, n) for p, n in [('/news', 'Official updates'), ('/glossary', 'Glossary'), ('/faq', 'FAQ'), ('/about', 'About'), ('/editorial-policy', 'Editorial policy'), ('/contact', 'Contact'), ('/privacy-policy', 'Privacy policy'), ('/cookie-policy', 'Cookie policy'), ('/terms', 'Terms'), ('/disclaimer', 'Disclaimer')]) + '</ul>'
emit('/site-map', page('/site-map', 'Site Map', 'A full list of Luumiya Finance tools, calculators, guides and policy pages in one place so you can find anything quickly.',
    f'<section class="hero small"><div class="container"><p class="crumbs"><a href="/">Home</a> › Site Map</p><h1>Site map</h1><p>Every page on Luumiya Finance.</p></div></section><section class="section"><div class="container prose card">{sm}</div></section>',
    trail=[('Home', '/'), ('Site Map', '/site-map')], priority='0.3'))

# 404 + offline (noindex)
four = f'<section class="hero small"><div class="container"><span class="eyebrow">404</span><h1>Page not found</h1><p>That address does not exist or has moved. Try one of these instead.</p><div class="btn-row"><a class="btn" href="/">Go home</a><a class="btn ghost" href="/stock-insight">Stock Insight</a><a class="btn ghost" href="/calculators">Calculators</a><a class="btn ghost" href="/site-map">Site map</a></div></div></section>'
wr('404.html', page('/404', 'Page not found', 'This page could not be found. Use the links to open Stock Insight, the calculators, the guides or the site map.', four, noindex=True, trail=[('Home', '/'), ('Not found', '/404')]))
lib.PAGES[:] = [p for p in lib.PAGES if p[0] != '/404']
wr('offline.html', page('/offline', 'You are offline', 'You appear to be offline. Reconnect to use the live tools; pages you opened earlier may still load.',
    '<section class="hero small"><div class="container"><h1>You are offline</h1><p>Check your connection and try again. Calculators you already opened may still work.</p></div></section>', noindex=True))
lib.PAGES[:] = [p for p in lib.PAGES if p[0] != '/offline']

# ------------------------------------------------------------------ assets
css = rd(f'{B}/style.src.css')
old = re.sub(r'/\*.*?\*/', '', rd(f'{ORIG}/style.css'), flags=re.S)
keep = re.compile(r'^(\.chat|\.msg|\.tape|\.credit|\.widget|\.quote|\.pick|\.scroll|\.nav-chart|\.check|\.term|\.chips|\.toc|\.article-layout|\.tool-grid|\.meter|\.bar-row|\.bar-label|\.icon\b|#progress)')
chunks = []
for mm in re.finditer(r'([^{}@]+)\{([^{}]*)\}', old):
    sel = mm.group(1).strip()
    body_compact = re.sub(r'\s+', '', mm.group(2).lower())
    if 'display:none' in body_compact and ('.chat-fab' in sel or '.chat-box' in sel):
        continue   # an old build hid the chat widget; that rule must never be carried forward again
    if all(keep.match(s.strip()) for s in sel.split(',')) and not sel.startswith('.toc-inline') and sel != '#progress':
        chunks.append(f'{sel}{{{mm.group(2)}}}')
chunks = list(dict.fromkeys(chunks))   # the root style.css is also the input, so duplicates used to pile up on every build
comp_css = re.sub(r'\.chat-fab\s*\{[^}]*display\s*:\s*none[^}]*\}', '', rd(f'{B}/compliance.css'), flags=re.I | re.S)
css += '\n/* legacy components kept for existing tools */\n' + '\n'.join(chunks) + '\n.hero .crumbs{color:#9fb3e6}.hero .crumbs a{color:#cfdcff}\n.chat-fab{display:inline-flex!important;align-items:center;gap:8px;background:var(--grad);color:#04121f;border:0;border-radius:99px;padding:12px 18px;font-weight:700;cursor:pointer;box-shadow:0 10px 24px rgba(6,182,212,.4)}\n'
mn = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
mn = re.sub(r'\s+', ' ', mn); mn = re.sub(r'\s*([{};,>])\s*', r'\1', mn).replace(';}', '}')
mn += ' ' + re.sub(r'\s+', ' ', re.sub(r'/\*.*?\*/', '', comp_css, flags=re.S))
mn = re.sub(r'(\.chat-fab[^{]*\{[^}]*?)display\s*:\s*none\s*!?\s*important\s*;?', r'\1', mn, flags=re.I)
wr('style.css', mn.strip() + '\n')

for f in ('app.js', 'chat.js', 'consent.js', 'site.js', 'tools.js', 'stock-insight.js', 'site-config.js'):
    s = rd(f'{B}/{f}')
    wr(f, s)
fj = rd(f'{B}/features.js')
old_fetch = 'fetch("/data/market.json?v=" + Date.now(), { cache: "no-store" })'
if old_fetch in fj:
    fj = fj.replace(old_fetch, 'fetch("/api/market").then(function (r) { if (!r.ok) throw 0; return r; }).catch(function () { return fetch("/data/market.json?v=" + Date.now(), { cache: "no-store" }); })')
wr('features.js', fj)
wr('currency.js', CUR.build_js())   # shared currency data from currencies.json
wr('icons.svg', sprite().replace('<svg xmlns="http://www.w3.org/2000/svg" style="display:none">', '<svg xmlns="http://www.w3.org/2000/svg">'))

# search index
idx = [('Stock Insight: search any stock', '/stock-insight', 'stock share price analysis rsi moving average nse bse'), ('Stock valuation analyzer', '/stock-analyzer', 'pe pb peg health score'), ('Portfolio risk analyzer', '/portfolio-analyzer', 'sector concentration rebalance'),
       ('Markets today', '/markets', 'sensex nifty gold dollar'), ('Mutual fund NAV', '/mutual-funds', 'nav returns watchlist'), ('Official news updates', '/news', 'pib rbi headlines'), ('Glossary', '/glossary', 'terms meaning'), ('FAQ', '/faq', 'questions help')]
CURKW = ' currency ' + ' '.join(x.lower() for x in CUR.CODES)
idx += [(c['name'], '/calculators/' + c['slug'], c['short'].lower() + ' ' + c['key'] + ('' if c['key'] in CUR.INR_ONLY else CURKW)) for c in CALCS]
idx += [(clean_title(meta[s]['title']), '/' + s, 'guide learn' + (CURKW + ' multi currency planning expat nri forex' if s == 'guide-multi-currency-financial-planning' else '')) for s in sorted(meta) if s.startswith('guide-')]
wr('search-index.js', 'window.LF_INDEX=' + json.dumps([[a, b, c] for a, b, c in idx], ensure_ascii=False) + ';\n')
if os.path.exists('config.js'):
    os.remove('config.js')

# sitemap / robots / headers
rows = sorted(lib.PAGES, key=lambda p: (-float(p[2]), p[0]))
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for p, lm, pr in rows:
    sm += f'  <url><loc>{SITE}{p if p != "/" else "/"}</loc><lastmod>{lm}</lastmod><priority>{pr}</priority></url>\n'
sm += '</urlset>\n'
wr('sitemap.xml', sm)
wr('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /api/\n\nUser-agent: Mediapartners-Google\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
wr('_headers', '''/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Cross-Origin-Opener-Policy: same-origin-allow-popups

/sw.js
  Cache-Control: no-cache
  Service-Worker-Allowed: /

/ads.txt
  Content-Type: text/plain; charset=utf-8

/*.js
  Cache-Control: public, max-age=86400, stale-while-revalidate=604800
/style.css
  Cache-Control: public, max-age=86400, stale-while-revalidate=604800
/icons.svg
  Cache-Control: public, max-age=604800
/*.png
  Cache-Control: public, max-age=2592000
/favicon.*
  Cache-Control: public, max-age=2592000
/data/*
  Cache-Control: public, max-age=300
/api/*
  X-Robots-Tag: noindex
''')
wr('ads.txt', (f'google.com, {lib.ADSENSE.replace("ca-", "")}, DIRECT, f08c47fec0942fa0\n' if lib.ADSENSE else '# Add your AdSense line here after you set adsenseClient in site-config.js:\n# google.com, pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0\n'))
mf = json.loads(rd('manifest.webmanifest'))
mf['shortcuts'] = [{'name': 'Stock Insight', 'url': '/stock-insight'}, {'name': 'SIP Calculator', 'url': '/calculators/sip-calculator'}, {'name': 'Income Tax Calculator', 'url': '/calculators/income-tax-calculator'}]
wr('manifest.webmanifest', json.dumps(mf, indent=2))
wr('sw.js', '''/* Network first; cache is only the offline fallback. API and data are never cached here. */
var CACHE = "lf-v5", CORE = ["/", "/style.css", "/site.js", "/features.js", "/currency.js", "/tools.js", "/calculators", "/offline", "/favicon.svg"];
self.addEventListener("install", function (e) { e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); })); });
self.addEventListener("activate", function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (n) { return n !== CACHE; }).map(function (n) { return caches.delete(n); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener("fetch", function (e) {
  var url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.indexOf("/data/") === 0 || url.pathname.indexOf("/api/") === 0) return;
  e.respondWith(fetch(e.request).then(function (r) {
    if (r.ok) { var copy = r.clone(); caches.open(CACHE).then(function (c) { c.put(e.request, copy); }); }
    return r;
  }).catch(function () {
    return caches.match(e.request).then(function (m) { return m || (e.request.mode === "navigate" ? caches.match("/offline") : Response.error()); });
  }));
});
''')
print('pages:', len(rows))
