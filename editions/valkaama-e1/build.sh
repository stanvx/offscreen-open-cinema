#!/usr/bin/env bash
# Makes valkaama-e1.m4a. Needs ffmpeg, Python 3 and numpy. Run beside Valkaama_720p.mkv (SHA-1 checked
# against the maker's own torrent) with network access to valkaama.com.
#
# The maker's 720p and 1080p files both lose 1.28 s of soundtrack at 37:34.85, over a line of
# dialogue. The maker's AVI of the same film with the same music has the sound, so patch.py takes
# those 1.28 s, and nothing else, from it.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
avi='https://www.valkaama.com/media/movie/Valkaama(music-MichaelGeorgi).avi'
ffmpeg -v error -y -i Valkaama_720p.mkv -map 0:a:0 -af aresample=async=1:first_pts=0 -ac 2 -ar 48000 -f f32le film.f32
ffmpeg -v error -y -ss 2230 -t 40 -i "$avi" -map 0:a:0 -ac 2 -ar 48000 -f f32le avi.f32
python3 "$here/patch.py" film.f32 avi.f32
ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i film.f32 -c:a aac -b:a 256k -movflags +faststart -map_metadata -1 valkaama-e1.m4a
rm film.f32 avi.f32
