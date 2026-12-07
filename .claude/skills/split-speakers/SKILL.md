---
name: split-speakers
description: Turn one Bible chapter JSON (data/bible/**/<book>/<chapter>.json) into a conversation by splitting each verse into speaker segments, registering new speakers with a researched appearance profile, writing the chapter's background image brief, and generating the avatar and background images from those briefs. Use when asked to split, annotate or tag speakers/dialogue in a chapter.
argument-hint: <path to chapter json, e.g. data/bible/pt-br/blivre/1corintios/1.json>
---

# Split speakers in one chapter

Input: `$ARGUMENTS` (one chapter file). If no path was given, ask for one.

**Once the split has started, never ask the user anything.** For every doubt, use your best judgement, apply your recommended option, and register it in the [review file](#review-file). The person reviews those items later.

Each run produces these outputs:

| Output | Path | When |
|---|---|---|
| Chapter with speaker segments | the input file | always |
| Speaker registry entry | `data/bible/{lang}/characters.json` | for each new speaker |
| Speaker appearance profile | `image-briefs/speakers/{id}/brief.md` | for each new speaker |
| Chapter background brief | `image-briefs/background/{book}-{chapter}/brief.md` | once per chapter |
| Speaker avatar | `image-briefs/speakers/{id}/image.svg` (or `.webp`), `public/img/speakers/{id}-*.webp` | for each speaker brief without an image |
| Chapter background | `image-briefs/background/{book}-{chapter}/image.svg` (or `.webp`), `public/img/background/{book}-{chapter}*` | if the chapter has no background image yet |
| Progress entry | `data/bible/{lang}/.progress` | at the end of every run |
| Items to review later | `data/bible/{lang}/.review` | for each rejected finding, uncertain attribution or outdated image |

The `.md` profiles and briefs live outside `public/` so they are never deployed. They are the input of the `generate-image` skill, which this skill runs at the end to make the images: the speaker's avatar and the chapter's background, in `public/img/`. The site picks up an image automatically once it exists; until then a speaker shows a coloured initial. The narrator has no avatar and needs no profile.

## Progress file

`data/bible/{lang}/.progress` has one line per chapter, in canonical order: `[ ] genesis 2` (pending) or `[x] genesis 1` (processed). The book is the folder name.

## Review file

`data/bible/{lang}/.review` lists what to look at again later: every decision you took by yourself without a rule settling it, and everything you are not 100% sure of (attributions, new or reused ids, rejected findings, images). When in doubt whether to register something, register it. One item per line, always written in the language of the Bible text (Portuguese for `pt-br`), starting with the place, using the usual book abbreviation:

```
Gn 24:30: as palavras de Rebeca ficaram numa bolha própria no meio da frase do narrador; alternativa: versículo inteiro como narrador.
Gn 20 e Gn 26: o mesmo id `abimelech` é usado para o rei de Gerar nos dois capítulos; talvez sejam reis diferentes.
```

Each line says what was decided and, when there is one, the alternative. Keep the lines in canonical order. When an item is resolved, delete its line. Don't add items for warnings that are plainly fine (a checker false positive, a convention applied as written).

## Workflow

0. **Check progress first.** Find the chapter's line in `data/bible/{lang}/.progress`. If it is `[x]`, **stop**: tell the user it was already processed and change nothing. Never process a chapter marked `[x]`.
1. **Read the context.**
   - The input chapter file.
   - `data/bible/{lang}/characters.json` (create it as `[]` if missing) and the existing profiles in `image-briefs/speakers/*/brief.md`. Reuse an existing id only under the rules in [Speaker ids](#speaker-ids); otherwise create a new one.
   - `data/bible/{lang}/books.json` for the book's display name.
   - When a verse continues speech from the previous chapter, read the end of the previous chapter file to know who is speaking.
2. **Decide the segments** for every verse, following the conventions below.
3. **Apply them with the script**, never by editing the JSON by hand. Write a patch to a scratch directory outside the repo and run:
   ```
   python3 .claude/skills/split-speakers/split_segments.py <patch.json> --dry-run
   python3 .claude/skills/split-speakers/split_segments.py <patch.json>
   ```
   Use `"force": true` only for the allowed presentational edits (see conventions), and check the printed diff.
4. **Review the result**, then fix and review again until it's clean:
   1. **Mechanical check.** Run the checker. It compares the chapter with the original `scripts/blivre/bliv-n4_vpl.txt` and checks the segments:
      ```
      python3 .claude/skills/split-speakers/check_chapter.py <chapter.json>
      ```
      Every `ERROR` must be fixed. Every `WARN` must be either fixed or confirmed as intended (e.g. an allowed presentational edit, or "chamou Deus à luz Dia", which is naming, not speech).
   2. **Independent semantic review.** Start the `speaker-reviewer` agent (Agent tool, `subagent_type: "speaker-reviewer"`) with only the chapter path. It reviews the split with a fresh context, without your reasoning, and returns a `CHECKED` line, `FINDINGS` and `QUESTIONS`. Don't tell it what you decided or why.
      - If `CHECKED` doesn't show all required steps (chapter, checker, source verses, rules), or the verdict is `INCOMPLETE`, the review doesn't count: run it again, once. If it fails again, go on without it, and add to the review file that the chapter had no independent review.
      - Skip it only when the chapter has no dialogue to judge: every segment has the same speaker (e.g. a letter all attributed to its author, or narration only) **and** the checker shows no "contains direct speech" warning.
   3. **Act on the findings.** Fix every `high` finding and every `medium` one you agree with, using a new patch through `split_segments.py` (never by hand). For a finding you reject, add it to the [review file](#review-file) with why, and mention it in the summary. `low` findings are optional.
   4. **Decide real doubts yourself.** For the reviewer's `QUESTIONS`, and anything else unclear (an odd source text, a case the conventions don't cover, a disputed attribution), don't ask the user: pick the option you recommend, apply it, and add it to the review file with the alternative. Don't change the conventions in this skill on your own; if the decision looks like a new rule, say so in the review item.
   5. **Re-check.** After any fix, run the checker again. Run the reviewer again only if the fixes changed more than a few verses.
5. **Register each new speaker** in `characters.json`: `{ "id": "paul", "name": "Paulo" }` (`name` in the chapter's language). Keep the array sorted by id.
6. **Write each new speaker profile** (see [Speaker profile](#speaker-profile)), after researching it.
7. **Write the background brief** for the chapter if `image-briefs/background/{book}-{chapter}/brief.md` doesn't exist yet (see [Background brief](#background-brief)).
8. **Generate the images** from the briefs, by running the `generate-image` skill (Skill tool) once per image and following its workflow:
   - the chapter background (`generate-image` with `{book}-{chapter}`), if `image-briefs/background/{book}-{chapter}/` has no `image.svg` or `image.webp` yet;
   - each speaker in the chapter (not `narrator`) whose `image-briefs/speakers/{id}/` has a brief but no `image.svg` or `image.webp` yet: always the new speakers, and any earlier one still missing its image.

   Never replace an existing image here: skip it, and mention in the summary and in the review file if its brief looks outdated (e.g. an id reused for a different person). Render and review each image as that skill says before moving on.
9. **Validate**: `npm run build` must pass (it fails on unknown speaker ids).
10. **Mark the chapter as done** in `data/bible/{lang}/.progress`, only after the build passes, changing only its line from `[ ]` to `[x]`:
   ```
   sed -i '' 's/^\[ \] {book} {chapter}$/[x] {book} {chapter}/' data/bible/{lang}/.progress
   ```
   (`sed -i` without `''` on Linux.) Then show the user a short summary: verses changed, new speakers, files created (briefs and images, with sizes), reviewer findings (fixed and rejected, with why), and any uncertain attributions. Everything in the summary that someone should check later must also be in the review file.

## Patch format

```json
{
  "operations": [
    {
      "file": "data/bible/pt-br/blivre/genesis/1.json",
      "book": "genesis",
      "chapter": 1,
      "verse": 3,
      "segments": [
        { "speaker": "narrator", "text": "E disse Deus:" },
        { "speaker": "god", "text": "Haja luz;" },
        { "speaker": "narrator", "text": "e houve luz." }
      ]
    },
    {
      "file": "data/bible/pt-br/blivre/genesis/2.json",
      "verse": 23,
      "action": "setSpeaker",
      "speaker": "adam"
    }
  ]
}
```

- `split` (default when `segments` is present) replaces a verse's segments. The script refuses the write if the joined text changes (quote marks and whitespace are ignored), unless the operation has `"force": true`.
- `setSpeaker` relabels one segment (`segmentIndex`, or none if the verse has a single segment) without touching text.
- `book`/`chapter` are optional sanity checks. One patch can hold every operation of the chapter.

## Segment conventions

- Keep the narrator's lead-in (`"E disse Deus:"`, `"Respondeu Jesus:"`) as its own `narrator` segment, colon included, followed by the speaker's segment.
- If speech continues into the next verse without a new lead-in, start that verse directly with the speaker segment. Split off narration that resumes (`"e foi assim."`) as a trailing `narrator` segment.
- Nested quotes (a speaker quoting Scripture or someone else) stay inside the outer speaker's segment.
- Narrator comments that follow a speech without a new lead-in (Gn 2:24 "Portanto, deixará o homem...") stay `narrator`, unless the text itself marks them as speech, even if another passage quotes them as someone's words.
- Verses that mention speech without quoting words (`"Caim falou a seu irmão Abel"`) stay narrator-only.
- Impersonal reports with no named speaker (Gn 38:13 "foi dado aviso a Tamar, dizendo: ...", Gn 41:43 "proclamaram diante dele: ...") stay narrator.
- Proverbs and popular sayings with no speaker (Gn 10:9 `"pelo qual se diz: Assim como Ninrode..."`) stay narrator.
- **Letters** (Romanos to Judas): the letter is the author speaking. Attribute the author's text to the author (`paul`, `peter`, `james`, `john`, `jude`). Co-senders named in the greeting (Sóstenes, Timóteo) don't get their own segments.
- **"O anjo do SENHOR"** is `angel`, following each lead-in literally, even when the passage later calls him the LORD (Gn 16:13).
- **Groups of heavenly visitors** (the three men of Gn 18:9, the two angels of Gn 19, as a pair or one alone) are `angels`, separate from `angel`.
- **Several people speaking together** ("Labão e Betuel responderam", "Abimeleque e Ficol... dizendo") get a group id (`rebekah_family`, `abimelech_party`), even when one of them is named first. The leader's own id is only for words he says alone.
- **One unnamed member of a group** ("um dos oficiais", Jo 18:22) gets a singular id (`officer`), not the group's. A mixed group (Jo 18:25 "os servos, e os oficiais"; Jo 19:6 "os chefes dos sacerdotes e os trabalhadores") gets a combined id (`servants_officers`, `chief_priests_officers`).
- **Translator notes** ("(que se traduz Pedro)", "(que quer dizer Mestre)") that come right after the speech are a separate `narrator` segment; a note in the middle of the speech (Jo 1:38 "Rabi, (que traduzido, quer dizer, Mestre) onde moras?") stays inside it.
- Text-critical markers of the source (`«` `»` around Jo 7:53–8:11 and Jo 5:3-4) are kept as they are.
- Inner speech ("disse em seu coração") is the speaker's segment, like spoken words.
- **Prophetic oracles**: text introduced by "Assim diz o SENHOR" is `god`; the prophet's own words are the prophet.
- **Allowed presentational edits** (with `"force": true`), per CLAUDE.md: remove quote marks that wrap a whole speech segment, and remove redundant attribution asides like `"(disse ela)"` when the speaker is already shown. Never change, add or remove words that carry meaning.
- If an attribution is uncertain, apply the most likely one (or keep it `narrator` when the text gives no basis for any speaker) and add it to the review file with the alternative. Other judgement calls the conventions don't settle (a new or reused id, speech without a lead-in) go there too.

## Speaker ids

- English, lowercase, one word when possible (`_` if needed): `god`, `jesus`, `paul`, `moses`, `pharaoh`.
- `narrator` is built in. Don't add it to `characters.json`.
- Unnamed speakers get a descriptive id: `serpent`, `angel`, `servant`.
- A person speaking before being named in the text still gets their eventual name (`eve`, not `woman`).
- Groups speaking together share one id within that scene: `people`, `disciples`, `pharisees`.
- **Prefer a new id over reusing one.** Each id has its own avatar, and more distinct avatars make the chat richer. Reuse an existing id (person or group) only when it is exactly the same speaker and its avatar represents it equally well: the same person (Abraham in Gn 12 and Gn 22), or the same group in the same role (the disciples of Jesus). Otherwise create a new, more specific id, even if a similar one exists: a different servant (`abraham_servant`, not `servant`), a different king with the same title (`pharaoh_joseph`, not `pharaoh`), a crowd in another place or time (`people_nazareth`, not `people`), a group with a different makeup (`chief_priests_elders`, not `chief_priests`).
- **In doubt, create a new id**, and add the choice to the review file (e.g. "novo id `x` em vez de reutilizar `y`; alternativa: reutilizar `y`").

## Speaker profile

File: `image-briefs/speakers/{id}/brief.md` (one folder per speaker, where the `generate-image` skill keeps the image's source too). It is the brief for a portrait avatar (head and shoulders, a small round image), so it describes only what is visible.

### Research before writing

Scripture rarely describes appearance, so build the profile from evidence, in this order:

1. **The Bible itself.** Search the whole text for the person, using their Portuguese name and variants: `grep -rl "Paulo" data/bible/pt-br/blivre`. Look for age, origin, tribe, occupation, status, physical details and objects associated with them (David "era ruivo, de bela aparência", Esau "ruivo, e todo ele peludo", Zacchaeus "era pequeno de altura", John the Baptist wore "roupa de pelos de camelo e um cinto de couro").
2. **Historical and archaeological context**, with WebSearch/WebFetch when available: the people group, region and period (e.g. "1st-century Jewish men's clothing Judea", "Egyptian New Kingdom pharaoh regalia"), typical complexion and features of that population, and the objects of their role.
3. **Tradition.** Early descriptions and long-standing iconography (e.g. the 2nd-century *Acts of Paul and Thecla* describes Paul as short and bald, with a large nose and joined eyebrows). Use it to fill gaps, and say that it's tradition.
4. **Model knowledge** for anything left, kept consistent with the above.

Prefer historically plausible over Western-art conventions: most people in the Bible were Middle Eastern or North African, with olive to brown skin and dark hair and eyes, unless a source says otherwise. If no web tools are available, use what you know and say so in the sources.

### Writing rules (profiles and background briefs)

- **Write in Portuguese (pt-BR)**, including field labels. Keep proper names and source titles as they are.
- **Concise and direct.** One line per field, short phrases instead of sentences. Add as many details as the evidence supports, but each detail appears once: no repeating it across fields or in the basis section, no filler, no explanations the image model doesn't need.
- **Base** lists only the references behind the less obvious choices, one short line each.

### Template

```markdown
# Paulo (paul)

Época e origem: [período, região, povo]
Papel: [ofício ou posição, no que afeta a aparência]
Idade no retrato: [idade aproximada]
Pele: [descrição]
Cabelo: [descrição]
Olhos: [descrição]
Rosto: [traços marcantes]
Corpo: [descrição]
Barba: [descrição, ou "nenhuma"]
Roupas e acessórios: [roupas e objetos historicamente adequados]
Expressão: [expressão calma e característica]

## Base
- Escritura: [referência: o que diz, ex. "1Sm 16:12: ruivo, de bela aparência"]
- História: [o que vem do contexto histórico]
- Tradição: [o que vem da tradição, se houver]

## Fontes
- [título](url)
```

Special cases:
- **`god`**: never a human face. Describe a symbolic avatar instead (radiant light, fire, a cloud), and say so in the profile.
- **`jesus`**: a 1st-century Galilean Jewish man, based on historical context rather than European art.
- **Groups and unnamed speakers** (`people`, `angel`, `serpent`): describe one representative figure or symbol, grounded in the text.

## Background brief

File: `image-briefs/background/{book}-{chapter}/brief.md`, using the book's folder name (`genesis-1/`, `1corintios-1/`). One per chapter. It is the brief for the image behind the chat bubbles of that chapter.

Base it on the chapter's main setting or theme, researched like the profiles (places, landscape, architecture and objects of the period). Requirements for the image:
- A place, landscape or symbolic scene, **without people in the foreground** and without God depicted as a person.
- **No text, letters or numbers.**
- Calm, muted and low in contrast, with little detail in the middle, so that chat bubbles stay readable on top of it.
- Portrait orientation that still works when cropped, for mobile screens.

Follow the same writing rules as the profiles (Portuguese, concise, no repetition).

```markdown
# 1 Coríntios 1

Resumo: [uma frase]
Cena: [o que a imagem mostra]
Local e época: [lugar, período, arquitetura, paisagem]
Elementos: [3 a 5 elementos visuais ligados ao capítulo]
Luz e clima: [hora do dia, atmosfera]
Cores: [poucas cores suaves]
Composição: [onde fica o detalhe, deixando o meio calmo]
Evitar: [o que não pode aparecer]

## Base
- [versículo: elemento que inspirou]

## Fontes
- [título](url)
```
