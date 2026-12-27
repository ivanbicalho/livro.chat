---
name: redraw-speakers
description: Redraw the avatars of the next N pending speakers in .progress, one at a time, so that no speaker looks like another and groups show real people instead of shadows. For each speaker, design a distinct portrait from its brief, draw a new image.svg, check it against every speaker already redrawn, then update public/img/speakers. Use only when the user types /redraw-speakers N.
argument-hint: <number of speakers, e.g. 5>
disable-model-invocation: true
---

# Redraw the next N speakers

Input: `$ARGUMENTS`, one positive integer `N`: how many speakers to redraw in this session. If it is missing or not a positive integer, tell the user the usage (`/redraw-speakers 5`) and stop.

The goal: **shown side by side at 40px, any two speakers are told apart at a glance, by shape and not only by colour**, and an image of several people shows several people.

Running this skill is the user's permission to replace the existing images of those N speakers, and to correct their `brief.md` as described below. It is not permission to commit, push or open a pull request.

Once the first speaker has started, don't ask the user anything: decide, and list the doubtful choices in the final report.

## Preflight (once)

1. Check the branch and the working tree:
   - Clean, on `main` or on a branch whose pull request is merged: update `main` and create `feat/redraw-speakers-{first id}` from it.
   - On a `feat/redraw-speakers-*` branch without a merged pull request: continue there, with or without uncommitted changes, as long as those are only in `.progress`, `image-briefs/speakers/` and `public/img/speakers/`. They are earlier speakers waiting for the user's review.
   - Anything else: stop and tell the user, as CLAUDE.md says. Never discard or stash work.
2. List the speakers of this session. The order is their first appearance in the Bible:
   ```
   node .claude/skills/redraw-speakers/speakers.mjs next N
   ```
   If none is pending, say so and stop.
3. Read the composition rules and drawing notes of the `generate-image` skill (`.claude/skills/generate-image/SKILL.md`). They apply here too.

## Loop: one speaker at a time

Finish a speaker completely, including step 7, before starting the next one. Never draw several at once, and never write a generator that draws more than one speaker: that is how the old avatars ended up with one face.

### 1. Read

- `image-briefs/speakers/{id}/brief.md`.
- The current `public/img/speakers/{id}-288.webp`, only to know what is being replaced. **Don't open or reuse the old `image.svg` or `draw.py`.**
- If the brief is thin or generic, a few verses where the speaker appears (`grep -rl '"speaker": "{id}"' data/bible/*/blivre`): what they are doing is often the best idea for the image.

### 2. Design, before drawing

Decide who is in the picture:

| Speaker | People drawn |
|---|---|
| One person | 1 |
| Two or three named people (`moses_aaron`, `peter_john`) | Exactly those people |
| A group | 3 to 5 people, 2 when the text says two |
| A symbol, voice or animal (`god`, `serpent`) | 0 |

Then choose a look that no redrawn speaker has. Search the ones that could collide, by role, garment, object or pose:
```
node .claude/skills/redraw-speakers/speakers.mjs cast "rei|coroa"
```

Vary **several** of these at once. The first three change the silhouette, so they count most; a new colour or beard on the same bust is not a new image:

- **Pose and framing**: front, three-quarter or profile, to either side; head bowed, raised or tilted; tight on the face or down to the waist; seated, leaning, seen from slightly above or below; hands visible and doing something.
- **Silhouette**: headwear, hair volume, veil, hood, build, width of the shoulders, raised arm, staff, load carried.
- **Head and face**: long, round, square, gaunt, heavy; jaw, cheekbones, nose, brows, eye shape and spacing, ears, age, scars, wrinkles, asymmetry.
- **Hair and beard**: length, texture (coiled, wavy, straight), parting, baldness, braids, stubble, a moustache alone, uneven or trimmed shapes.
- **Clothing**: cut, layers, pattern, collar, fastening, ornament.
- **Object or action** from this person's own story.
- **Setting**: a simple, recognisable place or light (doorway, tent, sea, night fire, palace wall), not a blurred gradient behind everyone.
- **Palette**: dominant colour and light direction.

The brief decides what is evidence and what is free:
- Never contradict it, above all anything under "Escritura": age, sex, origin, complexion, office, named objects. Its limits on what may not be shown also hold (God is never a human figure).
- What it leaves open or generic ("barba preta, cheia", "corpo médio") is yours to make specific. Keep it historically plausible and dignified. No caricature: difference comes from real human variety, not from exaggerating ethnic features or making a villain ugly.
- **The same person under another id** (`jesus` and `jesus_glorified`, or Moses inside `moses_elders`) keeps the same recognisable face, age aside, drawn again in another pose and composition. Look at the images of that person already redrawn first.

### 3. Update the brief

