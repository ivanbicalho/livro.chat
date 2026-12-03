import { readProgress, fill } from "./progress.js";

const normalize = (text) =>
  text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().trim();

// "jo 3:16", "1 co 13", "gen 1.3", "salmos 23 1" → { book, chapter, verse }.
function parseQuery(query) {
  const match = normalize(query).match(/^(\d?\s*\p{L}[\p{L}\s]*?)\s*(?:(\d+)(?:\s*[:.,\s]\s*(\d+))?)?$/u);
  if (!match) return { book: normalize(query).replace(/\s+/g, ""), chapter: null, verse: null };
  return {
    book: match[1].replace(/\s+/g, ""),
    chapter: match[2] ? Number(match[2]) : null,
    verse: match[3] ? Number(match[3]) : null,
  };
}

export function initBookList(list) {
  const { lang, version } = list.dataset;
  const rows = [...list.querySelectorAll("a.book-row")];
  const sections = [...list.querySelectorAll(".book-section")];
  const input = list.querySelector(".search-input");
  const noResults = list.querySelector(".no-results");

  // "Cap. 3" badge on books the reader has opened before. Waits for DOMContentLoaded so a
  // chapter page has saved its own progress first.
  document.addEventListener("DOMContentLoaded", () => {
    const { books } = readProgress(lang, version);
    for (const row of rows) {
      const chapter = books[row.dataset.book];
      const badge = row.querySelector(".book-badge");
      if (chapter && badge) {
        badge.textContent = fill(badge.dataset.template, { n: chapter });
        badge.hidden = false;
      }
    }
  });

  // On wide screens the list is a sidebar: bring the open book into view.
  const current = list.querySelector(".book-row.current");
  const scroller = list.closest(".sidebar-scroll");
  if (current && scroller && scroller.scrollHeight > scroller.clientHeight) {
    scroller.scrollTop = current.offsetTop - scroller.clientHeight / 3;
  }

  function filter() {
    const raw = input.value;
    const { book, chapter, verse } = parseQuery(raw);
    let visible = 0;

    for (const row of rows) {
      const [nameKey, slug] = row.dataset.key.split(" ");
      const max = Number(row.dataset.chapters);
      const matches =
        !raw.trim() ||
        ((nameKey.includes(book) || slug.startsWith(book)) && (!chapter || chapter <= max));
      row.parentElement.hidden = !matches;
      if (matches) visible++;

      // With a chapter typed, the row links straight to it.
      const meta = row.querySelector(".book-meta:not(.book-go)");
      const go = row.querySelector(".book-go");
      if (matches && chapter) {
        const ref = `${row.dataset.name} ${chapter}${verse ? `:${verse}` : ""}`;
        go.textContent = fill(go.dataset.template, { ref });
        row.href = `/${lang}/${version}/${row.dataset.book}/${chapter}/${verse ? `#${verse}` : ""}`;
      } else {
        row.href = `/${lang}/${version}/${row.dataset.book}/`;
      }
      go.hidden = !(matches && chapter);
      meta.hidden = !go.hidden;
    }

    for (const section of sections) {
      section.hidden = !section.querySelector("li:not([hidden])");
    }
    noResults.hidden = visible > 0;
  }

  // Enter opens the best match: exact name, then a name that starts with the query, then any.
  function bestMatch() {
    const { book } = parseQuery(input.value);
    const visible = rows.filter((row) => !row.parentElement.hidden);
    const nameKey = (row) => row.dataset.key.split(" ")[0];
    return (
      visible.find((row) => nameKey(row) === book) ||
      visible.find((row) => nameKey(row).startsWith(book)) ||
      visible[0]
    );
  }

  input.addEventListener("input", filter);
  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      bestMatch()?.click();
    } else if (event.key === "Escape" && input.value) {
      input.value = "";
      filter();
    }
  });

  // Back/forward cache can restore a typed query: keep the list in step with it.
  if (input.value) filter();
}
