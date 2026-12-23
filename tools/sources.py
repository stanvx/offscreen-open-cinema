#!/usr/bin/env python3
"""The public list of script sources, and the source this repository publishes itself.

`sources/sources.json` is the list the Offscreen app shows; docs/script-sources.md is the rule for
being on it. `sources/open-cinema/` is generated from `descriptions/` by

    python3 tools/check.py --write

Standard library only.
"""

import json
import re

OWN = "sources/open-cinema"
IMDB = re.compile(r"^tt[0-9]{7,10}$")
LIST = {"schema": int, "sources": list}
SOURCE = {"address": str, "name": str, "runBy": str, "scriptLicence": str, "films": list}
FILM = {"title": str, "imdb": str, "licence": str, "licenceEvidence": list}
MANIFEST = {
    "schema": 1,
    "id": "offscreen-open-cinema",
    "name": "Offscreen Open Cinema",
    "contact": "https://github.com/stanvx/offscreen-open-cinema/issues/new?template=rights-concern.md",
}
# What a source needs that a description record does not say: the film's IMDb id, and the length of
# the `timedTo` file, by which a player tells another cut apart, and the script's revision.
FILMS = {
    "paywall-the-business-of-scholarship-en": ("tt8657152", 2018, "Producer's master", 3888085, 1),
    "sintel-en": ("tt1727587", 2010, "Blender 1080p release", 888032, 2),
    "tears-of-steel-en": ("tt2285752", 2012, "Blender 720p release", 734167, 1),
}


def render(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def track(description, vtt):
    """The script as an Offscreen track: WebVTT that carries its own record and each cue's tier."""
    imdb, year, label, length, revision = FILMS[description["id"]]
    manifest = {
        "schema": 1,
        "id": description["id"],
        "revision": revision,
        "kind": "description-script",
        "language": description["language"],
        "work": {"title": description["title"], "kind": "film", "year": year, "ids": {"imdb": imdb}},
        "release": {"label": label, "durationMs": length, "timedTo": description["timedTo"]},
        # The records say AI tools drafted the scripts and no trained describer reviewed them.
        "provenance": {"script": "ai", "voice": "on-device"},
        "credits": {"writers": ["The Offscreen project, with AI tools"], "method": description["method"]},
        "densities": [t for t in ("light", "standard") if any(c["tier"] == t for c in description["cues"])],
        "rights": {
            "licence": description["licence"],
            "attribution": description["attribution"],
            "film": description["film"],
        },
    }
    tiers = {cue["id"]: cue["tier"] for cue in description["cues"]}
    blocks = []
    for block in vtt.rstrip("\n").split("\n\n")[1:]:
        if block.startswith("NOTE\n"):
            continue
        name, timing, text = block.split("\n")
        blocks.append(f"{name}\n{timing}\n" + (f"<c.light>{text}</c>" if tiers[name] == "light" else text))
    header = f"WEBVTT\nKind: descriptions\nLanguage: {description['language']}"
    note = "NOTE offscreen-track\n" + json.dumps(manifest, indent=1, ensure_ascii=False)
    return "\n\n".join([header, note, *blocks]) + "\n"


def own_files(descriptions, vtts):
    """Every file of this repository's own source, by path. A script with no WebVTT copy is left out."""
    files = {f"{OWN}/manifest.json": render(MANIFEST)}
    for name, (imdb, _, _, length, revision) in FILMS.items():
        if name not in descriptions or name not in vtts:
            continue
        description = descriptions[name]
        entry = {
            "kind": "description-script",
            "id": name,
            "revision": revision,
            "language": description["language"],
            "writer": "ai",
            "durationMs": length,
            "licence": description["licence"],
            "url": f"../../scripts/{name}.vtt",
        }
        files[f"{OWN}/tracks/imdb/{imdb}.json"] = render({"schema": 1, "tracks": [entry]})
        files[f"{OWN}/scripts/{name}.vtt"] = track(description, vtts[name])
    return files


def check_list(value, licences, shape, https):
    """Errors for a list that breaks the rule in docs/script-sources.md, as far as a file can show it."""
    where = "sources/sources.json"
    errors = shape(value, LIST, set(), where)
    if errors:
        return errors
    if value["schema"] != 1:
        errors.append(f"{where}: schema must be 1")
    addresses = set()
    for number, source in enumerate(value["sources"], 1):
        at = f"{where}: source {number}"
        problems = shape(source, SOURCE, set(), at)
        if problems:
            errors += problems
            continue
        address = source["address"]
        if not https(address) or not address.endswith("/manifest.json") or address in addresses:
            errors.append(f"{at}: address must be an https manifest.json, listed once")
        addresses.add(address)
        if source["scriptLicence"] not in licences:
            errors.append(f"{at}: scriptLicence must be one of {sorted(licences)}")
        seen = set()
        for film in source["films"]:
            title = film.get("title") if isinstance(film, dict) else film
            problems = shape(film, FILM, set(), f"{at}: film {title!r}")
            if problems:
                errors += problems
                continue
            if not IMDB.match(film["imdb"]) or film["imdb"] in seen:
                errors.append(f"{at}: film {title!r}: imdb must be an IMDb title id, listed once")
            seen.add(film["imdb"])
            if film["licence"] not in licences:
                errors.append(f"{at}: film {title!r}: licence must be one of {sorted(licences)}")
            if not all(https(url) for url in film["licenceEvidence"]):
                errors.append(f"{at}: film {title!r}: every licenceEvidence entry must be an https URL")
    return errors


def own_films(value):
    """The films the list says this repository's own source offers."""
    suffix = f"/{OWN}/manifest.json"
    return {f["imdb"] for s in value["sources"] if s["address"].endswith(suffix) for f in s["films"]}
