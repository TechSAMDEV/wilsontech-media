"""Verification suite (Python Playwright, installed Chrome). Mirrors the playbook's check.js, mobile.js,
focus.js, measure.js/leading.js, nojs.js and the consent audit.
Usage: python -I tools/check.py <base-url> [outdir]
Exit code 1 if any hard check fails. Screenshots go to outdir (default: ./shots)."""
import json, sys
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip("/")
OUTD = Path(sys.argv[2] if len(sys.argv) > 2 else "shots"); OUTD.mkdir(parents=True, exist_ok=True)
PAGES = ["/", "/solutions", "/company", "/contact", "/privacy", "/terms", "/no-such-page"]
LADDER = [320, 360, 375, 390, 768, 1024, 1440]
HOST = urlparse(BASE).netloc
FAIL, WARN = [], []

SETTLE = """async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { window.scrollTo({top: y, behavior: 'instant'}); await new Promise(r => setTimeout(r, 40)); }
  await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 3000); })));
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  window.scrollTo({top: 0, behavior: 'instant'}); await document.fonts.ready;
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }"""

OVERFLOW = """() => { const w = document.documentElement.clientWidth; const out = [];
  if (document.documentElement.scrollWidth > w + 1) {
    for (const el of document.querySelectorAll('body *')) { const r = el.getBoundingClientRect();
      if (r.width && r.right > w + 1 && getComputedStyle(el).position !== 'fixed' && !el.closest('.hp,.skip,.vh,#drawer'))
        out.push(el.tagName + '.' + (el.className||'').toString().slice(0,40) + ' right=' + Math.round(r.right)); } }
  return {sw: document.documentElement.scrollWidth, w, out: out.slice(0, 6)}; }"""

FONTS = """() => ({body: document.fonts.check('17px Barlow'), display: document.fonts.check('600 40px "Barlow Condensed"'),
  data: document.fonts.check('14px "JetBrains Mono"'), h1: document.querySelectorAll('h1').length,
  bodyFont: getComputedStyle(document.body).fontFamily})"""

TAPS = """() => { const bad = []; for (const el of document.querySelectorAll('a, button, input, select, textarea, label')) {
  if (el.closest('.hp, .skip, #drawer[hidden], .vh, .nav-links')) continue; const r = el.getBoundingClientRect();
  if (!r.width || !r.height || getComputedStyle(el).visibility === 'hidden') continue;
  const inline = el.tagName === 'A' && el.closest('p, li, dd, address, td, figcaption, .consent, .crumbs') && !el.classList.contains('btn') && !el.closest('.foot ul, .contact-lines');
  const min = inline ? 24 : 44;
  if (el.tagName === 'LABEL' && !el.closest('.kind')) continue; if (el.tagName === 'INPUT' && el.closest('.kind label')) continue;
  if (r.height < min - 0.5) bad.push(el.tagName + ' "' + (el.textContent||el.name||'').trim().slice(0,30) + '" h=' + Math.round(r.height)); }
  return bad.slice(0, 10); }"""

MEASURE = """() => { const res = []; const c = document.createElement('canvas').getContext('2d');
  for (const p of document.querySelectorAll('main p, main li span, main dd')) { const t = p.textContent.trim();
    if (t.length < 160) continue; const cs = getComputedStyle(p); const lh = parseFloat(cs.lineHeight); const fs = parseFloat(cs.fontSize);
    const lines = Math.round(p.getBoundingClientRect().height / lh); if (lines < 3) continue;
    res.push({cpl: Math.round(t.length / lines), lh: +(lh / fs).toFixed(2), fs, txt: t.slice(0, 40)}); }
  return res; }"""

CONTRAST = """() => { function rgb(s){const m=s.match(/[\\d.]+/g);return m?m.map(Number):[0,0,0,0]}
  function lum(c){const a=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*a[0]+.7152*a[1]+.0722*a[2]}
  function bg(el){while(el){const c=rgb(getComputedStyle(el).backgroundColor);if(c[3]===undefined||c[3]>0.9)return c;
    const bi=getComputedStyle(el).backgroundImage; if(bi && bi!=='none' && !bi.includes('gradient')) return null; el=el.parentElement}return [255,255,255]}
  const bad=[]; const seen=new Set();
  for(const el of document.querySelectorAll('body *')){ if(!el.childNodes.length) continue;
    const own=[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()); if(!own) continue;
    const r=el.getBoundingClientRect(); if(!r.width||!r.height) continue; if(el.closest('.hp,.vh,#drawer[hidden],.skip,noscript')) continue;
    const cs=getComputedStyle(el); const b=bg(el); if(!b) continue; const f=rgb(cs.color);
    const L1=lum(f),L2=lum(b); const ratio=(Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
    const fs=parseFloat(cs.fontSize), bold=parseInt(cs.fontWeight)>=600; const large=fs>=24||(fs>=18.66&&bold);
    if(ratio<(large?3:4.5)){const k=el.tagName+cs.color+cs.backgroundColor; if(!seen.has(k)){seen.add(k);bad.push(el.tagName+'.'+(el.className||'')+' "'+el.textContent.trim().slice(0,24)+'" '+ratio.toFixed(2))}}}
  return bad.slice(0,10);}"""


