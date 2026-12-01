# livro.chat

An open-source Bible in chat format. Free forever, no ads, no tricks. Built to make Scripture more accessible and help spread the Word.

## Product principles

- **Minimal friction**: the user opens the site and reads. No login, no accounts, no sign-up walls, no popups.
- **No backend**: everything ships as a static frontend artifact (`dist/`), hostable for free anywhere.
- **No ads, no tracking, no dark patterns.**
- **Content first**: Scripture must be readable even without JavaScript and load fast on slow mobile connections.
- **Never alter the biblical text.** Splitting a verse into speaker segments must preserve the original text exactly (concatenated segments == source verse).
- UI language is Portuguese (pt-BR) for now; keep strings easy to localize later.

## Architecture

- **Framework: [Astro](https://astro.build)** (static site generation).
  - Bible JSON is **build input**. Astro's `getStaticPaths` generates **one HTML page per chapter** (plus book and chapter-list pages).
  - URL shape: `/{lang}/{version}/{book}/{chapter}/`, verses addressable as `#{verse}`.
  - Interactivity (last-read, quick search, share, selectors) is added as small client scripts on top of pre-rendered HTML. Reading must never depend on JS.
  - Every chapter page gets proper `<title>`, meta description and OG tags (SEO and WhatsApp previews).
- **Language**: JavaScript.
- The raw JSON may also be published as a public read-only API under `dist/api/`.

## Data

- Source text: `scripts/blivre/bliv-n4_vpl.txt` (Bíblia Livre), converted by `scripts/blivre/bliv_to_json.py`.
- Chapter files: `public/api/{lang}/{version}/{book}/{chapter}.json`.
  ```json
  { "book": "genesis", "chapter": 1,
    "verses": [{ "verse": 3, "segments": [{ "speaker": "narrator", "text": "E disse Deus:" }, { "speaker": "god", "text": "Haja luz;" }] }] }
  ```
- `public/api/{lang}/init.json`: book list (`book`, `name`, `chapters`, `verseCount`) and `characters` (`id`, `name`, `icon`). Every `speaker` id used in chapter files must exist in `characters`.
- Speaker annotation edits go through `scripts/blivre/split_segments.py` (patch files), see `scripts/blivre/plan.md`.
- Don't read all JSON files to understand the data; sample a few.
- Bíblia Livre requires attribution; keep the credits visible in the app.

## Git workflow

- **Never commit directly to `main`.** Always create a branch before making changes (e.g. `feat/...`, `fix/...`, `docs/...`, `chore/...`).
- Keep commits small and focused, with clear messages.
- Changes reach `main` only through a pull request.
- Don't push or open PRs unless asked.

## Commands

- `npm run dev`: local dev server
- `npm run build`: production build to `dist/`
- `npm run preview`: preview the production build
