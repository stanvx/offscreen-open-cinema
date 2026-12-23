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
| `licence` | The script's own licence, as an SPDX identifier. One of `CC0-1.0`, `CC-BY-2.5`, `CC-BY-3.0`, `CC-BY-4.0`, `CC-BY-SA-3.0`, `CC-BY-SA-4.0`. ShareAlike when the film is |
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
| `tier` | yes | `light` or `standard`: the least detailed setting that includes this cue |
| `text` | yes | What to say |

A listener who chooses `light` hears only the `light` cues. `standard` adds the `standard`
cues.

Times are true only for the `timedTo` file. Another cut or encode of the same film can start at a
different moment.

## The WebVTT copy

`description.vtt` is the same script for a player that reads WebVTT. Give it to the player as a
`<track kind="descriptions">` on the film file named in `timedTo`.

- It holds every cue. A tier has no place in it, so a listener hears both `light` and `standard`.
- A cue starts at its `startMs`. Its end is the last moment the line should still be sounding: just
  before the next dialogue, or just before the next cue. Where the line runs on over speech, the
  end is when a normal read finishes.
- Its first `NOTE` gives both credits. No block is longer than 1,000 characters, because Able
  Player refuses the whole file if one is.

The end times in all four copies are proposed: a tool worked them out and no listener has checked
them. Check these lines first, because speech was detected before a normal read of them ends:

- `tears-of-steel-en`: `mango-juice-tower`, `image-shatters`, `credits-other-follow`, `robot-heap`
- `sintel-en`: `lone-traveller`, `nest-dragon-eye-opens`, `sintel-runs-at-dragon`,
  `dragon-stops-short`, `reflection-background-shifts`, `sintel-grey-streaked-hair`,
  `sintel-runs-for-mouth`

In `paywall-the-business-of-scholarship-en`, 127 of the 144 ends are estimated at 165 words a minute,
because its talk is nearly continuous.

In `valkaama-en`, every end is estimated at 14 characters a second. Check `teemu-falls` first: it
starts in a gap in the shouting and runs on over it.

`tools/check.py` refuses a copy whose ids, starts or text differ from `description.json`. Change
both together.

## Using a script

Give both credits: the script's `attribution` and the film's `film.attribution`, each with its
licence. Say what you changed.
