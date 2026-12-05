// RSQBW_Gun: base of every Brutal Wolf VR gun.
//
// The gun is drawn from separate meshes, one psprite layer per moving part, each with its own
// MODELDEF frame of the gun's sprite:
//   A body   B magazine / clip / warhead (or the held round)   C action (bolt, slide, pump, barrels)
//   D extra (chambered round, spinning barrels)   E a loose round / shell held in the off hand
// Parts move through ModifyBobLayer3D (translation) and ModifyBobPivotLayer3D (hinges), so nothing
// is hidden or swapped. A part in the off hand is a layer of the off-hand weapon (RSQBW_Hands),
// which QuestZDoom renders at the off controller.
//
// Feeds:   MAG    detachable magazine on a rail (pouch -> hand -> rail -> seated; drop / pull out)
//          PORT   rounds or shells pushed in one handful at a time at a loading port
//          DIRECT fires straight from the reserve (flamethrower, Gatling)
// Actions: NONE   self-loading, nothing to work
//          OPEN   open bolt: cock once, it stays back, closes when the magazine runs dry (MP40)
//          CLOSED spring-return bolt or slide: rack to chamber; may lock back when empty
//          MANUAL bolt or pump that stays where you leave it: back to eject, forward to chamber
//          BREAK  hinge or swing-out (M30 barrels, revolver cylinder): open to load, close to fire

class RSQBW_Gun : Weapon abstract
{
	const L_MAG   = 2140;
	const L_BOLT  = 2141;
	const L_EXTRA = 2142;
	const L_HELD  = 2240;	// caller: RSQBW_Hands

	enum EFeed { F_MAG, F_PORT, F_DIRECT };
	enum EAct { A_NONE, A_OPEN, A_CLOSED, A_MANUAL, A_BREAK };
	enum EHeld { H_NONE, H_MAG, H_RAIL, H_BOLT, H_ROUND };
	enum EExtra { X_NONE, X_CHAMBER, X_SPIN, X_LID, X_BOLT };

	// ---- rig (gun frame: metres, x forward, y left, z up, origin at the grip) ----
	Name rReserve, rLoaded, rOriginal;
	Name rSprite;
	int rFeed, rAction, rExtra;
	int rMagCap;
	// magazine
	Vector3 rMagTop, rMagRail, rMagGrab, rMagBottom;
	double rMagRailLen;
	bool rMagConsume;		// spent with its last round (warheads)
	bool rMagEjectEmpty;	// flies out when emptied (Garand clip)
	// loading port
	Vector3 rPort, rRoundGrab;
	int rPortLoad;			// rounds per handful (0: rsqbw_shells)
	bool rPortNeedOpen;
	// action
	Vector3 rBoltGrab, rBoltAxis;
	bool rSeatCloses;
	// X_LID: a top cover on a hinge (frame D). The belt goes in and out only with it open; the gun fires only with it shut.
	Vector3 rLidGrab, rLidHinge, rLidRot;
	bool lidOpen;
	double lidF, lidFOld;
	// BREAK: fired cases stay in the gun until it is opened, then fall out
	Name rBreakCase;
	Vector3 rMuzzle;		// the muzzle (gun frame, metres): ports.zs; True Bullets start here
	Vector3 rEject;			// where the empty case leaves the gun (gun frame, metres): ports.zs
	int rEjectMode;			// 0 none, 1 right, 2 left, 3 up, 4 down
	double rCarrierTravel;	// X_BOLT: the bolt seen in the ejection port (frame D) rides back this far while the gun is cocked
	double carrier, carrierOld;
	bool rHandleStays;		// open bolt, but the cocking handle does not ride the bolt (BAR, MG 42): it rests forward
	bool hasCase;			// a hand-worked gun: the fired case is still in the chamber
	int spent;		// a locked-back bolt closes by itself when the magazine or clip seats (M1 Garand)
	double rBoltTravel;
	bool rLockBack;
	Vector3 rHinge;			// BREAK: hinge point
	Vector3 rHingeRot;		// BREAK: rotation when fully open (yaw, pitch, roll degrees)
	// extra
	Vector3 rSpinPivot;
	// fire
	Sound sFire, sMagOut, sMagIn, sBoltBack, sBoltFwd, sDry, sLoad;
	double rSpreadXY, rSpreadZ;
	int rBullets, rDamage, rTics;
	Name rPuff, rCasing, rProjectile;
	bool rAuto, rTracer;
	double rKick;

