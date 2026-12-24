#!/usr/bin/env python3
"""The one check: every edition, description and recap record is complete, and catalogue.json matches
the editions.

    python3 tools/check.py           check
    python3 tools/check.py --write   regenerate catalogue.json and sources/open-cinema/, then check

Standard library only.
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources  # noqa: E402

REPO = "stanvx/offscreen-open-cinema"
SCHEMA_VERSION = 1
# Licences that allow commercial use and adaptations. An audio-only copy is an adaptation, so
# NoDerivatives works cannot be here; Offscreen ships nothing NonCommercial.
LICENCES = {
    "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "CC-BY-2.5": "https://creativecommons.org/licenses/by/2.5/",
    "CC-BY-3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC-BY-SA-3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC-BY-SA-4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
}
ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*-e[1-9][0-9]*$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
AUDIO_NAME = re.compile(r"^[a-z0-9][a-z0-9.-]*\.(m4a|mp3|flac)$")

FIELDS = {
    "schemaVersion": int,
    "id": str,
    "title": str,
    "releaseYear": int,
    "language": str,
    "licence": str,
    "licenceEvidence": list,
    "attribution": str,
    "excluded": str,
    "source": dict,
    "changes": str,
    "audio": dict,
}
OPTIONAL = {"releaseYear", "excluded", "audio"}
SOURCE = {"url": str, "revision": str, "file": str}
SOURCE_OPTIONAL = {"revision", "file"}
DESCRIPTION_ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DESCRIPTION = {
    "schemaVersion": int,
    "id": str,
    "title": str,
    "language": str,
    "licence": str,
    "attribution": str,
    "coverage": str,
    "method": str,
    "film": dict,
    "timedTo": str,
    "cues": list,
}
FILM = {"licence": str, "licenceEvidence": list, "attribution": str}
RECAP = {**{key: kind for key, kind in DESCRIPTION.items() if key not in ("coverage", "cues")}, "parts": list}
RECAP_PART = {"fromMs", "toldByMs", "text"}
RECAP_SENTENCES = range(2, 9)
COVERAGE = {"sample", "full"}
TIERS = {"light", "standard"}
CUE_REQUIRED = {"id", "startMs", "tier", "text"}
VTT_TIMING = re.compile(r"^(\d{2,}):([0-5]\d):([0-5]\d)\.(\d{3}) --> (\d{2,}):([0-5]\d):([0-5]\d)\.(\d{3})$")
# Able Player refuses a whole file when any block in it is longer than this.
VTT_BLOCK_MAX = 1000
AUDIO = {
    "file": str,
    "bytes": int,
    "sha256": str,
    "durationMs": int,
    "codec": str,
    "channels": int,
    "madeWith": str,
}


def shape(value, fields, optional, where):
    """Errors for a record whose keys or value types differ from `fields`."""
    if not isinstance(value, dict):
        return [f"{where}: must be an object"]
    errors = [f"{where}: unknown field '{key}'" for key in value if key not in fields]
    for key, kind in fields.items():
        if key not in value:
            if key not in optional:
                errors.append(f"{where}: missing '{key}'")
        elif not isinstance(value[key], kind) or isinstance(value[key], bool):
            errors.append(f"{where}: '{key}' must be {kind.__name__}")
        elif value[key] in ("", 0, [], {}):
            errors.append(f"{where}: '{key}' is empty")
    return errors


def https(url):
    return isinstance(url, str) and url.startswith("https://")


def audio_url(edition):
    """A release is tagged with the edition id, so a published file's address never changes."""
    return f"https://github.com/{REPO}/releases/download/{edition['id']}/{edition['audio']['file']}"


