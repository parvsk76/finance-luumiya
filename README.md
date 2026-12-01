# Luumiya Finance (finance.luumiya.com)

## Deploy
1. Upload ALL files and folders to the root of `parvsk76/finance-luumiya`, including the hidden `.github` folder and `.nojekyll`.
2. Settings > Pages: deploy from `main`, `/ (root)`. DNS: CNAME `finance` -> `parvsk76.github.io`. Enable "Enforce HTTPS".
3. Submit `https://finance.luumiya.com/sitemap.xml` in Google Search Console.

## Market data
- TradingView widgets work with no setup. Sensex there is end-of-day; free widgets do not carry NSE (Nifty).
- Optional delayed Nifty/Sensex/Bank Nifty cards: add Actions variable `ENABLE_MARKET_DATA` = `true`, then run the workflow once from the Actions tab.
  - The source is an unofficial Yahoo Finance endpoint. Its terms and exchange data licensing restrict redistribution, especially on a monetised site. It can also stop working. Enable only if you accept that risk; a licensed data vendor is the safe route.
  - GitHub may run schedules late, and disables them in inactive public repositories after 60 days.
  - Cards hide themselves when data is missing or older than 5 days.
  - The repository must be public. If you rename it, change `REMOTE` in `features.js`.

## Maintain
- News: official PIB headlines (credit shown, no outbound links). Feed URL is `CONFIG.feed` in `app.js`.
- Key Dates: `index.html`. Tax rules: `calculators.html` text, `features.js` slabs and guide pages.

## AI chatbot (Gemini, free)
The chat button works immediately as a site-answer search. To switch on Gemini:
1. DELETE any API key that was ever shared or screenshotted, then create a new one in Google AI Studio.
2. Sign in to Cloudflare (free) > Workers & Pages > Create Worker. Paste `worker/gemini-proxy.js` and deploy.
3. Worker > Settings > Variables and Secrets: add SECRET `GEMINI_API_KEY`. Optional variable `GEMINI_MODEL` (default `gemini-3.1-flash-lite`; check it still has a free tier).
4. In `chat.js`, put the Worker URL between the empty quotes on the `CHAT_ENDPOINT` line. The URL is not secret; the key is.
Never commit the key to GitHub. Free-tier data may be used by Google; the relay blocks EEA, UK and Switzerland, and the chat asks users to confirm they are 18+.
The origin check stops other websites using your relay from a browser, not scripts that fake headers, so keep billing off or set a budget.

## AdSense
- Put your publisher ID in `ads.txt`; add the AdSense script to each page `<head>`.
- Make sure the root domain `luumiya.com` loads and serves `ads.txt`.
- Turn on a Google-certified consent message for EEA, UK and Swiss visitors.
- Do not place ads next to calculator buttons or inside the app navigation.

## Google Play (Android app)
1. After the site is live, open https://www.pwabuilder.com, enter the URL and generate the Android package (Trusted Web Activity). Keep the signing key safe.
2. Publish the generated `assetlinks.json` at `/.well-known/assetlinks.json`, using the SHA-256 from Play Console > App signing.
3. In Play Console complete the privacy policy, data safety, content rating, ads and financial features declarations.
4. New personal developer accounts need a closed test with at least 12 testers for 14 continuous days before production access.
5. AdSense policy allows Trusted Web Activities on Android; do not wrap the site in a plain WebView with AdSense code.
