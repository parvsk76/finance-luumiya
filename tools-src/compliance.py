"""AdSense / trust compliance blocks shared by calculators, tools and policy pages.
Everything here is generated from lib.py constants (AUTHOR, EMAIL, SITE) so wording and contact details never drift."""
from lib import SITE, AUTHOR, EMAIL, TODAY_H

STATEMENT = ('Outputs on Luumiya Finance are educational, illustrative mathematical estimates. They are not personalised financial, '
             'investment, tax or legal advice.')


def tool_notice():
    """Prominent notice shown directly above the controls of every calculator and tool."""
    return (f'<aside class="tool-notice" role="note" aria-label="Important disclaimer"><strong>Educational estimate only.</strong> '
            f'{STATEMENT} Results use the numbers and assumptions you enter, ignore fees and taxes unless stated, and do not predict returns. '
            f'Luumiya Finance is not a SEBI-registered investment adviser. Read the <a href="/disclaimer">full disclaimer</a>.</aside>')


def tool_declaration(inr_only=False):
    """Declarations block placed after the tool, with clear space around it and away from any ad unit."""
    fx = ('This tool applies Indian rules defined in rupees. The symbol follows your selected currency, but amounts are not converted.' if inr_only else
          'The currency selector changes symbols, number format and example sizes only. It does not convert money, and the site uses no live '
          'exchange-rate, tax-rate or interest-rate feed. Nothing here promises or guarantees any exchange rate, tax result or return.')
    return (f'<section class="tool-declaration" aria-label="Declarations"><div class="container"><div class="card">'
            f'<h2>Declarations</h2><ul>'
            f'<li><strong>Purpose.</strong> {STATEMENT}</li>'
            f'<li><strong>Currency and rates.</strong> {fx}</li>'
            f'<li><strong>Your data.</strong> Inputs stay in your browser. Only your theme, cookie choice and currency preference are stored on your device.</li>'
            f'<li><strong>Advertising.</strong> Any advertisement is labelled and kept apart from the calculator controls. Advertisers do not influence results.</li>'
            f'<li><strong>Author and contact.</strong> Written and maintained by {AUTHOR}, <a href="mailto:{EMAIL}">{EMAIL}</a>, {SITE.replace("https://", "")}. '
            f'Updated {TODAY_H}.</li></ul></div></div></section>')


def site_declaration():
    """Common closing block for the seven policy and information pages."""
    return (f'<h2 id="site-declaration">Site and author declaration</h2>'
            f'<p><strong>Site:</strong> <a href="{SITE}">{SITE}</a> (Luumiya Finance). <strong>Author and editor:</strong> {AUTHOR}. '
            f'<strong>Contact:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a>. <strong>Last reviewed:</strong> {TODAY_H}.</p>'
            f'<p>{STATEMENT} Luumiya Finance is not a bank, broker or SEBI-registered investment adviser or research analyst. '
            f'Trademarks and brand names that appear on the site belong to their owners and are used only to identify them; no endorsement is implied.</p>')


EXTRA = {
 'disclaimer': '<h2>Calculators, currencies and estimates</h2><p>Every calculator produces an illustrative mathematical estimate from the figures you type. '
               'The currency selector (INR, USD, AUD, NZD, CAD, EUR, GBP, SGD, AED and JPY) is a display and input-formatting choice. It does not convert amounts, '
               'we do not use or show live exchange rates, and we never claim live or guaranteed foreign-exchange, tax or interest data. Tax and scheme calculators '
               '(income tax, PPF, NPS) apply Indian rules defined in rupees; their symbols follow your selection but amounts are never converted. Real products carry fees, taxes, exchange-rate movements and changing rules that a '
               'simple calculator cannot capture.</p><p>Nothing on the site is a promise of returns. Before acting, check official sources and speak to a qualified, '
               'registered professional who knows your situation.</p>',
 'terms': '<h2>Calculators and the currency selector</h2><p>You may use the calculators for personal planning. Results are educational estimates and you use them at your own risk. '
          'The currency selector only changes how numbers are shown; it does not convert money or provide exchange rates. We may change, correct or withdraw any tool without notice.</p>',
 'privacy-policy': '<h2>Currency preference and local storage</h2><p>When you choose a currency, the three-letter code (for example USD) is saved in your browser under the key '
                   '<code>lf_currency_v1</code> so the next visit opens in the same currency. It stays on your device, is not sent to our servers, is not linked to your identity '
                   'and is not used for advertising. You can remove it by clearing site data. A calculator link you share may include a <code>cur</code> value so the recipient sees the same currency.</p>',
 'cookie-policy': '<h2>Currency preference</h2><p>Essential browser storage includes <code>lf_currency_v1</code>, which remembers the display currency you picked in the calculators. '
                  'It holds only a currency code, never leaves your device and needs no consent because the tools cannot remember your choice without it.</p>',
 'editorial-policy': '<h2>Standards for calculators and multi-currency content</h2><p>Each calculator shows its formula, a worked example and its limits. Multi-currency content explains that '
                     'compounding, inflation and loan maths work the same in any currency, while rates, taxes and exchange rates differ and must come from official sources. '
                     'We do not publish exchange-rate forecasts, and we correct errors promptly when readers tell us at '
                     f'<a href="mailto:{EMAIL}">{EMAIL}</a>.</p>',
 'about': f'<h2>Who runs Luumiya Finance</h2><p>Luumiya Finance is an independent educational site at <a href="{SITE}">{SITE}</a>, founded, written and maintained by {AUTHOR}. '
          'Calculators support ten display currencies for planning and learning; they are mathematical estimates, not advice, and not a financial service.</p>',
 'contact': f'<h2>Contact details</h2><p><strong>Author and editor:</strong> {AUTHOR}<br><strong>Email:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a><br>'
            f'<strong>Website:</strong> <a href="{SITE}">{SITE}</a></p><p>We cannot give personal financial, investment, tax or legal advice by email.</p>',
}


def policy_extra(slug):
    """Unique section per page, then the common declaration."""
    return '<section class="section"><div class="container prose card">' + EXTRA.get(slug, '') + site_declaration() + '</div></section>'
