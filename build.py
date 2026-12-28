#!/usr/bin/env python3
"""Build one page per kit (data.json, locale.json, storage.json, app.json with template.html) and the overview
index.html (overview.html). Run: python3 build.py"""
import json, html
from pathlib import Path

here = Path(__file__).parent
REPO = "RenkuOS/Source"
LABEL = {"fixed": "Fixed", "working": "In progress", "open": "Not fixed", "partial": "Partly done", "done": "Done", "review": "In review"}
e = lambda s: html.escape(str(s or ""))
pill = lambda s: f'<span class="pill s-{e(s)}">{e(LABEL.get(s, s))}</span>'
link = lambda n: f'<a href="https://github.com/{REPO}/pull/{n}">#{n}</a>' if n else ""
count = lambda items, s: sum(1 for x in items if x["status"] == s)
KITS = ["data.json", "locale.json", "storage.json", "app.json", "support.json", "network.json"]  # Package, Locale, Storage, App, Support, Network
kits = [(f, json.loads((here / f).read_text())) for f in KITS]

def nav(current):
    items = [("index.html", "All kits")] + [(d["page"], d["name"]) for _, d in kits]
    return "".join(f'<a href="{p}"{" aria-current=\"page\"" if p == current else ""}>{e(n)}</a>' for p, n in items)

def kit_prs(d):
    return sorted({n for a in d["areas"] for n in a["prs"]})

def kit_stats(d):
    items = d["findings"] + d["smaller"]
    return [(len(items), "findings in all"), (count(items, "fixed"), "fixed in a PR"),
            (count(items, "working"), "being fixed now"), (len(kit_prs(d)), "pull requests")]

def build_kit(datafile, d):
    T = (here / "template.html").read_text()
    area = {a["id"]: a["name"] for a in d["areas"]}

    stats = kit_stats(d)
    stats_html = "".join(f'<div class="stat"><b>{b}</b><span>{s}</span></div>' for b, s in stats)

    def pr_lines(nums):
        return "".join(f'<div class="pr" data-pr="{n}">{link(n)} <span class="checks"><span class="title">{e(d.get("pr_titles", {}).get(str(n), ""))}</span> <span class="live"></span></span></div>' for n in nums)

    areas_html = "".join(f'''
        <div class="card"><h3>{e(a["name"])} {pill(a["state"])}</h3><p>{e(a["note"])}</p>
        <div class="prs">{pr_lines(a["prs"])}</div></div>''' for a in d["areas"])

    filters = [("all", "All")] + [(k, l) for k, l in [("fixed", "Fixed"), ("working", "In progress")] if count(d["findings"], k)] + [(k, l) for k, l in [("must", "Must fix"), ("should", "Should fix"), ("nice", "Nice to have")] if any(f["group"] == k for f in d["findings"])]
    filters_html = "".join(f'<button aria-pressed="{str(k == "all").lower()}" data-k="{k}">{l}</button>' for k, l in filters)

    groups = {"must": "Must fix", "should": "Should fix", "nice": "Nice to have"}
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

    extra = ""
    if d["smaller"]:
        extra += f'''  <h2>Smaller findings</h2>
      <table>
        <thead><tr><th>Finding</th><th>Status</th><th>Notes</th></tr></thead>
        <tbody>{smaller_html}</tbody>
      </table>
    '''
    if a2:
        extra += f'  <h2>Second audit: the fixed tree</h2>\n  <p class="lead">{e(d.get("audit2_note", ""))}</p>\n  <div id="audit2">{chr(10).join(a2)}</div>\n'
    if rv:
        extra += f'  <h2>Review before sending</h2>\n  <p class="lead">{e(d.get("review_note", ""))}</p>\n  <div id="review">{chr(10).join(rv)}</div>\n'
    t = d.get("testing")
    testing = (f'''<h2>How the fixes are tested</h2>
  <p class="lead">{e(t["lead"])}</p>
  <h3>{e(t["table_title"])}</h3>
  <table><thead><tr><th>What was tested</th><th>Old code</th><th>New code</th></tr></thead><tbody>'''
        + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in t["rows"])
        + f'''</tbody></table>
  <p class="meta">{e(t["rows_note"])}</p>
  <div class="areas">''' + "".join(f'<div class="card"><h3>{e(h)}</h3><p>{e(x)}</p></div>' for h, x in t["steps"])
        + "</div>\n  <h3>Not proven yet</h3>\n  <ul>" + "".join(f"<li>{e(x)}</li>" for x in t["open"]) + "</ul>") if t else ""
    page = T
    iv = d.get("interview")
    interview_html = (f'''<section class="interview"><p class="kicker">{e(iv["kicker"])}</p><h2>{e(iv["headline"])}</h2>
    <p class="standfirst">{e(iv["standfirst"])}</p>''' + "".join(f'<p class="q">{e(q)}</p><p class="a">{e(a)}</p>' for q, a in iv["qa"]) + f'<p class="byline">{e(iv["byline"])}</p></section>') if iv else ""
    if d.get("notice"):
        interview_html = f'<div class="card" style="margin-top:20px;border-left:6px solid var(--open)"><h3>{e(d["notice"][0])}</h3><p>{e(d["notice"][1])}</p></div>' + interview_html
    for k, v in {"nav": nav(d["page"]), "tab": e(d["tab"]), "title": e(d["title"]), "datafile": datafile, "extra": extra, "interview": interview_html, "summary": e(d["summary"]), "base": e(d["base"]), "updated": e(d["updated"]), "stats": stats_html,
                 "areas": areas_html, "testing": testing, "filters": filters_html, "findings": "\n".join(out)}.items():
        page = page.replace("{" + k + "}", v)
    (here / d["page"]).write_text(page)
    print("wrote", d["page"])


