# Song list tooling (work in progress)

Pipeline for growing `songs.js` past the hand-picked list:

1. `parse_bb.py`: Billboard Year-End Hot 100 top 25 for 2008–2025 (from Wikipedia) → `data/bb_dated.json`
2. `parse_acc.py`: Grammy Record/Song of the Year nominees + 2026 Hot 100 top-ten singles → `data/acc_dated.json`
3. `wikidates.py`: release year for each song from its Wikipedia infobox
4. `data/candidates.json`: merged, deduped list (596 songs, 2008–2026)
5. `resolve.mjs`: pins each song to one iTunes trackId (exact artist and title, no remix/live/cover/version, earliest release). Songs whose iTunes year disagrees with the listed year get dropped. Resumable: progress is saved in `data/resolved.json`.

Re-run: `node resolve.mjs` (resumable), then `python3 build_songs.py`.

## Songs pinned by hand

`build_songs.py` has a `MANUAL` table for songs the resolver can't match, found by searching the artist's albums directly. Reasons it misses them:
- renamed artists (Lady Antebellum → Lady A, Machine Gun Kelly → mgk)
- censored titles (F\*\*kin' Perfect, Norman f\*\*\*\*\*g Rockwell)
- extra-long official titles (Waka Waka … [The Official 2010 FIFA World Cup Song])
- deluxe-only bonus tracks (The Motto)
- artist catalogs bigger than the 200 songs the iTunes lookup returns (Live Your Life, My Ex's Best Friend)
