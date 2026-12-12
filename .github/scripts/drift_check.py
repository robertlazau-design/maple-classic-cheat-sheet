#!/usr/bin/env python3
"""Drift check: compare two builds of the site, page by page (main against a pull request).

Usage: drift_check.py BASE_PUBLIC_DIR HEAD_PUBLIC_DIR

Fails (exit 1) when the pull request:
  - loses a page that main has,
  - changes a page's canonical address,
  - has a page with no <h1> or more than one (noindex pages are skipped),
  - has JSON-LD that doesn't parse or has no @type.
Lists for a person to read (never fails): new pages, and changed titles, descriptions, H1s, JSON-LD types,
plus every page whose <main> content changed (those pages get a new date on the live site).
Both builds run on the same machine on the same day, so dates match unless a page really changed.
No dependencies beyond Python 3."""
import hashlib, html, json, os, re, sys

def pages(root):
    out = {}
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ("pagefind", "vendor", "fonts")]
        for f in files:
            if f.endswith(".html"):
                rel = "/" + os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
                out[rel[: -len("index.html")] if rel.endswith("/index.html") else rel] = open(os.path.join(d, f), encoding="utf-8").read()
    return out


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def first(pat, s):
    m = re.search(pat, s, re.S | re.I)
    return html.unescape(m.group(1)).strip() if m else None


def ld_types(o):
    if isinstance(o, list):
        return [t for x in o for t in ld_types(x)]
    if isinstance(o, dict):
        if "@graph" in o:
            return ld_types(o["@graph"])
        t = o.get("@type")
        return t if isinstance(t, list) else [t] if t else []
    return []


def info(s):
    lds, bad = [], []
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            o = json.loads(raw)
            types = ld_types(o)
            if not types:
                bad.append("a JSON-LD block has no @type")
            lds += types
        except ValueError as ex:
            bad.append(f"JSON-LD doesn't parse ({ex})")
    m = re.search(r"<main\b.*?</main>", s, re.S)
    main = re.sub(r'data-fb-key="[^"]*"', "", m.group(0)) if m else ""  # the form key can differ between machines
    return {
        "title": first(r"<title>(.*?)</title>", s),
        "desc": first(r'<meta name="description" content="([^"]*)"', s),
        "canonical": first(r'<link rel="canonical" href="([^"]*)"', s),
        "h1": [text(x) for x in re.findall(r"<h1\b[^>]*>(.*?)</h1>", s, re.S)],
        "noindex": bool(re.search(r'<meta name="robots" content="[^"]*noindex', s, re.I)),
        "ld": sorted(lds),
        "bad_ld": bad,
        "main": hashlib.sha256(main.encode()).hexdigest()[:16],
    }


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    base, head = pages(sys.argv[1]), pages(sys.argv[2])
    if not head:
        sys.exit(f"No pages found in {sys.argv[2]}. Did the build run?")
    B = {p: info(s) for p, s in base.items()}
    H = {p: info(s) for p, s in head.items()}
    fail, notes = [], []

    for p in sorted(set(B) - set(H)):
        fail.append(f"`{p}` is gone (main has it)")
    for p in sorted(H):
        h, b = H[p], B.get(p)
        if b and h["canonical"] != b["canonical"]:
            fail.append(f"`{p}` canonical changed: {b['canonical']} → {h['canonical']}")
        if len(h["h1"]) != 1 and not h["noindex"] and not p.startswith("/go/"):
            fail.append(f"`{p}` has {len(h['h1'])} H1s (should be exactly 1)")
        for x in h["bad_ld"]:
            fail.append(f"`{p}`: {x}")
        if not b:
            notes.append(f"New page `{p}`: {h['title']}")
            continue
        for k, label in (("title", "Title"), ("desc", "Description"), ("h1", "H1"), ("ld", "JSON-LD types")):
            if h[k] != b[k]:
                was, now = b[k], h[k]
                if isinstance(was, list):
                    was, now = ", ".join(was) or "none", ", ".join(now) or "none"
                notes.append(f"`{p}` {label}: {was} → **{now}**" + (f" ({len(h[k])} characters)" if k in ("title", "desc") and h[k] else ""))

    changed = sorted(p for p in H if p in B and H[p]["main"] != B[p]["main"])
    out = ["## Drift check", "", f"{len(H)} pages in this PR, {len(B)} on main."]
    out += ["", "### Problems (these fail the check)", ""] + [f"- {x}" for x in fail] if fail else ["", "No problems: no lost pages, no changed canonicals, one H1 per page, all JSON-LD parses."]
    out += ["", "### Head changes to read", ""] + ([f"- {x}" for x in notes] or ["- None"])
    out += ["", f"### Pages whose main content changed ({len(changed)})", "", "These get a new date on the live site after the merge.", ""]
    out += [f"- `{p}`" for p in changed] or ["- None"]
    report = "\n".join(out) + "\n"
    print(report)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(report)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
