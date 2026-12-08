"""Convert rendered DOM of Stappenplan task pages to Markdown."""
import re
from bs4 import BeautifulSoup, NavigableString, Tag
from markdownify import markdownify

SITE = "https://energiehubs.nl"

def absolute(href):
    if not href: return href
    if href.startswith("http"): return href
    if not href.startswith("/"): href = "/" + href
    return SITE + href

def clean(el):
    for t in el.find_all(["svg", "img", "button", "script", "style"]): t.decompose()
    for a in el.find_all("a"): a["href"] = absolute(a.get("href"))
    return el

def cards(section):
    """Render a card grid (tools / articles / related links) as a Markdown list."""
    out = []
    for a in section.find_all("a"):
        spans = [e.get_text(" ", strip=True) for e in a.find_all(True)
                 if e.get_text(strip=True) and not any(c.get_text(strip=True) for c in e.find_all(True))]
        spans = [s for s in spans if s and s != "Wordt geopend in een nieuw tabblad"]
        if not spans: continue
        line = f"- [{spans[0]}]({absolute(a.get('href'))})"
        if len(spans) > 1: line += f" — {spans[1]}"
        out.append(line)
    return "\n".join(dict.fromkeys(out))

def md(el):
    text = markdownify(str(el), heading_style="ATX", bullets="-", strong_em_symbol="*")
    text = re.sub(r"\*\*\s+", "** ", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def task(dom_html):
    """Return dict with title, tags, body (markdown), tools, articles for a task dialog."""
    s = BeautifulSoup(dom_html, "html.parser")
    d = s.find(attrs={"role": "dialog"})
    if d is None: return None
    clean(d)
    h1 = d.find("h1")
    title = h1.get_text(" ", strip=True)
    tagbox = h1.find_next_sibling("div")
    tags = [x.get_text(strip=True) for x in tagbox.find_all("span")] if tagbox else []
    sections = {}
    for h2 in d.find_all("h2"):
        name = h2.get_text(" ", strip=True)
        if name in ("Deze tools kunnen je helpen", "Relevante artikelen"):
            box = h2.parent
            h2.extract()
            sections[name] = cards(box) or md(box)
            box.decompose()
    # body = the container right after the header block holding h1
    header = h1.parent.parent
    body_el = header.find_next_sibling("div")
    body = md(body_el) if body_el else ""
    body = re.sub(r"\*\*(Tip|Let op):\s*\*\*\s*", r"> **\1:** ", body)
    return {"title": title, "tags": tags, "body": body,
            "tools": sections.get("Deze tools kunnen je helpen", ""),
            "articles": sections.get("Relevante artikelen", "")}

if __name__ == "__main__":
    import sys, json
    r = task(open(sys.argv[1]).read())
    print(r["title"], r["tags"]); print(r["body"]); print("TOOLS\n" + r["tools"]); print("ART\n" + r["articles"])
