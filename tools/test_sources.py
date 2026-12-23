"""python3 -m unittest discover -s tools"""

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import check
import sources

ROOT = Path(__file__).resolve().parent.parent
LISTED = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))


def problems(change):
    listed = copy.deepcopy(LISTED)
    change(listed)
    return sources.check_list(listed, check.LICENCES, check.shape, check.https)


class ListTest(unittest.TestCase):
    def test_the_list_passes(self):
        self.assertEqual(problems(lambda _: None), [])

    def test_refusals(self):
        first = lambda listed: listed["sources"][0]
        film = lambda listed: first(listed)["films"][0]
        cases = {
            "schema must be 1": lambda v: v.update(schema=2),
            "missing 'runBy'": lambda v: first(v).pop("runBy"),
            "unknown field 'email'": lambda v: first(v).update(email="a@b.c"),
            "'films' is empty": lambda v: first(v).update(films=[]),
            "address must be": lambda v: first(v).update(address="http://a.example/manifest.json"),
            "listed once": lambda v: v["sources"].append(copy.deepcopy(first(v))),
            "scriptLicence must be": lambda v: first(v).update(scriptLicence="CC-BY-NC-4.0"),
            "licence must be one of": lambda v: film(v).update(licence="public-domain"),
            "missing 'licenceEvidence'": lambda v: film(v).pop("licenceEvidence"),
            "licenceEvidence entry": lambda v: film(v).update(licenceEvidence=["http://a.example"]),
            "imdb must be": lambda v: film(v).update(imdb="Q1"),
            "must be an object": lambda v: first(v).update(films=["A film"]),
        }
        for message, change in cases.items():
            with self.subTest(message):
                self.assertTrue(any(message in p for p in problems(change)), problems(change))


class OwnSourceTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ("descriptions", "editions", "sources"):
            shutil.copytree(ROOT / name, self.root / name)
        shutil.copy(ROOT / "catalogue.json", self.root)

    def test_a_changed_script_makes_its_source_stale_until_written(self):
        self.assertEqual(check.check(self.root), [])
        track = self.root / "sources/open-cinema/scripts/sintel-en.vtt"
        track.write_text(track.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        self.assertEqual(
            check.check(self.root),
            ["sources/open-cinema/scripts/sintel-en.vtt is out of date: run python3 tools/check.py --write"],
        )
        self.assertEqual(check.check(self.root, write=True), [])
        self.assertEqual(check.check(self.root), [])

    def test_a_file_nobody_generated_is_refused(self):
        (self.root / "sources/open-cinema/scripts/extra.vtt").write_text("WEBVTT\n", encoding="utf-8")
        self.assertEqual(
            check.check(self.root), ["sources/open-cinema/scripts/extra.vtt: not made from descriptions/"]
        )

    def test_a_film_offered_but_not_listed_is_refused(self):
        listed = copy.deepcopy(LISTED)
        listed["sources"][0]["films"].pop()
        (self.root / "sources/sources.json").write_text(json.dumps(listed), encoding="utf-8")
        self.assertTrue(any("exactly those" in error for error in check.check(self.root)))

    def test_a_track_keeps_tiers_and_says_ai_wrote_it(self):
        text = (self.root / "sources/open-cinema/scripts/tears-of-steel-en.vtt").read_text(encoding="utf-8")
        self.assertIn("<c.light>A rocket's engines fire.</c>", text)
        self.assertIn("\nBlender Foundation presents.", text)
        note = text.split("\n\n")[1].split("\n", 1)[1]
        self.assertEqual(json.loads(note)["provenance"], {"script": "ai", "voice": "on-device"})


if __name__ == "__main__":
    unittest.main()
