import { setupDialog, bindOpeners } from "./dialogs.js";

// Keep in step with the inline script in Layout.astro, which applies these before first paint.
const KEY = "livro.chat:prefs";
const SIZES = [0.9, 1, 1.12, 1.25, 1.4];
const DEFAULT_SIZE = 1;

function readPrefs() {
  try {
    return JSON.parse(localStorage.getItem(KEY)) || {};
  } catch {
    return {};
  }
}

function savePrefs(prefs) {
  try {
    localStorage.setItem(KEY, JSON.stringify(prefs));
  } catch {
    // Not saved, but still applied to this page.
  }
}

function apply(prefs) {
  const root = document.documentElement;
  if (prefs.theme === "light" || prefs.theme === "dark") root.dataset.theme = prefs.theme;
  else delete root.dataset.theme;
  root.style.setProperty("--text-scale", SIZES[prefs.size ?? DEFAULT_SIZE]);
}

export function initSettings(dialog) {
  if (!dialog) return;
  setupDialog(dialog);
  bindOpeners(".settings-dialog", dialog);

  const prefs = readPrefs();
  const steps = dialog.querySelectorAll(".size-step");
  const sizeButtons = dialog.querySelectorAll("[data-size]");

  function render() {
    const size = prefs.size ?? DEFAULT_SIZE;
    steps.forEach((step, i) => step.classList.toggle("on", i <= size));
    sizeButtons.forEach((button) => {
      const delta = Number(button.dataset.size);
      button.disabled = size + delta < 0 || size + delta >= SIZES.length;
    });
    const theme = prefs.theme || "auto";
    dialog.querySelectorAll('input[name="theme"]').forEach((radio) => {
      radio.checked = radio.value === theme;
    });
  }

  sizeButtons.forEach((button) => {
    button.addEventListener("click", () => {
      const size = (prefs.size ?? DEFAULT_SIZE) + Number(button.dataset.size);
      if (size < 0 || size >= SIZES.length) return;
      prefs.size = size;
      apply(prefs);
      savePrefs(prefs);
      render();
    });
  });

  dialog.querySelectorAll('input[name="theme"]').forEach((radio) => {
    radio.addEventListener("change", () => {
      prefs.theme = radio.value;
      apply(prefs);
      savePrefs(prefs);
    });
  });

  dialog.querySelectorAll("select.js-nav").forEach((select) => {
    select.addEventListener("change", () => {
      window.location.href = select.value;
    });
  });

  render();
}
