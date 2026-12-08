"""Build the reference files of the Stappenplan Energiehubs skill from a crawl made by fetch_live.py.

Usage:
    python scripts/fetch_live.py <crawl_dir>
    python scripts/build_skill.py <crawl_dir> [skill_dir]

Writes references/*.md into the skill folder. SKILL.md itself is maintained by hand.
"""
import json
import pathlib
import re
import sys

from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from convert import SITE, absolute, cards, clean, md, task  # noqa: E402

CRAWL = pathlib.Path(sys.argv[1])
SKILL = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path(__file__).resolve().parent.parent / "stappenplan-energiehubs"
REF = SKILL / "references"
REF.mkdir(parents=True, exist_ok=True)

STEPS = ["orientatie", "initiatief", "groepsvorming", "analyse", "businessplan", "energiehubbesluit",
         "contract", "implementatie", "operatie", "doorontwikkeling"]
PHASES = {0: "Oriënteren", 1: "Verkennen", 2: "Verkennen", 3: "Verkennen", 4: "Plan & Ontwerp",
          5: "Plan & Ontwerp", 6: "Realiseren", 7: "Realiseren", 8: "Exploiteren", 9: "Exploiteren"}
# Contract types as stored on the site -> (tab label on the site, name used in the skill)
CONTRACTS = {
    "GTO": ("GTO", "GTO (groepstransportovereenkomst)"),
    "GDS": ("GDS", "Gesloten systeem (GDS)"),
    "GCBC": ("CBC", "G-CSC (groepscapaciteitsbeperkingscontract, op de site tab CBC)"),
    "CABLE_POOLING": ("Cable pooling", "Cable pooling"),
    "DIRECT_LINE": ("Directe lijn", "Directe lijn"),
}


def dom(path):
    return BeautifulSoup((CRAWL / "dom" / (path.replace("/", "__") + ".html")).read_text(), "html.parser")


def rsc_rows(name):
    """Parse the React Server Components payload of a static page into {row_id: json}."""
    rows = {}
    for line in (CRAWL / "static" / f"{name}.rsc").read_text().split("\n"):
        m = re.match(r"^([0-9a-f]+):(.*)$", line)
        if not m:
            continue
        try:
            rows[m.group(1)] = json.loads(m.group(2))
        except ValueError:
            pass
    return rows


def rsc_html(node, rows, depth=0):
    """Render an RSC element tree to simple HTML (enough for paragraphs, lists, links, bold)."""
    if depth > 60 or node is None:
        return ""
    if isinstance(node, str):
        if re.fullmatch(r"\$[0-9a-f]+", node):
            return rsc_html(rows.get(node[1:]), rows, depth + 1)
        if node.startswith("$"):
            return ""
        return node.replace("&", "&amp;").replace("<", "&lt;")
    if isinstance(node, list):
        if len(node) == 4 and node[0] == "$" and isinstance(node[3], dict):
            tag, props = node[1], node[3]
            inner = rsc_html(props.get("children"), rows, depth + 1)
            if isinstance(tag, str) and not tag.startswith("$"):
                return f"<{tag}>{inner}</{tag}>"
            if props.get("href"):
                return f'<a href="{absolute(props["href"])}">{inner}</a>'
            return inner
        return "".join(rsc_html(n, rows, depth + 1) for n in node)
    return ""


def find_aside(node, rows, title, depth=0):
    """Find the element whose children start with an h2 carrying `title`."""
    if depth > 80:
        return None
    if isinstance(node, list):
        if len(node) == 4 and node[0] == "$" and isinstance(node[3], dict):
            ch = node[3].get("children")
            if isinstance(ch, list) and ch and isinstance(ch[0], list) and len(ch[0]) == 4 \
                    and ch[0][1] == "h2" and ch[0][3].get("children") == title:
                return node
            return find_aside(ch, rows, title, depth + 1)
        for n in node:
            r = find_aside(n, rows, title, depth + 1)
            if r:
                return r
    return None


