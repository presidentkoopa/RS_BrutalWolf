# RS Brutal Wolf VR Weapons (RSQBW)

VR weapons for ZioMcCall's **Brutal Wolfenstein - Part II v0.2** on **QuestZDoom 17.3**.
Real 3D guns built from separate parts, reloaded by hand.

Load order: `Brutal Wolfenstein` then `RSQBW.pk3`.

## Status
All 26 Brutal Wolfenstein weapons are replaced by 3D, part-built VR versions (BWolf's own damage,
spread, pellets, puffs, fire rates, sounds and casings). Each reloads by hand:

| Reload | Weapons |
|---|---|
| magazine on a rail | MP40, Thompson, PPSh-41 (drum), StG 44, FG 42 (side), BAR, Colt 1911, Walther P38, Luger P08, AA-12, G43, MG 42 (belt box), Tesla (battery) |
| en-bloc clip (pings out empty) | M1 Garand |
| warhead / rocket | Panzerfaust (front), Panzerschreck (rear) |
| rounds into a port | Trench gun, Auto-5 (shells), Kar98k (stripper clip, bolt open), .357 (cylinder swung out), M30 (barrels broken open) |
| action | open bolt: MP40, PPSh, BAR - closed bolt/slide: StG, FG, AA-12, Auto-5, 1911 and Luger lock back - bolt/pump: Kar98k, trench gun |
| no reload | Gatling (spinning barrels), flamethrower - knife, axe, spear (swing to hit) |

## How to reload
- **Drop the magazine:** reload button. Or grab the magazine with the off-hand trigger and pull it down out of the gun.
- **New magazine:** squeeze the off-hand trigger: a loaded magazine comes out of the pouch (rounds come from your 9mm reserve). Keep holding the trigger.
- **Insert:** bring the magazine up under the magwell, upright; it locks onto the rail, push it home.
- **Cock:** grab the charging handle (left side) with the off-hand trigger and pull it back. The MP40 fires from an open bolt: it stays back until the magazine runs dry.
- Dropped magazines with rounds left go back into your reserve when you walk over them.
- **Shotguns, revolver, Kar98k:** squeeze for a handful of shells/rounds and touch them to the loading port (trench gun / Auto-5 under the receiver; Kar98k top of the open bolt; revolver: swing the cylinder out by grabbing it or with the reload button; M30: grab the barrels or press reload to break it open).
- **Bolt / pump:** grab and pull back, push forward. Slides and bolts on closed-bolt guns spring back by themselves; pistols lock open when empty and drop shut on a fresh magazine.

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
