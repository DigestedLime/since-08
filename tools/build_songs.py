"""Write ../songs.js from data/resolved.json: only songs pinned to an iTunes track
whose earliest original release year matches the listed release year."""
import json, collections, os
here = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(here, "data/resolved.json")))
# When the chart/Wikipedia year and the earliest iTunes year disagree, the song is
# dropped unless it is settled here by hand: the year the song first came out
# (usually its album), not the year it later charted as a single.
YEAR = {
    "Disturbia|Rihanna": 2008, "Forever|Chris Brown": 2008, "You Belong with Me|Taylor Swift": 2008,
    "Dead and Gone|T.I.": 2008, "Blame It|Jamie Foxx": 2008, "Halo|Beyoncé": 2008,
    "Dynamite|Taio Cruz": 2009, "Rude Boy|Rihanna": 2009, "Telephone|Lady Gaga": 2009,
    "Cooler Than Me|Mike Posner": 2009, "Good Life|OneRepublic": 2009, "The Cave|Mumford": 2009,
    "The House That Built Me|Miranda Lambert": 2009,
    "E.T.|Katy Perry": 2010, "Super Bass|Nicki Minaj": 2010, "Just Can't Get Enough|The Black Eyed Peas": 2010,
    "Last Friday Night (T.G.I.F.)|Katy Perry": 2010, "Lights|Ellie Goulding": 2010, "All of the Lights|Kanye West": 2010,
    "Moves Like Jagger|Maroon 5": 2011, "The A Team|Ed Sheeran": 2011,
    "Stronger (What Doesn't Kill You)|Kelly Clarkson": 2011, "Where Have You Been|Rihanna": 2011,
    "Swimming Pools (Drank)|Kendrick Lamar": 2012, "Just Give Me a Reason|P!nk": 2012,
    "When I Was Your Man|Bruno Mars": 2012, "Demons|Imagine Dragons": 2012,
    "Timber|Pitbull": 2013, "Let It Go|Idina Menzel": 2013,
    "Sugar|Maroon 5": 2014, "Bad Blood|Taylor Swift": 2014,
    "Panda|Desiigner": 2015, "Ride|Twenty One Pilots": 2015,
    "That's What I Like|Bruno Mars": 2016, "Congratulations|Post Malone": 2016, "Finesse|Bruno Mars": 2016,
    "There's Nothing Holdin' Me Back|Shawn Mendes": 2017, "Girls Like You|Maroon 5": 2017,
    "Boo'd Up|Ella Mai": 2017, "Delicate|Taylor Swift": 2017,
    "Going Bad|Meek Mill": 2018, "Always Remember Us This Way|Lady Gaga": 2018, "Babydoll|Dominic Fike": 2018,
    "I Hope|Gabby Barrett": 2019, "Say So|Doja Cat": 2019, "Under the Influence|Chris Brown": 2019,
    "Cruel Summer|Taylor Swift": 2019,
    "Forever After All|Luke Combs": 2020,
    "Super Gremlin|Kodak Black": 2021, "Wasted on You|Morgan Wallen": 2021, "You and Me on the Rock|Brandi Carlile": 2021,
    "Kill Bill|SZA": 2022, "Creepin|Metro Boomin": 2022, "Snooze|SZA": 2022,
    "Lose Control|Teddy Swims": 2023,
    "Wildflower|Billie Eilish": 2024,
    "Ordinary|Alex Warren": 2025, "So Easy (To Fall in Love)|Olivia Dean": 2025, "Opalite|Taylor Swift": 2025,
    # Recovered later through the artist-catalog fallback (tools/resolve_missing.mjs):
    "Knock You Down|Keri Hilson": 2009, "Imma Be|The Black Eyed Peas": 2009, "S&M|Rihanna": 2010,
    "Everybody Talks|Neon Trees": 2011, "Take Care|Drake": 2011, "The Box|Roddy Ricch": 2019,
    "ABCDEFU|Gayle": 2021,
}
# Deliberately left out: released before 2008 (Electric Feel, Paper Planes, No Air,
# Nothing Compares 2 U), iTunes matched the wrong track (Shabang), year unverified (Pink Clouding).
# Found by hand when the resolver couldn't match them (tools/README.md has the details):
# renamed artists, censored or extra-long official titles, deluxe-only bonus tracks.
# key: (display title, display artist, year, iTunes trackId)
MANUAL = {
    "Waka Waka (This Time for Africa)|Shakira": ("Waka Waka (This Time for Africa)", "Shakira", 2010, 371784883),
    "Mask Off|Future": ("Mask Off", "Future", 2017, 1205692004),
    "Sunflower|Post Malone": ("Sunflower", "Post Malone", 2018, 1445949267),
    "Live Your Life|T.I.": ("Live Your Life", "T.I.", 2008, 1258981727),
    "Need You Now|Lady Antebellum": ("Need You Now", "Lady A", 2009, 721253705),
    "Fuckin' Perfect|P!nk": ("F**kin' Perfect", "P!nk", 2010, 407367055),
    "The Motto|Drake": ("The Motto", "Drake", 2011, 1440643139),
    "My Ex's Best Friend|Machine Gun Kelly": ("My Ex's Best Friend", "mgk", 2020, 1526411933),
    "Norman Fucking Rockwell|Lana Del Rey": ("Norman F***ing Rockwell", "Lana Del Rey", 2019, 1474669065),
    "Cups (When I'm Gone)|Anna Kendrick": ("Cups (When I'm Gone)", "Anna Kendrick", 2013, 1440662586),
}
for k, (t, a, y, tid) in MANUAL.items():
    assert k in res, k
    res[k] = {**res[k], "title": t, "artist": a, "year": y, "itunes_year": y, "trackId": tid}