def good_to_know(name):
    rows = rsc_rows(name)
    for row in rows.values():
        el = find_aside(row, rows, "Goed om te weten")
        if el:
            body = el[3]["children"][1:]
            html = rsc_html(body, rows)
            html = html.replace("<span>Toon minder</span>", "").replace("<span>Toon meer</span>", "")
            return md(BeautifulSoup(html, "html.parser"))
    return ""


def demote(text, by=2):
    return re.sub(r"^(#{1,4}) ", lambda m: "#" * (len(m.group(1)) + by) + " ", text, flags=re.M)


def leaves(el):
    return [e.get_text(" ", strip=True) for e in el.find_all(True)
            if e.get_text(strip=True) and not any(c.get_text(strip=True) for c in e.find_all(True))]


tasks = json.loads((CRAWL / "tasks.json").read_text())
index_rows = []
overview_rows = []

for n, slug in enumerate(STEPS):
    s = clean(dom(f"stappenplan/{slug}").find("main"))
    h1 = s.find("h1")
    name = h1.get_text(strip=True)
    intro = md(h1.find_next_sibling("div"))
    done_h = s.find("h3", string=re.compile("Wanneer is deze stap compleet"))
    done = [li.get_text(" ", strip=True) for li in done_h.find_next("ul").find_all("li")] if done_h else []
    # General checklist (visible tab) in site order, with number, short title, short description, tags
    general = []
    panel = s.find(attrs={"role": "tabpanel"}) or s
    for a in panel.find_all("a", href=re.compile(rf"/stappenplan/{slug}/")):
        parts = leaves(a)
        href = a["href"].split("?")[0]
        general.append({"nr": parts[0], "short": parts[1], "desc": parts[2], "tags": parts[3:],
                        "slug": href.replace(SITE + "/", "")})
    step_tasks = [t for t in tasks if t["step"] == slug]
    specific = {}
    for t in step_tasks:
        for c in t["contract"]:
            specific.setdefault(c, []).append(t)
    # Related links ("Ga ook eens naar")
    related = ""
    hdr = s.find("h2", string="Ga ook eens naar")
    if hdr:
        related = cards(hdr.find_parent("section"))
    gtk = good_to_know(slug)

    def task_block(nr, short, slug_):
        d = task((CRAWL / "dom" / (slug_.replace("/", "__") + ".html")).read_text())
        out = [f"### {nr} {short}", "", f"**{d['title']}**", ""]
        meta = []
        if d["tags"]:
            meta.append("Domein: " + ", ".join(d["tags"]))
        meta.append(f"Pagina: {SITE}/{slug_}")
        out += [" · ".join(meta), "", demote(d["body"], 2)]
        if d["tools"]:
            out += ["", "**Deze tools kunnen je helpen**", "", d["tools"]]
        if d["articles"]:
            out += ["", "**Relevante artikelen**", "", d["articles"]]
        return "\n".join(out).strip(), d

    lines = [f"# Stap {n} · {name}", "",
             f"Fase: {PHASES[n]} · Pagina: {SITE}/stappenplan/{slug}", "", intro, ""]
    if done:
        lines += ["## Wanneer is deze stap compleet", ""] + [f"- {x}" for x in done] + [""]
    if gtk:
        lines += ["## Goed om te weten", "", gtk, ""]
    lines += ["## Checklist", ""]
    toc = [f"- {g['nr']} {g['short']} — {g['desc']}" for g in general]
    for c, items in specific.items():
        for i, t in enumerate(items, 1):
            toc.append(f"- {CONTRACTS[c][0]} {i} {t['shortTitle']} — {t['shortDescription']} *(alleen bij {CONTRACTS[c][0]})*")
    lines += toc + [""]
    lines += ["## Algemene checklist", "", "Geldt voor iedereen, ongeacht de oplossingsrichting.", ""]
    for g in general:
        block, d = task_block(g["nr"], g["short"], g["slug"])
        lines += [block, ""]
        index_rows.append((g["nr"], name, "Algemeen", g["short"], ", ".join(d["tags"]), g["slug"]))
    for c, items in specific.items():
        lines += [f"## Aanvullend bij {CONTRACTS[c][1]}", "",
                  f"Specifiek voor {CONTRACTS[c][0]}, aanvullend op de algemene checklist.", ""]
        for i, t in enumerate(items, 1):
            block, d = task_block(f"{CONTRACTS[c][0]} {i}", t["shortTitle"], t["slug"])
            lines += [block, ""]
            index_rows.append((f"{n} · {CONTRACTS[c][0]} {i}", name, CONTRACTS[c][0], t["shortTitle"], ", ".join(d["tags"]), t["slug"]))
    if related:
        lines += ["## Ga ook eens naar", "", related, ""]
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip() + "\n"
    (REF / f"stap-{n}-{slug}.md").write_text(text)
    overview_rows.append((n, name, PHASES[n], intro.split("\n")[0], len(general) + sum(len(v) for v in specific.values()),
                          ", ".join(CONTRACTS[c][0] for c in specific) or "–", slug))
    print(f"stap {n} {name}: {len(general)} algemeen, {sum(len(v) for v in specific.values())} specifiek")

