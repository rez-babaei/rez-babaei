"""Refresh the 'Latest publications' block in README.md from the public ORCID record."""
import json, re, urllib.request

ORCID = "0000-0002-2974-0307"
N = 8
req = urllib.request.Request(f"https://pub.orcid.org/v3.0/{ORCID}/works",
                             headers={"Accept": "application/json"})
groups = json.load(urllib.request.urlopen(req, timeout=60)).get("group", [])

items = []
for g in groups:
    s = g["work-summary"][0]
    title = ((s.get("title") or {}).get("title") or {}).get("value", "").strip()
    if not title:
        continue
    d = s.get("publication-date") or {}
    y = int(((d.get("year") or {}).get("value")) or 0)
    m = int(((d.get("month") or {}).get("value")) or 0)
    doi = ""
    for e in (s.get("external-ids") or {}).get("external-id", []):
        if e.get("external-id-type") == "doi":
            doi = e.get("external-id-value", "").strip()
            break
    venue = ((s.get("journal-title") or {}).get("value")) or ""
    items.append((y, m, title, venue, doi))

items.sort(key=lambda t: (t[0], t[1], bool(t[4])), reverse=True)
seen, uniq = set(), []
for it in items:
    k = re.sub(r"[^a-z0-9]", "", it[2].lower())
    if k in seen:
        continue
    seen.add(k)
    uniq.append(it)
items = uniq
lines = []
for y, m, title, venue, doi in items[:N]:
    link = f"https://doi.org/{doi}" if doi else ""
    t = f"[{title}]({link})" if link else title
    lines.append(f"- {t}" + (f" — *{venue}*" if venue else "") + (f" ({y})" if y else ""))
lines.append("")
lines.append("Full list: [rez-babaei.github.io/publications](https://rez-babaei.github.io/publications.html) · "
             "[Google Scholar](https://scholar.google.com/citations?user=Z_5roncAAAAJ&hl=en) · "
             f"[ORCID](https://orcid.org/{ORCID})")
block = "\n".join(lines)

readme = open("README.md", encoding="utf-8").read()
new = re.sub(r"(<!-- PUBS:START -->)[\s\S]*?(<!-- PUBS:END -->)",
             lambda mm: f"{mm.group(1)}\n{block}\n{mm.group(2)}", readme)
if new != readme:
    open("README.md", "w", encoding="utf-8").write(new)
    print("README updated")
else:
    print("No change")
