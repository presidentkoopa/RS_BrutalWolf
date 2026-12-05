#!/bin/bash
# run.sh <name> <secs> "<console script>" [pk3]   env: SHOTS=every-N-frames RES=px
n=$1; t=$2; s=$3; pk=$(realpath ${4:-/home/claude/bwwork/out/rsqbw.pk3})
R=/home/claude/rigdata; rm -rf $R/rig_$n; cp -r $R/rig $R/rig_$n
d=$R/shots/$n; rm -rf $d; mkdir -p $d
ex=""; [ -n "$SHOTS" ] && ex="QZ_DUMP_EVERY=$SHOTS QZ_DUMP_DIR=$d"
(cd $R/rig_$n && env QZ_RES=${RES:-200} $ex EGL_PLATFORM=surfaceless LIBGL_ALWAYS_SOFTWARE=1 timeout $t ./qz -iwad $R/freedoom2.wad -file ${BWMOD:-/home/claude/bwwork/bwstub.pk3} ${PRE} "$pk" /home/claude/pouchprobe.pk3 $EXTRA -nosound -warp 1 -skill 3 ${CLS} +logfile $R/logs/$n.log "+$s" > $R/logs/$n.out 2>&1)
echo "rc=$?"; rm -rf $R/rig_$n
grep -iE "script error|VM abort|exception|unknown (class|actor)|tried to|warning|error:|errors while|could not" $R/logs/$n.log $R/logs/$n.out 2>/dev/null | grep -viE "pw.conf|ALSA|ALSOFT|pipewire" | sort -u | head -15
