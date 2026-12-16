"""Core page builders: home, calculator hub, calculator pages, stock insight."""
import re
from lib import *
from calcs import CALCS, BY_SLUG
from extras2 import TIPS
import currency as CUR
import compliance as CP
from more_content import MORE

HERO_ART = '''<svg class="hero-art float" viewBox="0 0 520 420" role="img" aria-label="Illustration of a rising stock chart with candlesticks and coins">
<defs><linearGradient id="ga" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#10b981"/><stop offset=".6" stop-color="#06b6d4"/><stop offset="1" stop-color="#3b82f6"/></linearGradient>
<linearGradient id="gb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10b981" stop-opacity=".45"/><stop offset="1" stop-color="#10b981" stop-opacity="0"/></linearGradient></defs>
<rect x="20" y="30" width="480" height="340" rx="26" fill="#0e1c3f" stroke="#2a3d73"/>
<g stroke="#ffffff" stroke-opacity=".08"><path d="M50 100h420M50 160h420M50 220h420M50 280h420M50 340h420"/></g>
<g><rect x="78" y="240" width="22" height="70" rx="4" fill="#10b981"/><path d="M89 225v100" stroke="#10b981" stroke-width="3"/>
<rect x="124" y="214" width="22" height="64" rx="4" fill="#ef4444"/><path d="M135 200v92" stroke="#ef4444" stroke-width="3"/>
<rect x="170" y="196" width="22" height="70" rx="4" fill="#10b981"/><path d="M181 182v98" stroke="#10b981" stroke-width="3"/>
<rect x="216" y="176" width="22" height="58" rx="4" fill="#10b981"/><path d="M227 160v88" stroke="#10b981" stroke-width="3"/>
<rect x="262" y="186" width="22" height="50" rx="4" fill="#ef4444"/><path d="M273 170v78" stroke="#ef4444" stroke-width="3"/>
<rect x="308" y="148" width="22" height="70" rx="4" fill="#10b981"/><path d="M319 132v100" stroke="#10b981" stroke-width="3"/>
<rect x="354" y="120" width="22" height="64" rx="4" fill="#10b981"/><path d="M365 104v94" stroke="#10b981" stroke-width="3"/>
<rect x="400" y="96" width="22" height="60" rx="4" fill="#10b981"/><path d="M411 80v90" stroke="#10b981" stroke-width="3"/></g>
<path d="M60 300C120 270 150 250 200 220S290 200 330 160 420 100 462 70V345H60Z" fill="url(#gb)"/>
<path class="draw" d="M60 300C120 270 150 250 200 220S290 200 330 160 420 100 462 70" fill="none" stroke="url(#ga)" stroke-width="5" stroke-linecap="round"/>
<circle cx="462" cy="70" r="9" fill="#fff" stroke="#10b981" stroke-width="4"><animate attributeName="r" values="9;13;9" dur="2s" repeatCount="indefinite"/></circle>
<g class="pop"><rect x="352" y="22" width="128" height="40" rx="12" fill="#10b981"/><text x="416" y="48" text-anchor="middle" font-size="16" font-weight="700" fill="#04121f">+18.4% 1Y</text></g>
<circle cx="64" cy="352" r="30" fill="#f5b942"/><circle cx="64" cy="352" r="22" fill="none" stroke="#b7791f" stroke-width="3"/><text x="64" y="360" text-anchor="middle" font-size="24" font-weight="800" fill="#7a4a00">₹</text>
<circle cx="500" cy="300" r="22" fill="#f5b942" opacity=".9"/><text x="500" y="308" text-anchor="middle" font-size="20" font-weight="800" fill="#7a4a00">₹</text>
</svg>'''

def tile(href, icon, title, text, g='', tag='h3'):
    return f'<a class="card reveal" href="{href}"><span class="tile-ico {g}">{ic(icon)}</span><{tag}>{title}</{tag}><p>{text}</p></a>'

