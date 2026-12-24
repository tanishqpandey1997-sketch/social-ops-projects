cd "$(dirname "$0")"; R="$PWD/../render/lamp"; B=/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p "$R"; echo start > "$R/log.txt"
one(){ $B -b -P lamp.py -- "$@" 2>&1 | grep -E "Error|Traceback" >> "$R/log.txt"; }
one family 2000 1500 48 "$R/family.png"; one top 1080 1350 40 "$R/top.png"; for c in milk tomato fern plum; do one one-$c 800 800 40 "$R/$c.png"; done; echo stills >> "$R/log.txt"
one anim 1440 810 14 "$R/anim" 1; echo anim >> "$R/log.txt"; one reel 720 1280 14 "$R/reel" 2; echo finished >> "$R/log.txt"
