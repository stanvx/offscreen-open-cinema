# The list of script sources

A script source is a website that publishes description scripts for the Offscreen app. This list,
[`sources/sources.json`](../sources/sources.json), is the one the app offers a listener. Nobody has to
be on it: a listener can also add any source by its address. [Making a script source](making-a-source.md)
says how to build one.

## The rule

A source is listed only when all of these are true.

1. **The film is free to describe.** Whoever owns the film has released it under `CC0` or `CC BY`,
   and says so on a page of their own that we can link to. This is needed for every film the source
   offers.
2. **The script is free to share.** Whoever wrote the script has released it under `CC0` or `CC BY`.
   It is their own work, not copied from another description of the film.
3. **Text only.** No voice recording, no film sound and no picture.
4. **Every film is written down.** The list names each film the source offers, with its licence. A
   source asks here before it adds a film.
5. **It is honest about how the script was made.** If AI wrote it, it says so.
6. **Someone answers.** The source gives a working way to reach the person who runs it.

If anyone raises a rights concern, the source comes off the list first and is looked into after.

## What the rule leaves out

Films that are not openly licensed, even when a script's writer means well or says they have
permission. Describing such a film may need its owner's agreement, and we cannot check a private
agreement. Films said to be in the public domain are left out too, because that differs between
countries. Both could change after legal advice. This rule is a cautious choice, not legal advice.

## What being listed does not mean

It does not mean the script is good, or that a person has reviewed it. Taking a source off the list
stops the app offering it. It does not remove it from phones that have already added it.

## Ask to be listed

Open a pull request that adds an entry to `sources/sources.json`, then run
`python3 tools/check.py`. A maintainer checks each film's licence page, then reads every script the
source offers with `tools/source-check.mjs`.

| Field | Meaning |
| --- | --- |
| `address` | The https address of the source's `manifest.json` |
| `name` | What the app calls it |
| `runBy` | The person or group who runs it, as they wish to be named in public |
| `scriptLicence` | The scripts' licence. One of those in [description-format.md](description-format.md) |
| `films` | Each film: `title`, `imdb` (its IMDb id), `licence`, and `licenceEvidence`, the https pages where its owner states that licence |

To report a problem, use the [rights issue](../../../issues/new?template=rights-concern.md).

## Our own source

`sources/open-cinema/` offers the scripts in `descriptions/`. It is generated: change the script, then
run `python3 tools/check.py --write`. A changed script needs a higher `revision` in `tools/sources.py`.
Its end times are proposed, as [description-format.md](description-format.md) says.
