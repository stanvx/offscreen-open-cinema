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


def repo(edition, folder="a-film-e1"):
    root = Path(tempfile.mkdtemp())
    path = root / "editions" / folder
    path.mkdir(parents=True)
    (path / "edition.json").write_text(json.dumps(edition), encoding="utf-8")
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


if __name__ == "__main__":
    unittest.main()
