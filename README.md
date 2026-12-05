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
| [`the-deadline-e1`](editions/the-deadline-e1/edition.json) | "The Deadline" by Tamara Khudyakova and Ilya Goryuch | CC BY 4.0 | In preparation |

An edition is one fixed sound file of one cut of a film. It never changes after release: a
correction is a new edition (`-e2`), so timings written against an edition stay true.

## Layout

```text
editions/<id>/edition.json   The record: film, makers, licence and where it is stated, source, changes, file
catalogue.json               Generated: the published editions, each with its file's address
docs/edition-format.md       Every field of the record
docs/making-an-edition.md    How an edition is made, checked and released
tools/check.py               The one check, standard library only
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

The tools and records in this repository are under [Apache 2.0](LICENSE). Each sound file is under
its film's licence, named in its record. The films belong to their makers.
