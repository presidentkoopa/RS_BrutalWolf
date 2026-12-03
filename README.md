# RS Brutal Wolf VR Weapons (RSQBW)

VR weapons for ZioMcCall's **Brutal Wolfenstein - Part II v0.2** on **QuestZDoom 17.3**.
Real 3D guns built from separate parts, reloaded by hand.

Load order: `Brutal Wolfenstein` then `RSQBW.pk3`.

## Status
| Weapon | State |
|---|---|
| MP40 | playable: physical magazine + bolt |
| others (25) | meshes split and exported, reload rigs in progress |

## How to reload (MP40)
- **Drop the magazine:** reload button. Or grab the magazine with the off-hand trigger and pull it down out of the gun.
- **New magazine:** squeeze the off-hand trigger: a loaded magazine comes out of the pouch (rounds come from your 9mm reserve). Keep holding the trigger.
- **Insert:** bring the magazine up under the magwell, upright; it locks onto the rail, push it home.
- **Cock:** grab the charging handle (left side) with the off-hand trigger and pull it back. The MP40 fires from an open bolt: it stays back until the magazine runs dry.
- Dropped magazines with rounds left go back into your reserve when you walk over them.

## Options (console)
- `rsqbw_grabbutton` 0 trigger (default) / 1 grip / 2 either
- `rsqbw_vrreload` 0 = the reload button does a whole reload in one press
- `rsqbw_pouch` 0 anywhere (default) / 1 low: reach to the hip
- `rsqbw_pouchdrop` how far below your eyes (metres) the off hand must be to reach the pouch (0.35)

## How it works
Every moving part is its own psprite layer with its own MODELDEF frame; ModifyBobLayer3D moves it.
A part in the off hand is a layer of the off-hand weapon (`RSQBW_Hands`), which QuestZDoom draws at the
off controller. The hand frames come from `AttackDir`/`OffhandDir` (the very matrix the HUD model is
drawn and fired with). See `docs/HANDOFF.md`.

Credits: `pk3/CREDITS.txt`.
