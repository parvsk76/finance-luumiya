"""Post-build audit. Run from the repo root:  python3 tools-src/audit.py
Exits with status 1 when a hard check fails, so the GitHub Action stops before committing a broken build.
Hard failures: canonical/sitemap/title/description/H1/JSON-LD/link problems, new-guide word rule (800-1200),
currency module and compliance blocks missing, policy pages without author/email/site/statement, sw.js and search-index gaps.
Warnings (printed, not failing): pages under 900 main words."""
import re, glob, json, os, sys, datetime

SITE = 'https://finance.luumiya.com'
EMAIL = 'vaniparveenhindi@gmail.com'
AUTHOR = 'Parveen Kumar'
NEW_GUIDE = 'guide-multi-currency-financial-planning'
GUIDE_MIN, GUIDE_MAX = 800, 1200
CODES = ['INR', 'USD', 'AUD', 'NZD', 'CAD', 'EUR', 'GBP', 'SGD', 'AED', 'JPY']
POLICY = ['disclaimer', 'terms', 'privacy-policy', 'editorial-policy', 'cookie-policy', 'about', 'contact']
STATEMENT = 'educational, illustrative mathematical estimates'
UTILITY = ('news.html', 'site-map.html')   # auto-updating / navigational pages exempt from the 900-word warning
INR_ONLY = ('income-tax-calculator', 'ppf-calculator', 'nps-calculator')

bad, warn = [], []


def words(h):
    return len(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style).*?</\1>', '', h, flags=re.S)).split())


rd = lambda p: open(p, encoding='utf-8').read()
smx = rd('sitemap.xml')
sm = re.findall(r'<loc>([^<]+)</loc>', smx)
print('sitemap urls', len(sm), 'dups', len(sm) - len(set(sm)))
if len(sm) != len(set(sm)): bad.append(('sitemap', 'duplicate urls'))
for loc, lm in re.findall(r'<url><loc>([^<]+)</loc><lastmod>([^<]*)</lastmod>', smx):
    try: datetime.date.fromisoformat(lm)
    except ValueError: bad.append(('sitemap lastmod invalid', loc, lm))
if len(re.findall(r'<url>', smx)) != len(re.findall(r'<lastmod>', smx)): bad.append(('sitemap', 'url without lastmod'))
if f'{SITE}/{NEW_GUIDE}' not in sm: bad.append(('sitemap', 'new guide missing'))

titles, descs, can = {}, {}, {}
files = sorted(f for f in glob.glob('*.html') + glob.glob('calculators/*.html') if not f.startswith('google'))
for f in files:
    s = rd(f)
    b = re.search(r'<main.*?</main>', s, re.S).group(0)
    w = words(b)
    c = re.search(r'rel="canonical" href="([^"]+)"', s).group(1)
    ni = 'noindex' in s[:s.find('</head>')]
    t = re.search(r'<title>(.*?)</title>', s).group(1)
    d = re.search(r'name="description" content="([^"]*)"', s).group(1)
    if not ni:
        can[f] = c
        if c not in sm: bad.append((f, 'canonical not in sitemap', c))
        if not c.startswith(SITE + '/') and c != SITE + '/': bad.append((f, 'canonical host', c))
        titles.setdefault(t, []).append(f); descs.setdefault(d, []).append(f)
    if c.endswith('.html'): bad.append((f, 'html canonical'))
    if len(re.findall(r'<h1\b', s)) != 1: bad.append((f, 'h1 count'))
    if len(t) > 70: bad.append((f, 'title long', len(t)))
    if len(d) < 80 or len(d) > 175: bad.append((f, 'description length', len(d)))
    lv = [int(x) for x in re.findall(r'<h([1-6])\b', b)]
    if any(y - x > 1 for x, y in zip(lv, lv[1:])): bad.append((f, 'heading level jump'))
    ldj = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    for j in ldj:
        try: json.loads(j)
        except Exception as e: bad.append((f, 'json-ld', str(e)))
    for h in re.findall(r'href="(/[^"#?]*)', s):
        p = h.strip('/')
        if h == '/' or p == 'api': continue
        if not (os.path.exists(p + '.html') or os.path.exists(p)): bad.append((f, 'broken link', h))
    for h in re.findall(r'(?:src|href)="(/[^"#?]+\.(?:js|css|svg|png|webmanifest))', s):
        if not os.path.exists(h.strip('/')): bad.append((f, 'missing asset', h))
    if '.html"' in re.sub(r'google4a0[^"]*', '', s): bad.append((f, '.html link present'))
    qs = len(re.findall(r'"@type":"Question","name":"', s)); dts = len(re.findall(r'<details', s))
    if qs and qs != dts: bad.append((f, 'faq schema vs details', qs, dts))
    if EMAIL.replace('veen', 'ween') in s: bad.append((f, 'email typo'))
    if not ni and w < 900 and f not in UTILITY: warn.append((f, w))
    if not ni and w < 120: bad.append((f, 'thin page', w))
    print(f'{f:46}{w:5} t={len(t)} d={len(d)}')
