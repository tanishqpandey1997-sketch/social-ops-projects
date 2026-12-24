cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender; r(){ [ -f ../render/$1-$7.png ] || $B -b -P pad.py -- $1 $2 $3 $4 "$PWD/../render/$1-$7.png" $5 2>&1 | grep -E "Error|line [0-9]"; }
P="1080 1350 48"
r trio 2000 1500 56 1 x cover; r hero-bone 1920 1080 56 1 x wide
r hero-signal ${=P} 1.12 x post; r knob ${=P} .95 x post; r explode ${=P} 1.2 x post; r press ${=P} 1 x post; r trio ${=P} 1.02 x post; r box ${=P} 1 x post; r top-bone ${=P} 1 x post; r top-sky ${=P} 1 x post; r hero-graphite ${=P} 1.12 x post
r explode 1920 1080 56 .82 x wide; r box 1920 1080 56 1 x wide
echo stills done
