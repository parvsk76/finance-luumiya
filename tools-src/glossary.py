"""Finance glossary: one structured data list -> grouped, linkable, filterable HTML + DefinedTermSet JSON-LD.
Add a term by appending a (term, definition, why it matters, link or None) tuple to the right group."""
import re, html
from lib import SITE, AUTHOR

C = '/calculators/'
GROUPS = [
 ('investing', 'Investing basics', 'The ideas behind growing money over time.', [
  ('Asset allocation', 'The split of your money across equity, debt, gold and cash.', 'It drives most of the risk you take, often more than which individual stock or fund you pick.', '/guide-asset-allocation'),
  ('Compounding', 'Earning returns on earlier returns, so growth speeds up over time.', 'Starting early and staying invested matters more than small differences in the return rate.', C + 'sip-calculator'),
  ('CAGR', 'Compound annual growth rate: the constant yearly rate that links a start value to an end value.', 'It lets you compare investments held for different periods on one scale.', C + 'cagr-calculator'),
  ('Diversification', 'Spreading money across assets, sectors or countries so one failure hurts less.', 'It lowers concentration risk but cannot remove market risk.', '/portfolio-analyzer'),
  ('Rebalancing', 'Selling some of what grew and buying what lagged to return to your target split.', 'It keeps risk at the level you chose instead of letting winners dominate.', '/guide-asset-allocation'),
  ('Risk tolerance', 'How much loss, and how long a slump, you can accept without abandoning the plan.', 'A plan you cannot stick with is worse than a modest one you can.', None),
  ('Time horizon', 'The number of years until you need the money.', 'Short horizons call for stable assets; long horizons can absorb more volatility.', None),
  ('Volatility', 'How widely prices swing around their average.', 'Higher volatility means a wider range of outcomes, in both directions.', None),
  ('Inflation', 'The general rise in prices that reduces what each unit of money buys.', 'Returns below inflation lose purchasing power even when the balance grows.', C + 'inflation-calculator'),
  ('Real return', 'Return after removing inflation, roughly (1 + nominal) / (1 + inflation) - 1.', 'It shows whether your wealth actually grew in what it can buy.', '/guide-multi-currency-financial-planning'),
  ('Liquidity', 'How easily something turns into cash without a large loss.', 'Emergency money must be liquid; long-term money need not be.', '/guide-emergency-fund'),
  ('Emergency fund', 'Cash set aside for job loss, medical bills or urgent repairs.', 'It stops you from selling investments or borrowing at the worst time.', '/guide-emergency-fund')]),
 ('funds', 'Mutual funds and ETFs', 'Terms you meet when choosing a fund.', [
  ('NAV', 'Net asset value: the per-unit value of a mutual fund, calculated after market close.', 'You buy and sell units at NAV, so it matters at the time of the transaction, not as a "cheap or expensive" sign.', '/mutual-funds'),
  ('SIP', 'Systematic investment plan: investing a fixed amount at regular intervals.', 'It builds a habit and averages the purchase price across market ups and downs.', C + 'sip-calculator'),
  ('Step-up SIP', 'A SIP whose amount rises by a set percentage each year.', 'It matches investing to income growth and can lift the final corpus notably.', C + 'stepup-sip-calculator'),
  ('SWP', 'Systematic withdrawal plan: taking a fixed amount from a fund at regular intervals.', 'It turns a corpus into a steady income while the rest stays invested.', C + 'swp-calculator'),
  ('Lumpsum', 'Investing a single large amount at once.', 'Its result depends heavily on the entry point, unlike a spread-out SIP.', C + 'lumpsum-calculator'),
  ('Expense ratio', 'The yearly cost of running a fund, as a share of its assets.', 'A small annual difference compounds into a large gap over many years.', '/guide-index-vs-active'),
  ('Exit load', 'A charge for redeeming fund units before a set period.', 'Check it before investing money you may need soon.', '/guide-mutual-fund-basics'),
  ('AUM', 'Assets under management: the total money a fund or manager looks after.', 'Very small or very large funds can face different practical limits.', None),
  ('ETF', 'Exchange-traded fund: a fund whose units trade on an exchange like shares.', 'It offers low-cost market exposure but needs a demat account and has market-price spreads.', '/guide-index-vs-active'),
  ('Index fund', 'A fund that copies a market index such as the Nifty 50.', 'It aims to match the index at low cost rather than beat it.', '/guide-index-vs-active'),
  ('Tracking error', 'How far an index fund\'s returns differ from its index.', 'Lower tracking error means the fund follows its index more faithfully.', '/guide-index-vs-active'),
  ('Riskometer', 'The risk label printed on mutual fund schemes, from low to very high.', 'It is a quick check that the fund suits your tolerance.', '/guide-mutual-fund-basics')]),
 ('stocks', 'Stocks and valuation', 'Ratios and words used when reading a company.', [
  ('Market capitalisation', 'Share price multiplied by the number of shares outstanding.', 'It shows company size and is used to label large, mid and small caps.', '/stock-insight'),
  ('EPS', 'Earnings per share: net profit divided by the number of shares.', 'It is the base for the P/E ratio and shows profit on a per-share basis.', '/stock-analyzer'),
  ('P/E ratio', 'Price-to-earnings: share price divided by earnings per share.', 'It shows what investors pay for each unit of profit; compare it within the same sector.', '/stock-analyzer'),
  ('P/B ratio', 'Price-to-book: share price divided by book value per share.', 'It is most useful for banks and asset-heavy firms.', '/stock-analyzer'),
  ('PEG ratio', 'The P/E ratio divided by expected earnings growth.', 'It adjusts valuation for growth, though growth estimates are uncertain.', '/stock-analyzer'),
  ('Book value', 'Shareholders\' equity per share on the balance sheet.', 'It is an accounting figure, not what the business is worth in the market.', '/guide-read-financials'),
  ('ROE', 'Return on equity: net profit as a share of shareholders\' equity.', 'It shows how efficiently a company turns owners\' capital into profit.', '/guide-read-financials'),
  ('Debt-to-equity', 'Borrowings divided by shareholders\' equity.', 'High leverage raises risk when profits fall.', '/guide-read-financials'),
  ('Dividend', 'A share of profit paid to shareholders.', 'It is not guaranteed and a high yield can signal trouble.', None),
  ('Dividend yield', 'Annual dividend per share divided by the share price.', 'It shows cash income relative to price, but not total return.', None),
  ('IPO', 'Initial public offering: a company\'s first sale of shares to the public.', 'Read the offer document and risks; listing-day gains are never promised.', '/guide-stock-market-beginners'),
  ('Demat account', 'An account that holds securities in electronic form.', 'You need one, with a SEBI-registered broker, to hold shares and ETFs.', '/guide-stock-market-beginners'),
  ('Bull market', 'A long, broad rise in prices.', 'Optimism can push people to take more risk than planned.', None),
  ('Bear market', 'A long, broad fall in prices, often 20 percent or more from a peak.', 'Staying invested through one is hard; plan for it in advance.', None),
  ('RSI', 'Relative strength index: a 0 to 100 gauge of the speed of recent price changes.', 'Extreme readings flag stretched moves but do not predict reversals.', '/stock-insight'),
  ('Moving average', 'The average price over a set number of days, such as 50 or 200.', 'It smooths noise to show the direction of the trend.', '/stock-insight')]),
 ('loans', 'Loans and credit', 'Words you see on a loan sheet.', [
  ('EMI', 'Equated monthly instalment: the fixed monthly payment on a loan.', 'It combines principal and interest; early payments are mostly interest.', C + 'emi-calculator'),
  ('Principal', 'The amount borrowed, or the amount invested, before interest.', 'Interest is charged on the outstanding principal.', None),
  ('Tenure', 'The length of a loan or deposit.', 'Longer tenure lowers the EMI but raises total interest paid.', C + 'emi-calculator'),
  ('Prepayment', 'Paying part of a loan early, above the scheduled EMI.', 'It cuts interest and tenure; check the lender\'s charges first.', '/guide-home-loan'),
  ('Amortisation', 'The schedule that splits each payment into interest and principal.', 'It shows how the balance falls over time.', C + 'emi-calculator'),
  ('Floating rate', 'An interest rate that moves with a benchmark.', 'Your EMI or tenure can change when rates change.', '/guide-home-loan'),
  ('Credit score', 'A number summarising your repayment history and credit use.', 'A higher score usually earns better loan offers.', '/guide-credit-score'),
  ('Credit utilisation', 'The share of your card limit you are using.', 'Keeping it low supports a healthier credit score.', '/guide-credit-score'),
  ('Collateral', 'An asset pledged to secure a loan.', 'The lender may claim it if you stop repaying.', None)]),
 ('tax', 'Tax and savings schemes', 'Indian tax and small-savings vocabulary.', [
  ('PPF', 'Public Provident Fund: a government-backed 15-year savings scheme.', 'Its interest is set by the government and is tax-free under current rules.', C + 'ppf-calculator'),
  ('NPS', 'National Pension System: a regulated retirement scheme.', 'It invests in a mix of assets and has rules on exit and annuity purchase.', C + 'nps-calculator'),
  ('Old and new tax regime', 'The two ways an individual can compute income tax in India.', 'Which is cheaper depends on your deductions, so compare both.', '/guide-new-tax-regime'),
  ('Capital gains', 'Profit from selling an asset for more than you paid.', 'The tax rate depends on the asset and how long you held it.', '/guide-capital-gains-tax'),
  ('LTCG', 'Long-term capital gains: profit on assets held beyond the set period.', 'Equity LTCG has an annual exemption limit and its own rate.', '/guide-capital-gains-tax'),
  ('STCG', 'Short-term capital gains: profit on assets sold within the set period.', 'It is usually taxed at a higher rate than long-term gains.', '/guide-capital-gains-tax'),
  ('STT', 'Securities transaction tax charged on exchange trades.', 'It is a cost to include when you compute net returns.', None),
  ('Section 80C', 'An old-regime provision allowing deductions on specified investments and payments.', 'It is not available in the new regime, so check before relying on it.', C + 'income-tax-calculator'),
  ('Fixed deposit', 'A bank deposit that pays a set rate for a set period.', 'It is stable, but interest is taxable and may trail inflation.', C + 'fd-calculator'),
  ('Recurring deposit', 'A deposit where you add a fixed amount each month.', 'It suits disciplined saving for short goals.', C + 'rd-calculator')]),
 ('markets', 'Markets and economy', 'Terms from news and policy announcements.', [
  ('Nifty 50', 'An index of 50 large companies listed on the NSE.', 'It is a quick gauge of market mood, not of every stock.', '/markets'),
  ('Sensex', 'An index of 30 large companies listed on the BSE.', 'It is another broad barometer; movements usually mirror the Nifty.', '/markets'),
  ('Repo rate', 'The rate at which the RBI lends short-term money to banks.', 'It influences loan and deposit rates across the economy.', '/guide-home-loan'),
  ('GDP', 'Gross domestic product: the total value of goods and services an economy produces.', 'Growth trends shape company earnings and policy.', '/guide-geopolitics'),
  ('Fiscal deficit', 'The gap between government spending and its revenue, excluding borrowing.', 'It affects government borrowing and bond yields.', None),
  ('Bond yield', 'The return an investor earns from holding a bond.', 'Rising yields can pull money away from equities.', None),
  ('Circuit breaker', 'A limit that pauses trading after a large price move.', 'It cools panic and is set by the exchanges.', None),
  ('FII', 'Foreign institutional investor: an overseas fund investing in Indian markets.', 'Large inflows or outflows can move markets in the short run.', '/guide-geopolitics')]),
 ('currency', 'Currency and planning', 'Words that matter when you plan in more than one currency.', [
  ('Exchange rate', 'The price of one currency in terms of another.', 'It changes constantly and cannot be forecast reliably; Luumiya calculators do not use one.', '/guide-multi-currency-financial-planning'),
  ('Currency selector', 'A display setting that changes the symbol, number format and example sizes of a calculator.', 'It does not convert amounts; enter figures already in the currency you plan in.', '/calculators'),
  ('Forex spread', 'The gap between the buying and selling price of a currency, a cost of converting money.', 'It, plus transfer fees, reduces what arrives on the other side.', None),
  ('Nominal rate', 'A stated interest or return rate before adjusting for inflation.', 'Compare it only alongside inflation and costs.', '/guide-multi-currency-financial-planning'),
  ('Purchasing power', 'How much a unit of money can buy.', 'Inflation lowers it over time, which is why goals need inflating.', C + 'inflation-calculator'),
  ('Currency risk', 'The chance that exchange-rate moves change the value of money you must spend abroad.', 'Matching the currency of assets and goals reduces it.', '/guide-multi-currency-financial-planning'),
  ('Goal inflation', 'Raising a goal\'s present cost by expected price rises to reach its future cost.', 'It stops you from under-saving for distant goals.', C + 'goal-sip-calculator')]),
]

