# Contributing

## Suggest a film

[Open a film suggestion](../../issues/new?template=suggest-a-film.md) with:

- the page where the rights holder states the licence;
- where their own file or sources can be downloaded;
- anything they exclude from the licence.

A film fits when its licence allows adaptations and commercial use (`CC0`, `CC BY`,
`CC BY-SA`), the rights holder publishes a file or sources on their own host, and its soundtrack is
cleared with the film.
NonCommercial and NoDerivatives films cannot be published here.

## Change a record

Records are `editions/<id>/edition.json`; the fields are in
[docs/edition-format.md](docs/edition-format.md) and the steps in
[docs/making-an-edition.md](docs/making-an-edition.md). Before a pull request:

```bash
python3 tools/check.py --write
python3 -m unittest discover -s tools
```

Sound files are never committed. They are attached to a release by a maintainer.

## Description scripts

Scripts are `descriptions/<id>/description.json`; the fields are in
[docs/description-format.md](docs/description-format.md). A script enters only when its writer
licenses it under `CC0`, `CC BY` or `CC BY-SA`, and the film it describes allows adaptations. A
script for a `CC BY-SA` film must be `CC BY-SA`. Text only: no
voice recording. Say in `method` how the text was written, AI tools included. Run the same two commands before a pull request.

To publish scripts from your own site instead, see
[docs/making-a-source.md](docs/making-a-source.md).

## Rights concerns

Use the [rights issue](../../issues/new?template=rights-concern.md). It is handled before anything
else.
