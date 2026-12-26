# Wilson Multimedia Technologies website: source

The ready-to-upload site is in `../site/`. This folder is what generates it, for when the content changes.
The full walkthrough is `Wilson-Website-Handover-Guide.pdf` at the top of the package.

## What is here

| Path | What it is |
|---|---|
| `build.py` | All copy, data and page templates. Writes every page, robots.txt, sitemap.xml, llms.txt, og.jpg and icons into `public/`, then runs the build guards |
| `assets/css/site.css` | Styles, as three tiers of tokens (primitives, roles, components) |
| `assets/js/site.js` | Menu drawer, the three enquiry forms, video-wall motion. The form backend is the `CFG` block at the top |
| `assets/fonts/` | Self-hosted Barlow, Barlow Condensed and JetBrains Mono (SIL Open Font License) |
| `assets/img-src/` | Image masters. The build writes resized, hashed WebP copies to `public/img/` |
| `assets/src/` | The client's own words and pictures that the copy is taken from: the 2017, 2018, 2020 and 2025 websites, the 2025 company profile and wilsongrc.com. `SOURCE.md` says which page uses what |
| `vercel.json` | Clean addresses, redirects for old wilsontechmedia.com addresses, security and cache headers. `tools/serve.py` reads it too |
| `tools/serve.py` | Local preview server that behaves like the live host |
| `tools/check.py` | Browser test suite: every width from 320 to 1440 px, fonts, console and CSP errors, third-party requests, tap targets, contrast, focus, the menu drawer and rendering without JavaScript |
| `tools/hosting-check.py` | Checks a live host: pages, 404, redirects, headers, caching, canonical domain and form backend |

## Build, preview, test (tested with Python 3.13)

```
pip install -r requirements.txt
python -m playwright install chromium      # only needed for tools/check.py
python build.py
python tools/serve.py 5178                 # then open http://127.0.0.1:5178
python tools/check.py http://127.0.0.1:5178 shots
```

`tools/check.py` drives the installed Google Chrome (`channel="chrome"`). Without Chrome, delete
`channel="chrome"` from that file and it uses the Playwright Chromium download instead.

`build.py` stops with an error if a page breaks a rule: more or fewer than one h1, a missing canonical,
a description over 155 characters, inline styles or scripts (the CSP forbids them), Google Fonts or tracking
pixels, a broken internal link or anchor, structured data that does not match the visible text, a missing
required file, or a banned word.

## Content rules from the client
The banned-word list in `build.py` (`BANNED`) holds the client's standing decisions, so they cannot come back by accident:
- no camera or surveillance products, and no security page
- no LG or other manufacturers' brand names
- no electronic products, televisions, air conditioning, fridges or freezers, and no "customized televisions"
- the slogan is "Wilson … Innovation Beyond Imagination" (not "makes it better")
- the founder is Unachukwu Wilson

Copy comes only from the client's own sources in `assets/src/`. Nothing is invented: no figures, awards or claims the client has not published.

## Changing the domain
Set `SITE` near the top of `build.py` to the client's domain (for example `https://www.example.com`) and rebuild.
It sets canonical links, the sitemap, robots.txt, llms.txt, social-share tags and structured data.

## Upload
Upload the contents of `public/` (after a build) or `../site/` (as delivered), plus the matching file from `../hosting/`.
