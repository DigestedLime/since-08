// For songs with no pinned track, show what iTunes returns and why each was rejected.
import fs from "fs";
const res = JSON.parse(fs.readFileSync(new URL("data/resolved.json", import.meta.url)));
const norm = s => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9 ]/g, " ").replace(/\s+/g, " ").trim();
const out = {};
for (const [key, c] of Object.entries(res)) {
  if (c.trackId) continue;
  const r = await fetch(`https://itunes.apple.com/search?term=${encodeURIComponent(`${c.artist} ${c.title.replace(/\(.*?\)/g, "")}`)}&entity=song&limit=50&country=US`, { headers: { "User-Agent": "SongTimelineGame/1.0 (hobby project)" } });
  const results = r.ok ? (await r.json()).results : [];
  const t = norm(c.title).split(" ")[0];
  const rel = results.filter(x => norm(x.trackName).includes(t)).slice(0, 6)
    .map(x => ({ id: x.trackId, track: x.trackName, artist: x.artistName, album: x.collectionName, year: +x.releaseDate.slice(0, 4), preview: !!x.previewUrl }));
  out[key] = { year: c.year, status: r.status, results: rel };
  console.log(`\n## ${key} (${c.year}) [${r.status}, ${results.length} results]`);
  for (const x of rel) console.log(`   ${x.preview ? " " : "!"} ${x.track} | ${x.artist} | ${x.album} | ${x.year} | ${x.id}`);
  await new Promise(r => setTimeout(r, 3100));
}
fs.writeFileSync(new URL("data/diagnose.json", import.meta.url), JSON.stringify(out, null, 1));