def run():
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel="chrome")
        for path in PAGES:
            for w in LADDER:
                ctx = br.new_context(viewport={"width": w, "height": 860 if w > 700 else 720}, device_scale_factor=1)
                pg = ctx.new_page()
                errs, third = [], set()
                pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.on("request", lambda r: third.add(urlparse(r.url).netloc) if urlparse(r.url).netloc not in (HOST, "") else None)
                pg.add_init_script("document.addEventListener('securitypolicyviolation', e => console.error('CSP ' + e.violatedDirective + ' ' + e.blockedURI))")
                pg.goto(BASE + path, wait_until="networkidle")
                pg.evaluate(SETTLE)
                tag = f"{path} @{w}"
                ov = pg.evaluate(OVERFLOW)
                if ov["sw"] > ov["w"] + 1: FAIL.append(f"{tag}: horizontal overflow {ov['sw']}>{ov['w']} {ov['out']}")
                if path == '/no-such-page': errs = [e for e in errs if '404' not in e]
                if errs: FAIL.append(f"{tag}: console errors {errs[:3]}")
                if third: FAIL.append(f"{tag}: third-party requests {sorted(third)}")
                if w in (390, 1440):
                    f = pg.evaluate(FONTS)
                    if not (f["body"] and f["display"]): FAIL.append(f"{tag}: fonts not loaded {f}")
                    if f["h1"] != 1: FAIL.append(f"{tag}: {f['h1']} h1")
                    c = pg.evaluate(CONTRAST)
                    if c: FAIL.append(f"{tag}: contrast {c}")
                    for m in pg.evaluate(MEASURE):
                        if m["lh"] < 1.4: FAIL.append(f"{tag}: leading {m}")
                        if w == 1440 and not (55 <= m["cpl"] <= 80): WARN.append(f"{tag}: measure {m}")
                if w == 390:
                    t = pg.evaluate(TAPS)
                    if t: FAIL.append(f"{tag}: small tap targets {t}")
                if w in (390, 1440):
                    pg.screenshot(path=str(OUTD / f"{path.strip('/').replace('/', '_') or 'home'}-{w}.png"), full_page=True)
                ctx.close()
            print("checked", path, flush=True)

        # drawer is a real modal (mobile)
        ctx = br.new_context(viewport={"width": 390, "height": 760}); pg = ctx.new_page(); pg.goto(BASE + "/", wait_until="networkidle")
        pg.click("#menu-btn")
        st = pg.evaluate("() => ({open: !document.getElementById('drawer').hidden, exp: document.getElementById('menu-btn').getAttribute('aria-expanded'), inert: document.querySelector('main').inert, lock: document.documentElement.classList.contains('drawer-open'), focusIn: document.getElementById('drawer').contains(document.activeElement)})")
        pg.keyboard.press("Escape")
        st2 = pg.evaluate("() => ({closed: document.getElementById('drawer').hidden, focusBack: document.activeElement.id, inert: document.querySelector('main').inert})")
        if not (st["open"] and st["exp"] == "true" and st["inert"] and st["lock"] and st["focusIn"]): FAIL.append(f"drawer open state {st}")
        if not (st2["closed"] and st2["focusBack"] == "menu-btn" and not st2["inert"]): FAIL.append(f"drawer close state {st2}")
        ctx.close()

        # focus ring visible on every surface (desktop): tab through the page
        ctx = br.new_context(viewport={"width": 1440, "height": 900}); pg = ctx.new_page(); pg.goto(BASE + "/", wait_until="networkidle")
        nofocus = []
        for i in range(40):
            pg.keyboard.press("Tab")
            r = pg.evaluate("() => { const e = document.activeElement; const cs = getComputedStyle(e); return {t: e.tagName + ' ' + (e.textContent||e.name||'').trim().slice(0,20), o: cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2}; }")
            if not r["o"] and not r["t"].startswith("BODY"): nofocus.append(r["t"])
        if nofocus: FAIL.append(f"focus ring missing on {nofocus[:6]}")
        ctx.close()

        # no-JS render
        ctx = br.new_context(viewport={"width": 390, "height": 760}, java_script_enabled=False)
        for path in ["/", "/solutions", "/contact"]:
            pg = ctx.new_page(); pg.goto(BASE + path)
            r = pg.evaluate("() => ({h1: !!document.querySelector('h1') && document.querySelector('h1').getBoundingClientRect().height > 0, steps: document.querySelectorAll('.range-steps li').length, tiles: [...document.querySelectorAll('.tile img')].filter(i=>i.getBoundingClientRect().height>0).length})") if False else None
            html_ = pg.content()
            if "<h1" not in html_ or ("<form" in html_ and "nojs-note" not in html_): FAIL.append(f"no-JS {path}: missing h1 or call-us note")
            pg.screenshot(path=str(OUTD / f"nojs-{path.strip('/') or 'home'}-390.png"), full_page=False)
            pg.close()
        ctx.close()

        br.close()


run()
print("\nWARNINGS:" if WARN else "\nno warnings")
for x in WARN: print("  -", x)
print("FAILURES:" if FAIL else "ALL CHECKS PASSED")
for x in FAIL: print("  -", x)
sys.exit(1 if FAIL else 0)
