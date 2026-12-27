---
name: generate-image
description: Create a speaker avatar or a chapter background from its brief in image-briefs/, keep its source in the image's folder there, and write every web format the site uses (WebP avatars, WebP wallpaper, link-preview JPEG). Use when asked to create, draw, generate, replace or update a speaker image/avatar or a chapter background/wallpaper, or to import an image made elsewhere.
argument-hint: <speaker id (e.g. adam) or book-chapter (e.g. genesis-2)> [path to a ready-made image]
---

# Generate a site image

Input: `$ARGUMENTS`: what to make (a speaker id like `adam`, or a chapter like `genesis-2`) and, optionally, a ready-made image file to use as the source (for example one made with an image model). If nothing was given, ask.

The images are made once, here, and committed. The build never touches them.

Each image has its own folder, never deployed: `image-briefs/speakers/{id}/` or `image-briefs/background/{book}-{chapter}/` (the book's folder name, e.g. `genesis-1`, `1corintios-1`). Everything about that image lives there, with fixed file names:

| File | What |
|---|---|
| `brief.md` | The brief (written by the `split-speakers` skill) |
| `image.svg` or `image.webp` | The source the site images are made from (one of the two) |
| `draw.py` | Only when a script writes `image.svg` |

Site images, in `public/img/`:
- Speaker: `speakers/{id}-128.webp`, `speakers/{id}-288.webp`. Square; the browser picks the size by screen density: 128 for the 40px chat avatar, 288 for the 88px avatar the first time they speak in a chapter.
- Background: `background/{book}-{chapter}.webp` (1080×1920), and `background/{book}-{chapter}-og.jpg` (1200×630). "og" is Open Graph: the picture WhatsApp and other apps show in a shared link's preview.

The source is kept so the site images can be re-made at any time:
- A **drawing** is kept as `image.svg`. When the SVG is written by a script (many repeated shapes, too long to edit by hand), the script is kept as `draw.py`: it writes `image.svg` beside itself and is seeded so it always draws the same picture. A short, hand-editable SVG needs no script.
- A **picture made elsewhere** (an image model, an artist) is kept as a quality-92 WebP cropped to the image's shape (about 50–150 KB), not as a large PNG.

There is one source per image: storing a new one replaces the other kind.

The site shows an image as soon as its WebP exists. There is no page code to change.

## Workflow

1. **Read the brief.** If it doesn't exist, stop and say so: briefs are written by the `split-speakers` skill. For a speaker, also check `data/bible/{lang}/characters.json` has the id.
2. **Check for an existing image.** If the image's folder already has an `image.svg` or `image.webp`, ask before replacing it.
3. **Get a source picture.**
   - If the user gave a file, use it. Look at it first and say if it breaks the brief's "Evitar" list or the composition rules below.
   - Otherwise draw one: write the SVG (or the script that writes it) in the session's scratch directory while working on it, following the brief and the [drawing notes](#drawing-notes). Render it to PNG and look at it. Change it and look again until it matches the brief.
4. **Make the site images** with the script. Given a source file, it stores it in the image's folder as `image.svg` or `image.webp` (see above), then writes every web format, cropped to fill the shape. Without a file it uses the stored source.
   ```
   node .claude/skills/generate-image/make_image.mjs speaker <id> [source.svg|png|jpg|webp]
   node .claude/skills/generate-image/make_image.mjs background <book>-<chapter> [source]
   ```
   If the SVG was written by a script, save the script as `draw.py` in the image's folder, writing `image.svg` next to itself (`Path(__file__).parent / "image.svg"`), run it with `python3 -I`, then run `make_image.mjs` without a source.
5. **Review the outputs.** Open the source and the smallest format the reader sees:
   - Speaker: does `{id}-128.webp` still read as this person (or symbol) inside a small circle?
   - Background: is the middle plain enough that chat bubbles over it stay easy to read? Does `-og.jpg` show the scene (horizon, main elements) and not just sky or ground?
6. **Report** the files written with their sizes. Leave them uncommitted.

To change a drawn image later, edit its `image.svg` (or its `draw.py`, then run it) and run `make_image.mjs` without a source. If the output sizes or formats ever change, update the constants in `make_image.mjs` and re-make every image from its source with `node .claude/skills/generate-image/make_image.mjs refresh`. Then commit the new files.

## Composition rules

Speaker (shown cropped to a circle, as small as 40px):
- One person: head and shoulders or a little more, the face near the centre and about half the image height, in any pose. Nothing important near the corners: the circle cuts them off.
- Strong, simple shapes and clear contrast between face, hair and background. Fine detail is a bonus, not what makes the person recognisable.
- **No speaker looks like another.** Draw each from a blank file, with its own pose, silhouette, face and setting. Never start from another speaker's SVG or script, and never write a shared portrait template.
- **A group is several real people**, each with a complete and different face, big enough to count at 40px. Never shadows, silhouettes or blurred heads behind one person.
- Simple, low-detail background in the colours the brief suggests.
- Follow the brief exactly for what must not be shown (God is never a human figure).

Background (portrait 9:16; on phones it fills the screen, on desktop it is shown whole behind the chat column):
- Use the brief's composition: horizon and main elements in the lower third, light in the upper third, a plain middle (sky, mist) where most bubbles sit.
- Muted colours and low contrast. It sits under a veil in the page colour, in both light and dark mode, and must never compete with the text.
- No text, people or symbols unless the brief asks for them.
- Frame the scene with elements at the side edges, not across the middle.

## Drawing notes

Lessons from drawing these as SVG (rendered with sharp/librsvg):
- Put `color-interpolation-filters="sRGB"` on every filter that makes colour from `feTurbulence`; without it the colours come out washed out and too light.
- To add light (glows, rays, halos), give each element its own `style="mix-blend-mode:screen"`. Blending a whole group lets an opaque child cover what is under it.
- Dark gold or amber over a dark sky turns brown. Make light layers fade to black and screen them, not to transparent.
- Texture (fur, hair, water) from `feTurbulence`: map the noise into a narrow, dark colour range and `feComposite operator="in"` with the shape. Screening noise over hair makes it look grey and old.
- Mist and water: `feTurbulence` with a low, stretched `baseFrequency` (e.g. `0.003 0.015`), a Gaussian blur, and a gradient mask to keep it in its band.
- Foliage: clusters of circles through a `feDisplacementMap`; palms: fronds as curves with short leaflet strokes. Blur the far layers more than the near ones, for depth.
- Give each blurred element a filter region wide enough (`x="-20%" width="140%"`), or the blur is cut off in a straight line.
- Generating many similar shapes is easier with a short Python script in the scratch directory that writes the SVG.