def _id(t): return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')

def terms():
    return [t for _, _, _, ts in GROUPS for t in ts]

def body():
    n = len(terms())
    nav = ''.join(f'<li><a href="#{g}">{h}</a></li>' for g, h, _, _ in GROUPS)
    secs = ''
    for g, h, sub, ts in sorted(GROUPS, key=lambda x: 0):
        items = ''
        for t, d, why, link in sorted(ts, key=lambda x: x[0].lower()):
            more = f' <a href="{link}">Learn more</a>' if link else ''
            items += (f'<div class="term" id="{_id(t)}"><h3>{html.escape(t)}</h3><p>{html.escape(d)}</p>'
                      f'<p class="why"><strong>Why it matters:</strong> {html.escape(why)}{more}</p></div>')
        secs += f'<div class="gloss-group"><h2 id="{g}">{h}</h2><p class="muted">{sub}</p>{items}</div>'
    intro = (f'<p class="lede">{n} plain-English definitions, grouped by topic. Each entry says what the term means and why it matters to a real decision, with a link to the matching calculator or guide. Use the filter to find a word quickly.</p>'
             '<div class="callout tip"><strong>How to use this glossary</strong><ul><li>Type in the filter box to narrow every section at once.</li><li>Jump to a topic with the list below.</li><li>Follow "Learn more" to try the idea with your own numbers.</li></ul></div>')
    note = ('<p class="note">Definitions are general and simplified for education. Tax rules, limits and rates change; check official sources. '
            'They are not personalised financial, investment, tax or legal advice. See the <a href="/disclaimer">disclaimer</a>.</p>')
    return ('<section class="hero small"><div class="container"><span class="eyebrow">Reference</span><h1>Finance Glossary</h1>'
            f'<p>{n} finance terms explained simply, by {AUTHOR}.</p></div></section><section class="section"><div class="container"><article class="prose card guide-v2">'
            f'{intro}<nav class="toc-inline" aria-label="Glossary topics"><strong>Topics</strong><ol>{nav}</ol></nav>'
            f'<label>Filter terms<input id="gloss-q" type="search" placeholder="e.g. SIP, inflation, EMI" autocomplete="off"></label>{secs}{note}</article></div></section>')

def ld():
    return {'@context': 'https://schema.org', '@type': 'DefinedTermSet', 'name': 'Luumiya Finance Glossary', 'url': SITE + '/glossary',
            'hasDefinedTerm': [{'@type': 'DefinedTerm', 'name': t, 'description': d, 'url': f'{SITE}/glossary#{_id(t)}', 'inDefinedTermSet': SITE + '/glossary'} for t, d, _, _ in terms()]}
