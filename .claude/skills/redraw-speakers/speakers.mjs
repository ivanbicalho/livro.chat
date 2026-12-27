// Helper of the redraw-speakers skill.
//
//   node .claude/skills/redraw-speakers/speakers.mjs next [n]           the next n pending speakers in .progress
//   node .claude/skills/redraw-speakers/speakers.mjs cast [regex]       the "Desenho" lines of the speakers already redrawn
//   node .claude/skills/redraw-speakers/speakers.mjs check <id> <sheet.png> [image.svg]
//       compare a drawing (default: the stored image.svg) with every speaker already redrawn, and write a
//       sheet: the drawing at 512, 128 and 40px, then its closest neighbours at 128 and 40px
//   node .claude/skills/redraw-speakers/speakers.mjs done <id> <sheet.png>   run check on the stored source, then mark [x]
//   node .claude/skills/redraw-speakers/speakers.mjs sheet <sheet.png> <id>...   one sheet of finished avatars
//
// "Already redrawn" means marked [x] on a "speaker <id>" line of .progress.
// check exits 1 when it finds an ERROR.
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import sharp from "sharp";

const ROOT = join(import.meta.dirname, "..", "..", "..");
const BRIEFS = join(ROOT, "image-briefs", "speakers");
const IMG = join(ROOT, "public", "img", "speakers");
const BIBLE = join(ROOT, "data", "bible");

// Likeness of two silhouettes and compositions, from -1 to 1. Avatars drawn from one shared template
// had a median nearest neighbour of 0.88; unrelated drawings are nearly always below 0.6.
const TOO_CLOSE = 0.6;
const CLOSE = 0.5;
const LONG_SHAPE = 40; // characters; shorter outlines (a dot, a straight line) may repeat by chance
const NEIGHBOURS = 12;
const MAX_LINES = 15;
const S = 48;

const fail = (message) => {
  console.error(message);
  process.exit(1);
};

function progressFile() {
  const found = readdirSync(BIBLE).map((lang) => join(BIBLE, lang, ".progress")).filter((p) => existsSync(p));
  if (found.length !== 1) fail(`expected one .progress file, found ${found.length}`);
  return found[0];
}

const PROGRESS = progressFile();
const speakers = [...readFileSync(PROGRESS, "utf8").matchAll(/^\[([ x])\] speaker (\S+)$/gm)].map(([, mark, id]) => ({
  id,
  done: mark === "x",
}));
const redrawn = (except) => speakers.filter((s) => s.done && s.id !== except).map((s) => s.id);
const avatar = (id) => join(IMG, `${id}-128.webp`);
const brief = (id) => readFileSync(join(BRIEFS, id, "brief.md"), "utf8");
const field = (text, name) => text.match(new RegExp(`^${name}: *(.+)$`, "m"))?.[1].trim();

// Direction and strength of the edges inside the circle: what is drawn where, whatever its colours.
async function outline(input) {
  const px = await sharp(input).flatten({ background: "#fff" }).toColourspace("srgb").removeAlpha().resize(S, S).blur(0.8).raw().toBuffer();
  const light = (i) => 0.3 * px[3 * i] + 0.59 * px[3 * i + 1] + 0.11 * px[3 * i + 2];
  const edges = [];
  for (let y = 1; y < S - 1; y++) {
    for (let x = 1; x < S - 1; x++) {
      if (Math.hypot(x - (S - 1) / 2, y - (S - 1) / 2) >= S / 2 - 1) continue;
      const i = y * S + x;
      edges.push(light(i + 1) - light(i - 1), light(i + S) - light(i - S));
    }
  }
  const size = Math.hypot(...edges) || 1;
  return edges.map((v) => v / size);
}
const likeness = (a, b) => a.reduce((sum, v, i) => sum + v * b[i], 0);

