# Luumiya Finance (finance.luumiya.com)

## Deploy
1. Upload every file here to the root of `parvsk76/finance-luumiya` (includes `CNAME` and `.nojekyll`).
2. GitHub > Settings > Pages: deploy from branch `main`, folder `/ (root)`.
3. At your DNS provider add a CNAME record: `finance` -> `parvsk76.github.io`.
4. After the certificate is issued, enable "Enforce HTTPS".
5. Submit `https://finance.luumiya.com/sitemap.xml` in Google Search Console.

## Maintain
- RBI repo, PPF, Nifty, Sensex: edit `CONFIG.reference` at the top of `app.js`.
- Tax text: `guides.html`.

## AdSense
- Replace `pub-0000000000000000` in `ads.txt` with your publisher ID.
- Paste the AdSense script into the `<head>` of each page.
- AdSense usually reviews the root domain, so make sure `luumiya.com` loads and serves `ads.txt` too.
- Enable a Google-certified consent message (AdSense > Privacy & messaging) for EEA/UK/Swiss visitors.