def check_edition(folder, edition):
    where = f"editions/{folder}"
    errors = shape(edition, FIELDS, OPTIONAL, where)
    if errors:
        return errors
    if edition["schemaVersion"] != SCHEMA_VERSION:
        errors.append(f"{where}: schemaVersion must be {SCHEMA_VERSION}")
    if edition["id"] != folder or not ID.match(folder):
        errors.append(f"{where}: id must equal the folder name and end in -e<number>")
    if edition["licence"] not in LICENCES:
        errors.append(
            f"{where}: licence '{edition['licence']}' is not one of {sorted(LICENCES)}. "
            "A NonCommercial or NoDerivatives work cannot be published here."
        )
    if not all(https(url) for url in edition["licenceEvidence"]):
        errors.append(f"{where}: every licenceEvidence entry must be an https URL")
    errors += shape(edition["source"], SOURCE, SOURCE_OPTIONAL, f"{where}: source")
    if not https(edition["source"].get("url")):
        errors.append(f"{where}: source.url must be an https URL")
    if "audio" in edition:
        audio = edition["audio"]
        audio_errors = shape(audio, AUDIO, set(), f"{where}: audio")
        if not audio_errors:
            if not AUDIO_NAME.match(audio["file"]):
                audio_errors.append(f"{where}: audio.file must be a lower-case .m4a, .mp3 or .flac name")
            if not SHA256.match(audio["sha256"]):
                audio_errors.append(f"{where}: audio.sha256 must be 64 lower-case hex digits")
        errors += audio_errors
    return errors


def check_cues(cues, where):
    """Errors for cues that are not in time order, or that a player could not place or speak."""
    errors, seen, last = [], set(), -1
    for number, cue in enumerate(cues, 1):
        at = f"{where}: cue {number}"
        if not isinstance(cue, dict) or not CUE_REQUIRED <= set(cue) == CUE_REQUIRED:
            errors.append(f"{at}: needs id, startMs, tier and text, and nothing else")
            continue
        if not isinstance(cue["id"], str) or not DESCRIPTION_ID.match(cue["id"]) or cue["id"] in seen:
            errors.append(f"{at}: id must be lower case with hyphens, and used once")
        seen.add(cue["id"])
        start = cue["startMs"]
        if not isinstance(start, int) or isinstance(start, bool) or start <= last:
            errors.append(f"{at}: startMs must be a whole number of milliseconds, later than the cue before")
        else:
            last = start
        if cue["tier"] not in TIERS:
            errors.append(f"{at}: tier must be one of {sorted(TIERS)}")
        if not isinstance(cue["text"], str) or not cue["text"].strip():
            errors.append(f"{at}: text is empty")
    return errors


def check_parts(parts, where):
    """Errors for recap parts out of order, or that tell a listener something still to come."""
    errors, last = [], 0
    for number, part in enumerate(parts, 1):
        at = f"{where}: part {number}"
        if not isinstance(part, dict) or set(part) != RECAP_PART:
            errors.append(f"{at}: needs fromMs, toldByMs and text, and nothing else")
            continue
        start, told = part["fromMs"], part["toldByMs"]
        if any(not isinstance(ms, int) or isinstance(ms, bool) or ms < 0 for ms in (start, told)):
            errors.append(f"{at}: fromMs and toldByMs must be whole numbers of milliseconds")
            continue
        if told > start:
            errors.append(f"{at}: tells something from {told} ms to a listener who is at {start} ms")
        if start <= last:
            errors.append(f"{at}: fromMs must be later than the part before")
        last = start
        text = part["text"]
        if not isinstance(text, str) or len(re.findall(r"[.?!](?=\s|$)", text)) not in RECAP_SENTENCES:
            errors.append(f"{at}: text must be {RECAP_SENTENCES[0]} to {RECAP_SENTENCES[-1]} sentences")
    return errors


def check_recap(folder, recap):
    where = f"recaps/{folder}"
    errors = shape(recap, RECAP, set(), where)
    return errors or check_words(folder, recap, where, "recap") + check_parts(recap["parts"], where)


def check_description(folder, description):
    where = f"descriptions/{folder}"
    errors = shape(description, DESCRIPTION, set(), where)
    if errors:
        return errors
    errors = check_words(folder, description, where, "description")
    if description["coverage"] not in COVERAGE:
        errors.append(f"{where}: coverage must be one of {sorted(COVERAGE)}")
    return errors + check_cues(description["cues"], where)


