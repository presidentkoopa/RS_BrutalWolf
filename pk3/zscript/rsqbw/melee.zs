// Melee: knife, axe, Spear of Destiny. Swing the controller: a fast enough swing hits with
// Brutal Wolfenstein's own attack actor at the blade, along the swing. The trigger thrusts
// (the same attack straight ahead), as BWolf's fire button does.

class RSQBW_Melee : RSQBW_Gun abstract
{
	Name rHit;			// BWolf attack actor
	Vector3 rBlade;		// blade point, gun frame
	double rSwing;		// metres per second to count as a swing
	Sound sSwing;
	int cool;
	Vector3 bladeOld;

	override void DoEffect()
	{
		let pm = PlayerPawn(Owner);
		if (!pm || !pm.player || pm.player.ReadyWeapon != self || !rigReady) { Super.DoEffect(); return; }
		Super.DoEffect();
		Vector3 blade = gp.ToWorld(rBlade);
		Vector3 d = RSQBW_Util.ToMetric(blade - bladeOld);
		double speed = d.Length() * TICRATE;
		bool fresh = bladeOld != (0, 0, 0);
		bladeOld = blade;
		if (cool > 0) { cool--; return; }
		if (fresh && speed > rSwing) Strike(pm, blade, blade - RSQBW_Util.ToUnits(d));
	}

	void Strike(PlayerPawn pm, Vector3 blade, Vector3 from)
	{
		class<Actor> hit = RSQBW_Util.ClsActor(rHit);
		if (!hit) return;
		Vector3 dir = blade - from;
		double ang = atan2(dir.y, dir.x);
		double pit = -atan2(dir.z, dir.xy.Length());
		let a = Spawn(hit, from, ALLOW_REPLACE);
		if (!a) return;
		a.target = pm;
		a.angle = ang;
		a.pitch = pit;
		a.Vel3DFromAngle(max(a.Speed, 20), ang, pit);
		pm.A_StartSound(sSwing, CHAN_WEAPON);
		cool = 8;
	}

	States
	{
	Shoot:
		#### # 1
		{
			let w = RSQBW_Melee(invoker);
			let pm = PlayerPawn(self);
			if (w && pm)
			{
				Vector3 tip = w.gp.ToWorld(w.rBlade);
				w.Strike(pm, tip + w.gp.f * -8, tip);
				w.cool = 0;
			}
			return A_RSQBWWait();
		}
		Goto ReadyLoop;
	}
}

class RSQBW_Knife : RSQBW_Melee
{
	Default { Weapon.SlotNumber 1; Weapon.SelectionOrder 3000; Tag "Knife"; }
	override void SetupRig()
	{
		RigAmmo('BWKnifeAndMelee', 'None', 'None', 'RQKN', 0);
		rFeed = F_DIRECT; rAuto = true; rTics = 10;
		rHit = 'KnifeAttack'; rBlade = (0.2, 0, 0); rSwing = 2.2; sSwing = "Knife/Swing";
		rKick = 0;
	}
	override bool CanShoot() { return true; }
}

class RSQBW_Axe : RSQBW_Melee
{
	Default { Weapon.SlotNumber 1; Weapon.SelectionOrder 3100; Tag "Axe"; }
	override void SetupRig()
	{
		RigAmmo('BWAxe2', 'None', 'None', 'RQAX', 0);
		rFeed = F_DIRECT; rAuto = true; rTics = 14;
		rHit = 'AxeAttack'; rBlade = (0.30, 0, 0.11); rSwing = 2.5; sSwing = "weapons/gswing";
		rKick = 0;
	}
	override bool CanShoot() { return true; }
}

class RSQBW_Spear : RSQBW_Melee
{
	Default { Weapon.SlotNumber 1; Weapon.SelectionOrder 3200; Tag "Spear of Destiny"; }
	override void SetupRig()
	{
		RigAmmo('BWSOD', 'SpearAmmo', 'None', 'RQSD', 0);
		rFeed = F_DIRECT; rAuto = true; rTics = 12;
		rHit = 'SoDMelee'; rBlade = (1.1, 0, 0); rSwing = 2.0; sSwing = "weapons/gswing";
		rKick = 0;
	}
	override bool CanShoot() { return true; }
}

// Bare hands: the gun hand as a fist (BD22 VR Weapons' hand mesh). Swing it to punch with Brutal Wolfenstein's own punch
// (MeleeStrike2). Handed to every VR player by the handler; slot 1.
class RSQBW_Fists : RSQBW_Melee
{
	Default { Weapon.SlotNumber 1; Weapon.SelectionOrder 3300; Tag "Fists"; +WEAPON.CHEATNOTWEAPON +INVENTORY.UNDROPPABLE +INVENTORY.UNTOSSABLE }
	override void SetupRig()
	{
		RigAmmo('None', 'None', 'None', 'RQFS', 0);
		rFeed = F_DIRECT; rAuto = true; rTics = 12;
		rHit = 'MeleeStrike2'; rBlade = (0.02, 0.014, -0.043); rSwing = 2.5; sSwing = "fstatk";	// the knuckles; 2.5 m/s as BD22 VR
		rKick = 0;
	}
	// swing to punch: the trigger throws no canned punch (BD22 VR's "No Trigger Punch")
	override bool CanShoot() { return false; }
}
