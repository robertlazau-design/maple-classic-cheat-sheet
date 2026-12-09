"""Submit the Maple Classic Guide pages that changed in this push to IndexNow (Bing and friends).

1. After a merge to main, wait until Vercel reports the deploy of that commit as done (the "Vercel"
   commit status), the same way the other Golden Boy sites do, then check the key file is live.
2. Pick the pages from the live sitemap: any page whose maple-classic-cheat-sheet/data/lastmod.json
   entry changed in this push, plus any page the live sitemap dates today (Pacific) or later. A page
   that changed without a fresh lastmod.json gets the deploy date from Vercel, so it's caught either way.
   Since Dec 9 the build compares each page with the live site's /lastmod.json, so the sitemap dates
   only pages that really changed. If nothing qualifies, nothing is sent (a style-only change isn't news
   to Bing). Ticking "Submit every page" sends every page in the live sitemap.
   Pages that left the sitemap (redirects like /news/ and /tools/) are never sent.

This used to wait for the live sitemap to show exactly the dates in lastmod.json. When lastmod.json
wasn't committed with a change, those dates never showed up and every run timed out (Dec 1-2, 2026).
"""
import datetime, json, os, re, subprocess, sys, time, urllib.request, urllib.error

SITE = "https://www.mapleclassicguide.com"
HOST = "www.mapleclassicguide.com"
ROOT = "maple-classic-cheat-sheet"
KEY = open(f"{ROOT}/src/indexnow-key.txt").read().strip()
REPO = os.environ.get("GITHUB_REPOSITORY", "robertlazau-design/maple-classic-cheat-sheet")
SHA = os.environ.get("GITHUB_SHA", "")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
EVENT = os.environ.get("GITHUB_EVENT_NAME", "push")
SUBMIT_ALL = os.environ.get("SUBMIT_ALL") == "true"
BEFORE = os.environ.get("BEFORE", "")

try:  # build.py dates pages in Pacific time
    from zoneinfo import ZoneInfo
    START = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()
except Exception:
    START = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=8)).date().isoformat()


def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "maple-indexnow/2.0", "Cache-Control": "no-cache", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def lastmod(rev):
    try:
        return json.loads(subprocess.check_output(["git", "show", f"{rev}:{ROOT}/data/lastmod.json"], stderr=subprocess.DEVNULL))
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return {}


def vercel_state():
    headers = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = json.loads(get(f"https://api.github.com/repos/{REPO}/commits/{SHA}/status", headers))
    for s in data.get("statuses", []):  # newest first
        if s.get("context", "").startswith("Vercel"):
            return s.get("state")
    return None


# 1. After a merge, wait for Vercel to finish deploying that commit.
if EVENT == "push" and SHA:
    deadline = time.time() + 20 * 60
    while True:
        try:
            state = vercel_state()
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            state = f"unknown ({e})"
        if state == "success":
            break
        if state in ("failure", "error"):
            sys.exit(f"Vercel's deploy of {SHA[:7]} failed, so nothing was submitted.")
        if time.time() > deadline:
            sys.exit("Vercel didn't finish deploying within 20 minutes (daily build cap?), so nothing was submitted.")
        print(f"Waiting for Vercel to deploy {SHA[:7]} (status: {state})")
        time.sleep(20)
    time.sleep(30)  # let the new version reach the CDN

# 2. The key file has to be live, or IndexNow rejects the submission.
for _ in range(10):
    try:
        if get(f"{SITE}/{KEY}.txt").strip() == KEY:
            break
    except (urllib.error.URLError, TimeoutError):
        pass
    print("Waiting for the key file to go live")
    time.sleep(15)
else:
    sys.exit(f"The key file isn't live at {SITE}/{KEY}.txt, so nothing was submitted.")

# 3. Pick the pages from the live sitemap.
live = {}
for block in get(f"{SITE}/sitemap.xml?t={int(time.time())}").split("<url>")[1:]:
    loc = re.search(r"<loc>([^<]+)</loc>", block)
    if loc and loc.group(1).strip().startswith(SITE):
        d = re.search(r"<lastmod>([^<]+)</lastmod>", block)
        live[loc.group(1).strip().replace(SITE, "", 1) or "/"] = d.group(1).strip()[:10] if d else ""
if not live:
    sys.exit("The live sitemap lists no pages, so nothing was submitted.")

now = lastmod("HEAD")
old = lastmod(BEFORE) if BEFORE and set(BEFORE) != {"0"} else {}
by_file = {p for p, v in now.items() if old and old.get(p) != v}
by_date = {p for p, d in live.items() if d and d >= START}
changed = sorted(p for p in live if p in by_file or p in by_date)
if SUBMIT_ALL:
    pages, why = sorted(live), "every page in the live sitemap"
elif changed:
    pages, why = changed, f"{len(changed)} changed page(s)"
else:
    msg = "No page changed in this push (the live sitemap dates none of them today), so nothing was submitted."
    print(msg)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(f"### {msg}\n")
    sys.exit(0)
print(f"Submitting {why}: {pages}")

# 4. Submit.
body = {"host": HOST, "key": KEY, "keyLocation": f"{SITE}/{KEY}.txt", "urlList": [SITE + p for p in pages]}
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(body).encode(),
                             headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "maple-indexnow/2.0"},
                             method="POST")
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        status = r.status
except urllib.error.HTTPError as e:
    sys.exit(f"IndexNow said {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
msg = f"IndexNow accepted {len(pages)} URL(s) (HTTP {status}), {why}."
print(msg)
summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a") as f:
        f.write(f"### {msg}\n\n" + "\n".join(f"- {SITE}{p}" for p in pages) + "\n")