	// ---- live state ----
	bool magIn, chambered, cocked, lockedBack, isOpen, racked, needRelease;
	int magRounds, held, heldRounds, boltSnap;
	double railS, railSOld, bolt, boltOld, kick, kickOld, grabOfs, spin, spinOld, spinVel, openF, openFOld;
	Vector3 offOld, offVel;
	bool trigOld;
	RSQBW_Hands hands;
	bool railOut;			// the magazine on the rail has been outside the seat depth (one pulled from the gun starts inside it)
	bool handsOn;			// our hand is the off-hand weapon: hand reloading works
	int noAmmoTic;
	RSQBW_Pose gp, op;
	// the held part in the off hand (holds.zs, from tools/gen_holds.py): off hand's drawn frame, metres
	int rHoldFrame;
	Vector3 rHeldTop, rHeldAxis, rHeldGrip;
	double rMagMouth;		// how far the magazine's top is inside the gun when seated (metres along the rail)
	double rMagSeat;		// it counts as seated this far from home (BD22 VR's 60% rule, kept reachable: holds.zs)

	// BD22 VR Weapons' reload zones (its rsr_assist.zs), in metres
	const CAPTURE = 0.08;		// radius about the insertion axis, and how far beyond the mouth a part is caught
	const LEAVE = 0.12;			// further out than this it is back in the hand
	const TILT = 0.5;			// cos 60: how far off the axis the held part may point
	const GRABR = 0.10;			// a bolt, slide, pump or seated magazine is taken within this of the hand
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

	// ---- compact rig setters for SetupRig() ----
	void RigAmmo(Name orig, Name reserve, Name loaded, Name spr, int cap)
	{
		rOriginal = orig; rReserve = reserve; rLoaded = loaded; rSprite = spr; rMagCap = cap;
	}
	void RigMag(Vector3 top, Vector3 rail, double len, Vector3 grab, Vector3 bottom)
	{
		rFeed = F_MAG; rMagTop = top; rMagRail = rail.Unit(); rMagRailLen = len; rMagGrab = grab; rMagBottom = bottom;
	}
	void RigPort(Vector3 port, Vector3 roundGrab, int perLoad, bool needOpen)
	{
		rFeed = F_PORT; rPort = port; rRoundGrab = roundGrab; rPortLoad = perLoad; rPortNeedOpen = needOpen;
	}
	void RigAction(int kind, Vector3 grab, Vector3 axis, double travel)
	{
		rAction = kind; rBoltGrab = grab; rBoltAxis = axis.Unit(); rBoltTravel = travel;
	}
	void RigBullets(Sound snd, double sxy, double sz, int n, int dmg, Name puff, int tics, bool isAuto, Name casing)
	{
		sFire = snd; rSpreadXY = sxy; rSpreadZ = sz; rBullets = n; rDamage = dmg; rPuff = puff; rTics = tics; rAuto = isAuto; rCasing = casing;
	}
	void RigMissile(Sound snd, Name proj, int tics, bool isAuto)
	{
		sFire = snd; rProjectile = proj; rTics = tics; rAuto = isAuto; rTracer = false;
	}
	void RigSounds(Sound magOut, Sound magIn, Sound back, Sound fwd, Sound load)
	{
		sMagOut = magOut; sMagIn = magIn; sBoltBack = back; sBoltFwd = fwd; sLoad = load;
	}

