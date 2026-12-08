"""Fetch live Stappenplan pages: static HTML + RSC for steps, headless-Chrome DOM for tasks and content pages."""
import re, json, os, subprocess, urllib.request, concurrent.futures as cf, sys
OUT = sys.argv[1]
S = "https://energiehubs.nl"
STEPS = ["orientatie","initiatief","groepsvorming","analyse","businessplan","energiehubbesluit","contract","implementatie","operatie","doorontwikkeling"]
CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
os.makedirs(f"{OUT}/static", exist_ok=True); os.makedirs(f"{OUT}/dom", exist_ok=True)

def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 check"}), timeout=60).read().decode()

def rsc_of(h):
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', h, re.S)
    return "".join(json.loads('"' + c + '"') for c in chunks)

TASK_RX = re.compile(r'"contractTypes":(\[[^\]]*\]),"id":"([0-9a-f\-]+)".*?"shortDescription":"((?:[^"\\]|\\.)*)","shortTitle":"((?:[^"\\]|\\.)*)","slug":"([^"]+)","title":"((?:[^"\\]|\\.)*)"', re.S)

tasks = []
for s in ["", *STEPS]:
    path = "stappenplan" + (f"/{s}" if s else "")
    h = get(f"{S}/{path}")
    name = s or "overzicht"
    open(f"{OUT}/static/{name}.html", "w").write(h)
    r = rsc_of(h); open(f"{OUT}/static/{name}.rsc", "w").write(r)
    if s:
        seen = set()
        for ct, iid, sd, st, slug, title in TASK_RX.findall(r):
            if slug in seen: continue
            seen.add(slug)
            tasks.append({"step": s, "contract": json.loads(ct), "id": iid, "shortDescription": json.loads('"'+sd+'"'), "shortTitle": json.loads('"'+st+'"'), "slug": slug, "title": json.loads('"'+title+'"')})
for s in STEPS:
    if any(t["step"] == s for t in tasks): continue
    h = open(f"{OUT}/static/{s}.html").read()
    for slug in dict.fromkeys(re.findall(r'href="/(stappenplan/' + s + r'/[a-z0-9\-]+)', h)):
        tasks.append({"step": s, "contract": [], "id": None, "shortDescription": None, "shortTitle": None, "slug": slug, "title": None})
json.dump(tasks, open(f"{OUT}/tasks.json", "w"), ensure_ascii=False, indent=1)
print(len(tasks), "taken", flush=True)

pages = ["stappenplan", "stappenplan/leeswijzer", "stappenplan/vergelijking-oplossingsrichtingen", "stappenplan/rollen"] + [f"stappenplan/{s}" for s in STEPS] + [t["slug"] for t in tasks]

def dom(i_p):
    i, p = i_p
    fn = f"{OUT}/dom/{p.replace('/', '__')}.html"
    if os.path.exists(fn) and os.path.getsize(fn) > 50000: return p, "cached"
    prof = f"{OUT}/prof{i % 6}"
    for attempt in range(3):
        try:
            out = subprocess.run([CH, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--virtual-time-budget=10000", "--dump-dom", f"{S}/{p}"], capture_output=True, timeout=90).stdout
            if len(out) > 50000:
                open(fn, "wb").write(out); return p, "ok"
        except Exception as e:
            pass
    return p, "FAIL"

with cf.ThreadPoolExecutor(3) as ex:
    for n, (p, st) in enumerate(ex.map(dom, enumerate(pages)), 1):
        if st != "ok" or n % 20 == 0: print(n, p, st, flush=True)
print("klaar", len(pages), flush=True)
