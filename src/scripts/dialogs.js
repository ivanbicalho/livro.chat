// Shared behaviour for <dialog class="sheet">: close button, click on the backdrop.
export function setupDialog(dialog) {
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog || event.target.closest("[data-close]")) dialog.close();
  });
}

// Buttons with data-opens="<selector>" open that dialog.
export function bindOpeners(selector, dialog) {
  document.querySelectorAll(`[data-opens="${selector}"]`).forEach((button) => {
    button.addEventListener("click", (event) => {
      event.preventDefault();
      dialog.showModal();
    });
  });
}
