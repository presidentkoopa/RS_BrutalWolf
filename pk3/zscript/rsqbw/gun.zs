// RSQBW_Gun: base of every Brutal Wolf VR gun.
//
// The gun is drawn from separate meshes, one psprite layer per moving part, each with its own
// MODELDEF frame (sprite letter A body, B magazine, C bolt/handle). Parts move through
// ModifyBobLayer3D, so nothing is hidden or swapped: the magazine you pull out is the same mesh
// that was in the gun. A part held by the off hand is drawn on a layer of the off-hand weapon
// (RSQBW_Hands), which QuestZDoom renders at the off controller.
//
// Reload loop (per weapon rig data, gun frame metres):
//   pouch  -> off trigger low at the hip pulls a loaded magazine (rounds taken from reserve)
//   held   -> magazine rides the off hand
//   rail   -> brought to the magwell and lined up, it locks onto the rail and slides with the hand
//   seated -> pushed home: rounds move into the gun
//   release-> reload button drops the magazine; or grab it with the off hand and pull it out
//   bolt   -> grab the handle and pull it back to cock (open bolt stays back until the mag runs dry)

class RSQBW_Gun : Weapon abstract
{
	const L_MAG  = 2140;	// magazine on the gun
	const L_BOLT = 2141;	// bolt / charging handle
	const L_HELD = 2240;	// part in the off hand (caller: RSQBW_Hands)

	enum EHeld
	{
		H_NONE,
		H_MAG,		// magazine free in the off hand
		H_RAIL,		// magazine on the magwell rail, following the off hand
		H_BOLT		// off hand on the charging handle
	};

	// ---- rig data, set by SetupRig() in each gun ----
	Name rReserve, rLoaded;			// BWolf ammo: reserve rounds, rounds in the gun
	Name rSprite;					// A body, B magazine, C bolt
	Vector3 rMagTop;				// seated magazine: top centre (the well point)
	Vector3 rMagRail;				// direction the magazine travels to seat (unit)
	double rMagRailLen;				// how far the magazine slides on the rail
	Vector3 rMagGrab;				// where the off hand holds the magazine (seated coordinates)
	Vector3 rMagBottom;				// bottom centre of the seated magazine (origin of the world mesh)
	int rMagCap;
	Vector3 rBoltGrab;				// charging handle at rest
	Vector3 rBoltAxis;				// pull direction (unit)
	double rBoltTravel;
	bool rOpenBolt;					// fires from an open bolt (MP40): stays back when cocked
	Sound sMagOut, sMagIn, sBoltBack, sBoltFwd, sDry;
	double rKick;					// visual recoil per shot (metres)

	// ---- live state ----
	bool magIn;
	int magRounds;
	bool cocked;
	int held;
	int heldRounds;
	double grabOfs;
	double railS, railSOld;
	double bolt, boltOld;
	int boltSnap;					// tics the bolt shows forward after a shot
	double kick, kickOld;
	Vector3 offOld, offVel;
	bool trigOld;
	RSQBW_Hands hands;
	RSQBW_Pose gp, op;
	int sprIdx;
	bool rigReady;

	Default
	{
		Weapon.AmmoUse1 0;
		Weapon.AmmoUse2 0;
		Weapon.AmmoGive1 0;
		Weapon.AmmoGive2 0;
		Weapon.BobRangeX 0;
		Weapon.BobRangeY 0;
		+WEAPON.AMMO_OPTIONAL
		+WEAPON.ALT_AMMO_OPTIONAL
		+WEAPON.NOAUTOAIM
		+WEAPON.NOALERT
		+WEAPON.NOAUTOFIRE
	}

	virtual void SetupRig() {}

	override void BeginPlay()
	{
		Super.BeginPlay();
		gp = new("RSQBW_Pose");
		op = new("RSQBW_Pose");
		rKick = 0.015;
		SetupRig();
		AmmoType1 = RSQBW_Util.ClsAmmo(rReserve);
		AmmoType2 = RSQBW_Util.ClsAmmo(rLoaded);
		sprIdx = GetSpriteIndex(rSprite);
		// a gun comes ready: full magazine seated, cocked
		magIn = true;
		magRounds = rMagCap;
		cocked = true;
		rigReady = true;
	}