def check_words(folder, description, where, kind):
    """Errors in what a description and a recap share: its name, licences and the film it is for."""
    errors = []
    if description["schemaVersion"] != SCHEMA_VERSION:
        errors.append(f"{where}: schemaVersion must be {SCHEMA_VERSION}")
    if description["id"] != folder or not DESCRIPTION_ID.match(folder):
        errors.append(f"{where}: id must equal the folder name, lower case with hyphens")
    film = description["film"]
    errors += shape(film, FILM, set(), f"{where}: film")
    for name, licence in (("licence", description["licence"]), ("film.licence", film.get("licence"))):
        if licence not in LICENCES:
            errors.append(
                f"{where}: {name} '{licence}' is not one of {sorted(LICENCES)}. "
                "A NonCommercial or NoDerivatives work cannot be published here."
            )
    if str(film.get("licence")).startswith("CC-BY-SA-") and not str(description["licence"]).startswith("CC-BY-SA-"):
        errors.append(f"{where}: a ShareAlike film's {kind} must be ShareAlike too")
    if not all(https(url) for url in film.get("licenceEvidence") or [None]):
        errors.append(f"{where}: every film.licenceEvidence entry must be an https URL")
    if not https(description["timedTo"]):
        errors.append(f"{where}: timedTo must be the https URL of the file the times were read against")
    return errors


