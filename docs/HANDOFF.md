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

## test9 / test10 (2026-12-04): the meshes checked against the real weapons
- The owner found the Walther P38 had NO BARREL. The source model is a field-stripped display; the first build deleted what lay
  beside the pistol (the barrel) and stood an oversized magazine in the grip by eye. `tools/fix_p38.py`: barrel and front sight
  built to the real proportions (the source file was not kept), magazine scaled x0.80, put on the grip's axis, centred.
- `tools/audit.py`: every gun from the side with its parts coloured, for a check against the real weapon. Found and fixed
  (`tools/meshops.py`): Colt 1911 rear sight, front sight, spring plug, firing-pin stop and extractor were on the frame, not the
  slide (they did not move with it); Kar98k trigger was part of the bolt (it moved with it); PPSh-41 drum was turned 90 degrees
  (edge-on from the side); Panzerfaust was 136 cm long, the real one 104.5 (scaled x0.77, numbers with it).
- Overall lengths of the others match the real weapons to within a few cm (audit sheet titles).
- Right side and top checked too (`tools/audit.py <prefix> right|top`). Luger: two frame pieces at the front were part of the toggle
  (moved back to the body). Nothing else found. Not separate pieces in their meshes, so they do not move with the bolt: the StG 44's
  and BAR's left-side charging handles. The PPSh drum's cover side is a guess.

- P38 slide (2026-12-04, found by the owner): the source model had its slide drawn back 4.6 cm (locked open) and the first barrel was
  built around that. Slide moved forward along its rails to the frame front, barrel moved with it, firing-pin pieces #12/#17 moved from
  body to slide, whole pistol scaled x0.850 to the real 21.6 cm (it was 1.2x too big once closed). RigMag / RigAction re-derived.
  Backup of the parts before this: not in the repo. The magazine is still the x0.80 one (9.9 cm; real is about 12).

- 2026-12-04 evening (test12): punch / blade swing detection replaced with BD22's body-frame detector (`swing.zs`; the owner got a punch on
  every step). Blade trigger thrust was aimed backwards: fixed. Thompson bolt moved 9.9 cm forward to closed (source had it cocked) and now
  travels 9.9 cm along its slot; G43 charging handle + carrier top plate and StG 44 charging handle moved onto their bolts; Colt slide travels
  along its rails. Rest-position check of every action part done with `tools/closeup.py`: the others are forward in their meshes.
  BAR left handle is not a separate piece. P38: the owner rejected the built barrel; a replacement model is to be chosen by him. See docs/LESSONS.md.

- 2026-12-04 night (test13): P38 replaced with the owner's model (CGenesis, CC-BY, tools/src_models/walther_p38_cgenesis.glb) by
  `tools/import_p38.py` (python3 -I). `tools/fix_p38.py` and the DavidFalke P38 are retired. Colt slide direction put back to straight
  (its slide is level; the tilt reading was wrong). The owner's second file (VistaPrime "P38", low poly) is not used.

- test14: `testroom/` (RSQBW-TestRoom.wad, map RSQROOM: every weapon, reserves kept full). Punch test now real: the rig cannot walk
  (+forward does nothing), so the pawn is moved with `warp` 8 units a tic: test11 threw 18 punches, test14 throws 0, two real jabs give 2.
  swing.zs also restarts its history when the pawn's step changes by more than 3 units in a tic (dead stop, teleport).
  Every gun's length is within 3% of the real weapon's (MP40 is modelled stock-out).

