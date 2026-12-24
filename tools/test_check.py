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
RECAP = {
    **{key: value for key, value in DESCRIPTION.items() if key not in ("coverage", "cues")},
    "parts": [
        {"fromMs": 5000, "toldByMs": 4000, "text": "A door opened. It is raining."},
        {"fromMs": 9000, "toldByMs": 9000, "text": "It rained. Someone went out."},
    ],
}
VTT = """WEBVTT
Kind: descriptions
Language: en

NOTE
Description of "A Film" by Someone Else.
"A Film" by Someone.

opening
00:00:00.000 --> 00:00:03.800
A door opens.

street
00:00:04.000 --> 00:00:05.000
Rain.
"""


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

    def test_a_sharealike_film_needs_a_sharealike_script(self):
        film = {**DESCRIPTION["film"], "licence": "CC-BY-SA-3.0"}
        for licence, passes in (("CC-BY-SA-3.0", True), ("CC-BY-SA-4.0", True), ("CC-BY-4.0", False)):
            with self.subTest(licence):
                root = repo({**DESCRIPTION, "film": film, "licence": licence}, "a-film-en", "description")
                self.assertEqual(check.check(root, write=True) == [], passes)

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

    def test_a_recap_passes_and_may_tell_up_to_the_moment_it_is_read(self):
        root = repo(RECAP, folder="a-film-en", kind="recap")
        self.assertEqual(check.check(root, write=True), [])

    def test_recap_refusals(self):
        first, second = RECAP["parts"]
        cases = {
            "tells what comes later": {"parts": [{**first, "toldByMs": first["fromMs"] + 1}]},
            "out of order": {"parts": [second, first]},
            "one sentence": {"parts": [{**first, "text": "A door opened."}]},
            "no parts": {"parts": []},
            "no toldByMs": {"parts": [{"fromMs": 5000, "text": first["text"]}]},
            "time as text": {"parts": [{**first, "fromMs": "5000"}]},
            "NonCommercial": {"licence": "CC-BY-NC-4.0"},
            "not ShareAlike": {"film": {**RECAP["film"], "licence": "CC-BY-SA-3.0"}},
            "cues": {"cues": DESCRIPTION["cues"]},
        }
        for name, change in cases.items():
            with self.subTest(name):
                root = repo({**copy.deepcopy(RECAP), **change}, folder="a-film-en", kind="recap")
                self.assertNotEqual(check.check(root, write=True), [])

    def check_vtt(self, text):
        root = repo(DESCRIPTION, folder="a-film-en", kind="description")
        (root / "descriptions/a-film-en/description.vtt").write_text(text, encoding="utf-8")
        return check.check(root, write=True)

    def test_a_vtt_that_matches_its_script_passes(self):
        self.assertEqual(self.check_vtt(VTT), [])

    def test_vtt_refusals(self):
        cases = {
            "other words": ("Rain.", "Snow."),
            "other start": ("00:00:04.000", "00:00:04.100"),
            "other id": ("street", "road"),
            "missing cue": ("\nstreet\n00:00:04.000 --> 00:00:05.000\nRain.\n", ""),
            "ends before it starts": ("00:00:05.000", "00:00:03.900"),
            "overlap": ("00:00:03.800", "00:00:04.200"),
            "no film credit": ('"A Film" by Someone.\n\nopening', "\nopening"),
            "block Able Player refuses": ("NOTE\n", "NOTE\n" + "a" * 1000 + "\n"),
            "bad time": ("00:00:05.000", "5.000"),
            "wrong language": ("Language: en", "Language: fr"),
        }
        for name, (old, new) in cases.items():
            with self.subTest(name):
                self.assertIn(old, VTT)
                self.assertNotEqual(self.check_vtt(VTT.replace(old, new)), [])

    def test_this_repository_passes(self):
        self.assertEqual(check.check(Path(check.__file__).resolve().parent.parent), [])

    def test_symlinked_catalogue_write_is_rejected_without_touching_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            canary = base / "canary.txt"
            canary.write_text("ORIGINAL\n", encoding="utf-8")
            root = base / "repo"
            (root / "editions" / "a-film-e1").mkdir(parents=True)
            (root / "editions" / "a-film-e1" / "edition.json").write_text(
                json.dumps(EDITION), encoding="utf-8"
            )
            (root / "catalogue.json").symlink_to(canary)

            errors = check.check(root, write=True)
            self.assertEqual(len(errors), 1)
            self.assertIn("symbolic link", errors[0])
            self.assertEqual(canary.read_text(encoding="utf-8"), "ORIGINAL\n")

    def test_symlinked_catalogue_read_and_dangling_symlink_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            external = base / "external.json"
            external.write_text('{"schemaVersion": 1, "editions": []}\n', encoding="utf-8")
            root = base / "repo"
            (root / "editions" / "a-film-e1").mkdir(parents=True)
            (root / "editions" / "a-film-e1" / "edition.json").write_text(
                json.dumps(EDITION), encoding="utf-8"
            )
            target = root / "catalogue.json"
            target.symlink_to(external)

            errors = check.check(root, write=False)
            self.assertEqual(len(errors), 1)
            self.assertIn("symbolic link", errors[0])

            target.unlink()
            missing = base / "does-not-exist.json"
            target.symlink_to(missing)

            for write in (False, True):
                with self.subTest(write=write):
                    errors = check.check(root, write=write)
                    self.assertEqual(len(errors), 1)
                    self.assertIn("symbolic link", errors[0])
                    self.assertFalse(missing.exists())

    def test_symlinked_edition_and_description_files_are_rejected_without_reading(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            secret = base / "external-canary.json"
            secret.write_text('{"canaryKeyFromOutsideRepo": "inert-value"}\n', encoding="utf-8")

            for kind, folder in (("edition", "symlink-test-e1"), ("description", "symlink-test-en")):
                with self.subTest(kind=kind):
                    root = base / f"repo-{kind}"
                    record_dir = root / f"{kind}s" / folder
                    record_dir.mkdir(parents=True)
                    (record_dir / f"{kind}.json").symlink_to(secret)

                    records, errors = check.load(root, kind)
                    self.assertEqual(records, {})
                    self.assertEqual(len(errors), 1)
                    self.assertIn("symbolic link", errors[0])
                    self.assertNotIn("canaryKeyFromOutsideRepo", "\n".join(errors))

                    check_errors = check.check(root, write=False)
                    self.assertEqual(len(check_errors), 1)
                    self.assertIn("symbolic link", check_errors[0])
                    self.assertNotIn("canaryKeyFromOutsideRepo", "\n".join(check_errors))

    def test_symlinked_parent_directories_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            external_dir = base / "external-edition"
            external_dir.mkdir()
            (external_dir / "edition.json").write_text(
                '{"canaryKeyFromOutsideRepo": "inert-value"}\n', encoding="utf-8"
            )

            # Symlinked folder inside editions/
            root_folder = base / "repo-folder"
            (root_folder / "editions").mkdir(parents=True)
            (root_folder / "editions" / "a-film-e1").symlink_to(external_dir)
            records, errors = check.load(root_folder, "edition")
            self.assertEqual(records, {})
            self.assertEqual(len(errors), 1)
            self.assertIn("symbolic link", errors[0])
            self.assertNotIn("canaryKeyFromOutsideRepo", "\n".join(errors))

            # Dangling symlinked folder inside descriptions/
            root_dangling = base / "repo-dangling"
            (root_dangling / "descriptions").mkdir(parents=True)
            (root_dangling / "descriptions" / "a-film-en").symlink_to(base / "missing-dir")
            records, errors = check.load(root_dangling, "description")
            self.assertEqual(records, {})
            self.assertEqual(len(errors), 1)
            self.assertIn("symbolic link", errors[0])

            # Symlinked editions/ directory itself
            root_kind = base / "repo-kind"
            root_kind.mkdir()
            (root_kind / "editions").symlink_to(base / "external-edition")
            records, errors = check.load(root_kind, "edition")
            self.assertEqual(records, {})
            self.assertEqual(len(errors), 1)
            self.assertIn("symbolic link", errors[0])

    def test_validate_path_rejects_escape_outside_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "repo"
            root.mkdir()
            outside = base / "outside.json"
            self.assertIsNotNone(check.validate_path(root, outside, "outside.json"))
            self.assertIsNotNone(check.validate_path(root, root / ".." / "outside.json", "outside.json"))


if __name__ == "__main__":
    unittest.main()
