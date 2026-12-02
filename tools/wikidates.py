import json, re, sys, time, urllib.request, urllib.parse
items = json.load(open(sys.argv[1])); outp = sys.argv[2]
pages = sorted({i["page"] for i in items if i.get("page")})
info = {}
UA = "SongTimelineGame/1.0 (hobby project; github DigestedLime)"
for k in range(0, len(pages), 50):
    chunk = pages[k:k+50]
    q = urllib.parse.urlencode({"action":"query","prop":"revisions","rvprop":"content","rvslots":"main","titles":"|".join(chunk),"redirects":1,"format":"json","formatversion":2,"maxlag":5})
    for attempt in range(5):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request("https://en.wikipedia.org/w/api.php?"+q, headers={"User-Agent":UA})))
            break
        except Exception as e:
            print("retry", e, file=sys.stderr); time.sleep(20)
    alias = {}
    for n in d["query"].get("normalized", []): alias[n["to"]] = n["from"]
    for r in d["query"].get("redirects", []): alias[r["to"]] = alias.get(r["from"], r["from"])
    for p in d["query"]["pages"]:
        src = alias.get(p["title"], p["title"])
        txt = p.get("revisions", [{}])[0].get("slots", {}).get("main", {}).get("content", "")
        m = re.search(r"\|\s*released\s*=\s*(.*)", txt)
        rel = m.group(1) if m else ""
        years = [int(y) for y in re.findall(r"\b(19\d\d|20\d\d)\b", rel)]
        info[src] = {"released": rel[:120], "year": years[0] if years else None}
    time.sleep(3)
for i in items:
    i.update(info.get(i.get("page"), {"year": None}))
json.dump(items, open(outp, "w"), indent=0, ensure_ascii=False)
print("no year:", [(i["title"], i["page"]) for i in items if not i.get("year")])
