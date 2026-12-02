import json, re
def link_text(s):
    m = re.search(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", s)
    return (m.group(1), m.group(2) or m.group(1)) if m else (None, re.sub(r"[\"']", "", s).strip())
out = []
for y in range(2008, 2026):
    w = json.load(open(f"bb/{y}.json"))["parse"]["wikitext"]
    t = w[w.index("{|"):]
    t = t[:t.index("\n|}")]
    rows = t.split("\n|-")
    artist = None; carry = 0
    for r in rows:
        if "!" in r.strip()[:2] or not r.strip(): continue
        cells = [c.strip() for c in re.split(r"\|\||\n\|", r) if c.strip()]
        cells = [re.sub(r'^scope="row"\s*\|\s*', "", c) for c in cells]
        cells = [c for c in cells if c not in ('scope="row"',)]
        if not cells or not re.match(r"^\d+$", cells[0]): continue
        rank = int(cells[0])
        if rank > 25: break
        title_cell = cells[1]
        page, title = link_text(title_cell.strip('"'))
        title = title.strip('"')
        if len(cells) > 2:
            a = re.sub(r'rowspan="\d+"\s*\|', "", cells[2]).strip()
            a = re.split(r"\s+(?:featuring|with|and|&|x)\s+|,\s*", a)[0]
            artist = link_text(a)[1]
        out.append({"chart": y, "rank": rank, "title": title, "artist": artist, "page": page})
json.dump(out, open("bb_top25.json", "w"), indent=0, ensure_ascii=False)
print(len(out))
for y in (2008, 2024): print([ (o["rank"], o["title"], o["artist"]) for o in out if o["chart"]==y][:25])
