// Makes the web images the site uses from an image's source.
//
//   node .claude/skills/generate-image/make_image.mjs speaker <id> [source]
//   node .claude/skills/generate-image/make_image.mjs background <book>-<chapter> [source]
//   node .claude/skills/generate-image/make_image.mjs refresh        (re-make every image from its source)
//
// Each image has a folder, never deployed: image-briefs/{speakers|background}/{name}/ with its brief.md
// and its source, image.svg (a drawing) or image.webp (a picture made elsewhere, kept at high quality).
// Given a [source] file, it is stored there first: an SVG as is, any other picture (PNG, JPEG, WebP)
// as a quality-92 WebP cropped to the image's shape. Without one, the stored source is used.
//
// Outputs, cropped to fill the shape:
//   speaker    → public/img/speakers/{id}-128.webp, {id}-288.webp (avatars; the browser picks by screen density)
//   background → public/img/background/{book}-{ch}.webp (1080×1920 wallpaper)
//                public/img/background/{book}-{ch}-og.jpg (1200×630 link preview, the band around the horizon)
import { copyFileSync, existsSync, mkdirSync, readdirSync, rmSync, statSync } from "node:fs";
import { extname, join, resolve } from "node:path";
import sharp from "sharp";

const ROOT = join(import.meta.dirname, "..", "..", "..");
const SOURCES = join(ROOT, "image-briefs");
const IMG = join(ROOT, "public", "img");

const KINDS = {
  speaker: { dir: "speakers", width: 512, height: 512 },
  background: { dir: "background", width: 1080, height: 1920 },
};
// 128 covers the 40px chat avatar up to 3× screens; 288 the 88px first-appearance avatar.
const AVATAR_SIZES = [128, 288];
const OG = { width: 1200, height: 630, top: 0.5 }; // top: where the band starts, as a share of the height

const folder = (kind, name) => join(SOURCES, KINDS[kind].dir, name);
const sourcePath = (kind, name, ext) => join(folder(kind, name), `image.${ext}`);

// The stored source of an image: image.svg or image.webp in its folder, or null.
function storedSource(kind, name) {
  const found = ["svg", "webp"].map((ext) => sourcePath(kind, name, ext)).filter((p) => existsSync(p));
  if (found.length > 1) throw new Error(`two sources for ${name}, keep one: ${found.join(", ")}`);
  return found[0] ?? null;
}

// Render a source at the image's full size. SVGs are rasterised at that size, not scaled afterwards.
async function render(kind, file) {
  const { width, height } = KINDS[kind];
  let options = {};
  if (extname(file) === ".svg") {
    const meta = await sharp(file).metadata();
    options = { density: (72 * Math.max(width / meta.width, height / meta.height)) };
  }
  return sharp(file, options).resize(width, height, { fit: "cover" }).png().toBuffer();
}

// Keep a new source in the image's folder, replacing its previous one.
async function store(kind, name, file) {
  mkdirSync(folder(kind, name), { recursive: true });
  const isSvg = extname(file).toLowerCase() === ".svg";
  const target = sourcePath(kind, name, isSvg ? "svg" : "webp");
  if (resolve(file) !== target) {
    if (isSvg) copyFileSync(file, target);
    else await sharp(await render(kind, file)).webp({ quality: 92 }).toFile(target);
  }
  const other = sourcePath(kind, name, isSvg ? "webp" : "svg");
  if (existsSync(other)) rmSync(other);
  return target;
}

async function make(kind, name) {
  const source = storedSource(kind, name);
  if (!source) throw new Error(`no image.svg or image.webp in ${folder(kind, name)}`);
  const image = await render(kind, source);
  const out = [];
  if (kind === "speaker") {
    for (const size of AVATAR_SIZES) {
      const file = join(IMG, "speakers", `${name}-${size}.webp`);
      await sharp(image).resize(size, size).webp({ quality: 82 }).toFile(file);
      out.push(file);
    }
  } else {
    const wallpaper = join(IMG, "background", `${name}.webp`);
    await sharp(image).webp({ quality: 72 }).toFile(wallpaper);
    const og = join(IMG, "background", `${name}-og.jpg`);
    const { data, info } = await sharp(image).resize({ width: OG.width }).toBuffer({ resolveWithObject: true });
    await sharp(data)
      .extract({ left: 0, top: Math.round(info.height * OG.top), width: OG.width, height: OG.height })
      .jpeg({ quality: 78, mozjpeg: true })
      .toFile(og);
    out.push(wallpaper, og);
  }
  return [source, ...out];
}

const [kind, name, file] = process.argv.slice(2);
const written = [];
if (kind === "refresh") {
  for (const k of Object.keys(KINDS)) {
    const dir = join(SOURCES, KINDS[k].dir);
    for (const n of readdirSync(dir)) if (storedSource(k, n)) written.push(...(await make(k, n)));
  }
} else if (KINDS[kind] && name) {
  if (file) {
    if (!existsSync(file)) throw new Error(`source not found: ${file}`);
    await store(kind, name, file);
  }
  written.push(...(await make(kind, name)));
} else {
  console.error("usage: make_image.mjs speaker <id> [source] | background <book>-<chapter> [source] | refresh");
  process.exit(1);
}

for (const f of written) console.log(`${f.replace(`${ROOT}/`, "")}  ${(statSync(f).size / 1024).toFixed(0)} KB`);