	// ------------------------------------------------------------------
	// Input
	// ------------------------------------------------------------------

	static int GrabButtons(PlayerInfo plr)
	{
		let cv = CVar.GetCVar("rsqbw_grabbutton", plr);
		int m = cv ? cv.GetInt() : 0;
		// the off grip reaches ZScript as BT_USER4 with QuestZDoom's default bindings (rig-measured)
		int grip = BT_USER4 | BT_OFFHANDALTATTACK;
		if (m == 1) return grip;
		if (m == 2) return BT_OFFHANDATTACK | grip;
		return BT_OFFHANDATTACK;
	}

	// ------------------------------------------------------------------
	// Per tic
	// ------------------------------------------------------------------

	override void DoEffect()
	{
		Super.DoEffect();
		let pm = PlayerPawn(Owner);
		if (!pm || !pm.player || !rigReady) return;
		let plr = pm.player;

		if (plr.ReadyWeapon != self)
		{
			if (held != H_NONE) LetGo(pm, false);
			return;
		}

		EnsureHands(pm);

		railSOld = railS;
		boltOld = bolt;
		kickOld = kick;
		kick *= 0.5;
		if (kick < 0.0004) kick = 0;
		if (boltSnap > 0) boltSnap--;

		gp.SetFrom(pm.AttackPos, pm.AttackDir(pm, pm.angle, pm.pitch), pm.AttackDir(pm, pm.angle + 90, pm.pitch));
		op.SetFrom(pm.OffhandPos, pm.OffhandDir(pm, pm.angle, pm.pitch), pm.OffhandDir(pm, pm.angle + 90, pm.pitch));
		offVel = pm.OffhandPos - offOld;
		offOld = pm.OffhandPos;
		if (offVel.Length() > 40) offVel = (0, 0, 0);

		Vector3 offG = gp.ToLocal(pm.OffhandPos);
		int b = plr.cmd.buttons;
		bool trig = (b & GrabButtons(plr)) != 0;
		bool press = trig && !trigOld;
		bool release = !trig && trigOld;
		trigOld = trig;

		switch (held)
		{
		case H_NONE:
			if (press) TryGrab(pm, offG);
			break;

		case H_MAG:
		{
			if (release) { LetGo(pm, true); break; }
			// the held magazine's top and rail axis, seen from the gun
			Vector3 topG = offG + gp.DirToLocal(op.DirToWorld(rMagTop - rMagGrab));
			Vector3 axisG = gp.DirToLocal(op.DirToWorld(rMagRail));
			Vector3 d = topG - rMagTop;
			double s = d dot rMagRail;
			double lat = (d - rMagRail * s).Length();
			if (!magIn && lat < 0.045 && s > -rMagRailLen - 0.03 && s < 0.03 && (axisG dot rMagRail) > 0.8)
			{
				held = H_RAIL;
				railS = railSOld = clamp(s, -rMagRailLen, 0);
				ShowGunMag(plr, true);
				ShowHeld(plr, false);
				Owner.A_StartSound("rsqbw/railon", CHAN_AUTO, CHANF_DEFAULT, 0.6);
			}
			break;
		}

		case H_RAIL:
		{
			// on the rail the magazine keeps the gun's orientation and follows the hand along it
			Vector3 d = offG + (rMagTop - rMagGrab) - rMagTop;
			double s = d dot rMagRail;
			double lat = (d - rMagRail * s).Length();
			railS = clamp(s, -rMagRailLen, 0);
			if (s >= -0.008)
			{
				// home
				magIn = true;
				magRounds = heldRounds;
				heldRounds = 0;
				held = H_NONE;
				railS = railSOld = 0;
				Owner.A_StartSound(sMagIn, CHAN_AUTO);
			}
			else if (release)
			{
				// let go on the rail: it falls out
				DropMagOnGun(heldRounds, railS, true);
				heldRounds = 0;
				held = H_NONE;
				ShowGunMag(plr, false);
			}
			else if (lat > 0.07 || s < -rMagRailLen - 0.05)
			{
				// pulled clear of the well: back in the hand
				held = H_MAG;
				ShowGunMag(plr, false);
				ShowHeld(plr, true);
			}
			break;
		}

		case H_BOLT:
		{
			double p = (offG dot rBoltAxis) - grabOfs;
			bolt = clamp(p, 0, rBoltTravel);
			if (!cocked && bolt >= rBoltTravel * 0.9)
			{
				cocked = true;
				Owner.A_StartSound(sBoltBack, CHAN_AUTO);
			}
			if (release)
			{
				held = H_NONE;
				if (!(cocked && rOpenBolt))
				{
					bolt = 0;
					Owner.A_StartSound(sBoltFwd, CHAN_AUTO);
				}
				else bolt = rBoltTravel;
			}
			break;
		}
		}

		if (held == H_NONE && boltSnap <= 0)
			bolt = (cocked && rOpenBolt) ? rBoltTravel : 0;

		SyncAmmo();
	}

