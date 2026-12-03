// MP40 (model: Moony_State, CC-BY). Open bolt, 32-round stick magazine, left-side charging handle.
// Fires like Brutal Wolfenstein's MP40: 20 damage, 3/3 spread, HITPUFF, tracer, 9mm casing.

class RSQBW_MP40 : RSQBW_Gun
{
	Default
	{
		Weapon.SlotNumber 3;
		Weapon.SelectionOrder 700;
		Weapon.UpSound "MP40R3";
		Inventory.PickupSound "SMGPCK";
		Inventory.PickupMessage "Picked up a Machine Pistole 1940(SLOT 3)";
		Obituary "%o was shot down by %k's MP40.";
		Tag "Machine Pistole 1940";
	}

	override void SetupRig()
	{
		rReserve = '9mmMag';
		rLoaded = 'MPAmmo';
		rSprite = 'RQMP';
		rMagCap = 32;
		rMagTop    = (0.3205, 0.002,  0.101);
		rMagBottom = (0.3205, 0.002, -0.129);
		rMagGrab   = (0.3205, 0.002, -0.070);
		rMagRail = (0, 0, 1);
		rMagRailLen = 0.10;
		rBoltGrab = (0.262, 0.036, 0.117);
		rBoltAxis = (-1, 0, 0);
		rBoltTravel = 0.085;
		rOpenBolt = true;
		sMagOut = "MP40R1";
		sMagIn = "MP40R2";
		sBoltBack = "MP40R3";
		sBoltFwd = "MP40R3";
		sDry = "weapons/empty";
		rKick = 0.014;
	}

	States
	{
	Spawn:
		RQMW A -1;
		Stop;
	Shoot:
		#### # 1 Bright
		{
			A_StartSound("MP40F1", CHAN_WEAPON);
			A_AlertMonsters();
			A_Light(1);
			class<Actor> puff = RSQBW_Util.ClsActor('HITPUFF');
			if (!puff) puff = "BulletPuff";
			A_FireBullets(3, 3, -1, 20, puff, FBF_NORANDOM);
			class<Actor> tr = RSQBW_Util.ClsActor('DecorativeTracer');
			if (tr) A_FireProjectile(tr, frandom(-1, 1), false, 0, -12, 0, frandom(-1, 1));
			A_RSQBWShot();
		}
		#### # 1
		{
			A_Light(0);
			class<Actor> cs = RSQBW_Util.ClsActor('BW9MMCaseSpawn');
			if (cs) A_FireProjectile(cs, -5, false, 8, -4);
		}
		#### # 2;
		Goto FireEnd;
	Sprites:
		RQMP ABC 0;
		Stop;
	}
}
