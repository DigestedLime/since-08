// Plays Earworm (guess.html) headlessly with a stubbed DOM and iTunes API.
// Usage: node tools/guess_test.cjs   (run from the repo root)
const fs = require("fs"), path = require("path");
const root = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(root, "guess.html"), "utf8");
const at = html.indexOf("<script>") + 8;
const code = html.slice(at, html.indexOf("</script>", at))
  .replace('const audio = $("audio");', "const audio = { paused: true, currentTime: 0, pause() { this.paused = true; }, play() { this.paused = false; return Promise.resolve(); } };");
const el = () => ({ classList: { toggle() {}, add() {}, remove() {} }, style: {}, innerHTML: "", append() {}, focus() {},
  querySelector: () => el(), hidden: false, textContent: "", disabled: false });
const els = {};
global.document = { getElementById: id => (els[id] ||= el()), createElement: () => el(), querySelectorAll: () => [], head: { append() {} } };
global.localStorage = { d: {}, getItem(k) { return this.d[k] ?? null; }, setItem(k, v) { this.d[k] = String(v); } };
global.setTimeout = f => (Promise.resolve().then(f), 0);
global.clearTimeout = () => {};
let broken = null;
global.fetch = async url => {
  const ids = url.match(/id=([\d,]+)/)[1].split(",").map(Number);
  return { json: async () => ({ results: ids.map(id => ({ trackId: id, previewUrl: id === broken ? undefined : "p" + id, artworkUrl100: "a" })) }) };
};
global.window = global;
require(path.join(root, "songs.js"));
let failed = false;
const check = (ok, msg) => { console.log(`${ok ? "ok  " : "FAIL"} ${msg}`); if (!ok) failed = true; };
const tick = async (n = 30) => { for (let i = 0; i < n; i++) await new Promise(r => setImmediate(r)); };
eval(code + `
(async () => {
  await tick();
  const deck = dailyDeck();
  check(new Set(deck.map(s => s.id)).size === deck.length, "daily deck has " + deck.length + " different songs");
  check(state.cur.preview && state.cur.song.id === deck[0].id, "first song loads its preview");

  const s0 = state.cur.song;
  check(suggest(s0.title).some(s => s.id === s0.id), "typing the title suggests the song");
  check(suggest(s0.artist).every(s => norm(s.title + " " + s.artist).includes(norm(s0.artist).split(" ")[0])), "typing the artist only suggests matching songs");
  const fb = songs.find(s => /[\\u3040-\\u30ff\\u4e00-\\u9fff]/.test(s.title));
  if (fb) check(suggest(fb.title).some(s => s.id === fb.id), "Japanese titles can be found: " + fb.title);

  // song 1: skip twice, one wrong guess, then right → solved on the 4th try (7s) for 3 points
  const wrong = songs.find(s => s.id !== s0.id);
  move("skip"); move("skip"); move(wrong.trackId);
  check(stage() === 3 && STAGES[stage()] === 7, "clip grows to 7s after three misses");
  move(s0.trackId);
  check(state.cur.over && state.cur.won && points(state.done[0]) === 3, "right guess on the 4th try scores 3");

  // song 2: right away → 6 points. song 3: six skips → missed.
  advance(); await tick();
  move(state.cur.song.trackId);
  check(points(state.done[1]) === 6, "first-second guess scores 6");
  advance(); await tick();
  for (let i = 0; i < 6; i++) move("skip");
  check(state.cur.over && !state.cur.won && state.done.length === 3, "six misses end the song as missed");

  // reload mid-game: progress comes back, song 4 is next
  const s3 = state.queue[0];
  start("daily"); await tick();
  check(state.done.length === 3 && state.cur.song.id === s3.id, "reload mid-daily keeps progress and resumes at song 4");
  move(state.cur.song.trackId); advance(); await tick();
  move(state.cur.song.trackId); advance(); await tick();
  check(els.end.hidden === false && /<div class="big">21/.test(els.end.innerHTML), "daily ends with 3+6+0+6+6 = 21 points");
  start("daily"); await tick();
  check(els.end.hidden === false && state.done.length === 5, "finished daily stays finished after reload");

  // a song whose preview won't load is swapped before play
  localStorage.d = {}; cache.clear();
  broken = dailyDeck()[0].trackId;
  start("daily"); await tick(80);
  check(state.cur.song.trackId !== broken && state.cur.preview, "song with no preview is swapped for a spare");

  // endless: three misses end it
  broken = null; start("endless"); await tick();
  for (let k = 0; k < 3; k++) { for (let i = 0; i < 6; i++) move("skip"); advance(); await tick(); }
  check(state.lives === 0 && els.end.hidden === false, "endless ends after three missed songs");
  process.exitCode = failed ? 1 : 0;
})();
`);
