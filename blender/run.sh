cd "$(dirname "$0")"; R="$PWD/../render"; B=/Applications/Blender.app/Contents/MacOS/Blender; echo start > "$R/log.txt"
$B -b -P pad.py -- box 1080 1350 48 "$R/box-post.png" .9 >/dev/null 2>&1; $B -b -P pad.py -- trio 1080 1350 48 "$R/trio-post.png" .92 >/dev/null 2>&1; echo posts >> "$R/log.txt"
$B -b -P pad.py -- anim 1440 810 14 "$R/wide" 1 > "$R/anim.log" 2>&1; echo wide >> "$R/log.txt"; python3 ../assets.py wide >> "$R/log.txt" 2>&1
$B -b -P pad.py -- anim 1080 1920 12 "$R/tall" 1 >> "$R/anim.log" 2>&1; echo tall >> "$R/log.txt"; python3 ../assets.py reel >> "$R/log.txt" 2>&1; echo finished >> "$R/log.txt"
