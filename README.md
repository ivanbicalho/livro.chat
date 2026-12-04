# livro.chat

**An open-source Bible in chat format. Free forever, no ads, no tricks.**
Built to make Scripture more accessible and help spread the Word.

livro.chat presents the Bible as a conversation: the narration flows like messages in a chat, and when someone speaks (God, Moses, Jesus, Peter…) their words appear as their own message bubble. The goal is to make reading the Bible feel familiar and approachable, especially for people who spend their day in messaging apps.

## Goals

- **Zero friction.** Open the site and read. No login, no account, no app to install, no popups.
- **Free forever.** No ads, no tracking, no paywalls, no dark patterns.
- **Fast everywhere.** Every chapter is a static page that loads quickly even on slow mobile connections, and is readable without JavaScript.
- **Easy to share.** Every chapter and verse has its own link (e.g. `/pt-br/blivre/joao/3/#16`), with proper previews on WhatsApp, social networks and search engines.
- **Faithful to Scripture.** Adapting the text to a chat format only allows minimal presentational changes (like removing quote marks around speech). The meaning and wording are never changed.

## How it works

There is no backend. The whole Bible lives as JSON files in this repository, and at build time [Astro](https://astro.build) turns them into one static HTML page per chapter (about 1,250 pages in a few seconds). The result in `dist/` can be hosted for free on any static host.

```
data/bible/pt-br/books.json                    → book order, names and testament
data/bible/pt-br/blivre/joao/3.json            → one file per chapter
        │
        ▼  npm run build (Astro)
dist/pt-br/blivre/joao/3/index.html            → ready-to-read page
```

Each chapter file lists its verses, and each verse is split into segments with a speaker:

```json
{
  "book": "genesis",
  "chapter": 1,
  "verses": [
    {
      "verse": 3,
      "segments": [
        { "speaker": "narrator", "text": "E disse Deus:" },
        { "speaker": "god", "text": "Haja luz;" },
        { "speaker": "narrator", "text": "e houve luz." }
      ]
    }
  ]
}
```

Today most of the text is still attributed to the narrator. Splitting the dialogue into speakers, book by book, is the main ongoing work (see [Contributing](#contributing)).

## Tech stack

- [Astro](https://astro.build): static site generation, no client framework
- Plain JavaScript and CSS
- Python scripts for data conversion and speaker annotation

## Project structure

```
data/bible/          Bible text (build input, never served directly)
src/pages/           Astro routes: /{lang}/{version}/{book}/{chapter}/
src/layouts/         Shared page layout (header, meta tags, footer)
src/lib/             Build-time data access and UI strings
src/styles/          Global CSS
public/              Static assets (images, favicon)
image-briefs/        One folder per avatar and chapter background: its brief and source (not deployed)
scripts/blivre/      Original Bíblia Livre source file and its JSON converter
.claude/skills/      Procedures used with Claude Code (e.g. speaker splitting)
```

## Getting started

Requirements: Node.js 22.23 or newer.

```bash
npm install
npm run dev       # local dev server
npm run build     # production build to dist/
npm run preview   # preview the production build
```

## Deployment

The site is served by [Cloudflare](https://developers.cloudflare.com/workers/static-assets/) as static assets (config in `wrangler.jsonc`). Every merge to `main` builds the site, deploys it to https://livro.chat and creates a GitHub release named `vYYYY.MM.DD.N` with the merged changes. Pull requests run a build check.

## Bible text

The Portuguese text is the **[Bíblia Livre (BLIVRE)](https://ebible.org/porbr2018/copyright.htm)**, a free translation by Diego Santos, Mario Sérgio and Marco Teles, released under the Creative Commons Attribution license. Many thanks to its translators for making Scripture freely available.

The original file is kept in `scripts/blivre/bliv-n4_vpl.txt`, and `scripts/blivre/bliv_to_json.py` converts it into the JSON files in `data/bible/`.

## Contributing

Everyone is welcome to help, whatever your background. Some ways to contribute:

- **Split speakers.** Mark who is speaking in each verse, book by book. This is what turns the text into a real conversation, and it's the biggest task in the project.
- **Review.** Read chapters and report wrong speakers, typos or anything that reads oddly in the chat format.
- **Design and accessibility.** Improve readability, mobile experience, dark mode and support for screen readers.
- **Features.** Ideas on the roadmap include remembering the last chapter read, a quick search like "jo 3 16", verse sharing and offline reading.
- **New languages and versions.** Bring other freely licensed translations to the project.

To get started, [open an issue](https://github.com/ivanbicalho/livro.chat/issues) to discuss an idea or report a problem, or send a pull request. Small, focused pull requests are easiest to review.

If this project blesses you, share it with someone. That's the best way to help spread the Word.
