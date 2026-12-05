# Handoff - RSQBW (2026-12-04)

## Done
- 26 weapons sourced, split into named parts, exported as metre-scale OBJ + PNG (`pk3/models/rs_bw/<weapon>/`), MODELDEF generated.
- Reload core `pk3/zscript/rsqbw/gun.zs` (feeds MAG / PORT / DIRECT, actions NONE / OPEN / CLOSED / MANUAL / BREAK).
- **2026-12-04, the off hand, ported from BD22 VR Weapons:**
  - `hands.zs`: a drawn hand (models/rs_hands, BD22 VR's baked frames), handed out by `RSQBW_Handler.WorldTick` -> `RSQBW_Hands.Upkeep`
    and raised through `PendingWeapon`, only while the off hand is empty. (The old build wrote `player.OffhandWeapon` itself from the
    gun; on the rig that left `PendingWeapon` stuck on the hand weapon for good.)
  - `tools/gen_holds.py`: seats each gun's magazine / clip / shell / round in one of BD22 VR's hold frames (`tools/wtable.py` HOLD,
    `tools/holdref.json`), writes `<part>_h.obj` and `zscript/rsqbw/holds.zs` (top, axis, grip in the off hand's frame).
    The reload judges the part where it is drawn (`HandPt` / `HandDir`, mirrored left-right as the engine mirrors the off controller).
  - Empty reserve: a dry click and "No ... left". Not in VR, or the off hand holds something else: the reload button reloads.
  - Rig: all 21 hand-reload guns take the part, reach the well / port and load (`tools/rig/allguns.py`), no script errors.
- Generators are repo-relative now: `python3 tools/gen_holds.py && python3 tools/gen_modeldef.py`, then `tools/rig/build.sh`.

## Checked against the real mod (2026-12-04, ZMC-BWIIv0.2.pk3, rig)
- `tools/rig/bwcheck.py`: all 26 weapon classes, every reserve and loaded-ammo class and every magazine size match BWolf's DECORATE.
  Reserves count ROUNDS.
- `BWMOD=<pk3> tools/rig/allguns.py`: boots with no script errors, the start knife is swapped, the off hand is installed, and every
  hand-reload gun loads (the Panzerfaust run seated its warhead; the test's own check missed the carry step).
- BWolf gives NO reserve ammo with a weapon pickup, and a new game starts with 16 rounds of 9mm and 25 energy only. An emptied gun
  has nothing to take until ammo is picked up: the old build was silent about it, now it clicks and says "No ... left".

## test5 (2026-12-04): the insert rules are BD22 VR's now
- The owner could not load the Colt in an hour. Cause: the old rules caught a magazine only within 5 cm of the axis and 3 cm outside a
  6 cm "rail", and seated it within 0.8 cm of home. For the three pistols (the well is in the grip, on the gun hand's controller) that
  needs the two controllers 5 cm apart: not possible. BD22 VR catches at 8 cm, from 8 cm beyond the well's MOUTH, within 60 degrees,
  and seats 60% of the way in.
- Now: `gun.zs` CAPTURE / LEAVE / TILT / GRABR are BD22 VR's numbers. `tools/gen_holds.py` measures each well's mouth from the body
  mesh (`rMagMouth`) and a seat depth (`rMagSeat`): the 60% rule, moved out until the controllers are 9 cm apart (pistols seat as the
  magazine enters the grip). A seated magazine slides home by itself. A new magazine brought to a loaded gun pushes the old one out
  (no reload button needed). A magazine pulled from the gun by hand no longer re-seats at once.
- `tools/rig/allguns.py` keeps the hands 9 cm apart and uses no reload button: all 21 load on the real mod.

## test6 (2026-12-04)
- **No weapon could be switched** (every build so far; only a pickup changed the gun). BWolf's KEYCONF fills its slots by class name
  under `weaponsection "BWII"`, so the VR classes were in no slot. `pk3/KEYCONF.rsqbw` adds `weaponsection "RSQBW"` with the VR class in
  front of each original. Rig, real mod: slot keys and next / previous weapon change the gun. (The hand's ready state also lost
  WRF_NOSWITCH, to match BD22 VR's.)
- **The slide.** A locked-back slide used to drop by itself when a magazine went in, so nothing ever had to be racked. Now it stays
  back until the off hand takes it and lets go (`rsqbw_autoslide` 1 = the old behaviour). Rig: Colt shot dry -> locked back ->
  magazine in, trigger dead -> slide taken and released -> 7+1 -> fires.
- **Guns with NO bolt, slide or handle to work at all** (the mesh has no separate part; they chamber by themselves): Walther P38,
  Thompson, G43, Garand, MG 42, Tesla. Needs the part cut from each mesh.
- Not built: empty hands / fists for the gun hand, punching, posed gun hand, and most of BD22 VR's options menu.

## test7 (2026-12-04): missing actions cut, crooked guns straightened
- `tools/islands.py`: a body.obj is still made of the source model's separate pieces (connected islands). It lists them, draws them
  coloured, and `islands.cut(dir, [ids], name)` moves pieces out into their own part.
  Cut and wired (`weapons.zs`, `wtable.py` frame C): Walther P38 slide (islands 2, 9, 11; locks back), Thompson bolt (6; open bolt,
  knob on the right), G43 bolt carrier (3; locks back), M1 Garand bolt (9; locks back, `rSeatCloses`: the clip lets it forward),
  MG 42 charging handle (36, 40, 32; open bolt). The island numbers are those of the body BEFORE the cut.
- `tools/straighten.py` (fit / apply / mirror / move_part / view), logged per gun in `origin.txt`:
  Thompson roll -10.8 yaw 1.4; BAR body 3.8 cm left (its magazine was already centred: moved back under the gun); MG 42 yaw 1.2 and
  1.1 cm left; Panzerfaust rolled 90 (sight on top) and centred; Panzerschreck 10.1 cm right, MIRRORED (the source model had the shield
  on the wrong side), rocket put on the tube axis; axe yaw 27.3 and 7.7 cm right. Magazine / belt / rocket points re-measured.
  The symmetry fit is wrong for guns with a handle or box on one side (it moved the BAR for its carry handle): look at the top view.
- `tools/rig/actions.py`, real mod: all 13 magazine guns with an action: shot dry -> loaded -> trigger dead -> action worked by
  hand -> fires. (Garand: the clip closes the bolt, so it fires at once.)
- Kar98k already takes five rounds per handful (a stripper clip in the logic); what it shows in the hand is still one borrowed round.
- Still open: MG 42 top cover and laying the belt; revolver ejecting empties (unchecked); the three borrowed parts; the Garand body
  sits 0.7 cm left of centre; fists / punching; BD22 VR's options; posed gun hand.

## test8 (2026-12-04)
- **Off hand = a fist unless it holds something** (BD22 VR's rule; test3-7 showed an open hand, my own choice and wrong).
- **Fists** (`melee.zs` RSQBW_Fists, slot 1, handed out by `RSQBW_Hands.Upkeep`): the gun hand as BD22 VR's fist mesh. **VR punching**
  (`rsqbw_punch`): a 2.5 m/s swing of the fists or of the free off hand spawns BWolf's own `MeleeStrike2`. No trigger punch.
- **MG 42 top cover** (`rExtra = X_LID`, island 9 of the body, frame D): the reload button or the off hand opens it; the belt box goes
  in and out only with it open; it will not fire open; the off hand shuts it.
- **Break-action empties**: the revolver and the M30 count fired cases (`spent`) and drop them (`rBreakCase`) when opened.
- **Hinges were never right.** QZD 17.3 calls `ModifyBobPivotLayer3D` with the wrong parameters, so a pivot override cannot work:
  the M30's barrels and the Gatling's barrel cluster turned about the controller, not their hinge. The pivot is now folded into the
  layer's translation (`RSQBW_Util.PivotShift`). Hinge signs: negative pitch = what is ahead of the hinge goes down.
- **`ToHud` x is +left now** (it was -left, right for the old +100 X scale): since test4 every sideways part movement was reversed
  (FG 42 side magazine, revolver cylinder). Seen in the engine: cylinder out to the left, FG 42 magazine in from the left.
- Rig, real mod: 21 / 21 reloads, 13 / 13 actions, punches spawn from both hands, 3 empties fall from the revolver.

## Not proven
- Nothing is headset-confirmed. The rig loads a stand-in for Brutal Wolfenstein (ammo class names only): BWolf's real reserve
  amounts and whether its reserves count rounds or magazines are unchecked. The owner's "no way to get ammo" may be this.
- Left-handed play (the off hand on the right controller) is untested: the mirror in `HandPt` assumes the off hand is the left.
- With BD22 VR Weapons or the UBQ Series loaded, their `RSQ_Hands` and ours both want the off hand: not handled yet.

## Next
1. Main hand on all 26 guns (grip, trigger finger, support hand): BD22 VR's method, the gun moves to the hand, and every number
   in `weapons.zs` moves with it. Needs a `move_gun` tool (OBJ parts + the Rig vectors of that class). The same tool straightens
   the crooked guns (README "Not final").
2. Real parts for the three borrowed ones; measure the P38 and AA-12 magazines.
3. Then: true bullets, eject from the port, ballistics, alt fires, dual wield, voxels, UBQ integration (owner's order).

## Engine facts (QZD 17.3, commit 9afc750) learned the hard way
- **Left and right (test4, 2026-12-04, from the engine source).** hw_vrmodes.cpp GetWeaponTransform flips the LEFT controller's matrix
  left-right unless that hand's weapon has NOAUTOREVERSE: that flip is what turns the one right-hand mesh into a left hand. test3's
  hand had the flag, so the owner got a right hand on the left controller. Never put NOAUTOREVERSE on RSQBW_Hands.
- **HUD models need a NEGATIVE X scale.** The engine's model space is forward / up / LEFT and RenderHUDModel only rotates it, so at a
  positive X scale a HUD model is drawn left-right reversed. Every gun block was `Scale 100 100 100` from the first build: all 26 guns
  were drawn mirrored (MP40 cocking handle on the right) and a part in the off hand sat on the wrong side of the hand. Now -100.
- The engine's "left" (AttackDir / OffhandDir at angle + 90) comes back reversed for the flipped hand. RSQBW_Pose builds its frame from
  forward and up only (angle, pitch + 90 = the hand's up, rig-measured) and takes left = up x forward.
- CHECK RENDERS FROM ABOVE. A side view cannot tell a left hand from a right one or a mirrored gun from a true one (test3 was passed on
  side views). `qz_hmd "0.25 2.0 -0.55 -80 0 0"` looks straight down on the rig's rest pose.
- HUD model chain: hand matrix (metres, Y squashed by pixelstretch) -> scale 0.01 -> translate(0,5,30) -> MODELDEF scale -> offsets
  -> pivot/rotation -> bob translation -> rotate 90 Y. Metre OBJs at `Scale 100`, `Offset 0 -30 -5`: the OBJ origin is the controller.
- An MD3 hand at `Scale -1 1 1`, `Offset 0 -24 -10` and an OBJ at `Scale 100`, `Offset 0 -30 -5` share one frame (tools/handview.py).
- AttackAngle = view - 90 + hand yaw: NOT the barrel. Use `AttackDir(pm, pm.angle(+90), pm.pitch)`.
- One part per MODELDEF Model block. A sprite must appear in some actor's states (RSQBW_Sprites) before MODELDEF may name it.
- A fresh psprite layer has y 0 and tilts a HUD model 8 degrees: hand layers sit at WEAPONTOP with bAddWeapon off.
- psprite layers of a weapon that is neither ReadyWeapon nor OffhandWeapon are destroyed each tic.
- `Goto` in a base class binds to the base's label; use ResolveState(). Weapon.TryPickup needs a real sprite on Ready's first frame.
