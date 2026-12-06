# Description format

A description script is the text of an audio description: what to say, and when. It is text only.
No voice recording is published here, so a listener's own screen reader or voice can speak it.

One script is one folder, `descriptions/<id>/`, holding `description.json`. `tools/check.py`
refuses an unknown field.

| Field | Meaning |
| --- | --- |
| `schemaVersion` | `1` |
| `id` | The folder name: the film's name in lower case with hyphens, then the language. `tears-of-steel-en` |
| `title` | The film's title |
| `language` | The language of the text, as a BCP 47 tag (`en`) |
| `licence` | The script's own licence, as an SPDX identifier. One of `CC0-1.0`, `CC-BY-2.5`, `CC-BY-3.0`, `CC-BY-4.0` |
| `attribution` | The credit to give when you reuse the script |
| `coverage` | `full` when the script describes the whole film, `sample` when it describes a few moments |
| `method` | How the text was written and checked, in a sentence or two. Say so if AI tools drafted it, and whether a trained describer reviewed it |
| `film.licence` | The film's licence. A description is an adaptation of the film, so the film must allow adaptations |
| `film.licenceEvidence` | The https pages where the rights holder states that licence |
| `film.attribution` | The film's credit, in the licensor's own wording. Give it alongside the script's |
| `timedTo` | The https address of the exact file the times were read against: the rights holder's file, or an edition's release file |
| `cues` | The descriptions, in time order |

All fields are required.

Each cue:

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | A short name, lower case with hyphens, used once in the script |
| `startMs` | yes | When to start speaking, in milliseconds from the start of the `timedTo` file |
| `tier` | yes | `light`, `standard` or `extended`: the least detailed setting that includes this cue |
| `pausesFilm` | no | `true` when the text does not fit the gap in the film's sound, so the film should pause while it is spoken |
| `text` | yes | What to say |

A listener who chooses `light` hears only the `light` cues. `standard` adds the `standard` cues,
and `extended` adds the rest.

Times are true only for the `timedTo` file. Another cut or encode of the same film can start at a
different moment.

## Using a script

Give both credits: the script's `attribution` and the film's `film.attribution`, each with its
licence. Say what you changed.
