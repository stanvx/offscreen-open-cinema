# Offscreen Open Cinema: agent guide

This repository is public. It publishes sound-only editions of openly licensed films, and the
record that makes each one lawful to share.

- The one check is `python3 tools/check.py`; the tests are `python3 -m unittest discover -s tools`.
  Standard library only: add no dependency.
- Never commit a sound or video file. Files go on the release tagged with the edition id.
- A released edition is never replaced or re-uploaded. A fix is a new edition number.
- A film enters only with the rights holder's own licence statement, on their own host, read by
  you and linked in `licenceEvidence`. Never widen `LICENCES` in `tools/check.py` to a
  NonCommercial or NoDerivatives licence.
- A description script is text only. Never commit or release a voice recording of one, and never
  add a script whose writer has not licensed it under `CC0`, `CC BY` or `CC BY-SA`.
- A recap part tells nothing from after its `fromMs`, and its `toldByMs` says where the film gives
  away the last thing in it. [docs/recap-format.md](docs/recap-format.md) says how to write one.
- A ShareAlike film passes its licence on: its edition keeps the film's licence and its script is
  `CC BY-SA` too. `tools/check.py` refuses a script that is not.
- Creating a release, or deleting one, publishes or unpublishes a file. Ask the maintainer first.
- Nothing private goes in a record, an issue or a commit: no personal email, no server address, no
  notes from other repositories.