	override void BeginPlay()
	{
		Super.BeginPlay();
		gp = new("RSQBW_Pose");
		op = new("RSQBW_Pose");
		rKick = 0.012;
		rBullets = -1;
		rTics = 4;
		rMagRail = (0, 0, 1);
		rBoltAxis = (-1, 0, 0);
		rPortLoad = 1;
		rTracer = true;
		sDry = "weapons/empty";
		SetupRig();
		ApplyHold();
		ApplyPort();
		ApplyMuzzle();
		if (rMagMouth <= 0) rMagMouth = rMagRailLen;
		if (rMagSeat <= 0) rMagSeat = 0.008;
		if (rReserve != 'None') AmmoType1 = RSQBW_Util.ClsAmmo(rReserve);
		if (rLoaded != 'None') AmmoType2 = RSQBW_Util.ClsAmmo(rLoaded);
		let orig = RSQBW_Util.ClsActor(rOriginal);
		if (orig)
		{
			let def = Weapon(GetDefaultByType(orig));
			if (def) AmmoGive1 = def.AmmoGive1;
		}
		sprIdx = GetSpriteIndex(rSprite);
		// a gun comes ready to fire
		magIn = true;
		magRounds = rMagCap;
		cocked = true;
		if (rAction == A_CLOSED || rAction == A_MANUAL)
		{
			chambered = true;
			magRounds = max(0, rMagCap - 1);
		}
		if (rAction == A_OPEN && rBoltTravel > 0 && !rHandleStays) bolt = boltOld = rBoltTravel;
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

	int Loaded() { return (rFeed == F_DIRECT) ? (Ammo1 ? Ammo1.Amount : 0) : (magIn ? magRounds : 0) + (chambered ? 1 : 0); }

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
		if (!handsOn && held != H_NONE) LetGo(pm, false);

		railSOld = railS;
		if (held != H_RAIL && railS < 0) railS = min(0, railS + 0.05);	// a seated magazine slides home
		boltOld = bolt;
		kickOld = kick;
		spinOld = spin;
		carrierOld = carrier;
		carrier += ((cocked ? rCarrierTravel : 0) - carrier) * 0.6;	// an open bolt: held back when cocked, home when not
		openFOld = openF;
		lidFOld = lidF;
		lidF += clamp((lidOpen ? 1.0 : 0.0) - lidF, -0.2, 0.2);
		kick *= 0.5;
		if (kick < 0.0004) kick = 0;
		if (boltSnap > 0) boltSnap--;
		spin += spinVel;
		spinVel *= 0.93;
		if (!(plr.cmd.buttons & BT_ATTACK)) needRelease = false;

		gp.SetFrom(pm.AttackPos, pm.AttackDir(pm, pm.angle, pm.pitch), pm.AttackDir(pm, pm.angle, pm.pitch + 90));
		op.SetFrom(pm.OffhandPos, pm.OffhandDir(pm, pm.angle, pm.pitch), pm.OffhandDir(pm, pm.angle, pm.pitch + 90));
		offVel = pm.OffhandPos - offOld;
		offOld = pm.OffhandPos;
		if (offVel.Length() > 40) offVel = (0, 0, 0);

		// the middle of the closed off hand, seen from the gun: what reaches for bolts, handles and seated magazines
		Vector3 offG = HandPt((-0.015, 0.02, -0.045));
		int b = plr.cmd.buttons;
		bool trig = handsOn && (b & GrabButtons(plr)) != 0;
		bool press = trig && !trigOld;
		bool release = !trig && trigOld;
		trigOld = trig;

		// the break action eases open / shut
		double ot = isOpen ? 1 : 0;
		openF += clamp(ot - openF, -0.2, 0.2);

		switch (held)
		{
		case H_NONE:
			if (press) TryGrab(pm, offG);
			break;

		case H_MAG:
		{
			if (release) { LetGo(pm, true); break; }
			// THE CAPTURE ZONE, as BD22 VR Weapons has it: a cylinder of CAPTURE about the well's axis, from home out to
			// CAPTURE beyond the mouth. The part's top inside it, pointing within 60 degrees of the axis, is caught: from
			// here it is drawn on the axis at the depth the hand has reached, so the hand only pushes along it.
			Vector3 d = HandPt(rHeldTop) - rMagTop;
			double s = d dot rMagRail;
			double lat = (d - rMagRail * s).Length();
			if (LidOK() && lat < CAPTURE && s > -rMagMouth - CAPTURE && s < CAPTURE * 0.5 && (HandDir(rHeldAxis) dot rMagRail) > TILT)
			{
				if (magIn && !rMagConsume)
				{
					// a magazine is still in the gun: it drops for the new one (no reload button needed)
					magIn = false;
					DropMagOnGun(magRounds, 0, false);
					magRounds = 0;
					Owner.A_StartSound(sMagOut, CHAN_AUTO);
				}
				if (!magIn)
				{
					held = H_RAIL;
					railOut = s < -rMagSeat;
					railS = railSOld = clamp(s, -rMagMouth - CAPTURE, 0);
					ShowGunMag(plr, true);
					ShowHeld(plr, false, 1);
					Owner.A_StartSound("rsqbw/railon", CHAN_AUTO, CHANF_DEFAULT, 0.6);
				}
			}
			break;
		}

		case H_RAIL:
		{
			Vector3 d = HandPt(rHeldTop) - rMagTop;
			double s = d dot rMagRail;
			double lat = (d - rMagRail * s).Length();
			railS = clamp(s, -rMagMouth - CAPTURE, 0);
			if (!railOut)
			{
				// taken from the gun and not yet pulled clear: let go and it is still seated
				if (s < -rMagSeat - 0.02) railOut = true;
				else if (release)
				{
					magIn = true;
					magRounds = heldRounds;
					heldRounds = 0;
					held = H_NONE;
				}
				break;
			}
			if (s >= -rMagSeat)
			{
				// home: it slides the rest of the way by itself (DoEffect eases railS to 0)
				SeatMag(heldRounds);
				heldRounds = 0;
				held = H_NONE;
			}
			else if (release)
			{
				DropMagOnGun(heldRounds, railS, true);
				heldRounds = 0;
				held = H_NONE;
				railS = railSOld = 0;
				ShowGunMag(plr, false);
			}
			else if (lat > LEAVE || s < -rMagMouth - LEAVE)
			{
				held = H_MAG;
				railS = railSOld = 0;
				ShowGunMag(plr, false);
				ShowHeld(plr, true, 1);
			}
			break;
		}

		case H_ROUND:
		{
			if (release)
			{
				// put the rounds back
				if (Ammo1) Ammo1.Amount = min(Ammo1.MaxAmount, Ammo1.Amount + heldRounds);
				heldRounds = 0;
				held = H_NONE;
				ShowHeld(plr, false, 4);
				break;
			}
			// the round's nose, seen from the gun
			Vector3 rG = HandPt(rHeldTop);
			if ((rG - PortNow()).Length() < CAPTURE && (!rPortNeedOpen || isOpen) && magRounds < rMagCap)
			{
				int n = min(heldRounds, rMagCap - magRounds);
				magRounds += n;
				heldRounds -= n;
				Owner.A_StartSound(sLoad, CHAN_AUTO);
				if (rAction == A_CLOSED && lockedBack && !chambered && AutoSlide()) ReleaseSlide();
				if (heldRounds <= 0)
				{
					held = H_NONE;
					ShowHeld(plr, false, 4);
				}
			}
			break;
		}

		case H_BOLT:
		{
			double p = (offG dot rBoltAxis) - grabOfs;
			bolt = clamp(p, 0, rBoltTravel);
			ActionMoved(bolt);
			if (release)
			{
				held = H_NONE;
				ActionLetGo();
			}
			break;
		}
		}

		if (held != H_BOLT && boltSnap <= 0) ActionRest();
		SyncAmmo();
	}

