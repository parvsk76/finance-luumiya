"""Shared currency layer for the generator.

Single source of truth: tools-src/currencies.json (code, symbol, name, locale, decimals, compact style,
example sizes). This module
  * renders the accessible selector markup used on calculator and tool pages (static HTML, works without JS),
  * builds /currency.js by injecting the same JSON into tools-src/currency.js.
Currency is display/input formatting only. There is no exchange-rate feed and no conversion anywhere.
"""
import json, os, html as _h

B = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(B, 'currencies.json'), encoding='utf-8'))
CURRENCIES = DATA['currencies']
CODES = [c['code'] for c in CURRENCIES]
DEFAULT = DATA['default']
INR_ONLY = {'tax', 'ppf', 'nps'}   # calculator keys that apply Indian tax/scheme rules and use Indian rules; the symbol follows the selected currency


def build_js():
    src = open(os.path.join(B, 'currency.js'), encoding='utf-8').read()
    token = '/*__LF_CURRENCY_DATA__*/null'
    assert token in src, 'currency.js placeholder missing'
    payload = {k: DATA[k] for k in ('version', 'default', 'storageKey', 'currencies')}
    return src.replace(token, json.dumps(payload, ensure_ascii=False, separators=(',', ':')))


def options_html(selected=DEFAULT):
    return ''.join(
        f'<option value="{c["code"]}"{" selected" if c["code"] == selected else ""}>'
        f'{c["code"]} - {_h.escape(c["name"])} ({_h.escape(c["symbol"])})</option>' for c in CURRENCIES)


def currency_bar(inr_only=False, subject='calculator'):
    """Accessible, responsive selector. `inr_only` adds a visible explanation for India-specific tools."""
    lock = ('<p class="cur-lock"><strong>Indian rules apply:</strong> tax slabs, scheme limits and rates in this tool are defined in rupees. '
            'The symbol follows the currency you select, but amounts are not converted, so enter values on the rupee scale to get results that match Indian rules.</p>') if inr_only else ''
    return (f'<div class="cur-bar" data-cur-bar role="group" aria-labelledby="cur-label">'
            f'<div class="cur-ctl"><label id="cur-label" for="lf-currency">Currency</label>'
            f'<select id="lf-currency" name="currency" data-cur-select aria-describedby="cur-help cur-status">{options_html()}</select></div>'
            f'<p id="cur-help" class="cur-help">Display only. The selector changes the symbol, number format and example sizes of this {subject}. '
            f'It does not convert amounts and uses no exchange rates. Your choice is saved in this browser.</p>'
            f'{lock}<p id="cur-status" class="cur-status" role="status" aria-live="polite"></p></div>')
