"""Checks that a host serves the Wilson site the way it was built to be served. Standard library only.
Usage: python hosting-check.py https://your-domain [path/to/vercel.json]
Checks every page, the 404 page, clean addresses, the old-address redirects, security and cache headers,
and reports which domain the pages name as canonical and where the contact forms send enquiries.
Exit code 1 if any check fails."""
import json, re, sys, urllib.error, urllib.request
from pathlib import Path
from urllib.parse import urlparse

BASE = sys.argv[1].rstrip("/")
CFG = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "vercel.json"
PAGES = ["/", "/solutions", "/company", "/contact", "/privacy", "/terms"]
HEADERS = ["strict-transport-security", "x-content-type-options", "referrer-policy", "permissions-policy", "x-frame-options"]
fails = []


class NoFollow(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPEN = urllib.request.build_opener(NoFollow)


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "wilson-hosting-check"})
    try:
        r = OPEN.open(req, timeout=30)
        return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read().decode("utf-8", "ignore")


def check(ok, label):
    print(("PASS  " if ok else "FAIL  ") + label)
    if not ok:
        fails.append(label)


def redirects_to(path, dest):
    st, h, _ = get(path)
    loc = urlparse(h.get("location", "")).path or "-"
    check(st in (301, 302, 307, 308) and loc == dest, f"{path} redirects to {dest} (got {st} {loc})")


home = ""
for p in PAGES:
    st, h, body = get(p)
    check(st == 200, f"{p} loads (status {st})")
    if p == "/":
        home, home_h = body, h
st, _, body = get("/no-such-page-wilson")
check(st == 404 and "Wilson" in body, f"unknown address shows the site's 404 page (status {st})")

redirects_to("/company.html", "/company")
redirects_to("/company/", "/company")
for r in json.loads(CFG.read_text(encoding="utf-8")).get("redirects", []):
    src = r["source"].replace(":slug*", "old-product").replace(":path*", "old-page")
    redirects_to(src, r["destination"])

for name in HEADERS:
    check(name in home_h, f"header {name}")
check("content-security-policy" in home_h or "content-security-policy-report-only" in home_h, "header content-security-policy (enforced or report-only)")

css = re.search(r'href="(/assets/site\.[0-9a-f]+\.css)"', home)
js = re.search(r'src="(/assets/site\.[0-9a-f]+\.js)"', home)
img = re.search(r'src="(/img/[^"]+\.webp)"', home)
for m, what in ((css, "stylesheet"), (img, "image")):
    if m:
        st, h, _ = get(m.group(1))
        check(st == 200 and "immutable" in h.get("cache-control", ""), f"{what} {m.group(1)} cached for a year ({h.get('cache-control', 'no cache header')})")
    else:
        check(False, f"{what} found on the home page")

canon = re.search(r'<link rel="canonical" href="([^"]+)"', home)
canon_host = urlparse(canon.group(1)).netloc if canon else "-"
print(f"\nINFO  pages name {canon_host} as their canonical address")
if canon_host != urlparse(BASE).netloc:
    print(f"WARN  that is not {urlparse(BASE).netloc}: set the domain (guide section 4) before launch")
if js:
    _, _, code = get(js.group(1))
    form = re.search(r"url:\s*'([^']+)'", code)
    print(f"INFO  contact forms send enquiries to {form.group(1) if form else 'unknown'}")
    if form and "ndlrjfhhropxfpwbkfiy" in form.group(1):
        print("WARN  that is the preview's Supabase project: switch the forms (guide section 5) before launch")

print(f"\n{'ALL CHECKS PASSED' if not fails else str(len(fails)) + ' CHECK(S) FAILED'}")
sys.exit(1 if fails else 0)