Edit only what the new design needs, in Portuguese and in the brief's concise style:
- Add these two lines at the end of the fields, just before `## Base`:
  ```
  Pessoas: 3
  Desenho: três quartos à esquerda, cabeça baixa | capuz largo e cajado curvo | porta de tenda ao anoitecer | marca: nariz quebrado, barba bifurcada
  ```
  `Pessoas` is the number of people drawn (0 for a symbol or an animal). `Desenho` is pose | silhouette | setting | what makes this one unique. It is what `cast` searches, so be specific.
- For a group, rewrite `Figura:` (add it if missing) to say who each person is, with their age and one distinguishing trait each. Remove every "vulto".
- Make generic fields as specific as the drawing. Leave the evidence in `## Base` and `## Fontes` alone.

### 4. Draw

Work in the scratchpad (`{id}.svg`), 512×512. Write the SVG **from a blank file**, for this speaker only:

- Don't copy outlines, faces, eyes, shoulders or folds from another speaker, not even as a starting point. Techniques (filters, gradients, how to shade) may be reused; shapes may not.
- Build it as a picture, not as a symbol: head turned in space, neck and shoulders that follow the pose, one clear light source with a shadow side, planes on the face, hair with mass, cloth with folds.
- A script is allowed only for texture with many repeated strokes (curls, chain mail, rain). It draws this speaker only, and is kept as `draw.py` as `generate-image` describes.

For a group, **every person is really there**:
- Each has a full face with eyes, nose, mouth, skin tone, hair and clothes in normal colours, as finished as the one in front. No silhouettes, grey blobs, faceless heads or ghosted, transparent or heavily blurred figures.
- Each has a different age, face shape, hair or headwear, and turns a different way. Draw each separately: no `<use>`, no copy with another colour or mirrored.
- Arrange them so that all the faces fit inside the circle and are big enough to count at 40px. They overlap at different heights and interact (looking at each other, leaning in, one speaking). One may lead, but the others are at least two thirds of that head's size.
- Not always the same arrangement (one in front, two behind): vary it between groups.

### 5. Look, compare and correct

```
node .claude/skills/redraw-speakers/speakers.mjs check {id} {scratchpad}/{id}-sheet.png {scratchpad}/{id}.svg
```

It compares the drawing with every redrawn speaker and writes a sheet: the drawing at 512, 128 and 40px, and below it its closest neighbours at 128 and 40px, with their likeness. **Always open the sheet with Read**, even with no errors, and answer:

1. Is it well drawn? No misplaced eyes, broken necks, floating beards, gaps or stray shapes.
2. Does it match the brief?
3. In the 40px circle, does it still read as this person?
4. Could anyone mistake it for one of the neighbours? The number only measures shape, so also judge face, headwear and palette by eye.
5. For a group: can you count the people at 40px, and would each pass as a portrait of a different person?

Any "no", or a yes to 4, means redraw and check again. Every `ERROR` must be fixed, by changing the design rather than nudging points until the number drops. Every `WARN` needs a look at that pair. Expect two or three rounds per speaker; a first draft is rarely good enough.

If the same speaker still fails after 5 rounds, go back to step 2 with a different pose and composition. If it fails again, leave it `[ ]` with its old image and brief, report it, and go on; it counts towards N.

### 6. Store the source and update the site images

Only when the SVG is ready:

1. If the folder has an old `draw.py`, delete it (git keeps it). If the new drawing has its own script, save that one in its place and run it.
2. Store the SVG as `image.svg` and write `{id}-128.webp` and `{id}-288.webp`:
   ```
   node .claude/skills/generate-image/make_image.mjs speaker {id} {scratchpad}/{id}.svg
   ```
   (Without the last argument when `draw.py` wrote `image.svg`.)
3. Open `public/img/speakers/{id}-288.webp` once, to confirm it is the new drawing.

### 7. Mark as done

```
node .claude/skills/redraw-speakers/speakers.mjs done {id} {scratchpad}/{id}-sheet.png
```

It repeats the check on the stored files and changes the line `[ ] speaker {id}` to `[x]` in `.progress`. Never edit that line by hand: if the command refuses, fix what it reports.

## Finish

After the N-th speaker, stop, even if more are pending.

1. `npm run build` must pass.
2. `git status --porcelain` shows changes only in `.progress`, `image-briefs/speakers/` and `public/img/speakers/`.
3. Make one sheet of this session's avatars, open it, and redo any that look alike together:
   ```
   node .claude/skills/redraw-speakers/speakers.mjs sheet {scratchpad}/session.png {id} {id} ...
   ```
4. Leave everything uncommitted and report: the speakers done, each with its distinguishing idea in a few words; the ones left pending and why; doubtful choices; the full path of the session sheet; and how many speakers are still pending.