- test15 (2026-12-04 late):
  - Eject from port: `tools/gen_ports.py` -> `ports.zs` (rEject / rEjectMode / rMuzzle per gun, check sheet with an output prefix);
    `RSQBW_Gun.Eject()` spawns Brutal Wolfenstein's own casing actor at the port (right / left P38 / up Luger, PPSh / down MG 42, Gatling).
    Kar98k and trench gun throw the case when the bolt / pump comes back (they threw none before). Option `rsqbw_eject`.
    Rig: `tools/rig/ejecttest.py` (15 self-loaders: casing at the port, right way out); manual guns checked by hand in the rig.
  - True Bullets: `rounds.zs`, a port of BD22's RSQ_PlayerRound (hitscan cancelled, a round flies from the muzzle and delivers the
    original hitscan on arrival). `sv_rsqbw_true_bullets` (on), `sv_rsqbw_round_speed` (80). Rig: round starts at rMuzzle, target takes the
    gun's damage through BWolf's puff, credited to the player; 7 rounds for the trench gun's 7 pellets.
  - BAR replaced with the owner's model (Connor S. Nielsen, CC-BY) by `tools/import_bar.py`; bolt.obj is the charging handle (left side),
    travel 11.7 cm; no bolt is modelled (the port is a painted recess); steel darkened from the PBR base colour.
    `rHandleStays` (BAR, MG 42): the cocking handle does not ride the bolt, it rests forward.
  - Kar98k round.obj is now a five-round stripper clip from the owner's Kar98k model (Harri Snellman, CC-BY), `tools/import_k98clip.py`.
    The rifle itself is still the buh-late model.
  - Gatling spin axis checked against the barrel cluster (matches).

- test16 (2026-12-05, owner's answers): BAR bipod removed; BAR bolt built into the open ejection port (carrier.obj, frame D, `X_BOLT`
  / `rCarrierTravel`: back while cocked, forward when not and on each shot); Kar98k keeps the buh-late rifle, clip only from Snellman.
  Dropped from the plan by the owner: running alongside BD22 (never a goal). UBQ integration is still a later item.
  Still needs models from the owner: MG 42 belt box + loose belt, Panzerschreck rocket.

- test17 (2026-12-05): the last borrowed parts are gone.
  - Panzerschreck rocket: RPzB Gr. 4322 from the owner's print model (diakon22789, CC-BY), `tools/import_ps_rocket.py`: each turned part
    re-turned from its own profile at 20 sides (34,040 -> 5,176 triangles), fins kept, painted from a palette (the model has no colours).
    It now sits on the launch tube's fitted axis (L -0.65, U 13.8); the old rocket sat 2.5 cm low. RigMag moved to match.
  - MG 42: belt.obj is the gun's OWN olive drum (20 islands that were static in body.obj) plus four 7.92 mm rounds on links across the feed
    tray, from the owner's DavidFalke belt-box model (`tools/import_mg42_belt.py`; one round + link lifted out and laid four times; painted
    from a palette). The drum goes on from the left (RigMag rail (0,-1,0)); the grey Gatling box is gone. Cover strip island moved to cover.
    The owner's ammo cans themselves are not used (his call: "don't you have a drum").
  - A `pip install` of a mesh simplifier was refused by the session's permission check, so nothing was installed: the rocket is re-turned
    by our own code instead.

