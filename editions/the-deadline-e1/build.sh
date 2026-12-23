#!/usr/bin/env bash
# Builds the-deadline-e1.m4a from Morevna Project's own sources.
#
#   BLENDER=/path/to/blender-2.79b/blender editions/the-deadline-e1/build.sh <empty work folder>
#
# Needs git, git-lfs, ffmpeg and Blender 2.79b, the Blender release of the film's own year.
set -euo pipefail

work="${1:?give an empty work folder}"
blender="${BLENDER:?set BLENDER to the Blender 2.79b binary}"
revision=e7c4dfc092f1aaa0ea80d55ff975b611afe3c1b4

mkdir -p "$work"
work="$(cd "$work" && pwd)"
GIT_LFS_SKIP_SMUDGE=1 git clone https://gitlab.com/OpenSourceAnimation/deadline.git "$work/deadline"
cd "$work/deadline"
git checkout --quiet "$revision"
git lfs pull --include "sound,sound-fx,music,project-deadline-eng.blend"

# The project reads these three as WAVs that RenderChan, the film's render tool, converts first.
mkdir -p render/music render/sound-fx
for file in music/*.mp3 sound-fx/sound-eq.flac; do
  ffmpeg -v error -i "$file" -vn -c:a pcm_s16le "render/$file.wav"
done

# The project's whole timeline, at its own 48 kHz stereo setting.
"$blender" -b project-deadline-eng.blend --python-exit-code 1 --python-expr \
  "import bpy; bpy.ops.sound.mixdown(filepath='$work/mix.wav', container='WAV', codec='PCM', format='S24')"

ffmpeg -v error -i "$work/mix.wav" -c:a aac -b:a 256k -ar 48000 \
  -movflags +faststart -map_metadata -1 "$work/the-deadline-e1.m4a"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$work/the-deadline-e1.m4a"
sha256sum "$work/the-deadline-e1.m4a"