for k, y in YEAR.items():
    assert k in res, k
    res[k] = {**res[k], "year": y, "itunes_year": y}
# Songs whose release year would mislead players.
MISLEADING = {
    "Now and Then|The Beatles",  # 1970s Lennon demo, only finished and released in 2023
    # 1970s acts whose comeback songs would read as their classic era:
    "I Still Have Faith in You|ABBA", "Don't Shut Me Down|ABBA",
}
# Grammy nominees that never really charted: great songs, but most players won't know them.
# The full list, with listening links, is in tools/REMOVED.md.
CRITICS_PICKS = {
    "Pretty Wings|Maxwell", "The Cave|Mumford", "Beg, Steal or Borrow|Ray LaMontagne", "Holocene|Bon Iver",
    "Really Love|D'Angelo", "4:44|Jay-Z", "The Story of O.J.|Jay-Z", "The Joke|Brandi Carlile",
    "Colors|Black Pumas", "Hard Place|H.E.R.", "Hey, Ma|Bon Iver", "A Beautiful Noise|Alicia Keys",
    "Black Parade|Beyoncé", "I Can't Breathe|H.E.R.", "Fight for You|H.E.R.", "Good Morning Gorgeous|Mary J. Blige",
    "Right on Time|Brandi Carlile", "You and Me on the Rock|Brandi Carlile", "God Did|DJ Khaled",
    "Just Like That|Bonnie Raitt", "The Heart Part 5|Kendrick Lamar", "Not Strong Enough|Boygenius",
    "On My Mama|Victoria Monét", "Berghain|Rosalía",
}
MISLEADING |= CRITICS_PICKS
# Country is kept to a few huge hits: a Billboard year-end top 5, or a crossover megastar.
# Genres come from iTunes (data/genres.json); it files early Taylor Swift albums under country.
import re
genres = json.load(open(os.path.join(here, "data/genres.json")))
COUNTRY_OK_ARTISTS = {"Taylor Swift", "Beyoncé"}
def best_rank(v):
    ranks = [int(m.group(1)) for src in v.get("sources", []) for m in [re.search(r"billboard-\d+-#(\d+)", src)] if m]
    return min(ranks) if ranks else None
for k in [k for k, v in res.items() if v.get("trackId") and "country" in genres.get(str(v["trackId"]), "").lower()]:
    v = res[k]
    if v["artist"] not in COUNTRY_OK_ARTISTS and not (best_rank(v) or 99) <= 5:
        res.pop(k)
# No Taylor Swift after The Tortured Poets Department (April 2024).
for k in [k for k, v in res.items() if v["artist"] == "Taylor Swift" and v["year"] > 2024]:
    res.pop(k)
for k in MISLEADING:
    assert k in res, k
    res.pop(k)
# Display fixes: artist names cut short by the Wikipedia parser, and inconsistent spellings.
ARTIST = {"Lil Nas": "Lil Nas X", "Mumford": "Mumford & Sons", "Macklemore": "Macklemore & Ryan Lewis",
          "Tones": "Tones and I", "Fun": "fun.", "Jay-Z": "JAY-Z", "The Kid Laroi": "The Kid LAROI",
          "Black Eyed Peas": "The Black Eyed Peas", "Juice Wrld": "Juice WRLD", "Boygenius": "boygenius"}
TITLE = {"All Too Well (10 Minute Version) (The Short Film)": "All Too Well"}  # pinned track is the 2012 original
for v in res.values():
    v["artist"] = ARTIST.get(v["artist"], v["artist"])
    v["title"] = TITLE.get(v["title"], v["title"])
keep = sorted((v for v in res.values() if v.get("trackId") and v.get("itunes_year") == v["year"]),
              key=lambda v: (v["year"], v["artist"].lower(), v["title"].lower()))
# The same song can arrive from two sources under different spellings; keep one.
import re
seen, deduped = {}, []
for v in keep:
    k = (re.sub(r"[^a-z0-9]", "", v["title"].lower()), v["artist"].lower())
    if k in seen or v["trackId"] in seen.values():
        print(f"  removed duplicate: {v['title']} / {v['artist']}")
        continue
    seen[k] = v["trackId"]; deduped.append(v)
keep = deduped
lines = ["// [title, artist, release year, iTunes trackId]. Generated by tools/build_songs.py; edit there, not here.",
         "window.SONGS = ["]
year = None
for v in keep:
    if v["year"] != year:
        year = v["year"]; lines.append(f"  // {year}")
    lines.append("  " + json.dumps([v["title"], v["artist"], v["year"], v["trackId"]], ensure_ascii=False) + ",")
lines.append("];")
open(os.path.join(here, "../songs.js"), "w").write("\n".join(lines) + "\n")
dropped = [v for v in res.values() if v not in keep]
print(f"{len(keep)} songs kept, {len(dropped)} dropped (no clean track, year mismatch, or duplicate)")
print(sorted(collections.Counter(v["year"] for v in keep).items()))

# Stamp both games' pages with a hash of the song list, so browsers fetch the new list
# after every rebuild instead of a cached old one.
import hashlib
songs_js = open(os.path.join(here, "../songs.js"), "rb").read()
for name in ("index.html", "guess.html"):  # the timeline game and Earworm '08 share songs.js
    page_path = os.path.join(here, "..", name)
    page = open(page_path).read()
    page = re.sub(r'src="songs\.js(\?v=[0-9a-f]+)?"', f'src="songs.js?v={hashlib.sha1(songs_js).hexdigest()[:10]}"', page)
    open(page_path, "w").write(page)
