import fs from "fs";
const cands = JSON.parse(fs.readFileSync("candidates.json", "utf8"));
const outFile = "resolved.json";
const done = fs.existsSync(outFile) ? JSON.parse(fs.readFileSync(outFile, "utf8")) : {};
const norm = s => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9 ]/g, " ").replace(/\s+/g, " ").trim();
const squash = s => norm(s).replace(/ /g, "");
// strip "(feat. X)", "[with Y]", " - From the film" etc. to get the core title
const core = s => squash(s.replace(/\s*[\(\[](?:feat|ft|with|from)[^\)\]]*[\)\]]/gi, "").replace(/\s+-\s+.*$/, ""));
const BAD = /\b(remix|remixes|remixed|live|acoustic|karaoke|instrumental|sped|slowed|version|demo|cover|tribute|mix|unplugged|stripped|orchestral|piano|lullaby|reimagined|session|taylor s version|edit)\b/;
const UA = { headers: { "User-Agent": "SongTimelineGame/1.0 (hobby project)" } };
async function search(term) {
  for (let i = 0; i < 4; i++) {
    try {
      const r = await fetch(`https://itunes.apple.com/search?term=${encodeURIComponent(term)}&entity=song&limit=50&country=US`, UA);
      if (r.status === 403 || r.status === 429) { await new Promise(r => setTimeout(r, 30000)); continue; }
      return (await r.json()).results || [];
    } catch { await new Promise(r => setTimeout(r, 5000)); }
  }
  return null;
}
for (const c of cands) {
  const key = `${c.title}|${c.artist}`;
  if (done[key]) continue;
  const titleCore = core(c.title.replace(/\((?!.*feat).*?\)/g, "")) || core(c.title);
  const titleFull = core(c.title);
  const artist = ` ${norm(c.artist).replace(/^the /, "")} `;
  const results = await search(`${c.artist} ${c.title.replace(/\(.*?\)/g, "")}`);
  if (results === null) { console.log("NETFAIL", key); continue; }
  const ok = results.filter(r => r.previewUrl && r.kind === "song"
      && ` ${norm(r.artistName)} `.includes(artist)
      && [titleCore, titleFull].includes(core(r.trackName))
      && !BAD.test(norm(r.trackName)) && !BAD.test(norm(r.collectionName || "")))
    .sort((a, b) => a.releaseDate.localeCompare(b.releaseDate));
  const best = ok[0];
  const rec = best
    ? { trackId: best.trackId, itunes_year: +best.releaseDate.slice(0, 4), track: best.trackName, itunes_artist: best.artistName, album: best.collectionName }
    : { trackId: null };
  done[key] = { ...c, ...rec };
  fs.writeFileSync(outFile, JSON.stringify(done, null, 0));
  const flag = !best ? "MISSING" : rec.itunes_year !== c.year ? "YEAR" : "ok";
  if (flag !== "ok") console.log(flag, key, c.year, best ? `=> ${best.trackName} / ${best.collectionName} ${rec.itunes_year}` : "");
  await new Promise(r => setTimeout(r, 3100));
}
console.log("DONE", Object.keys(done).length);