// The long outlines of an SVG, normalised, so that a copied face or shoulder is found in any colour.
function shapes(svg) {
  const all = [...svg.matchAll(/\s(?:d|points)=(["'])(.*?)\1/gs)].map(([, , d]) => d.replace(/[\s,]+/g, " ").trim());
  return new Set(all.filter((d) => d.length >= LONG_SHAPE));
}

const circle = (size) =>
  Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}"><circle cx="${size / 2}" cy="${size / 2}" r="${size / 2}"/></svg>`);
const round = (input, size) =>
  sharp(input).resize(size, size).composite([{ input: circle(size), blend: "dest-in" }]).png().toBuffer();
const label = (text, width) =>
  Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="16"><text x="2" y="12" font-family="Helvetica, Arial, sans-serif" font-size="11" fill="#222">${text}</text></svg>`);

async function grid(ids, width, top, captions = ids) {
  const cols = Math.floor(width / 144);
  const cells = await Promise.all(
    ids.map(async (id, i) => {
      const left = (i % cols) * 144 + 8;
      const y = top + Math.floor(i / cols) * 196;
      return [
        { input: await round(avatar(id), 128), left, top: y },
        { input: await round(avatar(id), 40), left, top: y + 132 },
        { input: label(captions[i], 136), left, top: y + 174 },
      ];
    }),
  );
  return { layers: cells.flat(), height: Math.ceil(ids.length / cols) * 196 };
}

const save = (file, width, height, layers) =>
  sharp({ create: { width, height, channels: 3, background: "#f4f1ea" } }).composite(layers).png().toFile(file);

async function check(id, sheet, source) {
  if (!speakers.some((s) => s.id === id)) fail(`not in .progress: ${id}`);
  const own = join(BRIEFS, id, "image.svg");
  const file = source ? resolve(source) : own;
  if (!existsSync(file)) fail(`no drawing: ${file}`);
  const svg = readFileSync(file, "utf8");
  const text = brief(id);
  const errors = [];
  const warnings = [];

  const people = field(text, "Pessoas");
  if (!/^\d+/.test(people ?? "")) errors.push('brief.md needs "Pessoas: <number>" (0 for a symbol or an animal)');
  if (!field(text, "Desenho")) errors.push('brief.md needs a "Desenho:" line');
  if (/vulto/i.test(text.split(/^## /m)[0])) errors.push('brief.md still asks for "vultos": name real people instead');
  const script = join(BRIEFS, id, "draw.py");
  if (existsSync(script) && /def portrait|FACE = "M178 220/.test(readFileSync(script, "utf8"))) {
    errors.push("draw.py is still the old shared template: remove it, or replace it with this drawing's own script");
  }
  if (/<image\b/.test(svg)) errors.push("the SVG embeds a picture: draw it instead");

  const { width, height } = await sharp(file).metadata();
  if (width !== height) errors.push(`the drawing must be square, it is ${width}×${height}`);
  const picture = await sharp(file, { density: (72 * 512) / Math.max(width, height) }).resize(512, 512, { fit: "cover" }).png().toBuffer();

  const mine = shapes(svg);
  const mineOutline = await outline(picture);
  const others = await Promise.all(
    redrawn(id).map(async (other) => {
      const otherSvg = join(BRIEFS, other, "image.svg");
      const theirs = existsSync(otherSvg) ? shapes(readFileSync(otherSvg, "utf8")) : new Set();
      return {
        id: other,
        shared: [...mine].filter((d) => theirs.has(d)).length,
        like: likeness(mineOutline, await outline(avatar(other))),
      };
    }),
  );
  others.sort((a, b) => b.like - a.like);
  for (const o of others) {
    if (o.shared) errors.push(`${o.shared} shape(s) copied from ${o.id}`);
    if (o.like >= TOO_CLOSE) errors.push(`too close to ${o.id} (${o.like.toFixed(2)}): change the pose, silhouette or composition`);
    else if (o.like >= CLOSE) warnings.push(`close to ${o.id} (${o.like.toFixed(2)}): compare them on the sheet`);
  }

  const near = others.slice(0, NEIGHBOURS);
  const { layers, height: rows } = await grid(near.map((o) => o.id), 872, 528, near.map((o) => `${o.like.toFixed(2)} ${o.id}`));
  await save(sheet, 872, 528 + rows, [
    { input: picture, left: 8, top: 8 },
    { input: await round(picture, 128), left: 540, top: 8 },
    { input: await round(picture, 40), left: 540, top: 150 },
    ...layers,
  ]);

  for (const [kind, list] of [["ERROR", errors], ["WARN ", warnings]]) {
    for (const line of list.slice(0, MAX_LINES)) console.log(`${kind} ${line}`);
    if (list.length > MAX_LINES) console.log(`${kind} ... and ${list.length - MAX_LINES} more`);
  }
  console.log(`${id}: ${errors.length} errors, ${warnings.length} warnings, compared with ${others.length} redrawn speakers. Sheet: ${sheet}`);
  return errors.length === 0;
}

const [command, ...args] = process.argv.slice(2);
if (command === "next") {
  const pending = speakers.filter((s) => !s.done);
  console.log(`${speakers.length - pending.length} done, ${pending.length} pending`);
  for (const s of pending.slice(0, Number(args[0] ?? 1))) console.log(s.id);
} else if (command === "cast") {
  const wanted = new RegExp(args[0] ?? "", "i");
  const lines = redrawn().map((id) => `${id}: ${field(brief(id), "Desenho") ?? "(no Desenho line)"}`);
  for (const line of lines.filter((l) => wanted.test(l))) console.log(line);
} else if (command === "check" && args.length >= 2) {
  if (!(await check(...args))) process.exit(1);
} else if (command === "done" && args.length === 2) {
  const [id, sheet] = args;
  if (!(await check(id, sheet))) process.exit(1);
  const source = statSync(join(BRIEFS, id, "image.svg")).mtimeMs;
  for (const size of [128, 288]) {
    const file = join(IMG, `${id}-${size}.webp`);
    if (!existsSync(file) || statSync(file).mtimeMs < source) fail(`${id}-${size}.webp is older than image.svg: run make_image.mjs speaker ${id}`);
  }
  const before = readFileSync(PROGRESS, "utf8");
  writeFileSync(PROGRESS, before.replace(new RegExp(`^\\[ \\] speaker ${id}$`, "m"), `[x] speaker ${id}`));
  console.log(`marked done: ${id}`);
} else if (command === "sheet" && args.length >= 2) {
  const [file, ...ids] = args;
  const { layers, height } = await grid(ids, 872, 8);
  await save(file, 872, height + 8, layers);
  console.log(file);
} else {
  fail("usage: speakers.mjs next [n] | cast [regex] | check <id> <sheet.png> [image.svg] | done <id> <sheet.png> | sheet <sheet.png> <id>...");
}
