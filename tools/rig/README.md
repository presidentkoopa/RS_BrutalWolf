# tools/rig: the headless test rig for RSQBW (TEST ONLY, never ships)

Engine: the prebuilt QuestZDoom 17.3 Linux rig from RSQ_UBQSeries `tools/rig/bin` (+ its `PINS`), copied to `/home/claude/rigdata/rig`.
IWAD: Freedoom 0.13.0 `freedoom2.wad`. Brutal Wolfenstein itself is NOT loaded: `stub/` only declares its ammo classes by name,
so nothing here proves BWolf's real ammo counts, sounds or pickups.

- `build.sh <out.pk3>`: zips `pk3/`, the stub and the probe.
- `run.sh <name> <secs> "<console script>" [pk3]`: one run; `SHOTS=n RES=px` dumps the left eye every n frames.
- `probe/`: `netevent bwp` prints the hands, the layers and the gun's reload state (`BWP` / `BWG` lines).
- `drive.py`: poses the off hand from the gun's own numbers (weapons.zs, holds.zs); `python3 drive.py RQMP` = one reload with frames.
- `allguns.py`: every gun through its hand reload; prints the state trail and OK / FAIL.
- `holdref.py`: reads BD22 VR Weapons' repo and writes `tools/holdref.json` (where its held objects sit in each hold frame).

The scripts still carry this session's absolute paths (/home/claude/...): change them before running elsewhere.
