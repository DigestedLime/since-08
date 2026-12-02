# Song list tooling (work in progress)

Pipeline for growing `songs.js` past the hand-picked list:

1. `parse_bb.py`: Billboard Year-End Hot 100 top 25 for 2008–2025 (from Wikipedia) → `data/bb_dated.json`
2. `parse_acc.py`: Grammy Record/Song of the Year nominees + 2026 Hot 100 top-ten singles → `data/acc_dated.json`
3. `wikidates.py`: release year for each song from its Wikipedia infobox
4. `data/candidates.json`: merged, deduped list (596 songs, 2008–2026)
5. `resolve.mjs`: pins each song to one iTunes trackId (exact artist and title, no remix/live/cover/version, earliest release). Songs whose iTunes year disagrees with the listed year get dropped. Resumable: progress is saved in `data/resolved.json`.

TODO: finish the `resolve.mjs` run (about 30 min, because iTunes is rate-limited), then regenerate `songs.js` from songs that resolved with matching years.