	void TryGrab(PlayerPawn pm, Vector3 offG)
	{
		let plr = pm.player;

		// charging handle
		Vector3 hg = rBoltGrab + rBoltAxis * bolt;
		if (rBoltTravel > 0 && (offG - hg).Length() < 0.07)
		{
			held = H_BOLT;
			grabOfs = (offG dot rBoltAxis) - bolt;
			return;
		}

		// seated magazine: pull it out along the rail
		if (magIn && (offG - rMagGrab).Length() < 0.08)
		{
			magIn = false;
			heldRounds = magRounds;
			magRounds = 0;
			held = H_RAIL;
			railS = railSOld = 0;
			Owner.A_StartSound(sMagOut, CHAN_AUTO);
			return;
		}

		// pouch: the off hand low at the hip
		if (InPouch(pm))
		{
			int have = Ammo1 ? Ammo1.Amount : 0;
			int n = min(rMagCap, have);
			if (n <= 0) return;
			Ammo1.Amount -= n;
			heldRounds = n;
			held = H_MAG;
			ShowHeld(plr, true);
			Owner.A_StartSound("rsqbw/pouch", CHAN_AUTO, CHANF_DEFAULT, 0.7);
		}
	}

	bool InPouch(PlayerPawn pm)
	{
		let where = CVar.GetCVar("rsqbw_pouch", pm.player);
		if (!where || where.GetInt() == 0) return true;	// anywhere away from the gun's parts
		double s = RSQBW_Util.Stretch(), u = RSQBW_Util.VUPM();
		double handH = (pm.OffhandPos.z - pm.pos.z) * s / u;
		double eyeH = (pm.player.viewz - pm.pos.z) * s / u;
		let cv = CVar.GetCVar("rsqbw_pouchdrop", pm.player);
		double drop = cv ? cv.GetFloat() : 0.35;
		return handH < eyeH - drop;
	}

	// Off hand lets go of whatever it holds (or the gun is put away).
	void LetGo(PlayerPawn pm, bool fling)
	{
		let plr = pm.player;
		switch (held)
		{
		case H_MAG:
			DropMagInHand(pm, heldRounds, fling);
			ShowHeld(plr, false);
			break;
		case H_RAIL:
			DropMagOnGun(heldRounds, railS, fling);
			ShowGunMag(plr, false);
			break;
		case H_BOLT:
			if (!(cocked && rOpenBolt)) bolt = 0;
			break;
		}
		heldRounds = 0;
		held = H_NONE;
	}

	// Loose magazines. The world mesh has its origin at the magazine's bottom centre.
	void DropMagInHand(PlayerPawn pm, int rounds, bool fling)
	{
		SpawnMag(rounds, op.ToWorld(rMagBottom - rMagGrab), op.ang, op.pit, op.rol, fling);
	}

