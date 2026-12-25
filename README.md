# Offscreen Open Cinema

Sound-only editions of openly licensed films, for listening.

[Offscreen](#about-offscreen) plays films for people who listen to them rather than watch them. A
film file is mostly picture: a twelve-minute short can be 370 MB, of which the sound is about 12 MB.
This repository holds the sound on its own, made from the rights holder's own files, with a record
of where each one came from, who made it, its licence and exactly what was changed.

Every film here is under a licence that allows copying, adapting and commercial use. Nothing here
is NonCommercial or NoDerivatives.

## Editions

| Edition | Film | Licence | State |
| --- | --- | --- | --- |
| [`the-deadline-e1`](editions/the-deadline-e1/edition.json) | "The Deadline" by Tamara Khudyakova and Ilya Goryuch | CC BY 4.0 | [Released](https://github.com/stanvx/offscreen-open-cinema/releases/tag/the-deadline-e1) |
| [`paywall-the-business-of-scholarship-e1`](editions/paywall-the-business-of-scholarship-e1/edition.json) | "Paywall: The Business of Scholarship" by Jason Schmitt, Utopian Turtletop Productions | CC BY 4.0 | [Released](https://github.com/stanvx/offscreen-open-cinema/releases/tag/paywall-the-business-of-scholarship-e1) |
| [`sintel-e1`](editions/sintel-e1/edition.json) | "Sintel", Blender Foundation (durian.blender.org) | CC BY 3.0 | [Released](https://github.com/stanvx/offscreen-open-cinema/releases/tag/sintel-e1) |
| [`tears-of-steel-e1`](editions/tears-of-steel-e1/edition.json) | "Tears of Steel", Blender Foundation (mango.blender.org) | CC BY 3.0 | [Released](https://github.com/stanvx/offscreen-open-cinema/releases/tag/tears-of-steel-e1) |
| [`valkaama-e1`](editions/valkaama-e1/edition.json) | "Valkaama" by Tim Baumann, tVt (valkaama.com). Contains suicide, sex and strong language | CC BY-SA 3.0 | [Released](https://github.com/stanvx/offscreen-open-cinema/releases/tag/valkaama-e1) |

An edition is one fixed sound file of one cut of a film. It never changes after release: a
correction is a new edition (`-e2`), so timings written against an edition stay true.

## Description scripts

A description script is the text of an audio description, with the time each line is spoken. The
scripts here are written by the Offscreen project and are text only: no voice recording is
published.

| Script | Film | Script licence | Covers |
| --- | --- | --- | --- |
| [`tears-of-steel-en`](descriptions/tears-of-steel-en/description.json) | "Tears of Steel", (CC) Blender Foundation, mango.blender.org, CC BY 3.0 | CC BY 4.0 | The whole film: 69 descriptions |
| [`sintel-en`](descriptions/sintel-en/description.json) | "Sintel", © copyright Blender Foundation, durian.blender.org, CC BY 3.0 | CC BY 4.0 | The whole film: 108 descriptions |
| [`paywall-the-business-of-scholarship-en`](descriptions/paywall-the-business-of-scholarship-en/description.json) | "Paywall: The Business of Scholarship", Jason Schmitt, Utopian Turtletop Productions, CC BY 4.0 | CC BY 4.0 | The whole film: 144 descriptions |
| [`valkaama-en`](descriptions/valkaama-en/description.json) | "Valkaama", Tim Baumann, tVt, valkaama.com, CC BY-SA 3.0 | CC BY-SA 3.0 | The whole film: 239 descriptions |

`coverage` says which describe the whole film and which are samples. Each is timed to the rights
holder's own file, named in its `timedTo`.

## Recaps

A recap is the story so far, for a listener who comes back to a film after a break. It is written
ahead for each stretch of the film, and each part tells only what has happened by then.
Paywall, Sintel, Tears of Steel, Valkaama and Elephants Dream have one, in
[`recaps/`](recaps). AI tools drafted them, and no person has checked them yet.

## Layout

```text
editions/<id>/edition.json           The record: film, makers, licence and where it is stated, source, changes, file
catalogue.json                       Generated: the published editions, each with its file's address
descriptions/<id>/description.json   A description script: the text, its times and both licences
descriptions/<id>/description.vtt    The same script as WebVTT, for web players
recaps/<id>/recap.json               The story so far, for each stretch of a film
sources/sources.json                 The script sources the Offscreen app offers a listener
sources/open-cinema/                 Generated: the scripts above, as a source the app can read
docs/script-sources.md               Who can be on that list, and how to ask
docs/making-a-source.md              How to publish scripts from your own site
docs/example-source/                 A whole source to copy
docs/edition-format.md               Every field of an edition record
docs/description-format.md           Every field of a description script
docs/recap-format.md                 Every field of a recap
docs/making-an-edition.md            How an edition is made, checked and released
tools/check.py                       The one check, standard library only
tools/source-check.mjs               Checks anyone's script source, as the app reads it
```

The sound files are not in Git. Each is attached to the GitHub release tagged with its edition id:

```text
https://github.com/stanvx/offscreen-open-cinema/releases/download/<id>/<file>
```

Release files answer byte-range requests, so a player can seek without downloading the whole file.
`catalogue.json` lists each file's size and SHA-256.

## Using an edition

You may use these files under each film's own licence. Give the credit in the edition's
`attribution`, link the licence, and say what you changed. `changes` says what this repository
changed from the original.

## Using a description script

You may use a script under its own licence. Give its `attribution` and the film's
`film.attribution`, each with its licence, and say what you changed.

## Checking

```bash
python3 tools/check.py
python3 -m unittest discover -s tools
```

## Rights

If you hold rights in a film here and something is wrong (a credit, a licence, a file that should
not be here), please [open a rights issue](../../issues/new?template=rights-concern.md). The file
comes down first and the question is settled second.

To suggest a film, see [CONTRIBUTING.md](CONTRIBUTING.md).

## About Offscreen

Offscreen is an app for eyes-free listening to audio-described films and television. It is in
development.

## Licence

The tools and edition records in this repository are under [Apache 2.0](LICENSE). Each sound file
is under its film's licence, named in its record. Each description script is under the licence
named in its record, CC BY 4.0 or CC BY-SA 3.0 so far. The films belong to their makers.
