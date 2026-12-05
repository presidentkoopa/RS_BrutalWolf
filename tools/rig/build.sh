#!/bin/bash
# build.sh <out.pk3> : zip the repo's pk3/ folder; also the test stub and probe
set -e
out=$(realpath -m "$1"); src=/home/claude/presidentkoopa/rs_brutalwolf/pk3
rm -f "$out"; (cd "$src" && zip -q -r -X "$out" . -x '*/origin.txt')
(cd /home/claude/bwwork/stub && rm -f ../bwstub.pk3 && zip -q -r ../bwstub.pk3 .)
(cd /home/claude/bwwork/probe && rm -f ../bwprobe.pk3 && zip -q -r ../bwprobe.pk3 .)
ls -la "$out"