	void DropMagOnGun(int rounds, double s, bool fling)
	{
		SpawnMag(rounds, gp.ToWorld(rMagBottom + rMagRail * s), gp.ang, gp.pit, gp.rol, fling);
	}

	void SpawnMag(int rounds, Vector3 at, double ang, double pit, double rol, bool fling)
	{
		let m = RSQBW_DropMag(Spawn("RSQBW_DropMag", at, ALLOW_REPLACE));
		if (!m) return;
		m.Init(self, rounds, ang, pit, rol);
		if (fling) m.Vel = offVel;
	}

	// Reload button: drop the magazine (physical), or a full quick reload when rsqbw_buttonreload is on.
	void ReloadButton(PlayerPawn pm)
	{
		let cv = CVar.GetCVar("rsqbw_vrreload", pm.player);
		bool quick = cv && !cv.GetBool();
		if (magIn)
		{
			magIn = false;
			DropMagOnGun(magRounds, 0, false);
			magRounds = 0;
			ShowGunMag(pm.player, false);
			Owner.A_StartSound(sMagOut, CHAN_AUTO);
		}
		if (quick && held == H_NONE)
		{
			int have = Ammo1 ? Ammo1.Amount : 0;
			int n = min(rMagCap, have);
			if (n <= 0) return;
			Ammo1.Amount -= n;
			magIn = true;
			magRounds = n;
			ShowGunMag(pm.player, true);
			Owner.A_StartSound(sMagIn, CHAN_AUTO);
			if (!cocked) { cocked = true; Owner.A_StartSound(sBoltBack, CHAN_AUTO); }
		}
	}

	void SyncAmmo()
	{
		if (Ammo2) Ammo2.Amount = magIn ? magRounds : 0;
	}

	bool CanShoot()
	{
		return magIn && magRounds > 0 && (cocked || !rOpenBolt) && held != H_BOLT;
	}

	void Shot(Actor shooter)
	{
		magRounds--;
		let rc = Owner && Owner.player ? CVar.GetCVar("rsqbw_recoil", Owner.player) : null;
		kick = (!rc || rc.GetBool()) ? rKick : 0;
		kickOld = kick * 0.3;
		if (rOpenBolt)
		{
			boltSnap = 1;
			bolt = 0;
			if (magRounds <= 0)
			{
				cocked = false;	// the bolt closes on an empty magazine
				boltSnap = 0;
			}
		}
		SyncAmmo();
	}

	// ------------------------------------------------------------------
	// Layers
	// ------------------------------------------------------------------

	void EnsureHands(PlayerPawn pm)
	{
		let plr = pm.player;
		if (!hands || hands.Owner != pm)
		{
			hands = RSQBW_Hands(pm.FindInventory("RSQBW_Hands"));
			if (!hands)
			{
				hands = RSQBW_Hands(Spawn("RSQBW_Hands"));
				if (!hands) return;
				hands.AttachToOwner(pm);
			}
		}
		hands.gun = self;
		if (plr.OffhandWeapon == null || plr.OffhandWeapon == hands)
		{
			if (plr.OffhandWeapon != hands)
			{
				plr.OffhandWeapon = hands;
				plr.SetPsprite(PSP_OFFHANDWEAPON, hands.GetReadyState());
			}
			else if (!plr.FindPSprite(PSP_OFFHANDWEAPON))
				plr.SetPsprite(PSP_OFFHANDWEAPON, hands.GetReadyState());
		}
	}

	void SetPart(PlayerInfo plr, int id, bool on, int frame, Actor caller)
	{
		if (!on || sprIdx < 0)
		{
			if (plr.FindPSprite(id)) plr.SetPsprite(id, null);
			return;
		}
		State st = caller.FindState("Part");
		plr.SetPsprite(id, st, false, caller);
		let psp = plr.FindPSprite(id);
		if (psp)
		{
			psp.Sprite = sprIdx;
			psp.Frame = frame;
			psp.bAddBob = true;
			psp.bAddWeapon = true;
		}
	}