# ---------------------------------------------------------------------------------------- home
def home(news_markup):
    calc_tiles = ''.join(tile(f'/calculators/{c["slug"]}', c['icon'], c['name'], c['short'], ['', 'g2', 'g3', 'g4'][i % 4]) for i, c in enumerate(CALCS[:8]))
    guide_cards = [('guide-asset-allocation', 'Asset Allocation: The Decision That Comes First', 'How to split money between equity, debt and gold before choosing any product.'),
                   ('guide-new-tax-regime', 'Old vs New Tax Regime: How to Choose', 'A step-by-step way to compare both regimes using your own deductions.'),
                   ('guide-capital-gains-tax', 'LTCG and STCG Tax Rules', 'Rates, holding periods and the lakh-rupee exemption explained simply.'),
                   ('guide-sip-step-up', 'SIPs and Step-Up Investing', 'How a systematic plan works and why raising it yearly matters.'),
                   ('guide-index-vs-active', 'Index Funds vs Active Funds', 'Cost, tracking error and consistency compared in plain language.'),
                   ('guide-emergency-fund', 'Emergency Fund Planning', 'How much to keep, where to keep it and when to use it.')]
    gc = ''.join(f'<a class="card reveal" href="/{s}"><span class="badge good">Guide</span><h3 style="margin-top:10px">{t}</h3><p>{d}</p></a>' for s, t, d in guide_cards)
    faqs = [('Is Luumiya Finance free to use?', 'Yes. All calculators, the Stock Insight tool and the guides are free. The site is supported by advertising, which is clearly separated from our content.'),
            ('Is Stock Insight a buy or sell recommendation?', 'No. It summarises price trend, momentum, risk, key ratios and recent headlines using fixed, published rules. It never tells you to buy, sell or hold, and we are not a SEBI-registered adviser.'),
            ('Where does the stock data come from?', 'Prices, history and ratios come from third-party market data providers and may be delayed or incomplete. Headlines are shown with source credit. Always confirm prices with your broker.'),
            ('Do you store my inputs or watchlist?', 'Calculator values and your watchlist stay in your own browser. We do not need an account and we do not send your calculator inputs to our servers.'),
            ('How accurate are the calculators?', 'They use standard formulas, described on every page with a worked example. Real products have fees, taxes and changing rates, so treat results as estimates.'),
            ('Which regime or product is best for me?', 'That depends on your income, goals and risk tolerance. Our tools help you compare options, but for personal advice speak to a SEBI-registered adviser or a chartered accountant.')]
    body = f'''<section class="hero"><div class="container hero-grid"><div>
<span class="eyebrow">{ic('bolt')} Free tools for Indian investors</span>
<h1>Research stocks and plan your money <span class="gradtext">with clarity</span></h1>
<p>Search any NSE or BSE stock for trend, momentum, risk, key ratios and the latest headlines. Then plan goals with 14 advanced calculators and plain-English guides, all free and educational.</p>
<form class="hero-search" id="hero-search" role="search" aria-label="Search a stock"><input type="search" placeholder="Search a stock, e.g. Reliance, TCS, HDFC Bank" aria-label="Stock name or symbol" autocomplete="off"><button class="btn pulse" type="submit">{ic('search')} Analyse</button></form>
<div class="hero-chips" role="group" aria-label="Popular stocks"><span style="color:#9fb3e6;font-size:.85rem;align-self:center">Popular:</span><a class="chip" href="/stock-insight?s=RELIANCE.NS">Reliance</a><a class="chip" href="/stock-insight?s=TCS.NS">TCS</a><a class="chip" href="/stock-insight?s=HDFCBANK.NS">HDFC Bank</a><a class="chip" href="/stock-insight?s=INFY.NS">Infosys</a><a class="chip" href="/stock-insight?s=SBIN.NS">SBI</a></div>
</div><div>{HERO_ART}</div></div>
<div class="container"><div class="trust"><div><strong data-count="14" data-suffix="">14</strong><span>advanced calculators</span></div><div><strong data-count="16" data-suffix="">16</strong><span>in-depth money guides</span></div><div><strong>NSE + BSE</strong><span>stock search and signals</span></div><div><strong>100%</strong><span>free, no sign-up</span></div></div></div></section>

<section class="section"><div class="container"><div class="section-head"><div><h2>Our most useful tools</h2><p>Each tool has its own page with a worked example, the formula it uses and answers to common questions.</p></div><a class="btn ghost sm" href="/calculators">See all calculators {ic('arrow')}</a></div>
<div class="grid cols-4"><a class="card featured-card reveal" href="/stock-insight" style="grid-column:span 2"><span class="tile-ico g2">{ic('search')}</span><h3>Stock Insight</h3><p>Type a company name and get price action, trend and momentum signals, volatility, valuation and quality ratios, a composite score and the latest headlines, all in one view.</p><span class="btn sm" style="margin-top:12px">Try Stock Insight {ic('arrow')}</span></a>
{tile('/stock-analyzer', 'pie', 'Valuation Analyzer', 'P/E, P/B, PEG and a 100-point financial health score.', 'g3')}
{tile('/portfolio-analyzer', 'chart', 'Portfolio Analyzer', 'Spot sector and stock concentration risk.', 'g4')}
</div></div></section>

<section class="section alt"><div class="container"><div class="section-head"><div><h2>Calculators for every money decision</h2><p>SIP, loans, tax, retirement and more, each with charts and year-by-year tables.</p></div><a class="btn ghost sm" href="/calculators">All 14 calculators {ic('arrow')}</a></div>
<div class="grid cols-4">{calc_tiles}</div></div></section>

<section class="section" id="market"><div class="container"><div class="section-head"><div><h2>Market snapshot</h2><p>Delayed index levels and live charts from our data partners. Prices are for information only.</p></div><a class="btn ghost sm" href="/markets">Open markets {ic('arrow')}</a></div>
<p><span class="badge" id="session">Market session status</span></p><div class="grid cols-3" id="indices" hidden></div>
<div class="grid cols-2" style="margin-top:20px"><div class="card widget" data-tv="mini-symbol-overview" data-config='{{"symbol":"BSE:SENSEX","width":"100%","height":220,"dateRange":"12M"}}'></div><div class="card widget" data-tv="mini-symbol-overview" data-config='{{"symbol":"FX_IDC:USDINR","width":"100%","height":220,"dateRange":"12M"}}'></div></div>
<p><small>Chart widgets are by TradingView. Sensex in this widget is end-of-day data.</small></p></div></section>

<section class="section alt"><div class="container"><div class="grid cols-2" style="align-items:start"><div class="card reveal"><h2>Money Health Check</h2><form id="health-form" class="check">
<label><input type="checkbox" data-link="/guide-emergency-fund">I have 6 months of expenses set aside</label>
<label><input type="checkbox" data-link="/guide-insurance">I have health insurance</label>
<label><input type="checkbox" data-link="/guide-insurance">My dependants are covered by term insurance, or I have none</label>
<label><input type="checkbox" data-link="/guide-credit-score">I pay card bills in full</label>
<label><input type="checkbox" data-link="/guide-sip-step-up">I invest every month</label>
<label><input type="checkbox" data-link="/guide-asset-allocation">I know my equity and debt split</label></form><div id="health-out"></div></div>
<div class="card reveal"><h2>Key dates</h2><ul><li data-date="2026-12-15"><strong>15 Dec 2026:</strong> Advance tax instalment (cumulative 75%)</li><li data-date="2026-12-31"><strong>31 Dec 2026:</strong> Current small savings rate quarter ends</li><li data-date="2027-03-15"><strong>15 Mar 2027:</strong> Final advance tax instalment (100%)</li><li data-date="2027-03-31"><strong>31 Mar 2027:</strong> Tax year 2026-27 ends</li></ul><p><small>Confirm dates with the official source before acting.</small></p></div></div></div></section>

{news_markup}

<section class="section"><div class="container"><div class="section-head"><div><h2>Featured guides</h2><p>Written by our editor and reviewed against official sources. Updated {TODAY_H}.</p></div><a class="btn ghost sm" href="/guides">All guides {ic('arrow')}</a></div><div class="grid cols-3">{gc}</div></div></section>

<div class="section alt"><div class="container"><div class="grid cols-3">
<div class="card reveal"><span class="tile-ico">{ic('shield')}</span><h3>Independent and educational</h3><p>We do not sell financial products, take commissions or accept payment to rank a stock. Read our <a href="/editorial-policy">editorial policy</a>.</p></div>
<div class="card reveal"><span class="tile-ico g2">{ic('lock')}</span><h3>Private by design</h3><p>No account is needed. Calculator inputs and watchlists stay in your browser. See the <a href="/privacy-policy">privacy policy</a>.</p></div>
<div class="card reveal"><span class="tile-ico g3">{ic('book')}</span><h3>Transparent methods</h3><p>Every calculator states its formula and assumptions, and Stock Insight explains each signal in plain English.</p></div></div></div></div>

<section class="section"><div class="container prose"><h2>Why investors use Luumiya Finance</h2><p>Most people do not need hundreds of tools. They need a few reliable ones, explained honestly. Luumiya Finance gives you a stock research dashboard, fourteen calculators for the decisions Indian households actually face, and guides that explain the reasoning in plain English. Every tool shows its formula, states its assumptions and carries a clear reminder that results are estimates. We keep advertising separate from content, we never sell your data, and we do not recommend products.</p><p>If you are new, a good path is: build an emergency fund, check your insurance, decide your asset allocation, then use the SIP and goal calculators to set a monthly plan. When you are ready to research individual companies, Stock Insight gives a structured first look and points you to the numbers that matter, so that you can ask better questions before you invest.</p></div></section>
<section class="section"><div class="container prose">{MORE['home']}</div></section>
<section class="section"><div class="container prose"><h2 id="faq">Common questions</h2>{''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faqs)}</div></section>'''
    ld = [faq_ld(faqs)]
    return page('/', 'Luumiya Finance: Stock Insight, Calculators and Money Guides for India',
                'Search any NSE or BSE stock for trend, risk and ratios, use 14 free calculators for SIP, EMI, tax and retirement, and learn with plain-English guides.',
                body, ld=ld, kind='WebSite', priority='1.0', scripts=('/app.js',), raw_title=True)