- test18 (2026-12-05):
  - Left-handed play: the gun on the left controller is drawn mirrored, so its frame is now built mirrored too (`RSQBW_Pose.SetFrom(...,
    mirrored)`, `RSQBW_Util.Lefty()` = vr_control_scheme >= 10) and the off hand's points are not mirrored. Rig: `LEFTY=1` on any drive
    test runs the mirror image; all 21 reloads and 13 actions pass both ways (test17 could not swap the MG 42 / FG 42 left-handed).
    Not done for left-handers: a held MG 42 drum shows mirrored in the right hand.
  - `tools/rig/allguns.py` now needs the new magazine actually caught on its rail (held 2) to pass.
  - Hand Skin Tone (`rsqbw_hand_tone`, BD22's 17 tones, hand models moved to model slot 7) and a Two-Hand Grip row (the engine's own).
  - Enhanced ballistics: `ballistics.zs`, BD22's RSQ_Ballistics with its BD22-only parts removed (`sv_rsqbw_ballistics` 0/1/2, RQBWSURF
    lump, debris chips in models/rs_bw/debris). The surface list is Doom's texture names; Wolfenstein textures fall back to concrete.
  - Alt-fires (`rsqbw_altfire`, secondary trigger): fire selector on StG 44, FG 42, Thompson, PPSh-41; BAR fast / slow; M30 both barrels;
    trench gun slam fire. Rig-checked: StG 4 shots then 1 after the selector; M30 2 -> 0; BAR 5 fast, 2 slow in 20 tics; trench gun fires as
    the pump closes with the trigger held.
  - Not committed (a push was refused by the session's permission check after test16; the owner has to ask for it again).

- test19 (2026-12-05), alt-fires as the owner chose them, and dual wield:
  - Alt-fires kept: fire selector (StG 44, FG 42, Thompson, PPSh-41), trench gun slam fire, M30 both barrels. Removed: BAR fast / slow.
    Added: M30 rifle barrel (secondary trigger alone; one round from the Mauser reserve, loaded as the gun is shut or picked up; both
    triggers within 4 tics = both shotgun barrels) and the Kar98k rifle grenade (`BWPlayerGranate`, `BWGrenadeAmmo`, 2.2x throw speed).
    Rifle butts / pistol whips are left to RSQ Melee (owner).
  - Dual wield (`dual.zs`): `RSQBW_Off_*` copies of the 18 guns Brutal Wolfenstein itself pairs; `netevent rsqbw_dual` (key under
    Customize Controls) puts the copy of the held gun in the off hand or takes it away; a different main gun ends it. A copy takes its
    pose and trigger from the off controller (BT_OFFHANDATTACK) and draws its parts on layers +30. With two guns each reloads by
    pointing it at the ground and pulling its trigger (QuickReload). True Bullets and casings work for the off gun.
    Rig: both MP40s fire, the off one reloads by gesture (29 -> 32), switching to the Colt gives the hand back.
    Not done: per-gun on/off list, a second-pickup rule (the copy is free), the off gun's HUD count.
  - Steel darkened on MP40, FG 42 and M30 textures (`tools/darken_steel.py`; PBR base colours, as the BAR).
  - One engine crash (signal 11) was seen once on entering the test room, with the first skin-tone code, which re-applied the model skin
    every second. That code now touches the model only when the tone changes; 8 further loads did not crash. Cause not proven.
  - Still to do from the owner's list: VR throwing (needs a stick-grenade model), voxels, UBQ integration.

  - UBQ integration, first part (`ubq.zs`, `RSQTRFIT.rsqbw`): `RSQBW_LaserMuzzleService` (RSQ LaserSight: each gun's rMuzzle; LaserSight
    draws only the DOT for a gun it has no measured beam row for, so a beam needs rows in LaserSight itself), `RSQBW_GunModeService`
    (RSQ Gun Cards' MODE line: SEMI / AUTO, RIFLE / SHOT on the M30), and the Tactical Rig's holster table for all guns and off-hand
    copies (`tools/make_rsqtrfit.py`, the rig's own measure_pickups.py on each gun's whole world model). Rig: the pack loads with
    RSQ_LaserSight, RSQ_GunCards and RSQ_TacticalRig and the laser dot shows. Holstering, the card and RSQ Melee / Grenade are unchecked.
  - Voxels, looked into: BD22's voxels are an external voxel pack lent to pickups by category (voxels.zs). Brutal Wolfenstein ships none,
    and the RSQBW weapon pickups are already 3D models; ammo, health and treasure stay sprites until there is a Wolfenstein voxel pack.
  - Full run on this build: 21 reloads, 13 actions, 15 casing checks pass; 5 guns re-checked left-handed; no crash in about 55 runs.

- test20 (2026-12-05):
  - Test room: Brutal Wolfenstein clears the episode list and uses its own menu, so the room's episode never showed. The wad now also
    carries the room as map BWTEST: New Game > Test map starts in it. Command line: `+skill 2 +map RSQROOM`. The room hands out the
    second gun of every pair too. `level.ChangeLevel` from a handler at map start did nothing (tried twice): removed.
  - Surfaces: `RQBWSURF.txt` now names about 1000 of Brutal Wolfenstein's own textures (wood, brick, metal, dirt/rock, glass, liquids),
    sorted by `tools/bw_surfaces/classify.py` (name rules, then mean colour) and checked on contact sheets (`sheet.py`); the rest is
    stone = concrete. Rules are `any` (BW's maps put any texture on walls and floors).
  - Garand: body, bolt and clip moved 0.83 cm right (the bounding box had been centred with the op-rod handle in it); muzzle now L 0.
  - Left-handed MG 42 drum: an un-mirrored held copy (`belt_hl.obj`, frame G, `rHeldHanded`), seen on the rig.
  - Dual wield: `sv_rsqbw_dual_second` (on): the second gun has to be picked up (a pickup of a gun already carried gives the copy,
    `RSQBW_Gun.HandlePickup` -> `RSQBW_Dual.Second`). Rig: key refused with one MP40, works after a second.
  - Rig, real mod: 21 reloads; Garand + MG 42 actions, Garand casings, both left-handed. Not committed.

- test21 / test22 (2026-12-05): the crash, and the RSQ series (owner: "get this working with the RSQ series before anything else")
  - CRASH at map start (owner's report, PC, MAP99; seen under gdb on the rig as AF_AActor_AttackDir -> address 0): AttackDir /
    OffhandDir are function pointers the engine fills in when it first draws a VR frame. A tic before that = a null call.
    `gun.zs` DoEffect and `hands.zs` Punch now return while `!pm.OverrideAttackPosDir`. Rig: about 1 load in 3 crashed with four
    loads running at once; none in 60+ since.
  - Test room start: `+map` on the command line does nothing (Brutal Wolfenstein's TITLEMAP takes over). The wad carries the room as
    MAP99 too: `-warp 99 -skill 3`. Also as BWTEST (New Game > Test map).
  - Layers: RSQ LaserSight owns 2140 / 2141, which were our magazine and bolt (they vanished). Ours: 2150-2152 (+30 off gun);
    the hand 2200 and its held part 2201, the series' FREEHAND / HANDMAG.
  - The series knows a VR weapon pack by BD22 VR Reloaded's names (its other weapon sets carry them): the empty off hand is class
    `RSQ_Hands` (was RSQBW_Hands) on layer 2200, closed fist in state `AmmoH` (RSQ Melee punches with it; our own off-hand punch
    stands down when class RSQML_Sim exists), and `RSQ_BD22OffhandService` (main.of / off.of / is.off / equip). `Fist` is replaced
    by RSQBW_Fists (the Wheel's fist card), fists SelectionOrder 3700 (Tactical Rig's EmptyHand = highest in slot 1).
  - Dual wield is BD22 VR's rule now (`dual.zs`): owning a gun = its main class; the version for a hand is put there every tic
    whatever moved it (`Versions`; the Rig flags the main class bOffhandWeapon, the Wheel picks either); with ONE of a gun its
    loaded state follows it between versions (`Carry`, `stateOnCopy`) and the hand it left gets fists / hand; both hands at once
    needs a second (`second`, set by picking up a gun already carried; `sv_rsqbw_dual_second`). Different guns in each hand are fine.
  - Rig, real mod: each of 22 series mods alone and all 22 together load and the MP40 fires; Wheel test commands (wr_test_cards,
    wr_test_pick) put off / main / fist where asked; Tactical Rig rsqtr_holster / draw / holster_off / draw_off work and the drawn
    off gun fires; RSQ Grenade quick throw works; LaserSight dot shows. RSQ_GunBonsaiVR does not compile without its base mod.
    `tools/rig/suite.sh`, `punchtest.py`; probe: `netevent bweq_<class> <hand>`.
  - Options: also on Brutal Wolfenstein's own Options list (AddListMenu "BWMenu") and its Gameplay page.
  - MG 42 steel darkened; the off gun no longer writes the shared HUD counter.
  - OWNER'S LIST, NOT DONE (after the series): missing and repeating sounds; M30 barrels drop through the stock when opened; two
    sprite weapons (Brutal Wolfenstein's own BWKick / BWGrenadeX / BWQuickKnife / BWAxe quick actions are still sprites; no RSQBW
    version of GoldenP08, BLUEMP40, BWCUM, BWKar98Classic, NebelWerfer, Leichenfaust); controls; the options menu measured against
    BD22 VR's (MENUDEF.rsq); doors that slide sideways instead of lifting.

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
