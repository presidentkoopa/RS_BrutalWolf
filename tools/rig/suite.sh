#!/bin/bash
# suite.sh: each RSQ series mod alone with Brutal Wolfenstein + RSQBW in the test room. TEST ONLY.
U=/home/claude/presidentkoopa/rsq_ubqseries/pk3; R=/home/claude/presidentkoopa/rs_brutalwolf/testroom/RSQBW-TestRoom.wad
one() { m=$1; BWMOD=/home/claude/bwmod/x/ZMC-BWIIv0.2.pk3 EXTRA="$R $U/RSQ_$m.pk3" ./run.sh u_$m 170 "wait 70; closemenu; map RSQROOM; wait 20; closemenu; wait 100; use RSQBW_MP40; wait 40; netevent bwp; +attack; wait 12; -attack; wait 5; netevent bwp; wait 6; quit" out/RSQBW-test22.pk3 > /home/claude/rigdata/logs/u_$m.run 2>&1; }
mods="$@"; n=0
for m in $mods; do one $m & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait
for m in $mods; do L=/home/claude/rigdata/logs/u_$m.log
  lay=$(grep "BWP" $L | head -1 | grep -c "2150:RSQBW_MP40 2151:RSQBW_MP40"); mags=$(grep "BWG" $L | grep -o "mag [0-9]*" | tr '\n' ' ')
  err=$(sed 1d /home/claude/rigdata/logs/u_$m.run | grep -v "^$" | head -3 | cut -c1-200)
  echo "$m | $(head -1 /home/claude/rigdata/logs/u_$m.run) | parts drawn $lay | $mags| $err"; done
