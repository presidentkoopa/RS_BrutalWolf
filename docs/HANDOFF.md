# Handoff - RSQBW (2026-12-03)

## Done
- 26 weapons sourced (licences + NoAI checked), split into named parts, exported as metre-scale OBJ + PNG
  (`pk3/models/rs_bw/<weapon>/`). Tools in `tools/` (Blender 5 bpy module, run with `python3 -I`).
- Reload core (`pk3/zscript/rsqbw/gun.zs`) + MP40, tested on the Linux QZD 17.3 rig (freedoom2 + stub
  BWolf ammo, then with BWolf's real DECORATE/ZScript text lumps): drop, pouch, rail insert, seat, bolt,
  fire (4 tics/shot like BWolf), MP40 pickup/give swapped to RSQBW_MP40.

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
- Hardware check of the MP40 on Quest (grip offset, pouch height, trigger feel).
- Closed-bolt/slide guns (pistols, StG44, FG42, G43, BAR, Thompson, PPSh) on the same core.
- Tube shotguns, break-action M30, revolver cylinder, Kar98k bolt + rounds, Garand clip, MG42 cover,
  Panzerfaust/Panzerschreck, Gatling, flamethrower, Tesla, melee.
- UBQ: RSQ_Hands as off hand when present, TacticalRig pouch service, layer allocation via RSQ_Layers.
- Hands (posed) - deferred by the owner.
