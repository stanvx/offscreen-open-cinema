# Edition format

One edition is one folder, `editions/<id>/`, holding `edition.json`. `tools/check.py` refuses an
unknown field, so a misspelt one cannot pass.

| Field | Required | Meaning |
| --- | --- | --- |
| `schemaVersion` | yes | `1` |
| `id` | yes | The folder name: the film's name in lower case with hyphens, then `-e` and the edition number. `the-deadline-e1` |
| `title` | yes | The film's title as its makers write it |
| `releaseYear` | no | The year the film was first released, when the rights holder states it or its release post is dated |
| `language` | yes | The language spoken in this edition, as a BCP 47 tag (`en`) |
| `licence` | yes | The film's licence as an [SPDX identifier](https://spdx.org/licenses/). One of `CC0-1.0`, `CC-BY-2.5`, `CC-BY-3.0`, `CC-BY-4.0`, `CC-BY-SA-3.0`, `CC-BY-SA-4.0` |
| `licenceEvidence` | yes | The https pages where the rights holder states that licence. Pin a commit where the host allows it |
| `attribution` | yes | The credit to give, using the licensor's own wording where it gives one |
| `excluded` | no | Anything the licensor keeps out of the licence (logos, fonts, music), and why this edition is clear of it |
| `source.url` | yes | Where the source file or project was fetched from: the rights holder's own host |
| `source.revision` | no | The commit, when the source is a repository |
| `source.file` | no | The file used, when the source holds several |
| `changes` | yes | What was changed from the original, in a sentence a listener can read |
| `audio` | no | Present once the edition is released. Without it the edition is in preparation |

`audio`, all required:

| Field | Meaning |
| --- | --- |
| `file` | The release file's name: `<id>.m4a` |
| `bytes` | Its size |
| `sha256` | Its SHA-256, lower-case hex |
| `durationMs` | Its length, read with `ffprobe` |
| `codec` | `aac`, `mp3` or `flac` |
| `channels` | `2` for stereo |
| `madeWith` | The tools and versions that made it |

`catalogue.json` is generated from the released editions. Each entry is the record plus two
derived fields: `licenceUrl`, and `audio.url`, the file's address on the edition's release.
