"""Build references/wizard.md (the orientation check) from scripts/wizard.json.

Usage:
    python scripts/build_wizard.py [skill_dir]

Run after build_skill.py: task and step URLs are read from the generated references
(checklist-index.md and stap-*.md), so links follow the live site.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "stappenplan-energiehubs"
REF = SKILL / "references"
DATA = json.loads((HERE / "wizard.json").read_text())

SITE = "https://energiehubs.nl"
CHECK_URL = f"{SITE}/stappenplan/orientatie/orientatie-check"

# Small text fixes on top of the source document (typos).
TEXT_FIXES = {
    "maar je initiatief kenbaar": "maak je initiatief kenbaar",
    "dat scheelt laten tijd": "dat scheelt later tijd",
    "jouw organisatie wilt invullen": "jouw organisatie wil invullen",
    "energiehub initiatieven": "energiehubinitiatieven",
}
# Links in the source that moved or no longer work (checked 8 December 2026).
URL_FIXES = {
    f"{SITE}/tools/collaborative-business-model-aanpak": f"{SITE}/tools/collaboratieve-business-model-aanpak",
}
DEAD_URLS = {
    "https://www.rvo.nl/sites/default/files/2025-05/Rol%20van%20de%20gemeente%20bij%20Netcongestie.pdf",
}
ENTRY_FIXES = {"Eerst lezen": "Eerst inlezen"}


def fix(text):
    text = text.strip()
    for old, new in TEXT_FIXES.items():
        text = text.replace(old, new)
    return text


def task_index():
    """Task number -> (title, url) from checklist-index.md (tab Algemeen)."""
    tasks = {}
    for line in (REF / "checklist-index.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 6 and re.fullmatch(r"\d\.\d+", cells[0]) and cells[2] == "Algemeen":
            tasks[cells[0]] = (cells[3], cells[5])
    return tasks


def step_index():
    """Step number -> (name, file, url) from the stap-*.md headers."""
    steps = {}
    for path in sorted(REF.glob("stap-*.md")):
        text = path.read_text()
        head = re.search(r"^# Stap (\d) · (.+)$", text, re.M)
        url = re.search(r"Pagina: (\S+)", text)
        steps[head.group(1)] = (head.group(2).strip(), path.name, url.group(1))
    return steps


TASKS = task_index()
STEPS = step_index()


def target(code):
    """Describe where an action in 'Waar begin je' points to."""
    if not code:
        return ""
    if code == "OVERZICHT":
        return f"het stappenplan op hoofdlijnen (`overzicht.md`, {SITE}/stappenplan)"
    if code == "OVER":
        return f"de vergelijking van de oplossingsrichtingen (`vergelijking-oplossingsrichtingen.md`, {SITE}/stappenplan)"
    if code.startswith("S"):
        name, file, url = STEPS[code[1:]]
        return f"stap {code[1:]} {name} (`{file}`, {url})"
    title, url = TASKS[code]
    step = STEPS[code.split(".")[0]]
    return f"taak {code} {title} (`{step[1]}`, {url})"


def link(item):
    url = URL_FIXES.get(item["url"], item["url"])
    name = fix(item["naam"])
    if url in DEAD_URLS:
        return f"- {name} (op rvo.nl; de link uit de uitwerking werkte niet bij de controle op 8 december 2026)"
    if not url.startswith("http"):
        return f"- {name} ({url})"
    return f"- [{name}]({url})"


def entry(u):
    text = ENTRY_FIXES.get(u["instap"], u["instap"])
    if u["instap_stap"]:
        name, file, url = STEPS[u["instap_stap"][1:]]
        return f"{text} (`{file}`, {url})"
    return text


def outcome(u, question):
    lines = [f"### Uitslag {u['code']} · {fix(u['antwoord'])}", ""]
    lines += [f"*{question}* → {fix(u['antwoord'])}", "", fix(u["omschrijving"]), ""]
    lines += [f"**Instappunt:** {entry(u)}", ""]
    lines += ["**Waar sta je**", ""] + [fix(p) for p in u["waar_sta_je"]] + [""]
    lines += ["**Waar begin je**", ""]
    for n, action in enumerate(u["waar_begin_je"], 1):
        where = target(action["doel"])
        lines.append(f"{n}. {fix(action['tekst'])}" + (f" → {where}" if where else ""))
    lines += ["", "**Wat lees je**", ""] + [link(i) for i in u["wat_lees_je"]]
    lines += ["", "**Handige tools en links**", ""] + [link(i) for i in u["tools"]] + [""]
    return lines


def build():
    d = DATA
    out = [
        "# Oriëntatie-check (wizard)",
        "",
        "De oriëntatie-check hoort bij taak 0.1 van stap 0 "
        f"({CHECK_URL}). {d['intro']} De rode draad: **wat kun je zelf doen, en wanneer ga je samenwerken?**",
        "",
        "Bron: de uitwerking van de check door de redactie van het Kennisplatform Energiehubs (december 2026). "
        "De interactieve check komt op energiehubs.nl; tot die tijd neemt deze skill hem als gesprek af. "
        "Een paar artikelnamen in de leesroutes zijn nog werktitels; noem dan de link, niet een titel die je zelf bedenkt.",
        "",
        "Let op: de letters A–E van de check zijn situaties. De tabel met startpunten in taak 0.1 (`stap-0-orientatie.md`) "
        "gebruikt dezelfde letters voor doelgroepen (A ondernemer, B procesregisseur …). Dat zijn twee verschillende indelingen; "
        "gebruik voor de check de codes in deze file (A1 t/m E3).",
        "",
        "## Zo neem je de check af",
        "",
        "1. Stel **vraag 1** en laat de vraagsteller kiezen uit de vijf situaties (A–E). Blijkt de situatie al uit de vraag, "
        "benoem dan welke letter je denkt dat past en laat dat bevestigen.",
        "2. Stel de **vervolgvraag** die bij die letter hoort.",
        "3. Geef de **uitslag** met de vier blokken uit deze file, in deze volgorde: waar sta je, waar begin je, wat lees je, "
        "handige tools en links. Noem het instappunt en verwijs bij elke actie naar de taak of stap (nummer, titel, link).",
        "4. Bied aan om door te gaan bij de instapstap: lees dan het stapbestand en loop de taken samen door.",
        "",
        "Twee vragen is genoeg; maak er geen vragenlijst van. Past niets goed, combineer dan uitslagen "
        "(bijvoorbeeld A1 voor de eigen maatregelen en B1 voor de eerste stap naar samenwerking) en zeg dat je dat doet. "
        "Een tool van één netbeheerder (zoals de netburenscan van Stedin) noem je alleen als die netbeheerder in het gebied "
        "van de vraagsteller actief is; anders verwijs je naar de eigen netbeheerder.",
        "",
        "Uitgangspunten uit het stappenplan om mee te geven:",
        "- Kijk altijd eerst wat je zelf kunt doen (taak 0.4). Individuele maatregelen en een collectieve verkenning lopen náást elkaar, niet ná elkaar.",
        "- Ook uit een gezamenlijke verkenning kunnen individuele maatregelen komen. \"Collectief kan nu niet\" is een geldige uitkomst van stap 3.",
        "- Een energiehub vergt tijd, samenwerking en geld. Wie samen wil, begint bij stap 1 (Initiatief); wie aanhaakt bij een lopende groep, stapt in bij de stap waar die groep staat.",
        "",
        f"## Vraag 1 · {d['vraag1']}",
        "",
    ]
    out += [f"- **{o['code']}** {o['tekst']}" for o in d["opties"]]
    out += ["", "## Vraag 2 · per situatie", ""]
    for code, q in d["vragen2"].items():
        out += [f"**{code} · {q['vraag']}**", ""] + [f"- **{a['code']}** {a['tekst']}" for a in q["antwoorden"]] + [""]
    out += ["## Overzicht van de uitslagen", "", "| Uitslag | Situatie | Antwoord | Instappunt |", "| --- | --- | --- | --- |"]
    options = {o["code"]: o["tekst"] for o in d["opties"]}
    for u in d["uitslagen"]:
        out.append(f"| {u['code']} | {options[u['persona']]} | {fix(u['antwoord'])} | {ENTRY_FIXES.get(u['instap'], u['instap'])} |")
    out += ["", "## Uitslagen", ""]
    for u in d["uitslagen"]:
        out += outcome(u, d["vragen2"][u["persona"]]["vraag"])
    (REF / "wizard.md").write_text("\n".join(out).rstrip() + "\n")
    print(f"wizard.md: {len(d['uitslagen'])} uitslagen")


if __name__ == "__main__":
    build()
