# Making an edition

1. **Clear the film.** Find where the rights holder states the licence, in their own words, on
   their own host. It must allow adaptations and commercial use. Read what they keep out of it:
   logos, fonts and music are common exclusions. A film page on an archive or a video site is a
   lead, not evidence.
2. **Fetch from the rights holder.** Use their file or their project sources, never a third
   party's copy. Record the address, and the commit if it is a repository.
3. **Make the sound file.** Sound only, stereo, nothing added and nothing cut. No description or
   narration is mixed in: that stays separate, so a listener can choose it. Record the exact
   commands and tool versions in `madeWith`, and keep the script beside the record as
   `editions/<id>/build.sh` when it is more than one command.
4. **Listen to it** from start to end against the original. Check the length with `ffprobe`.
5. **Write the record** (`docs/edition-format.md`) without `audio`, and open a pull request. The
   edition is now in preparation.
6. **Release.** Tag a release with the edition id and attach the file:

   ```bash
   shasum -a 256 the-deadline-e1.m4a
   gh release create the-deadline-e1 the-deadline-e1.m4a \
     --title "The Deadline, edition 1" --notes-file notes.md
   ```

   The release notes carry the attribution, the licence link and the changes.
7. **Add `audio`** to the record, run `python3 tools/check.py --write`, and merge.

A released edition is never replaced. If the file is wrong, release `-e2` and leave a note on the
old release. If a rights holder asks, the file comes down.