	// where the loading port is right now (it rides the swing-out cylinder)
	Vector3 PortNow()
	{
		if (rAction == A_BREAK) return rPort + rBoltAxis * (rBoltTravel * openF);
		return rPort;
	}

	// ---- actions -------------------------------------------------------

	void ActionMoved(double b)
	{
		bool back = b >= rBoltTravel * 0.9;
		switch (rAction)
		{
		case A_OPEN:
			if (back && !cocked) { cocked = true; Owner.A_StartSound(sBoltBack, CHAN_AUTO); }
			break;
		case A_CLOSED:
			if (back && !racked)
			{
				racked = true;
				if (chambered) chambered = false;	// the round in the chamber flies out
				lockedBack = false;
				Owner.A_StartSound(sBoltBack, CHAN_AUTO);
			}
			break;
		case A_MANUAL:
			if (back && !isOpen)
			{
				isOpen = true;
				if (chambered) chambered = false;	// eject the live round
				cocked = false;
				if (hasCase) { hasCase = false; Eject(); }	// and the spent case, out of the port
				Owner.A_StartSound(sBoltBack, CHAN_AUTO);
			}
			else if (isOpen && b <= rBoltTravel * 0.1)
			{
				isOpen = false;
				if (magIn && magRounds > 0) { magRounds--; chambered = true; }
				Owner.A_StartSound(sBoltFwd, CHAN_AUTO);
			}
			break;
		}
	}

	void ActionLetGo()
	{
		switch (rAction)
		{
		case A_CLOSED:
			if (racked)
			{
				racked = false;
				if (magIn && magRounds > 0) { magRounds--; chambered = true; }
				else if (rLockBack) { lockedBack = true; return; }
			}
			Owner.A_StartSound(sBoltFwd, CHAN_AUTO);
			break;
		case A_OPEN:
			if (!cocked) Owner.A_StartSound(sBoltFwd, CHAN_AUTO);
			break;
		}
	}

	void ActionRest()
	{
		switch (rAction)
		{
		case A_OPEN:   bolt = (cocked && !rHandleStays) ? rBoltTravel : 0; break;
		case A_CLOSED: bolt = lockedBack ? rBoltTravel : 0; break;
		case A_BREAK:  bolt = 0; break;
		// MANUAL: stays where it was left
		}
	}

	bool AutoSlide()
	{
		let cv = CVar.GetCVar("rsqbw_autoslide", Owner ? Owner.player : null);
		return cv && cv.GetBool();
	}

	void ReleaseSlide()
	{
		lockedBack = false;
		if (magIn && magRounds > 0) { magRounds--; chambered = true; }
		Owner.A_StartSound(sBoltFwd, CHAN_AUTO);
	}

	void ToggleBreak()
	{
		isOpen = !isOpen;
		Owner.A_StartSound(isOpen ? sBoltBack : sBoltFwd, CHAN_AUTO);
		if (isOpen && spent > 0)
		{
			// the fired cases fall out as it opens
			class<Actor> cs = RSQBW_Util.ClsActor(rBreakCase);
			for (int i = 0; cs && i < spent; i++)
			{
				let c = Spawn(cs, gp.ToWorld(rPort + (frandom(-0.01, 0.01), frandom(-0.01, 0.01), 0)), ALLOW_REPLACE);
				if (c) { c.target = Owner; c.angle = gp.ang + 180 + frandom(-20, 20); c.Vel = (frandom(-1, 1), frandom(-1, 1), frandom(0, 1)); }
			}
			spent = 0;
		}
	}