# ---------------------------------------------------------------------------------------- calculators hub
def hub():
    cards = ''.join(tile(f'/calculators/{c["slug"]}', c['icon'], c['name'], c['short'] + '. ' + c['desc'].split('.')[0][:90] + '.', ['', 'g2', 'g3', 'g4'][i % 4], tag='h2') for i, c in enumerate(CALCS))
    faqs = [('Are these calculators free?', 'Yes, every calculator is free, needs no sign-up and runs in your browser.'),
            ('How accurate are the results?', 'Each tool uses a standard formula that is shown on its page along with a worked example. Real products have fees, taxes and changing rates, so use the results as estimates.'),
            ('Which calculator should I start with?', 'If you are saving for a goal, start with the Goal SIP calculator. For loans use the EMI calculator, and for taxes compare regimes with the income tax calculator.'),
            ('Can I share my result?', 'Yes. The page address updates with your inputs, so you can copy the link or use the Share button to send the exact scenario to someone.'),
            ('Do you save what I enter?', 'No. Inputs stay in your browser and are not sent to our servers.')]
    body = f'''<section class="hero small"><div class="container"><span class="eyebrow">{ic('calc')} 14 calculators</span><h1>Financial calculators for India</h1><p>Plan investments, loans, taxes and retirement with tools that show the formula, a chart and a year-by-year table. Pick a calculator below.</p><p class="crumbs"><a href="/">Home</a> › Calculators</p></div></section>
<div class="section"><div class="container"><div class="grid cols-4">{cards}</div></div></div>
<div class="section alt"><div class="container prose"><h2>How to choose the right calculator</h2>
<p>Money decisions fall into a few families. <strong>Growing wealth</strong>: use the SIP, step-up SIP and lumpsum calculators to see compounding at work, and the CAGR calculator to measure what an existing investment has actually earned. <strong>Planning goals</strong>: the goal SIP, retirement and inflation calculators convert tomorrow's costs into a monthly action today. <strong>Safe savings</strong>: the PPF, FD, RD and NPS calculators estimate fixed-rate or government-backed products. <strong>Borrowing and tax</strong>: the EMI and income tax calculators help you compare loan offers and tax regimes before you commit.</p>
<p>Every page follows the same pattern. You adjust sliders or type exact values, the result and chart update instantly, and a short explanation underneath tells you what the formula means, who the tool suits, which mistakes to avoid and how to read the answer. We also link each tool to the guide that explains the idea in more depth, because a number is only useful when you understand the assumptions behind it.</p>
{MORE['calculators']}
<h2>About the assumptions</h2><p>Calculators cannot predict markets. When you enter an expected return, you are making an assumption, not receiving a promise. For planning, we suggest running three scenarios: a cautious one, a realistic one and an optimistic one. If your plan only works in the optimistic case, it needs more time, more money or a smaller goal. Tax rules, interest rates and product features also change, so confirm current rules with official sources or a qualified professional before acting.</p>
{faq_html(faqs)}</div></div>'''
    return page('/calculators', 'Financial Calculators for India: SIP, EMI, Tax, PPF, NPS',
                'Free calculators for SIP, step-up SIP, lumpsum, goals, EMI, PPF, FD, RD, NPS, income tax, retirement, SWP, CAGR and inflation with charts and tables.',
                body, trail=[('Home', '/'), ('Calculators', '/calculators')], ld=[faq_ld(faqs)], priority='0.9', kind='CollectionPage', og='og-calculators.png')