for f, d in kits:
    build_kit(f, d)

# The overview: every kit with its numbers
O = (here / "overview.html").read_text()
all_items = [x for _, d in kits for x in d["findings"] + d["smaller"]]
all_prs = {n for _, d in kits for n in kit_prs(d)}
stats = [(len(all_items), "findings in all"), (count(all_items, "fixed"), "fixed in a PR"),
         (count(all_items, "working"), "being fixed now"), (len(all_prs), "pull requests")]
state = lambda d: "working" if count(d["findings"], "working") else ("review" if kit_prs(d) else "open")
def prange(d):
    p = kit_prs(d)
    return f"PRs #{p[0]} to #{p[-1]}" if len(p) > 3 else ("PRs " + ", ".join(f"#{n}" for n in p) if p else "No PRs yet")
cards = "".join(f'''
    <div class="card kitcard"><h3><a href="{d["page"]}">{e(d["name"])}</a> {pill(state(d))}</h3><p>{e(d["summary"].split(". ")[0])}.</p>
    <p class="nums">{" · ".join(f"{b} {s}" for b, s in kit_stats(d))}</p>
    <p>{e(prange(d))} · audited <code>{e(d["base"])}</code> · updated {e(d["updated"])}</p></div>''' for _, d in kits)
page = O
for k, v in {"nav": nav("index.html"), "tab": "RenkuOS/Source · kit audits", "title": "Renku OS kit audits",
             "summary": e("Quality audits of Renku OS's kits, the libraries every app is built on, and the pull requests that fix what they found. "
                          "Each audit reads the kit as the developer who will be paged when it breaks: bugs, security holes, what fails under real load, untested risky code and dead code. "
                          "Each kit has its own page with every finding and where its fix stands."),
             "updated": e(max(d["updated"] for _, d in kits)), "stats": "".join(f'<div class="stat"><b>{b}</b><span>{s}</span></div>' for b, s in stats),
             "kits": cards}.items():
    page = page.replace("{" + k + "}", v)
(here / "index.html").write_text(page)
print("wrote index.html")
