#!/bin/bash
# build_rsqbw.sh <out.pk3> [weapon ...]  (only the listed weapons' models; all if none)
set -e
out=$1; shift
src=/home/claude/rs_brutalwolf/pk3
rm -f "$out"
cd "$src"
files="zscript.txt zscript MODELDEF.rsqbw MAPINFO.rsqbw CVARINFO.rsqbw SNDINFO.rsqbw MENUDEF.rsqbw sprites"
[ -f CREDITS.txt ] && files="$files CREDITS.txt"
if [ $# -eq 0 ]; then files="$files models"; else for w in "$@"; do files="$files models/rs_bw/$w"; done; fi
zip -q -r -X "$out" $files -x '*/origin.txt'
cd /home/claude/work/stub && rm -f ../bwstub.pk3 && zip -q -r ../bwstub.pk3 .
cd /home/claude/work/rsqbwtest && rm -f ../rsqbwtest.pk3 && zip -q -r ../rsqbwtest.pk3 .
ls -la "$out"
