import json, re
SONG = re.compile(r'"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]"')
def clean(c):
    c = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|\{\{.*?\}\}|'''|''", "", c)
    c = re.sub(r'^\s*(?:rowspan|style|colspan)[^|]*\|', "", c.strip())
    c = re.sub(r"\[\[(?:[^\]|]+\|)?([^\]]+)\]\]", r"\1", c)
    return c.strip()
def lead(c):
    return re.split(r"\s+(?:featuring|feat\.|with|and|x|X|&)\s+|,\s*", clean(c))[0].strip()
def parse(path, artist_offset, source):
    w = json.load(open(path))["parse"]["wikitext"]
    out, carry = [], None
    for row in w.split("\n|-"):
        cells = [c for c in re.split(r"\n\||\|\|", row)]
        for k, c in enumerate(cells):
            m = SONG.search(c)
            if not m: continue
            nxt = cells[k + artist_offset] if k + artist_offset < len(cells) else ""
            a = lead(nxt) if nxt.strip() and not re.match(r'^\s*style="text-align', nxt) and not re.fullmatch(r"\s*\d+\s*", clean(nxt)) else None
            if a: carry = a
            out.append({"source": source, "title": m.group(2) or m.group(1), "page": m.group(1), "artist": a or carry})
            break
    return out
items = parse("acc/Grammy_Award_for_Record_of_the_Year.json", 1, "grammy-roty") \
      + parse("acc/Grammy_Award_for_Song_of_the_Year.json", 2, "grammy-soty") \
      + parse("acc/List_of_Billboard_Hot_100_top-ten_singles_in_2026.json", 1, "hot100-top10-2026")
json.dump(items, open("acc_items.json", "w"), indent=0, ensure_ascii=False)
for s in ("grammy-roty","grammy-soty","hot100-top10-2026"):
    l=[i for i in items if i["source"]==s]; print(s, len(l), [(i["title"], i["artist"]) for i in l[-8:]])