	bool LidOK() { return rExtra != X_LID || lidOpen; }
	Vector3 LidGrabNow()
	{
		// the grab point rides the cover: up and forward as it opens (close enough for a 10 cm reach)
		return rLidGrab + (0.04, 0, 0.08) * lidF;
	}
	void ToggleLid()
	{
		lidOpen = !lidOpen;
		Owner.A_StartSound(lidOpen ? sBoltBack : sBoltFwd, CHAN_AUTO);
	}

	void SeatMag(int rounds)
	{
		magIn = true;
		magRounds = rounds;
		Owner.A_StartSound(sMagIn, CHAN_AUTO);
		// the slide stays locked back on a fresh magazine: take it and let it go (rsqbw_autoslide 1 drops it for you)
		if (rAction == A_CLOSED && lockedBack && (rSeatCloses || AutoSlide())) ReleaseSlide();
	}

	// ---- grabbing ------------------------------------------------------

	void TryGrab(PlayerPawn pm, Vector3 offG)
	{
		let plr = pm.player;

		// the top cover: take it to swing it open or shut
		if (rExtra == X_LID && (offG - LidGrabNow()).Length() < GRABR) { ToggleLid(); return; }

		// action: bolt, slide, pump, barrels, cylinder
		if (rAction != A_NONE && rBoltTravel + rHingeRot.Length() > 0)
		{
			Vector3 hg = rBoltGrab + rBoltAxis * (rAction == A_BREAK ? rBoltTravel * openF : bolt);
			if ((offG - hg).Length() < GRABR)
			{
				if (rAction == A_BREAK) { ToggleBreak(); return; }
				held = H_BOLT;
				grabOfs = (offG dot rBoltAxis) - bolt;
				return;
			}
		}

		// seated magazine: take it where the hand would hold it, and pull it out along the rail
		Vector3 mg = rMagTop - rMagRail * ((rHeldTop - rHeldGrip) dot rHeldAxis);
		if (rFeed == F_MAG && magIn && !rMagConsume && LidOK() && ((offG - mg).Length() < GRABR || (offG - rMagGrab).Length() < GRABR))
		{
			magIn = false;
			heldRounds = magRounds;
			magRounds = 0;
			held = H_RAIL;
			railOut = false;
			railS = railSOld = 0;
			Owner.A_StartSound(sMagOut, CHAN_AUTO);
			return;
		}

		if (rFeed == F_DIRECT || !InPouch(pm)) return;
		int have = Ammo1 ? Ammo1.Amount : 0;
		if (rFeed == F_MAG)
		{
			int n = min(rMagCap, have);
			if (n <= 0) { NoAmmo(pm); return; }
			Ammo1.Amount -= n;
			heldRounds = n;
			held = H_MAG;
			ShowHeld(plr, true, 1);
		}
		else
		{
			int per = rPortLoad;
			if (per <= 0)
			{
				let sc = CVar.GetCVar("rsqbw_shells", plr);
				per = sc ? clamp(sc.GetInt(), 1, 8) : 1;
			}
			int n = min(per, have);
			if (n <= 0) { NoAmmo(pm); return; }
			Ammo1.Amount -= n;
			heldRounds = n;
			held = H_ROUND;
			ShowHeld(plr, true, 4);
		}
		Owner.A_StartSound("rsqbw/pouch", CHAN_AUTO, CHANF_DEFAULT, 0.7);
	}

	// the reserve is empty: say so (a dry click and a line), at most once a second
	void NoAmmo(PlayerPawn pm)
	{
		if (level.maptime - noAmmoTic < 35 && noAmmoTic > 0) return;
		noAmmoTic = level.maptime;
		pm.A_StartSound(sDry, CHAN_AUTO, CHANF_DEFAULT, 0.8);
		String what = Ammo1 ? Ammo1.GetTag() : "ammo";
		pm.A_Print(String.Format("No %s left", what), 1.5);
	}

	// a point / a direction given in the off hand's drawn frame (a right hand: the engine mirrors it left-right on the
	// off controller), seen from the gun
	Vector3 HandPt(Vector3 d) { return gp.ToLocal(op.ToWorld((d.x, -d.y, d.z))); }
	Vector3 HandDir(Vector3 d) { return gp.DirToLocal(op.DirToWorld((d.x, -d.y, d.z))); }

