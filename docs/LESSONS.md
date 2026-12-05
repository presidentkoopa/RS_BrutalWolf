# Lessons from RSQBW (read before starting the next VR weapon set)

Every one of these cost the owner a wasted build.

1. **BD22 VR Weapons (`RSQ_BD_VR_Reloaded`) is the worked example. Read its code before writing any system.**
   Punching, fists, off hand, reload zones, options menu: all already solved there, with the reasons in comments.
   - Punch / swing detection: port `src/zscript/rsq/fists.zs` `RSQ_FistHand` (hand measured in the body's frame, forward jab,
     re-arm, jump guard). Measuring hand speed in the world makes walking and turning read as punches. (`pk3/zscript/rsqbw/swing.zs`)
   - Free off hand is a fist. Reload zones: 8 cm capture, 12 cm leave, 60 degree tilt.
2. **Check every source model against the real gun before building on it**: left, right and top views, at a size where
   parts can be seen (`tools/audit.py`, `tools/closeup.py`).
   - Is anything missing (the P38 had no barrel)? Is the model a display piece (field-stripped, slide drawn back, bolt cocked)?
   - Is each moving part at REST in the mesh (slide / bolt fully forward)? The game pulls it back from there. P38 slide and
     Thompson bolt were stored pulled back.
   - Does the handle you grab ride with the part that moves (Colt front sight, G43 and StG 44 charging handles did not)?
   - Is it the real size (overall length and height against the real weapon's figures)?
   - Keep the downloaded source files. Never delete geometry "by box".
3. **Test on the real mod, in the rig, before the first delivery**, and say up front what the rig cannot show.
4. **Renders can lie about left and right.** Check hands and magazines from above as well as from the side.
5. **One complete build, not a string of partial ones.** Weapon switching, racking, lock-back and the options menu are part of
   "VR reloading", not extras.
6. **Slide / bolt travel direction follows the gun's own rails**, not the controller's forward axis (pistols sit raked a few degrees).
7. Plain words with the owner. No telling him a file he was just handed has not been seen in the headset.
8. **PBR textures**: a model's steel base colour is light grey and relies on reflections. This engine draws the colour as it is, so
   darken the metal (metallic map) on import or the gun looks like bare aluminium (`tools/import_bar.py`).
9. **Importing a replacement model**: `tools/import_p38.py` / `import_bar.py` are the pattern (glbload.py, pieces by position, mirror
   check against the real gun's left-side controls, life size, rig numbers printed). Keep the source .glb in `tools/src_models`.
10. **Rig tests must be able to fail.** The first walking-punch test passed on the broken build too, because `+forward` does nothing in
    the rig; moving the pawn with `warp` reproduced the fault (18 punches) and proved the fix (0).
