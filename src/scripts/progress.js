// Reading progress, kept only in this browser (localStorage). Nothing is sent anywhere.
// Shape: { last: { book, name, chapter, verse, url }, books: { [book]: chapter } }

const key = (lang, version) => `livro.chat:progress:${lang}/${version}`;

export function readProgress(lang, version) {
  try {
    const data = JSON.parse(localStorage.getItem(key(lang, version)));
    return { last: data?.last ?? null, books: data?.books ?? {} };
  } catch {
    return { last: null, books: {} };
  }
}

export function saveProgress(lang, version, last) {
  try {
    const progress = readProgress(lang, version);
    progress.last = last;
    progress.books[last.book] = last.chapter;
    localStorage.setItem(key(lang, version), JSON.stringify(progress));
  } catch {
    // Private mode or storage full: reading still works, it just isn't remembered.
  }
}

export function fill(template, values) {
  return template.replace(/\{(\w+)\}/g, (_, name) => String(values[name] ?? ""));
}
