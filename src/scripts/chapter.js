// Chapter page enhancements. The chapter is fully readable without any of this.
import { saveProgress } from "./progress.js";
import { setupDialog, bindOpeners } from "./dialogs.js";

const HINT_KEY = "livro.chat:hint-seen";

// [3, 4, 5, 7] → "3-5, 7"
function verseRanges(verses) {
  const ranges = [];
  for (const v of verses) {
    const last = ranges.at(-1);
    if (last && v === last[1] + 1) last[1] = v;
    else ranges.push([v, v]);
  }
  return ranges.map(([a, b]) => (a === b ? `${a}` : `${a}-${b}`)).join(", ");
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const area = Object.assign(document.createElement("textarea"), { value: text });
    area.style.cssText = "position:fixed;opacity:0";
    document.body.append(area);
    area.select();
    const ok = document.execCommand("copy");
    area.remove();
    return ok;
  }
}

function storage(action, key, value) {
  try {
    return action === "get" ? localStorage.getItem(key) : localStorage.setItem(key, value);
  } catch {
    return null;
  }
}

export function initChapter(chat) {
  if (!chat) return;
  const { lang, version, book, bookName, chapter, edition, url } = chat.dataset;
  const chapterNumber = Number(chapter);
  const verseAnchors = [...chat.querySelectorAll(".msg[id]")];
  const root = document.documentElement;
  // Opened at a verse with the intro playing: the inline script in Layout.astro keeps the "#12" here.
  const introVerse = root.dataset.introVerse;

  // --- Reading progress: remember this chapter and the verse at the top of the screen.
  const remember = (verse) =>
    saveProgress(lang, version, { book, name: bookName, chapter: chapterNumber, verse, url });
  remember(Number((introVerse || location.hash).slice(1)) || 1);

  let scrollTimer;
  window.addEventListener(
    "scroll",
    () => {
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(() => {
        const top = document.querySelector(".app-bar")?.getBoundingClientRect().bottom ?? 0;
        const visible = verseAnchors.find((el) => el.getBoundingClientRect().bottom > top + 8);
        if (visible) remember(Number(visible.dataset.verse));
      }, 250);
    },
    { passive: true },
  );

  // --- Chapter picker (the title in the app bar).
  const chapterDialog = document.querySelector(".chapter-dialog");
  if (chapterDialog) {
    setupDialog(chapterDialog);
    bindOpeners(".chapter-dialog", chapterDialog);
    chapterDialog.addEventListener("toggle", (event) => {
      if (event.newState !== "open") return;
      const current = chapterDialog.querySelector(".chapter-btn.current");
      current?.scrollIntoView({ block: "center" });
      current?.focus();
    });
  }

  // --- Background intro (classes "intro" and "intro-play", set by the inline script in Layout.astro):
  // any tap, scroll or key shows the conversation at once.
  if (root.classList.contains("intro")) {
    const skip = () => {
      root.classList.remove("intro", "intro-play");
      ["pointerdown", "wheel", "touchmove", "keydown"].forEach((type) => removeEventListener(type, skip));
    };
    ["pointerdown", "wheel", "touchmove", "keydown"].forEach((type) =>
      addEventListener(type, skip, { passive: true }),
    );
    chat.lastElementChild?.addEventListener("animationend", skip, { once: true });
  }

  // Opened at a verse: the intro plays from the top, then the page goes to the verse as the messages
  // come in (or at once, if the intro is skipped or gave up waiting for the picture).
  if (introVerse) {
    delete root.dataset.introVerse;
    const target = document.getElementById(decodeURIComponent(introVerse.slice(1)));
    if (target) {
      // Messages arrive one after another from the verse (and its speaker's entrance) on.
      const children = [...chat.children];
      const first = children.indexOf(
        target.previousElementSibling?.matches(".entrance") ? target.previousElementSibling : target,
      );
      children.forEach((el, i) => el.style.setProperty("--i", Math.min(Math.max(i - first, 0), 8)));
    }
    const arrive = () => {
      observer.disconnect();
      target?.removeEventListener("animationstart", arrive);
      location.replace(introVerse);
    };
    const observer = new MutationObserver(() => {
      if (!root.classList.contains("intro")) arrive();
    });
    if (root.classList.contains("intro")) {
      observer.observe(root, { attributeFilter: ["class"] });
      target?.addEventListener("animationstart", arrive);
    } else arrive();
  }

  // --- Next chapter's wallpaper, fetched once this page has fully loaded.
  const nextWallpaper = chat.dataset.nextWallpaper;
  if (nextWallpaper) {
    const prefetch = () => {
      const link = document.createElement("link");
      link.rel = "prefetch";
      link.href = nextWallpaper;
      document.head.append(link);
    };
    if (document.readyState === "complete") prefetch();
    else addEventListener("load", prefetch, { once: true });
  }

  // --- One-time hint about tapping messages.
  // Shown by the inline script in Layout.astro (class "show-hint") until dismissed.
  const dismissHint = () => {
    document.documentElement.classList.remove("show-hint");
    storage("set", HINT_KEY, "1");
  };
  chat.querySelector(".hint-close")?.addEventListener("click", dismissHint);

  // --- Verse selection: tap messages to select their verses, then copy or share them.
  const bar = document.querySelector(".action-bar");
  const refLabel = bar.querySelector(".action-ref");
  const toast = document.querySelector(".toast");
  const selected = new Set();

  const reference = () => {
    const verses = [...selected].sort((a, b) => a - b);
    return { verses, ref: `${bookName} ${chapterNumber}:${verseRanges(verses)}` };
  };

  function render() {
    chat.querySelectorAll(".msg").forEach((msg) => {
      const on = selected.has(Number(msg.dataset.verse));
      msg.classList.toggle("selected", on);
    });
    bar.hidden = selected.size === 0;
    document.body.classList.toggle("has-selection", selected.size > 0);
    if (selected.size) refLabel.textContent = reference().ref;
  }

  function clear() {
    selected.clear();
    render();
  }

  function shareContent() {
    const { verses, ref } = reference();
    const text = verses
      .map((v) =>
        [...chat.querySelectorAll(`.msg[data-verse="${v}"] .text`)]
          .map((p) => {
            const copy = p.cloneNode(true);
            copy.querySelector(".vnum")?.remove();
            return copy.textContent.trim();
          })
          .join(" "),
      )
      .join(" ");
    const link = `${location.origin}${url}#${verses[0]}`;
    return { ref, text: `${text}\n\n${ref} (${edition})`, link };
  }

  let toastTimer;
  function showToast(message) {
    toast.textContent = message;
    toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove("show"), 1800);
  }

  chat.addEventListener("click", (event) => {
    // A speaker's entrance (large avatar and name) belongs to the message right after it.
    const msg = event.target.closest(".msg") ?? event.target.closest(".entrance")?.nextElementSibling;
    if (!msg || event.target.closest("a, button")) return;
    // Let people select text with the mouse or a long press without toggling the verse.
    if (!window.getSelection().isCollapsed) return;
    const verse = Number(msg.dataset.verse);
    if (selected.has(verse)) selected.delete(verse);
    else selected.add(verse);
    dismissHint();
    render();
  });

  bar.addEventListener("click", async (event) => {
    const action = event.target.closest("[data-action]")?.dataset.action;
    if (action === "clear") return clear();
    if (!action) return;
    const { ref, text, link } = shareContent();
    if (action === "share" && navigator.share) {
      try {
        await navigator.share({ title: ref, text, url: link });
        clear();
      } catch {
        // Share sheet dismissed: keep the selection.
      }
      return;
    }
    if (await copyText(`${text}\n${link}`)) {
      showToast(toast.dataset.copied);
      clear();
    }
  });

  // --- Keyboard: Esc clears the selection, ← → change chapter.
  document.addEventListener("keydown", (event) => {
    if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (document.querySelector("dialog[open]") || event.target.closest("input, select, textarea")) return;
    if (event.key === "Escape" && selected.size) clear();
    const link =
      event.key === "ArrowRight"
        ? document.querySelector('a[rel="next"]')
        : event.key === "ArrowLeft"
          ? document.querySelector('a[rel="prev"]')
          : null;
    if (link) location.href = link.href;
  });

  // Back/forward cache restores the page as it was: start clean.
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) clear();
  });
}
