// @ts-check
import { defineConfig } from "astro/config";
import { DEFAULT_LANGUAGE, LANGUAGES } from "./src/lib/bible.js";

// "/" and "/{lang}/" have no content of their own: send readers to a default edition.
const redirects = {
  "/": `/${DEFAULT_LANGUAGE}/${LANGUAGES[DEFAULT_LANGUAGE].defaultVersion}/`,
};
for (const [lang, { defaultVersion }] of Object.entries(LANGUAGES)) {
  redirects[`/${lang}/`] = `/${lang}/${defaultVersion}/`;
}

export default defineConfig({
  site: "https://livro.chat",
  trailingSlash: "always",
  redirects,
});
