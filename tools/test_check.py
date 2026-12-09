"""python3 -m unittest discover -s tools"""

import copy
import json
import tempfile
import unittest
from pathlib import Path

import check

EDITION = {
    "schemaVersion": 1,
    "id": "a-film-e1",
    "title": "A Film",
    "language": "en",
    "licence": "CC-BY-4.0",
    "licenceEvidence": ["https://example.org/licence"],
    "attribution": '"A Film" by Someone.',
    "source": {"url": "https://example.org/a-film.mov"},
    "changes": "Audio only.",
}
AUDIO = {
    "file": "a-film-e1.m4a",
    "bytes": 1234,
    "sha256": "a" * 64,
    "durationMs": 60_000,
    "codec": "aac",
    "channels": 2,
    "madeWith": "ffmpeg 7.1",
}
DESCRIPTION = {
    "schemaVersion": 1,
    "id": "a-film-en",
    "title": "A Film",
    "language": "en",
    "licence": "CC-BY-4.0",
    "attribution": 'Description of "A Film" by Someone Else.',
    "coverage": "sample",
    "method": "Written by Someone Else from the film.",
    "film": {
        "licence": "CC-BY-3.0",
        "licenceEvidence": ["https://example.org/licence"],
        "attribution": '"A Film" by Someone.',
    },
    "timedTo": "https://example.org/a-film.mov",
    "cues": [
        {"id": "opening", "startMs": 0, "tier": "light", "text": "A door opens."},
        {"id": "street", "startMs": 4000, "tier": "standard", "text": "Rain."},
    ],
}


def repo(record, folder="a-film-e1", kind="edition"):
    root = Path(tempfile.mkdtemp())
    path = root / f"{kind}s" / folder
    path.mkdir(parents=True)
    (path / f"{kind}.json").write_text(json.dumps(record), encoding="utf-8")
    return root


class CheckTest(unittest.TestCase):
    def test_an_edition_in_preparation_passes_and_stays_out_of_the_catalogue(self):
        root = repo(EDITION)
        self.assertEqual(check.check(root, write=True), [])
        self.assertEqual(json.loads((root / "catalogue.json").read_text())["editions"], [])

    def test_a_published_edition_lists_its_release_address_and_licence_link(self):
        root = repo({**EDITION, "audio": AUDIO})
        self.assertEqual(check.check(root, write=True), [])
        (entry,) = json.loads((root / "catalogue.json").read_text())["editions"]
        self.assertEqual(
            entry["audio"]["url"],
            f"https://github.com/{check.REPO}/releases/download/a-film-e1/a-film-e1.m4a",
        )
        self.assertEqual(entry["licenceUrl"], "https://creativecommons.org/licenses/by/4.0/")

    def test_a_stale_catalogue_fails(self):
        root = repo(EDITION)
        check.check(root, write=True)
        (root / "editions/a-film-e1/edition.json").write_text(
            json.dumps({**EDITION, "audio": AUDIO}), encoding="utf-8"
        )
        self.assertIn("out of date", check.check(root)[0])

    def test_refusals(self):
        cases = {
            "NonCommercial": {"licence": "CC-BY-NC-4.0"},
            "NoDerivatives": {"licence": "CC-BY-ND-4.0"},
            "unknown field": {"audioUrl": "https://example.org/a.m4a"},
            "http evidence": {"licenceEvidence": ["http://example.org/licence"]},
            "http source": {"source": {"url": "http://example.org/a.mov"}},
            "no attribution": {"attribution": ""},
            "bad hash": {"audio": {**AUDIO, "sha256": "abc"}},
            "path in file name": {"audio": {**AUDIO, "file": "../a.m4a"}},
        }
        for name, change in cases.items():
            with self.subTest(name):
                edition = {**copy.deepcopy(EDITION), **change}
                self.assertNotEqual(check.check(repo(edition), write=True), [])

    def test_the_id_must_be_the_folder_name(self):
        self.assertNotEqual(check.check(repo(EDITION, folder="another-e1"), write=True), [])

    def test_a_description_passes_and_may_start_at_zero(self):
        root = repo(DESCRIPTION, folder="a-film-en", kind="description")
        self.assertEqual(check.check(root, write=True), [])

    def test_description_refusals(self):
        first, second = DESCRIPTION["cues"]
        cases = {
            "NonCommercial script": {"licence": "CC-BY-NC-4.0"},
            "NoDerivatives film": {"film": {**DESCRIPTION["film"], "licence": "CC-BY-ND-4.0"}},
            "http evidence": {"film": {**DESCRIPTION["film"], "licenceEvidence": ["http://example.org"]}},
            "no film credit": {"film": {**DESCRIPTION["film"], "attribution": ""}},
            "timed to nothing": {"timedTo": "a-film.mov"},
            "unknown coverage": {"coverage": "most"},
            "no method": {"method": ""},
            "unknown field": {"voice": "https://example.org/voice.m4a"},
            "out of order": {"cues": [second, first]},
            "same id twice": {"cues": [first, {**second, "id": "opening"}]},
            "unknown tier": {"cues": [{**first, "tier": "loud"}]},
            "empty text": {"cues": [{**first, "text": " "}]},
            "unknown cue field": {"cues": [{**first, "audioUri": "a.m4a"}]},
            "extended tier": {"cues": [{**first, "tier": "extended"}]},
            "pausesFilm": {"cues": [{**first, "pausesFilm": True}]},
            "time as text": {"cues": [{**first, "startMs": "0"}]},
        }
        for name, change in cases.items():
            with self.subTest(name):
                description = {**copy.deepcopy(DESCRIPTION), **change}
                root = repo(description, folder="a-film-en", kind="description")
                self.assertNotEqual(check.check(root, write=True), [])

    def test_this_repository_passes(self):
        self.assertEqual(check.check(Path(check.__file__).resolve().parent.parent), [])


if __name__ == "__main__":
    unittest.main()