# ---------------------------------------------------------------------------------------- calculator pages
def field_html(f):
    if f.get('sel'):
        opts = ''.join(f'<option value="{v}"{" selected" if v == f["v"] else ""}>{l}</option>' for v, l in f['opts'])
        return f'<div class="field full"><label for="f-{f["id"]}">{f["label"]}</label><select id="f-{f["id"]}" data-f="{f["id"]}" data-default="{f["v"]}">{opts}</select></div>'
    u = f['u']
    money = u == '₹'
    pre = '<span class="cur-sym" data-cur-sym aria-hidden="true">₹</span> ' if money else ''
    mattr = (f' data-money="1" data-base-default="{f["v"]}" data-base-min="{f["min"]}" data-base-max="{f["max"]}" data-base-step="{f["step"]}"') if money else ''
    suf = f' <span style="color:var(--muted)">{u}</span>' if u and u != '₹' else ''
    hint = f'<small>{f["hint"]}</small>' if f.get('hint') else ''
    return (f'<div class="field full"><label for="f-{f["id"]}">{f["label"]}</label>'
            f'<div style="display:flex;gap:10px;align-items:center">{pre}<input type="number" id="f-{f["id"]}" data-f="{f["id"]}" data-default="{f["v"]}" value="{f["v"]}" min="{f["min"]}" max="{f["max"]}" step="{f["step"]}" inputmode="decimal" style="max-width:190px"{mattr}>{suf}</div>'
            f'<input type="range" aria-label="{f["label"]} slider" data-f="{f["id"]}" data-default="{f["v"]}" value="{f["v"]}" min="{f["min"]}" max="{f["max"]}" step="{f["step"]}"{mattr}>{hint}</div>')

