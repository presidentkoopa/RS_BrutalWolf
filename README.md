<h1 align="center"><img src="docs/img/title.gif" alt="Brutal Wolf VR"></h1>

<p align="center"><b>Brutal Wolfenstein in VR, with every gun in your hands and every magazine in the other.</b><br>
<sub>RS Brutal Wolf VR Weapons (RSQBW) · build test27 · QuestZDoom 17.3 · not headset-confirmed yet</sub></p>

Project conceptualized, directed and coordinated by **PresidentKoopa**. All coding done by agentic **Claude**.

A VR weapon pack for ZioMcCall's **Brutal Wolfenstein - Part II v0.2** on **QuestZDoom 17.3**, built to the same
standard as [BD22 VR Reloaded](https://github.com/presidentkoopa/RSQ_BD_VR_Reloaded) and tied into the
[RSQ UBQ Series](https://github.com/presidentkoopa/RSQ_UBQSeries). Every one of Brutal Wolfenstein's 2D guns becomes a
real 3D gun built from separate parts: the bolt rides, the slide locks back, the cylinder swings out, the Drilling breaks
open. Damage, spread, pellets, fire rate and sounds stay Brutal Wolfenstein's own. Now you hold them.

<p align="center"><img src="docs/img/arsenal.png" alt="The arsenal: 23 hand-reload guns, two specials, two no-reload guns and three blades" width="100%"></p>

<p align="center"><sub>Every weapon in the pack, drawn side-on from its own meshes in <code>pk3/models/rs_bw</code>
(<code>tools/readme_art/</code>), magazines seated. Not a game screenshot.</sub></p>

**[Install](#install)** · **[The guns](#the-guns)** · **[Reloading](#reloading)** · **[Two guns](#two-guns)** ·
**[Shooting](#shooting)** · **[Doors and blades](#doors-blades)** · **[The Series](#the-series)** · **[Options](#options)** ·
**[Under the hood](#under-the-hood)** · **[Not yet](#not-yet)** · **[Credits](#credits)**

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="install"></a><img src="docs/img/h2_install.gif" alt="Install">

The current build is **test27**, in the RSQ UBQ Series repo at `weaponsets/BrutalWolf_VR/` (`RSQBW-test27.pk3`, with
`RSQBW-TestRoom.wad`). Load, in this order:

```
ZMC-BWIIv0.2.pk3  ->  RSQBW-test27.pk3  ->  any RSQ series pk3s
```

- **The test room:** add `RSQBW-TestRoom.wad` and start with `-warp 99 -skill 3`. You get every gun and a second of each.
- **Build it yourself:** zip the `pk3/` folder (leave out the `origin.txt` notes); `tools/rig/build.sh out.pk3` does it.
- Not confirmed in a headset yet, and netplay is untested.

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="the-guns"></a><img src="docs/img/h2_the-guns.gif" alt="The guns">

**28 guns and three blades.** The first build replaced Brutal Wolfenstein's 26 weapons; the Golden Luger, the blue
MP40, the Nebelwerfer and both Leichenfausts came after. **23 of them reload by hand**, and the rig's `allguns.py` checks every one of those 23
on test27.

| Slot | Guns |
|---|---|
| 1 | Fists, Knife, Axe, Spear of Destiny |
| 2 | Colt M1911, Walther P38, Luger P08, Golden Luger, .357 Revolver |
| 3 | MP40, blue MP40, Thompson M1A1, PPSh-41, StG 44, FG 42, BAR |
| 4 | Trench Gun, Browning Auto-5, M30 Drilling, AA-12 |
| 5 | Gewehr 43, M1 Garand, Karabiner 98k |
| 6 | MG 42, Gatling Gun |
| 7 | Panzerfaust, Panzerschreck, Nebelwerfer |
| 8 | Flammenwerfer, Tesla Gewehr |
| 9 | Leichenfaust 1944, Leichenfaust 1943 |

- **The Nebelwerfer** has six tubes. Rockets go in at the front, one at a time, and you can see them sitting in the
  tubes while any are loaded.
- **The Leichenfaust 1944** takes an energy cell pushed down into the top of its stock: 200 energy, 50 a shot. The
  1943 takes three of its own charges.
- **Brutal Wolfenstein's quick moves** are drawn in 3D too: the kick, the slide, the flip-off and the grenade toss use
  BD22 VR Reloaded's boot, fist and grenade models, and the quick knife and axe throw use this pack's knife and axe.

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="reloading"></a><img src="docs/img/h2_reloading.gif" alt="Reloading">

Each gun loads the way the real one does.

| How | Guns |
|---|---|
| **Magazine on a rail** | MP40, Thompson, PPSh-41 (drum), StG 44, FG 42 (from the side), BAR, Colt 1911, Walther P38, Luger P08, AA-12, G43, MG 42 (belt box), Tesla (battery), Leichenfaust 1944 (energy cell) |
| **En-bloc clip** (pings out empty) | M1 Garand |
| **Warhead or rocket** | Panzerfaust (from the front), Panzerschreck (from the back), Nebelwerfer (six tubes, one at a time) |
| **Rounds into a port** | Trench Gun and Auto-5 (shells), Kar98k (stripper clip, bolt open), .357 (cylinder swung out), M30 (barrels broken open) |
| **No reload** | Gatling (spinning barrels), Flammenwerfer |

**How it goes:**

1. **Drop the magazine:** press Reload, or grab it with the off-hand trigger and pull it down out of the gun.
2. **Take a new one:** squeeze the off-hand trigger away from the gun and a loaded magazine is in your hand. Its rounds
   come from your reserve. With nothing left you hear a dry click and read "No ... left".
3. **Seat it:** bring it up under the magwell, upright. It locks onto the rail; push it home.
4. **Cock it:** grab the charging handle, bolt or pump with the off-hand trigger and pull. Closed-bolt guns spring
   back by themselves. Pistols lock open when empty and drop shut on a fresh magazine. The MP40, PPSh, Thompson, BAR
   and MG 42 fire from an open bolt, so theirs stays back until the magazine runs dry.

**And:**

- **Shells, rounds and clips** go one handful at a time to the port: under the receiver on the Trench Gun and Auto-5,
  on top of the open bolt on the Kar98k. Swing the .357's cylinder out by grabbing it or with Reload; break the M30 the
  same way.
- **Dropped magazines** fall, bounce and lie there. One with rounds left goes back into your reserve when you walk
  over it.
- **With RSQ Tactical Rig loaded,** ammunition comes only from the rig's pouch (Rig Pouch Only, on).
- **Don't want it?** Turn **VR Reloading** off and the Reload button does a whole reload in one press.

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="two-guns"></a><img src="docs/img/h2_two-guns.gif" alt="Two guns">

- **18 guns can go in the off hand,** each with its own magazine: the four pistols, the six SMGs and automatic rifles,
  the G43 and Garand, the Auto-5, AA-12 and M30, the MG 42, the Gatling and the Tesla. Each one has its own switch on
  the Dual Wield page; all are on.
- **The Dual Wield key** puts a copy of the gun you hold in your off hand, or gives your hand back. Brutal
  Wolfenstein's own Dual key (C) does the same.
- **Needs A Second Gun** (on): the copy has to be found first. Pick up a gun you already carry and you have its pair.
  Reserve ammunition is shared.
- **The off gun's ammo shows bottom left,** beside your health, and the main gun's bottom right, as BD22 VR's VR Row
  does. Brutal Wolfenstein's own status bar can't see these guns, so the pack draws its own.
- **Left-handed play** (QuestZDoom's left-handed control schemes) puts the gun on the left controller.

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="shooting"></a><img src="docs/img/h2_shooting.gif" alt="Shooting">

- **True Bullets** (on): every hitscan becomes a round flying from the muzzle you see, one per pellet, drawn exactly
  as BD22 VR Reloaded draws them: Dakka's tracer dots, puff and sparks, every one an ordinary actor.
- **Ballistics** (Low): dust, sparks and chips that match the surface, with a table made for Brutal Wolfenstein's own
  textures.
- **Brass from the port:** each gun throws its case from its own ejection port.
- **Alt-fires:** fire selectors, slam fire on the Trench Gun, both barrels or the rifle barrel on the M30, and the
  Kar98k's rifle grenade.
- **Recoil** (on), per gun.

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="doors-blades"></a><img src="docs/img/h2_hands-on.gif" alt="Doors and blades">

- **Slide doors by hand.** Brutal Wolfenstein's doors are sliding doors. Put your free off hand on one, hold the grab
  button and move your hand: the door follows, from shut to fully open, and stays where you let go. A locked door asks
  for its key. Use still opens doors as before.
- **Knife, axe and the Spear of Destiny:** swing the controller to hit with Brutal Wolfenstein's own attack at the
  blade. The trigger thrusts straight ahead.
- **Punch with your empty off hand.** The punch is measured in your body's own frame, so walking and turning never
  set it off.

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="the-series"></a><img src="docs/img/h2_series.gif" alt="The Series">

The pack and the [RSQ UBQ Series](https://github.com/presidentkoopa/RSQ_UBQSeries) find each other by name; neither
needs the other. On test27, each series mod was run alone and all together with the pack: no script errors.

- **RSQ Tactical Rig:** the ammo pouch, and a holster table for every gun.
- **RSQ Gun Cards:** a magazine counter for each hand, and the fire-selector MODE line.
- **RSQ LaserSight:** a beam from each gun's real muzzle.
- **RSQ Wheel:** the magazine guns. **RSQ Score:** the M30 counts as a super shotgun. **RSQ Distance Grab:**
  grenade and axe pickups. **RSQ Visual Rewards:** shotgun hits.
- **RSQ Melee:** the pistol whip and butt strike are left to it.

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="options"></a><img src="docs/img/h2_options.gif" alt="Options">

**Options → Brutal Wolf VR Weapons**, also on Brutal Wolfenstein's own Options screen and Gameplay page. Laid out like
BD22 VR Reloaded's page, with the same section names:

- **Top:** VR Hands, Hand Skin Tone, HUD Ammo.
- **Reloading:** VR Reloading, Grab Ammo With (off trigger, grip or either), Magazine From (anywhere, or low at the
  hip), Rig Pouch Only, Shells Per Insert (1 to 4, default 2), Auto Slide Release (off).
- **Combat:** True Bullets, Ballistics, VR Punching, Slide Doors By Hand.
- **Weapons:** Alt-Fires, Recoil. **Bullets:** Two-Hand Grip. **Casings:** Cases From The Port.
- **Dual Wield** page: the switch, Needs A Second Gun, and the 18 guns one by one.
- **Test and Debug** page: Hip Pouch Depth, True Bullet Speed.

Everything is on except Auto Slide Release.

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="under-the-hood"></a><img src="docs/img/h2_under-the-hood.gif" alt="Under the hood">

No engine changes. Brutal Wolfenstein is DECORATE, so ZScript can't inherit from its guns: `handler.zs` swaps each one
for its VR gun by name, at run time. **4,028 lines of ZScript** in `pk3/zscript/rsqbw/`:

| File | Lines | What it does |
|---|---|---|
| `gun.zs` | 1,311 | The base of every gun. Each moving part is its own psprite layer with its own MODELDEF frame (body, magazine, action, extras, the round in your hand), moved in 3D by `ModifyBobLayer3D` |
| `ballistics.zs` | 560 | Impacts that match the surface (from BD22 VR's) |
| `weapons.zs` | 485 | The 28 guns: Brutal Wolfenstein's attack numbers, and rig numbers measured on the meshes |
| `dual.zs` | 313 | Dual wield, after BD22 VR's rule |
| `shotfx.zs`, `rounds.zs` | 427 | True Bullets and their look, taken from BD22 VR Reloaded |
| `hands.zs`, `holds.zs`, `swing.zs` | 320 | The off hand (BD22 VR's own way: a weapon that never fires, drawn on the off controller), how it holds each part, punches and swings |
| `doors.zs`, `melee.zs`, `drop.zs`, `hud.zs`, `ubq.zs`, `ports.zs`, `util.zs` | 609 | Doors by hand, blades, dropped magazines, the ammo HUD, the series' services, ejection ports, the maths |

- **`tools/`**: the model pipeline (importers, part splitters, `gen_modeldef.py`, `gen_holds.py`, `gen_ports.py`) and
  `tools/rig/`, the Linux test rig: `allguns.py` reloads every gun, `suite.sh` runs each series mod with the pack.
- **`testroom/`**: `make_room.py` builds the test room WAD.
- **`tools/readme_art/`**: this page's art (`arcade.py` is the Series' README kit; `gunshots.py` draws the guns from
  their own meshes).

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="not-yet"></a><img src="docs/img/h2_not-yet.gif" alt="Not yet">

- **Off-hand poses** are next ([NEXT.md](NEXT.md)): many holds on magazines, shells and clips are wrong, and the off
  hand needs a posed support grip on every gun and poses for riding the slide, pulling the bolt and working the pump.
- **Blocked:** the stick grenade (needs a model), and voxels (there is no Wolfenstein voxel pack).
- The state of things for the next session is in [HANDOFF.md](HANDOFF.md).

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="credits"></a><img src="docs/img/h2_credits.gif" alt="Credits">

- **Brutal Wolfenstein - Part II:** ZioMcCall.
- **Gun models:** Sketchfab authors, every one named with its licence in [pk3/CREDITS.txt](pk3/CREDITS.txt)
  (mostly CC-BY 4.0; the G43 and MG 42 are CC-BY-SA 4.0, the Spear of Destiny CC BY-NC 4.0). Nebelwerfer: "Launcher-X"
  by Vijaysarathi; Leichenfaust: "energy gun prototype (project c0r3)".
- **VR hands:** BD22 VR Reloaded's baked hand frames, fitted from Ermac's holds (Force Unleashed / Rusted Legacy, MIT).
- **True Bullets look:** Dakka by ijon (WTFPL), as ported in BD22 VR Reloaded.
- **QuestZDoom:** Team Beef.
- **Code** (ZScript, MODELDEF, tools): written by Claude for Radiant Silvergun (PresidentKoopa).
