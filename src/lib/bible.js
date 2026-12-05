// Build-time access to the Bible JSON in data/bible.
// Runs only in Node while Astro builds the pages; nothing here ships to the browser.
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const DATA_ROOT = join(process.cwd(), "data", "bible");

const PUBLIC_DIR = join(process.cwd(), "public");
const SPEAKERS_IMG_DIR = join(PUBLIC_DIR, "img", "speakers");
const BACKGROUND_IMG_DIR = join(PUBLIC_DIR, "img", "background");

// The narrator is always available, even without a characters.json.
const NARRATOR = { id: "narrator", name: "" };

export const DEFAULT_LANGUAGE = "pt-br";

// Languages and the Bible versions available for each one.
export const LANGUAGES = {
  "pt-br": {
    defaultVersion: "blivre",
    versions: {
      blivre: { name: "Bíblia Livre" },
    },
  },
};

// Each file is read once per build. The dev server skips the cache, so edits to data/bible
// (which it doesn't watch) show on the next page load without a restart.
const cache = new Map();

function cached(key, load) {
  if (import.meta.env.DEV) return load();
  if (!cache.has(key)) cache.set(key, load());
  return cache.get(key);
}

function readJson(...parts) {
  const path = join(DATA_ROOT, ...parts);
  return cached(path, () => JSON.parse(readFileSync(path, "utf8")));
}

// Number of chapters, counted from the chapter files. Fails the build on gaps.
function countChapters(lang, version, book) {
  const dir = join(DATA_ROOT, lang, version, book);
  const numbers = readdirSync(dir)
    .filter((file) => /^\d+\.json$/.test(file))
    .map((file) => Number.parseInt(file, 10))
    .sort((a, b) => a - b);
  numbers.forEach((n, i) => {
    if (n !== i + 1) throw new Error(`Missing chapter ${i + 1} in ${dir}`);
  });
  if (numbers.length === 0) throw new Error(`No chapter files in ${dir}`);
  return numbers.length;
}

// Books in canonical order: { book, name, testament, chapters }.
export function getBooks(lang, version) {
  return cached(`books:${lang}/${version}`, () =>
    readJson(lang, "books.json").map((book) => ({
      ...book,
      chapters: countChapters(lang, version, book.book),
    })),
  );
}

export function getTestaments(lang, version) {
  const books = getBooks(lang, version);
  return {
    old: books.filter((b) => b.testament === "old"),
    new: books.filter((b) => b.testament === "new"),
  };
}

// Avatar for a speaker once its images exist (made by the generate-image skill), otherwise null:
// the page then draws a coloured circle with the speaker's initial. { src, srcset }.
function speakerIcon(id) {
  const url = (size) => `/img/speakers/${id}-${size}.webp`;
  if (!existsSync(join(SPEAKERS_IMG_DIR, `${id}-128.webp`))) return null;
  return {
    src: url(128),
    srcset: [128, 288].map((size) => `${url(size)} ${size}w`).join(", "),
  };
}

// Hues for speaker bubbles, far enough apart to tell speakers apart in one chapter.
const SPEAKER_HUES = [42, 212, 340, 268, 18, 190, 300, 96, 232, 0];

// Stable hue per speaker id, so a speaker keeps its colour across chapters.
function speakerHue(id) {
  let hash = 0;
  for (const char of id) hash = (hash * 31 + char.codePointAt(0)) >>> 0;
  return SPEAKER_HUES[hash % SPEAKER_HUES.length];
}

// Speakers by id: { id, name, icon, hue }.
export function getCharacters(lang) {
  const file = join(DATA_ROOT, lang, "characters.json");
  const characters = [NARRATOR, ...(existsSync(file) ? readJson(lang, "characters.json") : [])];
  return Object.fromEntries(
    characters.map((c) => [c.id, { ...c, icon: speakerIcon(c.id), hue: speakerHue(c.id) }]),
  );
}

// Chapter background once its images exist (made by the generate-image skill), otherwise null:
// { wallpaper, og }, the WebP behind the chat and the link-preview JPEG.
export function chapterBackground(book, chapter) {
  const name = `${book}-${chapter}`;
  if (!existsSync(join(BACKGROUND_IMG_DIR, `${name}.webp`))) return null;
  return { wallpaper: `/img/background/${name}.webp`, og: `/img/background/${name}-og.jpg` };
}

// Short label for a book's avatar: "Gênesis" → "Gê", "1 Coríntios" → "1Co".
export function bookAbbr(name) {
  const match = name.match(/^(\d)\s*(.*)$/);
  const [prefix, rest] = match ? [match[1], match[2]] : ["", name];
  const letters = rest.replace(/[^\p{L}]/gu, "");
  return prefix + letters.charAt(0).toUpperCase() + letters.charAt(1).toLowerCase();
}

// Lowercase, accent-free text for client-side matching ("Êxodo" → "exodo").
export function searchKey(text) {
  return text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().replace(/\s+/g, "");
}

export function getChapter(lang, version, book, chapter) {
  return readJson(lang, version, book, `${chapter}.json`);
}

// Number of verses in each chapter of a book, in chapter order: [31, 25, 24, …].
export function verseCounts(lang, version, book) {
  const { chapters } = getBooks(lang, version).find((b) => b.book === book);
  return Array.from({ length: chapters }, (_, i) => getChapter(lang, version, book, i + 1).verses.length);
}

// Every (lang, version) pair the site is built for.
export function getEditions() {
  return Object.entries(LANGUAGES).flatMap(([lang, { versions }]) =>
    Object.keys(versions).map((version) => ({ lang, version })),
  );
}

export function versionName(lang, version) {
  return LANGUAGES[lang].versions[version].name;
}

export function bookUrl(lang, version, book) {
  return `/${lang}/${version}/${book}/`;
}

export function chapterUrl(lang, version, book, chapter) {
  return `/${lang}/${version}/${book}/${chapter}/`;
}

// Previous/next chapter, crossing book boundaries.
export function neighbours(lang, version, book, chapter) {
  const books = getBooks(lang, version);
  const index = books.findIndex((b) => b.book === book);
  const current = books[index];
  let prev = null;
  let next = null;
  if (chapter > 1) prev = { book: current, chapter: chapter - 1 };
  else if (index > 0) {
    const b = books[index - 1];
    prev = { book: b, chapter: b.chapters };
  }
  if (chapter < current.chapters) next = { book: current, chapter: chapter + 1 };
  else if (index < books.length - 1) next = { book: books[index + 1], chapter: 1 };
  return { prev, next };
}