def calc_page(c):
    rel_cards = ''.join(tile(f'/calculators/{r}', BY_SLUG[r]['icon'], BY_SLUG[r]['name'], BY_SLUG[r]['short'], ['', 'g2', 'g3'][i % 3]) for i, r in enumerate(c['rel']))
    gmeta = {'guide-sip-step-up': 'SIPs and Step-Up Investing', 'guide-mutual-fund-basics': 'Mutual Fund Basics', 'guide-asset-allocation': 'Asset Allocation', 'guide-emergency-fund': 'Emergency Fund Planning',
             'guide-index-vs-active': 'Index Funds vs Active Funds', 'guide-home-loan': 'Home Loan Guide', 'guide-credit-score': 'Credit Score and Smart Borrowing', 'guide-ppf': 'PPF Explained',
             'guide-nps': 'National Pension System', 'guide-new-tax-regime': 'Old vs New Tax Regime', 'guide-capital-gains-tax': 'LTCG and STCG Tax Rules', 'guide-insurance': 'Term and Health Insurance',
             'guide-read-financials': 'How to Read Financial Statements', 'guide-geopolitics': 'Geopolitics and Indian Markets', 'guide-multi-currency-financial-planning': 'Multi-Currency Financial Planning'}
    inr_only = c['key'] in CUR.INR_ONLY
    guides_l = list(c['guides']) + ['guide-multi-currency-financial-planning']
    gl = ''.join(f'<li><a href="/{g}">{gmeta.get(g, g)}</a></li>' for g in guides_l)
    # prose is written for Indian readers: show rupee amounts as "INR 5 lakh" so text never contradicts the selected currency symbol
    T = lambda s: re.sub(r'₹\s?(?=\d)', 'INR ', s) if isinstance(s, str) else s
    c = dict(c)
    for k in ('intro', 'how', 'example', 'who', 'mistakes', 'tips', 'short', 'desc'):
        if k in c: c[k] = [T(x) for x in c[k]] if isinstance(c[k], list) else T(c[k])
    c['faqs'] = [(T(q), T(a)) for q, a in c['faqs']]
    faq_qa = c['faqs']
    steps = ''.join(f'<li>{s}</li>' for s in ['Enter your numbers in the boxes or drag the sliders. The result updates as you type.', 'Read the highlighted figure first, then check the chart to see how the value builds over time.', 'Open the year-by-year table where available, and try two or three different assumptions before deciding.', 'Use the Share button to copy a link with your exact inputs so you can revisit or send the scenario.'])
    body = f'''<section class="hero small"><div class="container"><p class="crumbs"><a href="/">Home</a> › <a href="/calculators">Calculators</a> › {c['name']}</p><span class="eyebrow">{ic(c['icon'])} Calculator</span><h1>{c['name']}</h1><p>{c['desc']}</p><div class="meta-row"><span>{ic('clock')} Updated {TODAY_H}</span><span>{ic('users')} By {AUTHOR}</span><span>{ic('shield')} Free, no sign-up</span></div></div></section>
<div class="section" style="padding-top:34px"><div class="container">{CP.tool_notice()}{CUR.currency_bar(inr_only)}<div class="calc-wrap" id="calc" data-calc="{c['key']}"{' data-inr-rules' if inr_only else ''}>
<form class="card" id="calc-form" aria-label="{c['name']} inputs"><h2 style="font-size:1.2rem">Your numbers</h2>{''.join(field_html(f) for f in c['fields'])}<div class="btn-row"><button class="btn sm" type="submit" id="calc-submit">Calculate</button><button class="btn ghost sm" type="button" id="calc-reset">Reset</button><button class="btn sm" type="button" id="calc-share">{ic('arrow')} Share this result</button></div><p id="calc-status" class="calc-status" role="status" aria-live="polite" hidden>Calculating…</p></form>
<div class="card calc-out" aria-live="polite"><h2 style="font-size:1.2rem">Result</h2><div id="calc-out"><p class="empty">Calculating...</p></div></div></div>
<noscript><p class="note">This calculator needs JavaScript. Without it, read the formula and worked example below.</p></noscript></div></div>
<div class="section alt"><div class="container"><article class="prose card"><h2>About the {c['name']}</h2>{''.join(f'<p>{p}</p>' for p in c['intro'])}
<h2>How to use this calculator</h2><ol>{steps}</ol>
<h2>How the calculation works</h2>{''.join(f'<p>{p}</p>' for p in c['how'])}
<h2>A worked example</h2><p>{c['example']}</p><p class="note">The worked example is written in Indian rupees (INR). The calculator above uses the currency you select; the formula is identical and only the symbol, number format and example sizes change.</p>
<h2>Who should use it</h2><ul>{''.join(f'<li>{w}</li>' for w in c['who'])}</ul>
<h2>Common mistakes to avoid</h2><ul>{''.join(f'<li>{m}</li>' for m in c['mistakes'])}</ul>
<h2>Tips for better planning</h2><p>{TIPS[c['slug']]}</p>
<h2>Check your result against another source</h2><p>Good habits protect you from small input errors. Re-enter the figures from your own documents (a loan sanction letter, a fund factsheet, a bank deposit receipt), compare the answer with the lender's or fund house's own calculator, and note any difference. A gap of a few rupees usually comes from rounding or day-count rules, while a large gap often means that a fee, a rate reset or a different compounding period is involved. If the numbers still do not match, ask the provider to explain the difference in writing before you commit.</p>
<h2>Assumptions and limits</h2><p>This tool is a planning aid. It uses constant rates and ignores fees, taxes, exit loads and changes in rules unless stated in the result note. Actual outcomes depend on the product you choose, the date of each transaction and market conditions. Figures are rounded to the nearest rupee. Always check the offer document, your lender or fund house, and the latest government notification before acting. The calculations run in your browser, so your inputs are not sent to us.</p>
<h2>Read more</h2><p>Understanding the idea behind a number helps you use it well. These guides explain the concepts in plain English:</p><ul>{gl}</ul>
{faq_html(faq_qa)}
<p class="note">Educational content, not personal financial, tax or investment advice. Luumiya Finance is not a SEBI-registered investment adviser. Rates, rules and limits change; verify with official sources.</p></article></div></div>
{CP.tool_declaration(inr_only)}
<section class="section"><div class="container"><h2>Related calculators</h2><div class="grid cols-3">{rel_cards}</div></div></section>'''
    ld = [faq_ld(faq_qa), {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': c['name'], 'url': f'{SITE}/calculators/{c["slug"]}', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Any',
          'browserRequirements': 'Requires JavaScript', 'inLanguage': 'en-IN', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'INR'}, 'author': {'@type': 'Person', 'name': AUTHOR}}]
    return page(f'/calculators/{c["slug"]}', c['title'], c['desc'], body, trail=[('Home', '/'), ('Calculators', '/calculators'), (c['name'], f'/calculators/{c["slug"]}')], ld=ld,
                scripts=('/currency.js', '/tools.js'), priority='0.8', og='og-calculators.png')