	// what the off hand shows: a hold frame (0 and up) while it has this gun's part, else -1 open, -2 fist
	clearscope int HandLook()
	{
		if (held == H_MAG || held == H_RAIL || held == H_ROUND) return rHoldFrame;
		if (held == H_BOLT) return -2;
		return -1;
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
			ShowHeld(plr, false, 1);
			break;
		case H_RAIL:
			DropMagOnGun(heldRounds, railS, fling);
			ShowGunMag(plr, false);
			break;
		case H_ROUND:
			if (Ammo1) Ammo1.Amount = min(Ammo1.MaxAmount, Ammo1.Amount + heldRounds);
			ShowHeld(plr, false, 4);
			break;
		case H_BOLT:
			ActionLetGo();
			break;
		}
		heldRounds = 0;
		held = H_NONE;
	}

	// Loose magazines. The world mesh has its origin at the magazine's bottom centre.
	void DropMagInHand(PlayerPawn pm, int rounds, bool fling)
	{
		// the magazine's bottom, from where it is in the hand
		Vector3 hb = rHeldTop - rHeldAxis * ((rMagTop - rMagBottom) dot rMagRail);
		SpawnMag(rounds, op.ToWorld((hb.x, -hb.y, hb.z)), op.ang, op.pit, op.rol, fling);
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

	// Reload button: drop the magazine / open the action (VR reloading),
	// or a whole reload in one press (rsqbw_vrreload off).
	void ReloadButton(PlayerPawn pm)
	{
		let cv = CVar.GetCVar("rsqbw_vrreload", pm.player);
		// no hand to reload with (not in VR, or the off hand holds something else): the button does the whole reload
		bool quick = (cv && !cv.GetBool()) || !handsOn;
		if (quick) { QuickReload(pm); return; }
		if (rAction == A_BREAK) { ToggleBreak(); return; }
		if (rExtra == X_LID && !lidOpen) { ToggleLid(); return; }	// the button opens the cover; the box comes out by hand or on the next press
		if (rFeed == F_MAG && magIn && !rMagConsume)
		{
			magIn = false;
			DropMagOnGun(magRounds, 0, false);
			magRounds = 0;
			ShowGunMag(pm.player, false);
			Owner.A_StartSound(sMagOut, CHAN_AUTO);
		}
	}

	void QuickReload(PlayerPawn pm)
	{
		if (rFeed == F_DIRECT || held != H_NONE || !Ammo1) return;
		int room = rMagCap - (magIn ? magRounds : 0);
		if (rFeed == F_MAG)
		{
			if (Ammo1.Amount <= 0) return;
			if (magIn && magRounds > 0 && !rMagConsume) Ammo1.Amount = min(Ammo1.MaxAmount, Ammo1.Amount + magRounds);
			int n = min(rMagCap, Ammo1.Amount);
			Ammo1.Amount -= n;
			magIn = true;
			magRounds = n;
			ShowGunMag(pm.player, true);
			Owner.A_StartSound(sMagIn, CHAN_AUTO);
		}
		else
		{
			int n = min(room, Ammo1.Amount);
			if (n <= 0) return;
			Ammo1.Amount -= n;
			magRounds += n;
			Owner.A_StartSound(sLoad, CHAN_AUTO);
		}
		isOpen = false;
		lockedBack = false;
		if ((rAction == A_CLOSED || rAction == A_MANUAL) && !chambered && magRounds > 0) { magRounds--; chambered = true; }
		if (rAction == A_OPEN) cocked = true;
		if (rAction == A_MANUAL) bolt = 0;
		Owner.A_StartSound(sBoltFwd, CHAN_AUTO);
	}

	void SyncAmmo()
	{
		if (Ammo2) Ammo2.Amount = clamp(Loaded(), 0, Ammo2.MaxAmount);
	}

	// ------------------------------------------------------------------
	// Firing
	// ------------------------------------------------------------------

	virtual bool CanShoot()
	{
		if (needRelease || held == H_BOLT) return false;
		if (rExtra == X_LID && (lidOpen || lidF > 0.05)) return false;
		switch (rFeed)
		{
		case F_DIRECT: return Ammo1 && Ammo1.Amount > 0;
		}
		switch (rAction)
		{
		case A_OPEN:   return magIn && magRounds > 0 && cocked;
		case A_CLOSED: return chambered && !racked;
		case A_MANUAL: return chambered && !isOpen;
		case A_BREAK:  return !isOpen && openF < 0.05 && magRounds > 0;
		}
		return magIn && magRounds > 0;
	}

	// ---- the empty case, out of the gun's own ejection port (after BD22 VR Weapons' RSA_Casings) ----
	bool CanEject()
	{
		let eo = Owner && Owner.player ? CVar.GetCVar("rsqbw_eject", Owner.player) : null;
		return rEjectMode != 0 && gp && Owner && Owner.player && Owner.player.PlayInVR && (!eo || eo.GetBool());
	}

	// Brutal Wolfenstein's spawner -> the casing it throws (actors/MISC/Casing.dec)
	static Name CaseOf(Name spawner)
	{
		if (spawner == 'BW9MMCaseSpawn') return '9MMCasing';
		if (spawner == '45acpCasingSpawn' || spawner == 'ThompsonCaseSpawn') return '45acpCasing';
		if (spawner == 'MauserCaseSpawn' || spawner == 'MG42CaseSpawn') return '792Casing';
		if (spawner == 'ShotCaseSpawn') return 'ShotgunCasing';
		if (spawner == 'PistolCaseSpawn') return 'PistolCasing';
		if (spawner == 'RifleCaseSpawn') return 'EmptyBrass';
		return 'None';
	}

	void Throw(Name what)
	{
		class<Actor> cls = RSQBW_Util.ClsActor(what);
		if (!cls) return;
		let c = Spawn(cls, gp.ToWorld(rEject), ALLOW_REPLACE);
		if (!c) return;
		Vector3 d;
		double slow = 1.0;
		if (rEjectMode == 4) d = gp.u * -frandom(0.85, 1.0) - gp.f * frandom(0.0, 0.2) + gp.l * frandom(-0.3, 0.3);
		else if (rEjectMode == 3) { d = gp.u * frandom(0.8, 1.0) - gp.l * frandom(0.15, 0.45) - gp.f * frandom(0.05, 0.25); slow = 0.8; }
		else if (rEjectMode == 2) d = gp.l * 0.75 + gp.u * frandom(0.45, 0.7) - gp.f * frandom(0.05, 0.25);
		else d = gp.l * -0.75 + gp.u * frandom(0.45, 0.7) - gp.f * frandom(0.05, 0.25);
		d = d.Unit();
		double spd = c.Speed > 0 ? c.Speed : 6;
		c.target = Owner;
		c.vel = d * spd * slow + Owner.vel;
		c.angle = atan2(d.y, d.x);
	}

	void Eject()
	{
		if (!CanEject()) return;
		Throw(CaseOf(rCasing));
		if (rCasing == 'MG42CaseSpawn') Throw('MGLinks');
	}

	void Shot()
	{
		let rc = Owner && Owner.player ? CVar.GetCVar("rsqbw_recoil", Owner.player) : null;
		kick = (!rc || rc.GetBool()) ? rKick : 0;
		kickOld = kick * 0.3;
		if (!rAuto) needRelease = true;
		if (rExtra == X_SPIN) spinVel = 40;
		if (rExtra == X_BOLT) carrier = 0;	// the bolt flies forward on the shot, then comes back if there is another round

		if (rFeed == F_DIRECT)
		{
			if (Ammo1) Ammo1.Amount--;
			SyncAmmo();
			return;
		}
		switch (rAction)
		{
		case A_OPEN:
			magRounds--;
			boltSnap = 1;
			bolt = 0;
			if (magRounds <= 0) { cocked = false; boltSnap = 0; }
			break;
		case A_CLOSED:
			chambered = false;
			boltSnap = 1;
			bolt = rBoltTravel * 0.6;
			if (magIn && magRounds > 0) { magRounds--; chambered = true; }
			else if (rLockBack) lockedBack = true;
			break;
		case A_MANUAL:
			chambered = false;	// the spent case waits for the bolt / pump
			hasCase = true;
			break;
		default:
			magRounds--;
			if (rAction == A_BREAK) spent++;
			break;
		}
		if (rFeed == F_MAG && magIn && magRounds <= 0 && !chambered)
		{
			if (rMagConsume)
			{
				magIn = false;
				ShowGunMag(Owner.player, false);
			}
			else if (rMagEjectEmpty)
			{
				magIn = false;
				DropMagOnGun(0, 0, false);
				ShowGunMag(Owner.player, false);
				Owner.A_StartSound(sMagOut, CHAN_AUTO);
			}
		}
		SyncAmmo();
	}

	// ------------------------------------------------------------------
	// Layers
	// ------------------------------------------------------------------

	// the hand itself is handed out and raised by the handler (RSQBW_Hands.Upkeep); here the gun only finds it
	void EnsureHands(PlayerPawn pm)
	{
		if (!hands || hands.Owner != pm) hands = RSQBW_Hands(pm.FindInventory("RSQBW_Hands"));
		handsOn = hands && pm.player.OffhandWeapon == hands;
		if (hands) hands.gun = self;
	}

	void SetPart(PlayerInfo plr, int id, bool on, int frame, Actor caller)
	{
		if (!on || sprIdx < 0 || !caller)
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

	void ShowGunMag(PlayerInfo plr, bool on) { if (rFeed == F_MAG) SetPart(plr, L_MAG, on, 1, self); }
	void ShowHeld(PlayerInfo plr, bool on, int frame) { if (hands) hands.Part(plr, L_HELD, on, sprIdx, frame); }

	void ShowAll(PlayerInfo plr)
	{
		let psp = plr.FindPSprite(PSP_WEAPON);
		if (psp && sprIdx >= 0) { psp.Sprite = sprIdx; psp.Frame = 0; }
		ShowGunMag(plr, magIn || held == H_RAIL);
		SetPart(plr, L_BOLT, rAction != A_NONE && (rBoltTravel > 0 || rHingeRot.Length() > 0), 2, self);
		ShowExtra(plr);
	}

	void ShowExtra(PlayerInfo plr)
	{
		bool on = rExtra == X_SPIN || rExtra == X_LID || rExtra == X_BOLT || (rExtra == X_CHAMBER && chambered);
		let psp = plr.FindPSprite(L_EXTRA);
		if (on != (psp != null)) SetPart(plr, L_EXTRA, on, 3, self);
	}

	override void Tick()
	{
		Super.Tick();
		if (rExtra == X_CHAMBER && Owner && Owner.player && Owner.player.ReadyWeapon == self) ShowExtra(Owner.player);
	}

	// ------------------------------------------------------------------
	// Rendering: every part's offset, interpolated between tics
	// ------------------------------------------------------------------

	override Vector3, Vector3 ModifyBobLayer3D(Vector3 t, Vector3 r, int layer, double ticfrac)
	{
		double k = kickOld + (kick - kickOld) * ticfrac;
		Vector3 g = (-k, 0, 0);
		Vector3 ra = (0, 0, 0);		// this part's own rotation, about pv (gun frame)
		Vector3 pv = (0, 0, 0);
		if (layer == L_MAG)
		{
			double s = railSOld + (railS - railSOld) * ticfrac;
			g += rMagRail * s;
		}
		else if (layer == L_BOLT)
		{
			if (rAction == A_BREAK)
			{
				double o = openFOld + (openF - openFOld) * ticfrac;
				g += rBoltAxis * (rBoltTravel * o);
				ra = rHingeRot * o;
				pv = rHinge;
			}
			else
			{
				double b = boltSnap > 0 ? bolt : boltOld + (bolt - boltOld) * ticfrac;
				g += rBoltAxis * b;
			}
		}
		else if (layer == L_EXTRA && rExtra == X_SPIN)
		{
			ra = (0, 0, spinOld + (spin - spinOld) * ticfrac);
			pv = rSpinPivot;
		}
		else if (layer == L_EXTRA && rExtra == X_BOLT) g += rBoltAxis * (carrierOld + (carrier - carrierOld) * ticfrac);
		else if (layer == L_EXTRA && rExtra == X_LID)
		{
			ra = rLidRot * (lidFOld + (lidF - lidFOld) * ticfrac);
			pv = rLidHinge;
		}
		// the pivot is folded into the translation (RSQBW_Util.PivotShift says why)
		return t + RSQBW_Util.ToHud(g) + RSQBW_Util.PivotShift(RSQBW_Util.ToHud(pv + g), ra), r + ra;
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
		if (invoker.CanShoot()) return ResolveState("Shoot");
		if (invoker.needRelease) return ResolveState("ReadyLoop");
		return ResolveState("Dry");
	}

	// one shot of the gun's own BWolf attack (ammo and parts are handled by Shot())
	action void A_RSQBWFire()
	{
		let w = invoker;
		if (w.sFire) A_StartSound(w.sFire, CHAN_WEAPON);
		A_AlertMonsters();
		if (w.rProjectile != 'None')
		{
			class<Actor> pr = RSQBW_Util.ClsActor(w.rProjectile);
			if (pr) A_FireProjectile(pr, 0, false, 0, -5);
		}
		else if (w.rDamage > 0)
		{
			class<Actor> puff = RSQBW_Util.ClsActor(w.rPuff);
			if (!puff) puff = "BulletPuff";
			A_FireBullets(w.rSpreadXY, w.rSpreadZ, w.rBullets, w.rDamage, puff, FBF_NORANDOM);
			if (w.rTracer)
			{
				class<Actor> tr = RSQBW_Util.ClsActor('DecorativeTracer');
				if (tr) A_FireProjectile(tr, frandom(-1, 1), false, 0, -12, 0, frandom(-1, 1));
			}
		}
		class<Actor> cs = RSQBW_Util.ClsActor(w.rCasing);
		if (w.rAction != A_MANUAL && w.rAction != A_BREAK)
		{
			if (w.CanEject()) w.Eject();
			else if (cs) A_FireProjectile(cs, -5, false, 8, -4);	// flat screen: Brutal Wolfenstein's own throw
		}
		w.Shot();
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
		invoker.SetPart(player, L_EXTRA, false, 3, invoker);
	}

	action state A_RSQBWWait()
	{
		// the BWolf fire time between shots
		A_SetTics(max(1, invoker.rTics - 1));
		return null;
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
		#### # 1 Bright { A_Light(1); A_RSQBWFire(); }
		#### # 1 { A_Light(0); return A_RSQBWWait(); }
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
	Spawn:
		TNT1 A 0 NoDelay { invoker.SetWorldLook(); }
		#### # -1;
		Stop;
	}

	// on the ground: the whole gun as one mesh (frame F)
	void SetWorldLook()
	{
		if (sprIdx >= 0) { sprite = sprIdx; frame = 5; }
	}
}
