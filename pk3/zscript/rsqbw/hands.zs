// RSQBW_Hands: the empty off hand. QuestZDoom draws every psprite layer whose caller is the
// off-hand weapon at the off controller, so a part the off hand holds is a layer of this weapon.
// It never fires and is never selected from a slot. (Posed hand meshes come later.)

class RSQBW_Hands : Weapon
{
	RSQBW_Gun gun;

	Default
	{
		Weapon.SelectionOrder 99999;
		Weapon.AmmoUse1 0;
		Weapon.BobRangeX 0;
		Weapon.BobRangeY 0;
		Tag "Hands";
		+WEAPON.OFFHANDWEAPON
		+WEAPON.NOAUTOREVERSE
		+WEAPON.CHEATNOTWEAPON
		+WEAPON.AMMO_OPTIONAL
		+WEAPON.ALT_AMMO_OPTIONAL
		+WEAPON.NOALERT
		+WEAPON.NOAUTOAIM
		+WEAPON.NOAUTOFIRE
		+INVENTORY.UNDROPPABLE
		+INVENTORY.UNTOSSABLE
	}

	override Vector3, Vector3 ModifyBobLayer3D(Vector3 t, Vector3 r, int layer, double ticfrac)
	{
		if (layer == RSQBW_Gun.L_HELD && gun) return t + gun.HeldTranslation(), r;
		return t, r;
	}

	States
	{
	Select:
		TNT1 A 1 A_Raise(99);
		Wait;
	Deselect:
		TNT1 A 1 A_Lower(99);
		Wait;
	Ready:
		TNT1 A 1 A_WeaponReady(WRF_NOFIRE | WRF_NOSWITCH);
		Loop;
	Fire:
		TNT1 A 1;
		Goto Ready;
	Spawn:
		TNT1 A -1;
		Stop;
	Part:
		#### # -1;
		Stop;
	}
}
