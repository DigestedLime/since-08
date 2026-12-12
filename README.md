# Since '08

A music timeline game for songs released in 2008 or later. Hear a song, then drop it into the right spot on your timeline.

- **Daily**: the same 8 songs for everyone each day, with a shareable result.
- **Endless**: keep going until you've missed 3.

Plain HTML/JS with no build step. 516 songs (2008–2026) from Billboard year-end top 25s, Grammy Record and Song of the Year nominees, and 2026 Hot 100 top-ten hits. Each song is pinned to its original recording on iTunes. See `tools/`.

Play: https://www.akiratakaki.com/since-08/

## Earworm '08

`guess.html` is a second game using the same songs: name the song from a 1-second clip that grows with every miss (1, 2, 4, 7, 11, 16 seconds). Daily (5 songs) and Endless.

Play: https://www.akiratakaki.com/since-08/guess.html

Tests: `node tools/smoke_test.cjs` (timeline game) and `node tools/guess_test.cjs` (Earworm '08).
