# Recap format

A recap is the story so far, for a listener who comes back to a film. It is written ahead, so an app
needs no language model, no network and nothing of the listener's to tell it.

One recap is one folder, `recaps/<id>/`, holding `recap.json`. `tools/check.py` refuses an unknown
field. Every field is required. `schemaVersion`, `id`, `title`, `language`, `licence`,
`attribution`, `method`, `film` and `timedTo` mean what they do in a
[description script](description-format.md). `parts` holds the text, in film order:

| Field | Meaning |
| --- | --- |
| `fromMs` | Read this part to a listener who has heard the film up to here or further, until the next part's `fromMs` |
| `toldByMs` | Where the film gives away the last thing the text tells. Never later than `fromMs` |
| `text` | The whole story up to `fromMs`, in two to eight sentences. Three to five is the aim |

A player picks the last part whose `fromMs` is at or before the listener's place. Before the first
part, there is no story to tell.

## Writing one

- Put `fromMs` where a scene ends, soon after something the listener would want to be reminded of.
- Each part stands alone: it names who everyone is again.
- Say only what the film has said or shown by `toldByMs`. Do not name a character, a relation or a
  motive before the film does, and do not hint ("not yet", "little does she know").
- `tools/check.py` compares the two times. It cannot read the story: a person must check each part
  for spoilers and mistakes, playing the film up to its `fromMs`.
