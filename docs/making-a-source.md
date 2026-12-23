# Making a script source

A script source is a folder of files on any https host, such as GitHub Pages. It gives the Offscreen
app description scripts for films a listener already has. It is data: the app runs no code from it.
You don't need to ask anyone to make one, and a listener can add it by its address.
[example-source](example-source/) is a whole one.

1. Copy `example-source` and put your own name in `manifest.json`.
2. Write each script and its listing, as below.
3. Check the folder. This needs [Node](https://nodejs.org) 22.15 or later and installs nothing:

   ```bash
   node tools/source-check.mjs path/to/your-source
   ```

4. Put the folder online. Check it again where it is, naming the films it offers:

   ```bash
   node tools/source-check.mjs https://your-host/your-source/manifest.json tt1234567
   ```

5. Give listeners the address of `manifest.json`. In the app: Services, Script sources.
6. To be offered inside the app, ask to be on [the list](script-sources.md). It has more rules.

## The files

```text
manifest.json                                       who you are
tracks/imdb/<film id>.json                          what you have for a film
tracks/imdb/<series id>/<season>/<episode>.json     what you have for an episode
```

No file for a title means you have nothing for it.

**`manifest.json`**: `schema` (1), `id` (lower case words joined by hyphens), `name`, `contact` (how
to reach you).

**A listing**: `schema` (1) and `tracks`. Each track has:

| Field | Meaning |
| --- | --- |
| `kind` | `description-script` |
| `id` | The script's name: lower case words joined by hyphens, used once in the listing |
| `revision` | A whole number from 1. Raise it when you change the script, and keep the `id` |
| `language` | BCP 47 tag, such as `en` |
| `writer` | `human`, `ai-assisted`, `ai` or `unknown` |
| `durationMs` | The length of the copy of the film you timed it to |
| `alsoFits` | Optional: the lengths of other releases it plays on. The script's own `alsoFits` must describe each |
| `licence` | The script's licence, such as `CC-BY-4.0` |
| `url` | The script, relative to the listing or whole, inside your own folder |

**A script** is WebVTT. Its first `NOTE` begins `NOTE offscreen-track` and holds a record in JSON,
with no blank line and no `-->`. The record repeats every listing field above, under the names the
example shows, and names the title: `work.ids.imdb` for a film; `work.series` with `season` and
`episode` for an episode. It also gives `credits.writers`, `credits.method` (how it was made, and
whether a trained describer reviewed it), `densities` and `rights.attribution`.

- Each cue has a name, a time and one text. Names are lower case words joined by hyphens.
- A cue starts when to begin speaking, and ends at the last moment it may still sound.
- Wrap a cue's whole text in `<c.light>` for the few that matter most. Leave the rest plain.
- `densities` names the kinds used: `light`, `standard`.
- `alsoFits` in the record lines another release up with yours. Each entry has a `label`, a
  `durationMs`, and `segments` in order: `startMs` and `endMs` on that release, `refStartMs` on
  yours, and `rate`, how many of your milliseconds pass in each of its own (0.9 to 1.1).

One mistake refuses the whole listing, and nothing is repaired. Limits: 100 KB for a manifest or
listing, 1 MB for a script, 10 seconds to answer, and no redirects.

## What you learn about a listener

The film or episode they asked about, and what any web request shows. Never their library or their name.