for k, v in list(titles.items()) + list(descs.items()):
    if len(v) > 1: bad.append(('duplicate title/description', k[:50], v))
for u in sm:
    p = u.replace(SITE, '').strip('/') or 'index'
    if not os.path.exists(p + '.html'): bad.append(('sitemap url has no file', u))

# ---- new guide: strict word rule
g = rd(NEW_GUIDE + '.html')
gm = words(re.search(r'<main.*?</main>', g, re.S).group(0)); ga = words(re.search(r'<article.*?</article>', g, re.S).group(0))
print(f'NEW GUIDE words: main={gm} article={ga} (allowed {GUIDE_MIN}-{GUIDE_MAX})')
for label, n in (('main', gm), ('article', ga)):
    if not GUIDE_MIN <= n <= GUIDE_MAX: bad.append((NEW_GUIDE, f'{label} word count out of range', n))
if '"@type":"Article"' not in g.replace(' ', ''): bad.append((NEW_GUIDE, 'Article JSON-LD missing'))
for code in CODES:
    if code not in g: bad.append((NEW_GUIDE, 'currency not covered', code))
if 'guide-multi-currency' not in rd('search-index.js'): bad.append(('search-index.js', 'new guide missing'))
if 'guide-multi-currency' not in rd('guides.html'): bad.append(('guides.html', 'new guide not listed'))

# ---- currency module
cj = rd('currency.js')
if '__LF_CURRENCY_DATA__' in cj: bad.append(('currency.js', 'placeholder not replaced'))
for code in CODES:
    if f'"code":"{code}"' not in cj: bad.append(('currency.js', 'missing', code))
for f in glob.glob('calculators/*.html'):
    s = rd(f); slug = os.path.basename(f)[:-5]
    if 'data-cur-select' not in s: bad.append((f, 'no currency selector'))
    if len(re.findall(r'<option value="(?:%s)"' % '|'.join(CODES), s)) < 10: bad.append((f, 'currency options incomplete'))
    if 'tool-notice' not in s or 'tool-declaration' not in s: bad.append((f, 'disclaimer/declaration missing'))
    if '/currency.js' not in s or s.index('/currency.js') > s.index('/tools.js'): bad.append((f, 'currency.js must load before tools.js'))
    if (slug in INR_ONLY) != ('data-inr-only' in s): bad.append((f, 'inr-only flag mismatch'))
for f in ('portfolio-analyzer.html', 'stock-analyzer.html'):
    s = rd(f)
    if 'data-cur-select' not in s or '/currency.js' not in s: bad.append((f, 'currency selector/script missing'))
for f in ('stock-insight.html', 'portfolio-analyzer.html', 'stock-analyzer.html'):
    if 'tool-notice' not in rd(f): bad.append((f, 'disclaimer missing'))

# ---- policy alignment
for slug in POLICY:
    s = re.sub(r'<[^>]+>', ' ', rd(slug + '.html'))
    for need in (AUTHOR, EMAIL, SITE, STATEMENT):
        if need not in s: bad.append((slug + '.html', 'missing declaration text', need))

# ---- robots / sw
rb = rd('robots.txt')
if f'Sitemap: {SITE}/sitemap.xml' not in rb or re.search(r'^Disallow:\s*/\s*$', rb, re.M): bad.append(('robots.txt', 'sitemap line missing or site blocked'))
sw = rd('sw.js'); cv = re.search(r'CACHE = "(lf-v\d+)"', sw)
if not cv: bad.append(('sw.js', 'cache version missing'))
else: print('sw cache', cv.group(1))
for a in re.search(r'CORE = \[(.*?)\]', sw).group(1).replace('"', '').replace(' ', '').split(','):
    if a != '/' and not (os.path.exists(a.strip('/')) or os.path.exists(a.strip('/') + '.html')): bad.append(('sw.js', 'precache asset missing', a))

print('ISSUES', len(bad))
for x in sorted(set(map(str, bad))): print('  FAIL', x)
print('WARN <900 words:', warn)
sys.exit(1 if bad else 0)