# Guide pages
for page, fname in [("leeswijzer", "leeswijzer"), ("vergelijking-oplossingsrichtingen", "vergelijking-oplossingsrichtingen"),
                    ("rollen", "rollen")]:
    m = clean(dom(f"stappenplan/{page}").find("main"))
    text = md(m) + f"\n\nPagina: {SITE}/stappenplan/{page}\n"
    (REF / f"{fname}.md").write_text(text)

# Overview
ov = clean(dom("stappenplan").find("main"))
goals = {}
for a in ov.find_all("a", href=re.compile(r"/stappenplan/[a-z]+$")):
    parts = leaves(a)
    if len(parts) >= 3 and parts[0].isdigit():
        goals[int(parts[0])] = parts[2]
overview_rows = [(n, name, ph, goals.get(n, goal), cnt, ctr, sl) for n, name, ph, goal, cnt, ctr, sl in overview_rows]
ov_intro = ov.find("h1").find_next("p").get_text(" ", strip=True)
toolkit = next((a["href"] for a in ov.find_all("a") if a.get("href", "").endswith(".zip")), "")
update = next((t.strip() for t in ov.find_all(string=re.compile("Laatste update"))), "")
lines = ["# Overzicht Stappenplan Energiehubs", "", ov_intro, "",
         f"Pagina: {SITE}/stappenplan · {update}", ""]
if toolkit:
    lines += [f"Toolkit (afvinkposter, stappenplan als PDF, presentatie): {toolkit}", ""]
lines += ["| Stap | Naam | Fase | Doel | Checklist-items | Oplossingsrichtingen met eigen items | Bestand |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
for n, name, phase, goal, count, ctr, slug in overview_rows:
    lines.append(f"| {n} | {name} | {phase} | {goal} | {count} | {ctr} | references/stap-{n}-{slug}.md |")
lines += ["", f"Totaal: {sum(r[4] for r in overview_rows)} checklist-items.", ""]
(REF / "overzicht.md").write_text("\n".join(lines))

# Checklist index
lines = ["# Index van alle checklist-items", "",
         "Zoek hier een taak op en lees de volledige uitleg in het bestand van de stap.", "",
         "| Nr | Stap | Tabblad | Taak | Domein | Pagina |", "| --- | --- | --- | --- | --- | --- |"]
for nr, step, tab, short, tags, slug in index_rows:
    lines.append(f"| {nr} | {step} | {tab} | {short} | {tags} | {SITE}/{slug} |")
(REF / "checklist-index.md").write_text("\n".join(lines) + "\n")
print(len(index_rows), "items in index")