	void ShowGunMag(PlayerInfo plr, bool on) { SetPart(plr, L_MAG, on, 1, self); }
	void ShowHeld(PlayerInfo plr, bool on) { if (hands) SetPart(plr, L_HELD, on, 1, hands); }

	void ShowAll(PlayerInfo plr)
	{
		let psp = plr.FindPSprite(PSP_WEAPON);
		if (psp && sprIdx >= 0) { psp.Sprite = sprIdx; psp.Frame = 0; }
		ShowGunMag(plr, magIn || held == H_RAIL);
		if (rBoltTravel > 0) SetPart(plr, L_BOLT, true, 2, self);
	}

	// ------------------------------------------------------------------
	// Rendering: every part's offset, interpolated between tics
	// ------------------------------------------------------------------

	override Vector3, Vector3 ModifyBobLayer3D(Vector3 t, Vector3 r, int layer, double ticfrac)
	{
		double k = kickOld + (kick - kickOld) * ticfrac;
		Vector3 g = (-k, 0, 0);
		if (layer == L_MAG)
		{
			double s = (held == H_RAIL) ? railSOld + (railS - railSOld) * ticfrac : 0;
			g += rMagRail * s;
		}
		else if (layer == L_BOLT)
		{
			double b = boltSnap > 0 ? 0 : boltOld + (bolt - boltOld) * ticfrac;
			g += rBoltAxis * b;
		}
		return t + RSQBW_Util.ToHud(g), r;
	}

	// translation of the off-hand layer: the grab point sits at the off controller
	clearscope Vector3 HeldTranslation()
	{
		return RSQBW_Util.ToHud(-rMagGrab);
	}

	// ------------------------------------------------------------------
	// Actions
	// ------------------------------------------------------------------

	action void A_RSQBWShowParts()
	{
		invoker.ShowAll(player);
	}

	action state A_RSQBWTryFire()
	{
		// ResolveState looks the label up in the real gun class (a Goto would bind to this base)
		if (invoker.CanShoot()) return ResolveState("Shoot");
		return ResolveState("Dry");
	}

	// bookkeeping for one shot: call it from the gun's Shoot state
	action void A_RSQBWShot()
	{
		invoker.Shot(self);
	}

	action void A_RSQBWDry()
	{
		A_StartSound(invoker.sDry, CHAN_WEAPON);
	}

	action void A_RSQBWReload()
	{
		invoker.ReloadButton(PlayerPawn(self));
	}

	action void A_RSQBWPutAway()
	{
		if (invoker.held != H_NONE) invoker.LetGo(PlayerPawn(self), false);
		invoker.ShowGunMag(player, false);
		invoker.SetPart(player, L_BOLT, false, 2, invoker);
	}

	States
	{
	Select:
		TNT1 A 0 A_RSQBWShowParts;
		#### # 1 A_Raise(12);
		Wait;
	Deselect:
		#### # 0 A_RSQBWPutAway;
		#### # 1 A_Lower(12);
		Wait;
	Ready:
		TNT1 A 0 A_RSQBWShowParts;	// a real sprite here: Weapon.TryPickup validates the Ready frame
	ReadyLoop:
		#### # 1 A_WeaponReady(WRF_ALLOWRELOAD | WRF_NOSECONDARY);
		Loop;
	Fire:
		#### # 0 A_RSQBWTryFire;
		Goto ReadyLoop;
	Shoot:
		#### # 1 A_RSQBWShot;
	FireEnd:
		#### # 0 A_ReFire;
		Goto ReadyLoop;
	Dry:
		#### # 8 A_RSQBWDry;
		Goto ReadyLoop;
	Reload:
		#### # 0 A_RSQBWReload;
		#### # 6;
		Goto ReadyLoop;
	Part:
		#### # -1;
		Stop;
	}
}
