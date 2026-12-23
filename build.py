#!/usr/bin/env python3
"""Build index.html from data.json and template.html. Run: python3 build.py"""
import json, html
from pathlib import Path

here = Path(__file__).parent
d = json.loads((here / "data.json").read_text())
T = (here / "template.html").read_text()
REPO = "RenkuOS/Source"
LABEL = {"fixed": "Fixed", "working": "In progress", "open": "Not fixed", "partial": "Partly done", "done": "Done"}
e = lambda s: html.escape(str(s or ""))
pill = lambda s: f'<span class="pill s-{e(s)}">{e(LABEL.get(s, s))}</span>'
link = lambda n: f'<a href="https://github.com/{REPO}/pull/{n}">#{n}</a>' if n else ""
area = {a["id"]: a["name"] for a in d["areas"]}

count = lambda items, s: sum(1 for x in items if x["status"] == s)
prs = sorted({n for a in d["areas"] for n in a["prs"]})
stats = [
    (len(d["findings"]) + len(d["smaller"]), "findings in all"),
    (count(d["findings"], "fixed") + count(d["smaller"], "fixed"), "fixed in a PR"),
    (count(d["findings"], "working") + count(d["smaller"], "working"), "being fixed now"),
    (len(prs), "pull requests"),
]
stats_html = "".join(f'<div class="stat"><b>{b}</b><span>{s}</span></div>' for b, s in stats)

def pr_lines(nums):
    return "".join(f'<div class="pr" data-pr="{n}">{link(n)} <span class="checks"><span class="title">{e(d.get("pr_titles", {}).get(str(n), ""))}</span> <span class="live"></span></span></div>' for n in nums)

areas_html = "".join(f'''
    <div class="card"><h3>{e(a["name"])} {pill(a["state"])}</h3><p>{e(a["note"])}</p>
    <div class="prs">{pr_lines(a["prs"])}</div></div>''' for a in d["areas"])

filters = [("all", "All"), ("fixed", "Fixed"), ("working", "In progress"), ("must", "Must fix"), ("should", "Should fix")]
filters_html = "".join(f'<button aria-pressed="{str(k == "all").lower()}" data-k="{k}">{l}</button>' for k, l in filters)

groups = {"must": "Must fix", "should": "Should fix"}
out, last = [], None
for f in d["findings"]:
    if f["group"] != last:
        out.append(f'<p class="grouplabel" data-group="{f["group"]}">{groups[f["group"]]}</p>')
        last = f["group"]
    res = f'<p class="res">{e(f["result"])}</p>' if f.get("result") else ""
    out.append(f'''<div class="finding" data-status="{e(f["status"])}" data-group="{e(f["group"])}">
      <div class="top"><span class="n">{f["n"]}</span><h3>{e(f["title"])}</h3>{pill(f["status"])}</div>
      <div class="body"><p class="where"><code>{e(f["where"])}</code> · {e(area.get(f["area"], "All areas"))}{" · " + link(f["pr"]) if f.get("pr") else ""}</p>
      <p>{e(f["problem"])}</p>{res}</div></div>''')
smaller_html = "".join(f'<tr><td>{e(s["title"])}</td><td>{pill(s["status"])} {link(s.get("pr"))}</td><td>{e(s.get("note"))}</td></tr>' for s in d["smaller"])

a2, last = [], None
for f in d.get("audit2", []):
    if f["group"] != last:
        a2.append(f'<p class="grouplabel">{groups[f["group"]]}</p>'); last = f["group"]
    src = "New: " + " and ".join("#" + x for x in f["pr"].split("+")) if f["pr"] != "new" else "Older code"
    a2.append(f'''<div class="finding"><div class="top"><span class="n">{f["n"]}</span><h3>{e(f["title"])}</h3>{pill(f["status"])}</div>
      <div class="body"><p class="where"><code>{e(f["where"])}</code> · {e(src)}</p><p>{e(f["problem"])}</p><p class="res">{(("Fixed in " if f["status"] == "fixed" else "Partly fixed in ") + link(int(f["fixed_in"])) + ": " + e(f["result"])) if f.get("fixed_in") else "Fix: " + e(f["fix"])}</p></div></div>''')

rv, last = [], None
for f in d.get("review", []):
    if f["group"] != last:
        rv.append(f'<p class="grouplabel">{groups[f["group"]]}</p>'); last = f["group"]
    src = " and ".join(link(int(x)) for x in f["pr"].split("+"))
    rv.append(f'''<div class="finding"><div class="top"><span class="n">{e(f["id"])}</span><h3>{e(f["title"])}</h3>{pill(f["status"])}</div>
      <div class="body"><p class="where">In {src}</p><p>{e(f["problem"])}</p><p class="res">{("Fixed: " + e(f["result"])) if f.get("result") else "Fix: " + e(f["fix"])}</p></div></div>''')

page = T
iv = d.get("interview")
interview_html = (f'''<section class="interview"><p class="kicker">{e(iv["kicker"])}</p><h2>{e(iv["headline"])}</h2>
<p class="standfirst">{e(iv["standfirst"])}</p>''' + "".join(f'<p class="q">{e(q)}</p><p class="a">{e(a)}</p>' for q, a in iv["qa"]) + f'<p class="byline">{e(iv["byline"])}</p></section>') if iv else ""
for k, v in {"interview": interview_html, "summary": e(d["summary"]), "base": e(d["base"]), "updated": e(d["updated"]), "stats": stats_html,
             "areas": areas_html, "filters": filters_html, "findings": "\n".join(out), "smaller": smaller_html, "audit2": "\n".join(a2), "audit2_note": e(d.get("audit2_note", "")), "review": "\n".join(rv), "review_note": e(d.get("review_note", ""))}.items():
    page = page.replace("{" + k + "}", v)
(here / "index.html").write_text(page)
print("wrote index.html")
