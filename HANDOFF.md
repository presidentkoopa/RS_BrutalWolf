# RSQ Brutal Wolf VR: handoff (2026-12-05)

VR hand-reloading 3D weapon pack for Brutal Wolfenstein II v0.2 (`ZMC-BWIIv0.2.pk3`) on QuestZDoom 17.3, built to
BD22 VR Reloaded's standard and tied into the RSQ UBQ series. Branch `qzd-reload`.

**Read first:** `rsq_ubqseries/weaponsets/VR_WEAPONSET_LESSONS.md` (rules, engine traps, series ties, workflow).
**Do next:** `NEXT.md` (off-hand poses).

## Where things stand

| What | State |
|---|---|
| Latest build | test27, `rsq_ubqseries/weaponsets/BrutalWolf_VR/RSQBW-test27.pk3` (+ `RSQBW-TestRoom.wad`). Not headset-confirmed; netplay untested. |
| Guns | 23 hand-reload guns + Golden P08, Blue MP40, Leichenfaust 1943; all pass `allguns.py` on test27. Nebelwerfer and Leichenfaust from the owner's models. CUM rifle shelved (owner). |
| Built in this stretch | sprite guns made 3D; BD22-style options menu and controls; doors slid by hand; Tactical Rig pouch; True Bullets drawn like BD22 (actor dots, `shotfx.zs`); dual wield (BD22's rule, per-gun on/off list, off-gun HUD ammo); Gun Cards counters (`RSQBW_MagCount` / `RSQBW_OffMagCount`); quick knife and axe as 3D (one model per MODELDEF block); quick-move flash states so the gun no longer vanishes. |
| RSQ series | Ties pushed in rsq_ubqseries: Wheel (magazine guns), Score (M30 = SSG), Distance Grab (grenade/axe pickups), Visual Rewards (shotgun hits), LaserSight beams (`LaserSight/tools/gen_rsqbw.py`, release pk3 rebuilt). Each series mod tested alone and all together with test27: no script errors. |
| Left to RSQ Melee | pistol whip / butt strike (owner) |
| Blocked | stick-grenade model (needs the owner's model); voxels (no Wolfenstein voxel pack) |

## BD22 VR Reloaded (separate repo, same session)

- Release is `pk3/03_BD22_VR-Reloaded_3.0.4.3.pk3` (pushed): True Bullets back to the pre-optimisation actor version,
  BD22's extra DecorativeTracer swapped out with True Bullets on, Bullet Dot Spacing / Bullet Dot Limit sliders.
- Do NOT bring back 2.0.6d's VisualThinker dots or 2.0.6g's baked frames. Branch `local-6g-backup` (local only) holds
  that experiment; leave it.
- Owner numbering is now 3.0.4.x.

## Rig (copies in `tools/rig/`)

- Build: `tools/rig/build.sh out.pk3`. Run: `run.sh <name> <secs> "<console script>" <pk3>`; env `BWMOD` (the base mod),
  `EXTRA` (more pk3s), `SHOTS=1 RES=400` (frame dumps to `rigdata/shots/<name>`).
- `run_w99.sh` (test room), `run_bd.sh` / `run_bdp.sh` (BD22: `PRE=` voxel pack, base `brutal22test6.pk3`).
- Tests: `allguns.py` (every gun's hand reload), `actions.py`, `ejecttest.py`, `punchtest.py`, `suite.sh` (each RSQ
  series mod with the pack).
- Probes: `probe/` (`bwp`, `bweq_<class> <hand>`, `bwdoor`), `countprobe/` (counts tracers / rounds / dots per tic).
- Test room: `-warp 99 -skill 3` gives every gun plus a second of each.

## Owner's standing rules

- Commit/push only when he says. No release pk3 replaced without his okay.
- Stay out of `RS_VR_Weapons`.
- Plain words, say what's happening, ask only real questions. Complete, tested work.
