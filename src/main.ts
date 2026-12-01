import "./style.css";
import Alpine from "alpinejs";
import Navigo from "navigo";
import { getChapter, getInit } from "./api.ts";

interface Book {
  book: string;
  name: string;
  chapters: number;
  [key: string]: unknown;
}

interface Character {
  id: string;
  name: string;
  icon: string;
}

interface Segment {
  speaker: string;
  text: string;
}

interface VerseEntry {
  verse: number;
  segments: Segment[];
}

interface ChapterResponse {
  chapter: number;
  book: string;
  verses: VerseEntry[];
}

interface Message {
  id: string;
  verse: number;
  text: string;
  name: string;
  icon: string;
  side: "left" | "right";
}

type View = "books" | "chapters" | "reader";

interface Option {
  code: string;
  name: string;
}

interface AppStore {
  languages: Option[];
  versions: Option[];
  language: string;
  version: string;
  view: View;
  books: Book[];
  currentBook: Book | null;
  chapter: number | null;
  messages: Message[];
  loading: boolean;
  error: string | null;
  goHome(): void;
  goBook(book: string): void;
  goChapter(book: string, chapter: number): void;
}

declare global {
  interface Window {
    Alpine: typeof Alpine;
  }
}

interface InitResponse {
  books: Book[];
  characters: Character[];
}

const DEFAULT_LANGUAGE = "pt-br";
const DEFAULT_VERSION = "blivre";

const BOOKS: Record<string, Book> = {};
const CHARACTERS: Record<string, Character> = {};
const initCache: Record<string, Promise<void>> = {};

let router: Navigo;

function loadInit(language: string): Promise<void> {
  if (!initCache[language]) {
    initCache[language] = getInit<InitResponse>(language).then((data) => {
      (data.books || []).forEach((book: Book) => {
        BOOKS[book.book] = book;
      });
      (data.characters || []).forEach((character: Character) => {
        CHARACTERS[character.id] = character;
      });
      const store = Alpine.store("app") as unknown as AppStore;
      store.books = data.books || [];
    });
  }
  return initCache[language];
}

function characterFor(speakerId: string): Character {
  return CHARACTERS[speakerId] || { id: speakerId, name: speakerId, icon: "" };
}

function buildMessages(verses: VerseEntry[]): Message[] {
  const messages: Message[] = [];
  verses.forEach((verseEntry) => {
    verseEntry.segments.forEach((segment, index) => {
      const character = characterFor(segment.speaker);
      messages.push({
        id: `${verseEntry.verse}-${index}`,
        verse: verseEntry.verse,
        text: segment.text,
        name: character.name,
        icon: character.icon ? `/img/${character.icon}` : "",
        side: segment.speaker === "narrator" ? "left" : "right",
      });
    });
  });
  return messages;
}

async function showBooks(language: string) {
  const store = Alpine.store("app") as unknown as AppStore;
  store.view = "books";
  store.loading = true;
  store.error = null;
  try {
    await loadInit(language);
  } catch {
    store.error = "Não foi possível carregar a lista de livros.";
  } finally {
    store.loading = false;
  }
}

async function showChapters(language: string, book: string) {
  const store = Alpine.store("app") as unknown as AppStore;
  store.view = "chapters";
  store.loading = true;
  store.error = null;
  try {
    await loadInit(language);
    store.currentBook = BOOKS[book] || null;
    if (!store.currentBook) store.error = "Livro não encontrado.";
  } catch {
    store.error = "Não foi possível carregar este livro.";
  } finally {
    store.loading = false;
  }
}

async function showReader(
  language: string,
  version: string,
  book: string,
  chapter: string,
) {
  const store = Alpine.store("app") as unknown as AppStore;
  store.view = "reader";
  store.loading = true;
  store.error = null;
  try {
    await loadInit(language);
    store.currentBook = BOOKS[book] || null;
    const data = await getChapter<ChapterResponse>(
      language,
      version,
      book,
      chapter,
    );
    store.chapter = data.chapter;
    store.messages = buildMessages(data.verses);
  } catch {
    store.error = "Não foi possível carregar este capítulo.";
    store.messages = [];
  } finally {
    store.loading = false;
  }
}

document.addEventListener("alpine:init", () => {
  Alpine.store("app", {
    languages: [{ code: DEFAULT_LANGUAGE, name: "Português Brasil" }],
    versions: [{ code: DEFAULT_VERSION, name: "BLivre" }],
    language: DEFAULT_LANGUAGE,
    version: DEFAULT_VERSION,
    view: "books",
    books: [],
    currentBook: null,
    chapter: null,
    messages: [],
    loading: true,
    error: null,
    goHome() {
      router.navigate(`/${this.language}`);
    },
    goBook(book: string) {
      router.navigate(`/${this.language}/${book}`);
    },
    goChapter(book: string, chapter: number) {
      router.navigate(`/${this.language}/${book}/${chapter}`);
    },
  } satisfies AppStore);

  router = new Navigo("/");
  router
    .on("/:lang/:book/:chapter", (match) => {
      const { lang, book, chapter } = match!.data!;
      const store = Alpine.store("app") as unknown as AppStore;
      showReader(lang, store.version, book, chapter);
    })
    .on("/:lang/:book", (match) => {
      const { lang, book } = match!.data!;
      showChapters(lang, book);
    })
    .on("/:lang", (match) => {
      const { lang } = match!.data!;
      showBooks(lang);
    })
    .notFound(() => router.navigate(`/${DEFAULT_LANGUAGE}`))
    .resolve();
});

window.Alpine = Alpine;
Alpine.start();
