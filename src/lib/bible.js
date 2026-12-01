// Build-time access to the Bible JSON in data/bible.
// Runs only in Node while Astro builds the pages; nothing here ships to the browser.
import { readFileSync } from "node:fs";
import { join } from "node:path";

const DATA_ROOT = join(process.cwd(), "data", "bible");

// The narrator is always available, even when init.json defines no characters.
const NARRATOR = { id: "narrator", name: "", icon: "narrator.png" };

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

const OLD_TESTAMENT_BOOKS = 39;

const cache = new Map();

function readJson(...parts) {
  const path = join(DATA_ROOT, ...parts);
  if (!cache.has(path)) cache.set(path, JSON.parse(readFileSync(path, "utf8")));
  return cache.get(path);
}

export function getInit(lang) {
  return readJson(lang, "init.json");
}

export function getBooks(lang) {
  return getInit(lang).books;
}

export function getTestaments(lang) {
  const books = getBooks(lang);
  return {
    old: books.slice(0, OLD_TESTAMENT_BOOKS),
    new: books.slice(OLD_TESTAMENT_BOOKS),
  };
}

export function getCharacters(lang) {
  const characters = getInit(lang).characters ?? [];
  return { narrator: NARRATOR, ...Object.fromEntries(characters.map((c) => [c.id, c])) };
}

export function getChapter(lang, version, book, chapter) {
  return readJson(lang, version, book, `${chapter}.json`);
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
export function neighbours(lang, book, chapter) {
  const books = getBooks(lang);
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
