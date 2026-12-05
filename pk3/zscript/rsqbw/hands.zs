// RSQBW_Hands: the off hand. The way BD22 VR Weapons does it (zscript/rsq/hands.zs there):
//   - an off-hand weapon that never fires, handed to the player by the handler every tic and raised through the
//     engine's own weapon switch (PendingWeapon), only while the off hand is empty: a saber, shield or second gun
//     that is already there is left alone;
//   - QuestZDoom draws every psprite layer whose caller is the off-hand weapon on the off controller, so the hand
//     itself is a layer of this weapon (L_HAND) and so is the magazine, shell or round it holds (RSQBW_Gun.L_HELD);
//   - the hand mesh is one right hand: the engine mirrors it on the off controller.
// The hand: a fist unless it holds something (BD22 VR's rule), and one hold per kind of part (tools/gen_holds.py seats
// each gun's part in that hold; the part's mesh is already where the hand closes, so neither layer is offset).

class RSQBW_Hands : Weapon
{
	const L_HAND = 2239;
	const WEAPONTOP = 32;

	RSQBW_Gun gun;
	int sprHand, sprHold;
	Vector3 punchOld;		// the off hand's knuckles last tic (world)
	int punchCool;
	double handSpeed;		// metres per second

	Default
	{
		Weapon.SelectionOrder 99999;
		Weapon.AmmoUse1 0;
		Weapon.BobRangeX 0;
		Weapon.BobRangeY 0;
		Weapon.Kickback 0;
		Weapon.UpSound "";
		Weapon.ReadySound "";
		Tag "Hand";
		+WEAPON.OFFHANDWEAPON
		+WEAPON.NOHANDSWITCH
		+WEAPON.NO_AUTO_SWITCH
		+WEAPON.NOAUTOSWITCHTO
		+WEAPON.CHEATNOTWEAPON
		+WEAPON.AMMO_OPTIONAL
		+WEAPON.ALT_AMMO_OPTIONAL
		+WEAPON.NOALERT
		+WEAPON.NOAUTOAIM
		+WEAPON.NOAUTOFIRE
		+WEAPON.NODEATHINPUT
		+INVENTORY.UNDROPPABLE
		+INVENTORY.UNTOSSABLE
		+INVENTORY.QUIET
	}

	override void BeginPlay()
	{
		Super.BeginPlay();
		sprHand = GetSpriteIndex('RQWH');
		sprHold = GetSpriteIndex('RQWF');
	}

	static bool InVR(PlayerPawn mo)
	{
		return mo && mo.player && mo.player.PlayInVR && mo.OverrideAttackPosDir;
	}

	// every tic, from RSQBW_Handler.WorldTick
	static void Upkeep(PlayerPawn mo)
	{
		let p = mo.player;
		if (!p || p.playerstate != PST_LIVE || mo.health <= 0 || !InVR(mo)) return;
		let h = Weapon(mo.FindInventory('RSQBW_Hands'));
		if (!h)
		{
			mo.GiveInventory('RSQBW_Hands', 1);
			h = Weapon(mo.FindInventory('RSQBW_Hands'));
		}
		if (h && !p.OffhandWeapon && p.PendingWeapon == WP_NOCHANGE) p.PendingWeapon = h;
		if (!mo.FindInventory('RSQBW_Fists')) mo.GiveInventory('RSQBW_Fists', 1);
	}

	bool PunchOn(PlayerInfo p)
	{
		let cv = CVar.GetCVar("rsqbw_punch", p);
		return !cv || cv.GetBool();
	}

	void Punch(PlayerPawn pm, PlayerInfo p, bool free)
	{
		// the knuckles: 2 cm ahead of the controller, 4 cm below it (the fist frame's front)
		Vector3 f = RSQBW_Pose.DirOf(pm.OffhandDir(pm, pm.angle, pm.pitch));
		Vector3 u = RSQBW_Pose.DirOf(pm.OffhandDir(pm, pm.angle, pm.pitch + 90));
		Vector3 k = pm.OffhandPos + RSQBW_Util.ToUnits(f * 0.02 - u * 0.043);
		Vector3 d = RSQBW_Util.ToMetric(k - punchOld);
		bool fresh = punchOld != (0, 0, 0);
		punchOld = k;
		handSpeed = fresh ? d.Length() * TICRATE : 0;
		if (punchCool > 0) { punchCool--; return; }
		if (!free || !fresh || handSpeed < 2.5 || !PunchOn(p)) return;		// 2.5 m/s: BD22 VR Weapons' PUNCH
		class<Actor> hit = RSQBW_Util.ClsActor('MeleeStrike2');
		if (!hit) return;
		Vector3 from = k - RSQBW_Util.ToUnits(d);
		Vector3 dir = k - from;
		let a = Spawn(hit, from, ALLOW_REPLACE);
		if (!a) return;
		a.target = pm;
		a.angle = atan2(dir.y, dir.x);
		a.pitch = -atan2(dir.z, dir.xy.Length());
		a.Vel3DFromAngle(max(a.Speed, 20), a.angle, a.pitch);
		pm.A_StartSound("fstatk", CHAN_AUTO);
		punchCool = 8;
	}

	// one layer on the off controller. A fresh layer has y 0, which tilts a HUD model 8 degrees
	// (hw_weapon.cpp: pitch (y - WEAPONTOP) / -4), so every layer here sits at WEAPONTOP.
	void Part(PlayerInfo p, int id, bool on, int spr, int fr)
	{
		let psp = p.FindPSprite(id);
		if (!on || spr < 0)
		{
			if (psp) p.SetPsprite(id, null);
			return;
		}
		if (!psp || psp.Caller != self)
		{
			p.SetPsprite(id, FindState("Part"), false, self);
			psp = p.FindPSprite(id);
			if (!psp) return;
			psp.bAddWeapon = false;
			psp.bAddBob = true;
			psp.y = WEAPONTOP;
			psp.oldy = WEAPONTOP;
		}
		psp.Sprite = spr;
		psp.Frame = fr;
	}

	override void DoEffect()
	{
		Super.DoEffect();
		let pm = PlayerPawn(Owner);
		if (!pm || !pm.player) return;
		let p = pm.player;
		if (p.OffhandWeapon != self)
		{
			Part(p, L_HAND, false, 0, 0);
			return;
		}
		let cv = CVar.GetCVar("rsqbw_hands", p);
		bool show = !cv || cv.GetBool();
		int look = -1;
		let g = RSQBW_Gun(p.ReadyWeapon);
		if (g && g.rigReady) look = g.HandLook();
		// VR punching: the free off hand closes as it swings, and a fast swing lands Brutal Wolfenstein's punch
		Punch(pm, p, look == -1);
		if (look == -1) look = -2;	// BD22 VR Weapons' rule: the off hand is a fist unless it holds something
		if (look >= 0) Part(p, L_HAND, show, sprHold, look);		// a hold: the frame for this gun's part
		else Part(p, L_HAND, show, sprHand, -look - 1);			// -1 open, -2 fist, -3 pinch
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
		// NOT WRF_NOSWITCH: on this engine the off hand's ready state also gates the gun hand's weapon switch, and with it
		// set no weapon could be changed at all (every build up to test5). BD22 VR's hand uses these two flags.
		TNT1 A 1 A_WeaponReady(WRF_NOFIRE | WRF_NOBOB);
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
