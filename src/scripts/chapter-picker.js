// Two-step picker: choose a chapter, then a verse. Without this script the chapter
// buttons are plain links to the start of each chapter.
import { readProgress, fill } from "./progress.js";

export function initChapterPicker(picker) {
  const { lang, version, book } = picker.dataset;
  const chaptersStep = picker.querySelector('[data-step="chapters"]');
  const versesStep = picker.querySelector('[data-step="verses"]');
  const title = versesStep.querySelector(".verse-step-title");
  const fromStart = versesStep.querySelector(".from-start");
  const verseGrid = versesStep.querySelector(".verse-grid");
  const dialog = picker.closest("dialog");
  const progress = readProgress(lang, version);
  let chosen = null;

  // The chapter the reader stopped at gets a dot (not inside a chapter's own picker,
  // where the open chapter is already highlighted).
  if (!picker.querySelector(".chapter-btn.current")) {
    const chapter = progress.books[book];
    picker.querySelector(`.chapter-btn[data-chapter="${chapter}"]`)?.classList.add("last-read");
  }

  function showVerses(link) {
    chosen = link;
    const chapter = Number(link.dataset.chapter);
    const count = Number(link.dataset.verses);
    const last = progress.last;
    const lastVerse = last && last.book === book && last.chapter === chapter ? last.verse : null;

    title.textContent = fill(title.dataset.template, { n: chapter });
    fromStart.href = link.href;
    verseGrid.replaceChildren(
      ...Array.from({ length: count }, (_, i) => {
        const verse = i + 1;
        const a = document.createElement("a");
        a.className = verse === lastVerse ? "chapter-btn last-read" : "chapter-btn";
        a.href = `${link.pathname}#${verse}`;
        a.textContent = verse;
        a.setAttribute("aria-label", `${verseGrid.dataset.label} ${verse}`);
        const li = document.createElement("li");
        li.append(a);
        return li;
      }),
    );

    chaptersStep.hidden = true;
    versesStep.hidden = false;
    if (dialog) dialog.scrollTop = 0;
    else window.scrollTo(0, 0);
    title.focus({ preventScroll: true });
  }

  function showChapters() {
    versesStep.hidden = true;
    chaptersStep.hidden = false;
    chosen?.focus({ preventScroll: true });
    chosen?.scrollIntoView({ block: "nearest" });
  }

  chaptersStep.addEventListener("click", (event) => {
    const link = event.target.closest(".chapter-btn");
    // Ctrl/Cmd/Shift/middle click keep their usual meaning (open in a new tab, etc.).
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    showVerses(link);
  });

  versesStep.querySelector("[data-back]").addEventListener("click", showChapters);

  // A verse in the chapter that is already open: just close the picker and scroll there.
  versesStep.addEventListener("click", (event) => {
    const link = event.target.closest("a");
    if (!link || link.pathname !== location.pathname || !dialog) return;
    event.preventDefault();
    dialog.close();
    const verse = link.hash.slice(1);
    if (!verse) window.scrollTo(0, 0);
    else if (location.hash === link.hash) document.getElementById(verse)?.scrollIntoView();
    else location.hash = link.hash;
  });

  // Reopening the picker starts again from the chapters.
  dialog?.addEventListener("close", () => {
    versesStep.hidden = true;
    chaptersStep.hidden = false;
  });

  // A chapter tapped while the page was still loading (see ChapterGrid.astro).
  const queue = window.chapterPickerQueue;
  if (queue?.pending && chaptersStep.contains(queue.pending)) {
    showVerses(queue.pending);
    queue.pending = null;
  }
}