def vtt_text(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def check_vtt(text, description, where):
    """Errors for a plain WebVTT copy that does not say exactly what description.json says."""
    header, *blocks = text.rstrip("\n").split("\n\n")
    errors = []
    if header != f"WEBVTT\nKind: descriptions\nLanguage: {description['language']}":
        errors.append(f"{where}: must open with WEBVTT, Kind: descriptions and Language: {description['language']}")
    if any(len(block) > VTT_BLOCK_MAX for block in blocks):
        errors.append(f"{where}: no block may be longer than {VTT_BLOCK_MAX} characters")
    notes = [block for block in blocks if block.startswith("NOTE\n")]
    for credit in (description["attribution"], description["film"]["attribution"]):
        if not any(credit in note for note in notes):
            errors.append(f"{where}: a NOTE must give the credit '{credit}'")
    found, last_end = [], 0
    for block in blocks:
        if block in notes:
            continue
        lines = block.split("\n")
        timing = VTT_TIMING.match(lines[1]) if len(lines) == 3 else None
        if not timing:
            errors.append(f"{where}: '{lines[0]}' must be an id, a timing line and one line of text")
            continue
        h, m, s, ms, end_h, end_m, end_s, end_ms = map(int, timing.groups())
        start = ((h * 60 + m) * 60 + s) * 1000 + ms
        end = ((end_h * 60 + end_m) * 60 + end_s) * 1000 + end_ms
        if end <= start or start < last_end:
            errors.append(f"{where}: '{lines[0]}' must end after it starts and start after the last cue ends")
        last_end = end
        found.append((lines[0], start, lines[2]))
    if found != [(cue["id"], cue["startMs"], vtt_text(cue["text"])) for cue in description["cues"]]:
        errors.append(f"{where}: its cues must have the same ids, starts and text as description.json")
    return errors


def validate_path(root, path, label):
    """Return an error string if `path` contains a symlink or escapes `root`, else None."""
    try:
        rel = path.relative_to(root)
    except ValueError:
        return f"{label}: path escapes repository root"
    current = root
    for part in rel.parts:
        if part == "..":
            return f"{label}: path escapes repository root"
        current = current / part
        if current.is_symlink():
            return f"{label}: symbolic links are not allowed"
    if not path.resolve().is_relative_to(root.resolve()):
        return f"{label}: path escapes repository root"
    return None


def read_text_nofollow(path):
    """Read UTF-8 text from `path` without following a trailing symbolic link."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    try:
        handle = os.fdopen(fd, "r", encoding="utf-8")
    except Exception:
        os.close(fd)
        raise
    with handle:
        return handle.read()


def write_text_atomic(root, target, content):
    """Write `content` to a temporary file in `root` and atomically replace `target`."""
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=root, prefix=".catalogue.", suffix=".tmp", delete=False
        ) as tmp:
            tmp_path = Path(tmp.name)
            tmp.write(content)
            tmp.flush()
        os.replace(tmp_path, target)
        tmp_path = None
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)


def load(root, kind):
    """(records by folder, errors). A record that will not parse is an error, not a skip."""
    records, errors = {}, []
    kind_dir = root / f"{kind}s"
    if error := validate_path(root, kind_dir, f"{kind}s"):
        return records, [error]
    if not kind_dir.exists():
        return records, errors
    if not kind_dir.is_dir():
        return records, [f"{kind}s: must be a directory"]
    for folder in sorted(kind_dir.iterdir()):
        if error := validate_path(root, folder, f"{kind}s/{folder.name}"):
            errors.append(error)
            continue
        if not folder.is_dir():
            continue
        path = folder / f"{kind}.json"
        if not (path.is_symlink() or path.exists()):
            continue
        if error := validate_path(root, path, f"{kind}s/{folder.name}/{kind}.json"):
            errors.append(error)
            continue
        try:
            records[folder.name] = json.loads(read_text_nofollow(path))
        except (ValueError, OSError) as error:
            errors.append(f"{kind}s/{folder.name}: {error}")
    return records, errors


def catalogue(editions):
    """What an app reads: the published editions, each with its file's address and licence link."""
    published = []
    for edition in editions.values():
        if "audio" not in edition:
            continue
        entry = {key: value for key, value in edition.items() if key != "schemaVersion"}
        entry["licenceUrl"] = LICENCES[edition["licence"]]
        entry["audio"] = {**edition["audio"], "url": audio_url(edition)}
        published.append(entry)
    return {"schemaVersion": SCHEMA_VERSION, "editions": published}


def render(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def check_sources(root, descriptions, write):
    """Errors in the public list of script sources, or in this repository's own source."""
    target = root / "sources" / "sources.json"
    if not (target.exists() or target.is_symlink()):
        return []
    if error := validate_path(root, target, "sources/sources.json"):
        return [error]
    try:
        listed = json.loads(read_text_nofollow(target))
    except (ValueError, OSError) as error:
        return [f"sources/sources.json: {error}"]
    errors = sources.check_list(listed, LICENCES, shape, https)
    if errors:
        return errors
    vtts = {}
    for folder in descriptions:
        path = root / "descriptions" / folder / "description.vtt"
        if path.exists():
            vtts[folder] = read_text_nofollow(path)
    wanted = sources.own_files(descriptions, vtts)
    for name, content in wanted.items():
        path = root / name
        if error := validate_path(root, path, name):
            errors.append(error)
        elif write:
            path.parent.mkdir(parents=True, exist_ok=True)
            write_text_atomic(root, path, content)
        elif not path.is_file() or read_text_nofollow(path) != content:
            errors.append(f"{name} is out of date: run python3 tools/check.py --write")
    own = root / sources.OWN
    extra = [p.relative_to(root).as_posix() for p in own.rglob("*") if not p.is_dir()]
    errors += [f"{name}: not made from descriptions/" for name in sorted(extra) if name not in wanted]
    offered = {Path(name).stem for name in wanted if "/tracks/imdb/" in name}
    if offered != sources.own_films(listed):
        errors.append("sources/sources.json: its films must be exactly those sources/open-cinema/ offers")
    return errors


def check(root, write=False):
    editions, errors = load(root, "edition")
    descriptions, unreadable = load(root, "description")
    errors += unreadable
    recaps, unreadable = load(root, "recap")
    errors += unreadable
    for folder, edition in editions.items():
        errors += check_edition(folder, edition)
    for folder, recap in recaps.items():
        errors += check_recap(folder, recap)
    for folder, description in descriptions.items():
        problems = check_description(folder, description)
        path = root / "descriptions" / folder / "description.vtt"
        label = f"descriptions/{folder}/description.vtt"
        if not problems and (path.exists() or path.is_symlink()):
            if error := validate_path(root, path, label):
                problems.append(error)
            else:
                try:
                    problems += check_vtt(read_text_nofollow(path), description, label)
                except (OSError, UnicodeError) as error:
                    problems.append(f"{label}: {error}")
        errors += problems
    if errors:
        return errors
    errors += check_sources(root, descriptions, write)
    if errors:
        return errors
    wanted = render(catalogue(editions))
    target = root / "catalogue.json"
    if error := validate_path(root, target, "catalogue.json"):
        errors.append(error)
        return errors
    if write:
        write_text_atomic(root, target, wanted)
    elif not target.exists():
        errors.append("catalogue.json is out of date: run python3 tools/check.py --write")
    else:
        try:
            actual = read_text_nofollow(target)
        except FileNotFoundError:
            errors.append("catalogue.json is out of date: run python3 tools/check.py --write")
        except OSError as error:
            errors.append(f"catalogue.json: {error}")
        else:
            if actual != wanted:
                errors.append("catalogue.json is out of date: run python3 tools/check.py --write")
    return errors


if __name__ == "__main__":
    problems = check(Path(__file__).resolve().parent.parent, write="--write" in sys.argv[1:])
    for problem in problems:
        print(problem, file=sys.stderr)
    print("failed" if problems else "ok")
    sys.exit(1 if problems else 0)
