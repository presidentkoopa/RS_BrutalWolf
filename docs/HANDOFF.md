# Handoff - RSQBW (2026-12-03, e## Done
- 26 weapons sourced (licences + NoAI checked), split into named parts, exported as metre-scale OBJ + PNG
  (`pk3/models/rs_bw/<weapon>/`), re-seated at the grip (`tools/prep_rigs.py`), MODELDEF generated
  (`tools/gen_modeldef.py`). Build: `tools/build_rsqbw.sh <out.pk3> [weapon...]`.
- Reload core `pk3/zscript/rsqbw/gun.zs`: feeds MAG / PORT / DIRECT, actions NONE / OPEN / CLOSED /
  MANUAL / BREAK, slide lock, en-bloc ejection, consumable warheads, spin barrels. Guns in
  `weapons.zs`, melee in `melee.zs`, BWolf swap in `handler.zs`, options in MENUDEF/CVARINFO.rsqbw.
- Rig: every gun selects, fires with BWolf's numbers and reloads, with BWolf's DECORATE/ZScript loaded
  (`/home/claude/work/bwtext.pk3`, text lumps only). Test build sent to the owner: RSQBW-test2.pk3.

## Waiting on
- Owner's Quest test: grip position and scale in hand, magazine rail feel, pouch, trigger/grip buttons,
  which button gives the reload command on his bindings.

W_MP40.

## Engine facts (QZD 17.3, commit 9afc750) learned the hard way
- HUD model chain: hand matrix (metres, Y squashed by pixelstretch) -> scale 0.01 -> translate(0,5,30)
  -> MODELDEF scale -> offsets -> pivot/rotation -> **bob translation** -> rotate 90 Y.
  With metre OBJs at `Scale 100` the bob translation is metres: X right, Y up, Z back.
  `Offset 0 -30 -5` puts the OBJ origin on the controller.
- AttackAngle = view - 90 + hand yaw: NOT the barrel. Use `AttackDir(pm, pm.angle(+90), pm.pitch)`
  for forward/left; up = f x l (z un-squashed by pixelstretch first).
- One part per MODELDEF Model block: a block draws ALL its models on every frame it lists.
- Weapon.TryPickup validates the Ready state's first frame: it needs a real sprite (TNT1 is fine).
- `Goto` in a base class binds to the base's label; use ResolveState() to reach the subclass's.
- psprite layers of a weapon that is neither ReadyWeapon nor OffhandWeapon are destroyed each tic.

## Next
- Fix whatever the Quest test shows (one change to grip/scale fixes all 26).
- Unverified on the rig: melee swings, M30 barrel tip direction, Gatling spin, knife not visible in its frame.
- Placeholder parts: P38/AA-12 mags placed by eye, Kar98k round = revolver round, MG42 belt box = Gatling box,
  Panzerschreck rocket = slimmed Panzerfaust warhead.
- More of the BD22-style options (dual wield per gun, casing models, two-hand grips, scopes).
- Fictional BWolf weapons (Leichenfaust, Nebelwerfer, C.U.M. rifle) from existing parts; Blue MP40.
- UBQ: RSQ_Hands as off hand when present, TacticalRig pouch service, layers via RSQ_Layers.
- Posed hands (deferred by the owner).
