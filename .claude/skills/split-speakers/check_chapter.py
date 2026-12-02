#!/usr/bin/env python3
"""Check a speaker-split chapter JSON for errors and suspicious spots.

Usage:
    python3 .claude/skills/split-speakers/check_chapter.py data/bible/pt-br/blivre/genesis/1.json

Compares the chapter against the original Bíblia Livre source
(scripts/blivre/bliv-n4_vpl.txt) and checks the segments themselves.

ERROR lines must be fixed. WARN lines must be reviewed: each is either fixed
or confirmed as intended (e.g. an allowed presentational edit).
Exit code is 1 when there is at least one ERROR.
"""

import difflib
import importlib.util
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CONVERTER = REPO / "scripts" / "blivre" / "bliv_to_json.py"

QUOTES = re.compile(r"[“”«»‘’\"']")
SPACES = re.compile(r"\s+")
# Narration that usually introduces direct speech.
SPEECH_VERB = re.compile(
    r"\b(disse|disseram|dizendo|diz|respondeu|responderam|falou|clamou|perguntou|ordenou|chamou)\b[^:]{0,60}:\s*\S",
    re.IGNORECASE,
)
LEAD_IN_START = re.compile(r"^(E\s+)?(disse|respondeu|falou|clamou)\b", re.IGNORECASE)


def normalize(text):
    return SPACES.sub(" ", QUOTES.sub("", text)).strip()


def load_source(book, chapter):
    spec = importlib.util.spec_from_file_location("bliv_to_json", CONVERTER)
    converter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(converter)
    code = next((c for c, (slug, _) in converter.BOOKS.items() if slug == book), None)
    if code is None:
        return None
    return converter.parse_raw(converter.RAW_FILE).get(code, {}).get(chapter)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = Path(sys.argv[1]).resolve()
    lang, version = path.parts[-4], path.parts[-3]
    data = json.loads(path.read_text(encoding="utf-8"))

    characters_file = REPO / "data" / "bible" / lang / "characters.json"
    known = {"narrator"}
    if characters_file.exists():
        known |= {c["id"] for c in json.loads(characters_file.read_text(encoding="utf-8"))}

    errors, warnings = [], []
    err = lambda v, m: errors.append(f"ERROR v{v}: {m}")
    warn = lambda v, m: warnings.append(f"WARN  v{v}: {m}")

    source = load_source(data["book"], data["chapter"]) if version == "blivre" else None
    numbers = [v["verse"] for v in data["verses"]]
    if numbers != sorted(set(numbers)):
        err("-", f"verses out of order or duplicated: {numbers}")
    if source is not None and set(numbers) != set(source):
        err("-", f"verses differ from source: missing {sorted(set(source) - set(numbers))}, extra {sorted(set(numbers) - set(source))}")

    for verse in data["verses"]:
        n, segments = verse["verse"], verse["segments"]
        if not segments:
            err(n, "no segments")
            continue
        for i, seg in enumerate(segments):
            text, speaker = seg.get("text", ""), seg.get("speaker", "")
            if speaker not in known:
                err(n, f"segment {i}: unknown speaker '{speaker}'")
            if not text.strip():
                err(n, f"segment {i}: empty text")
            elif text != text.strip() or "  " in text:
                warn(n, f"segment {i}: extra whitespace: {text!r}")
            if sum(text.count(q) for q in "“”\"") % 2:
                warn(n, f"segment {i} ({speaker}): unbalanced quote marks: {text}")
            if speaker == "narrator" and SPEECH_VERB.search(text) and not text.rstrip().endswith(":"):
                warn(n, f"segment {i}: narrator text looks like it contains direct speech: {text}")
            if speaker != "narrator" and LEAD_IN_START.match(text):
                warn(n, f"segment {i} ({speaker}): starts with a narration lead-in: {text}")
            if i and segments[i - 1]["speaker"] == speaker:
                warn(n, f"segments {i - 1} and {i}: same speaker '{speaker}' twice in a row (merge?)")
            if speaker == "narrator" and text.rstrip().endswith(":") and i == len(segments) - 1:
                warn(n, f"segment {i}: lead-in ends the verse; check that the speech starts in the next verse")

        if source is not None and n in source:
            joined = normalize(" ".join(s["text"] for s in segments))
            original = normalize(source[n])
            if joined != original:
                diff = " ".join(
                    d for d in difflib.ndiff(original.split(), joined.split()) if d[0] in "+-"
                )
                warn(n, f"text differs from source (allowed only for presentational edits): {diff}")

    for line in errors + warnings:
        print(line)
    status = "FAILED" if errors else "OK"
    print(f"{status}: {len(data['verses'])} verses, {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
