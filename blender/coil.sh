cd "$(dirname "$0")"; R="$PWD/../render/coil"; mkdir -p "$R"; B=/Applications/Blender.app/Contents/MacOS/Blender; echo start > "$R/log.txt"
$B -b -P coil.py -- wreath 2000 1500 48 "$R/wreath.png" >/dev/null 2>&1; $B -b -P coil.py -- two 1080 1920 40 "$R/two.png" >/dev/null 2>&1; $B -b -P coil.py -- macro 1080 1920 40 "$R/macro.png" >/dev/null 2>&1; $B -b -P coil.py -- wreath2 1080 1920 40 "$R/ring.png" >/dev/null 2>&1; echo stills >> "$R/log.txt"
$B -b -P coil.py -- strip 6480 1350 40 "$R/strip.png" > "$R/strip.log" 2>&1; echo strip >> "$R/log.txt"
$B -b -P coil.py -- anim 1440 810 14 "$R/anim" 1 > "$R/anim.log" 2>&1; echo finished >> "$R/log.txt"