# ---------------------------------------------------------------------------------------- stock insight
def stock_insight():
    faqs = [('What is Stock Insight?', 'It is a free research dashboard. You type a company name or NSE symbol and it shows the price chart, returns, trend and momentum signals, volatility, key financial ratios, recent headlines and a composite Insight Score, each with a plain-English explanation.'),
            ('Is the Insight Score a buy or sell signal?', 'No. The score is a descriptive summary of how a stock has behaved and how it looks on a few widely used measures. It does not forecast prices and it is not a recommendation to buy, sell or hold.'),
            ('How is the Insight Score calculated?', 'It blends trend (30%), momentum (20%), risk (15%), valuation (15%), business quality (10%) and headline tone (10%) using fixed rules. If ratios are missing for a stock, the remaining parts are re-weighted.'),
            ('Where does the data come from?', 'Prices, history and ratios are fetched from third-party market data providers through our own service. They can be delayed by several minutes, can be missing for some companies and may contain errors, so always verify with your broker or the exchange.'),
            ('Which stocks can I search?', 'Stocks and ETFs listed on NSE and BSE. Type the company name, or its NSE symbol such as RELIANCE, TCS or HDFCBANK. For a BSE-only listing add .BO, for example 500325.BO.'),
            ('What do RSI and moving averages mean?', 'RSI measures the speed of recent price changes on a 0 to 100 scale. Moving averages smooth prices over 50 or 200 days to show the direction of the trend. Both are explained inside the results and in our guide on reading the market.'),
            ('Why are some ratios missing?', 'Fundamental data is not available for every company or fund. When it is missing, Stock Insight still shows price-based signals and tells you which measures could not be computed.'),
            ('Is my watchlist private?', 'Yes. Your watchlist and recent searches are stored only in your browser. Clearing site data removes them.')]
    body = f'''<section class="hero small"><div class="container"><p class="crumbs"><a href="/">Home</a> › Stock Insight</p><span class="eyebrow">{ic('search')} New</span><h1>Stock Insight: research any NSE or BSE stock</h1><p>Type a company name to see its trend, momentum, risk, key ratios and latest headlines in one place, explained in plain English.</p></div></section>
<div class="section" style="padding-top:30px"><div class="container">
<div class="card si-search" style="overflow:visible"><form id="si-form" role="search" aria-label="Stock search" autocomplete="off"><label for="si-input">Company name or NSE symbol</label><div class="si-box"><div style="flex:1;position:relative"><input id="si-input" type="search" placeholder="e.g. Reliance, TCS, HDFC Bank, Tata Motors" aria-autocomplete="list" aria-controls="si-list" autocomplete="off"><div class="si-list" id="si-list" role="listbox"></div></div><button class="btn" type="submit">{ic('search')} Analyse stock</button></div></form>
<div class="hero-chips" id="si-chips" style="margin-top:14px" role="group" aria-label="Popular stocks"></div><div id="si-lists" style="margin-top:12px"></div></div>
<div id="si-out" style="margin-top:20px" aria-live="polite"><div class="card empty">{ic('chart')}<h2 style="margin-top:10px">Search a stock to begin</h2><p>Pick a popular name above or type a company. You will get a score out of 100, a chart with moving averages, key numbers, plain-English signals and the latest headlines.</p></div></div>
</div></div>
<div class="section alt"><div class="container"><article class="prose card"><h2>What you get in every Stock Insight report</h2>
<p>Stock Insight is built for investors who want a quick, structured first look at a company before reading annual reports or speaking to an adviser. Instead of showing a wall of numbers, it explains each measure in everyday language, so a new investor can understand why a signal is positive, cautious or negative.</p>
<ul><li><strong>Price and returns.</strong> The latest price, day range, 52-week range and returns over one week to one year show how the market has treated the stock recently.</li><li><strong>Trend.</strong> The 50-day and 200-day moving averages reveal whether the stock is in an uptrend, a downtrend or a sideways phase.</li><li><strong>Momentum.</strong> The Relative Strength Index (RSI) and MACD histogram show whether buying or selling pressure is building or fading.</li><li><strong>Risk.</strong> Annualised volatility and the worst peak-to-trough fall in the last year give a feel for how bumpy the ride has been.</li><li><strong>Valuation and quality.</strong> P/E, P/B, return on equity, debt-to-equity and margins, when available, help you judge what you pay and what you get.</li><li><strong>Headlines.</strong> Recent news with source credit, tagged with a simple tone reading, so you notice events that could move the price.</li></ul>
<h2>How to read the Insight Score</h2><p>The score runs from 0 to 100 and combines up to six parts: trend (30%), momentum (20%), risk (15%), valuation (15%), business quality (10%) and headline tone (10%). A high score means that most of the measures currently look favourable; a low score means that several look weak. It is a snapshot, not a forecast. A stock with a high score can still fall, and a stock with a low score can still recover, so use the score as a starting point for questions rather than an answer.</p>
<p>Look at the individual signals, not just the total. A strong company in a temporary downtrend may need patience, while a cheap-looking stock in a persistent downtrend may be cheap for a reason. Combine this view with the company's annual report, the sector outlook and your own time horizon.</p>
<h2>Limits of technical and ratio-based analysis</h2><p>Moving averages and RSI are based only on past prices. They cannot see a surprise result, a regulatory order or a change in management. Ratios depend on the latest reported financials and on how the data provider classifies items, which is especially tricky for banks and insurers. Small-cap and thinly traded stocks can move sharply on small volumes, so their signals are less reliable. News tone is derived from keywords and can misread sarcasm or context.</p>
<h2>A simple research routine</h2><ol><li>Use Stock Insight to check trend, risk and valuation for a company you already know about.</li><li>Open the <a href="/stock-analyzer">Valuation Analyzer</a> and enter the company's own reported numbers to compute a health score.</li><li>Read our guide on <a href="/guide-read-financials">how to read financial statements</a> and the company's latest results.</li><li>Check how the stock fits your plan in the <a href="/portfolio-analyzer">Portfolio Analyzer</a> so one name does not dominate your savings.</li><li>Decide your amount, time horizon and exit rules before you invest, and consider speaking to a SEBI-registered adviser.</li></ol>
{faq_html(faqs)}
<p class="note"><strong>Important:</strong> Stock Insight is an educational tool. It is not investment advice, a research report or a recommendation. Securities investments are subject to market risk, including loss of capital. Luumiya Finance is not registered with SEBI as an investment adviser or research analyst. See the <a href="/disclaimer">disclaimer</a>.</p></article></div></div>'''
    ld = [faq_ld(faqs), {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'Stock Insight', 'url': SITE + '/stock-insight', 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Any',
                         'inLanguage': 'en-IN', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'INR'}, 'author': {'@type': 'Person', 'name': AUTHOR}}]
    return page('/stock-insight', 'Stock Insight: Analyse Any NSE/BSE Stock Free',
                'Type a stock name to see price trend, RSI, moving averages, volatility, P/E, key ratios, latest headlines and an Insight Score explained in plain English.',
                body, trail=[('Home', '/'), ('Stock Insight', '/stock-insight')], ld=ld, scripts=('/stock-insight.js',), priority='0.9', og='og-stock.png')
