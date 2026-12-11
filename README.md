# Luumiya Finance

Static site + Cloudflare Pages Functions. Live: https://finance.luumiya.com

## Hosting: Cloudflare Pages (recommended)
1. Cloudflare Dashboard > Workers & Pages > Create > Pages > Connect to Git > select this repo.
2. Build command: *(empty)*. Output directory: `/` (root). `functions/` is picked up automatically (`/api/search`, `/api/stock`, `/api/market`).
3. Custom domain: add `finance.luumiya.com`. Then in DNS point the CNAME to `<project>.pages.dev` (Cloudflare does this if the domain is on Cloudflare). Remove the old GitHub Pages setting.
4. `.html` URLs automatically 308-redirect to clean URLs; Search Console indexed `.html` pages consolidate to the clean ones.

## Search Console
- Verify with a DNS TXT record (Domain property). Keep `google4a082392566e7911.html` in the repo root if you still use file verification.
- Submit `https://finance.luumiya.com/sitemap.xml`. Inspect the home page URL and click "Request indexing" so the new favicon is picked up (can take days to weeks).

## AdSense - one place
1. Edit `site-config.js`: `adsenseClient: "ca-pub-XXXXXXXXXXXXXXXX"`.
2. Edit `ads.txt`: `google.com, pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0`.
3. AdSense dashboard > Sites > enable Auto ads. Optional `adSlot` in `site-config.js` adds labelled in-article units.
Ads load only after cookie consent and never on 404/offline pages. For EEA/UK/CH personalised ads, use a Google-certified CMP.

## Regenerating pages
All HTML is generated. Do not hand-edit `*.html`; edit `tools-src/` and run the generator (it writes the site into the folder it is configured for in `build.py`). Keep `/api` secrets out of the repo.

## Other
- `worker/gemini-proxy.js`: unchanged. Keep the Gemini key only as a Worker secret.
- `.github/workflows/update-news.yml`: continues to refresh `data/news.json`.
