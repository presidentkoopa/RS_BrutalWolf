// RSQBW_Gun: base of every Brutal Wolf VR gun.
//
// The gun is drawn from separate meshes, one psprite layer per moving part, each with its own
// MODELDEF frame of the gun's sprite:
//   A body   B magazine / clip / warhead (or the held round)   C action (bolt, slide, pump, barrels)
//   D extra (chambered round, spinning barrels)   E a loose round / shell held in the off hand
// Parts move through ModifyBobLayer3D (translation) and ModifyBobPivotLayer3D (hinges), so nothing
// is hidden or swapped. A part in the off hand is a layer of the off-hand weapon (RSQ_Hands),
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
	const L_MAG   = 2150;	// 2140 / 2141 are RSQ LaserSight's: with both loaded the magazine and bolt vanished
	const L_BOLT  = 2151;
	const L_EXTRA = 2152;
	const L_HELD  = 2201;	// caller: RSQ_Hands

	enum EFeed { F_MAG, F_PORT, F_DIRECT };
	enum EAct { A_NONE, A_OPEN, A_CLOSED, A_MANUAL, A_BREAK };
	enum EHeld { H_NONE, H_MAG, H_RAIL, H_BOLT, H_ROUND };
	// the secondary trigger (rsqbw_altfire), as agreed with the owner 2026-12-05:
	//   ALT_SELECT   the fire selector: automatic / single shots (StG 44, FG 42, Thompson, PPSh-41)
	//   ALT_DRILLING the M30: the secondary trigger alone fires its rifle barrel (one 7.92 round, loaded from the Mauser
	//                reserve as the gun is shut); both triggers together fire both shotgun barrels
	//   ALT_GRENADE  the Kar98k's cup launcher: one of Brutal Wolfenstein's grenades, thrown hard
	// rSlam: a pump gun with no trigger disconnector (the M1897 trench gun) fires as the pump closes if the trigger is held.
	// (Rifle butts and pistol whips are left to RSQ Melee.)
	enum EAlt { ALT_NONE, ALT_SELECT, ALT_DRILLING, ALT_GRENADE };
	int rAlt;
	bool rSlam, semi, both, rifleLoaded, rifleInit;
	bool second;		// two of this gun are carried (dual.zs): set on the main-hand class
	bool stateOnCopy;	// with one of this gun: what is loaded is on its off-hand version right now (dual.zs Carry)

	void LoadRifleBarrel()
	{
		if (rAlt != ALT_DRILLING || rifleLoaded || !AltOn() || !Owner) return;
		let rr = Owner.FindInventory('MauserClip');
		if (rr && rr.Amount > 0) { rr.Amount--; rifleLoaded = true; }
	}
	enum EExtra { X_NONE, X_CHAMBER, X_SPIN, X_LID, X_BOLT, X_LOADED };	// X_LOADED: shown while anything is loaded (the Nebelwerfer's rockets)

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
	// test23, each as Brutal Wolfenstein's own gun plays it (its SelectAnimation / Fire / FireStop states):
	Sound sDraw;		// brought up
	Sound sFire2;		// fire, every other shot (MG 42: F2 / F3)
	Sound sFireBoth;	// both barrels at once (M30: M30F1)
	Sound sFireStop;	// trigger let go after firing (Gatling spin-down, flamethrower cut-off, Tesla power-off)
	int rPerShot;		// a direct-fed gun's ammunition per shot (the Leichenfaust 1944: 50 energy); 0 = 1
	Sound sCycle; int rCycleAt, cycleTic;	// a reload sound this many tics after each shot (the Nebelwerfer's next rocket)
	bool rFireLoops;	// sFire is a loop held while firing (the flamethrower), not a shot
	Sound sIdle;		// a loop while the gun is in the hand (the flamethrower's pilot light)
	Sound lastSnd; int lastSndTic; bool firing, fireFlip;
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
	RSQ_Hands hands;
	bool railOut;			// the magazine on the rail has been outside the seat depth (one pulled from the gun starts inside it)
	bool handsOn;			// our hand is the off-hand weapon: hand reloading works
	int noAmmoTic;
	// DUAL WIELD (dual.zs): an off-hand copy of a gun is the same class with bOffhandWeapon. It takes its pose and trigger
	// from the off controller and draws its parts on layers of its own. With a gun in each hand nothing is free to work a
	// magazine, so each gun reloads by BD22 VR's gesture: point it at the ground and pull its trigger.
	const OFF_LAYERS = 30;
	bool Mine(PlayerInfo plr) { return (bOffhandWeapon ? plr.OffhandWeapon : plr.ReadyWeapon) == self; }
	static bool TwoGuns(PlayerInfo plr) { return RSQBW_Gun(plr.OffhandWeapon) != null; }
	RSQBW_Pose gp, op;
	bool lefty;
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
		// what is loaded, counted where other mods read it (Weapon.Ammo2: RSQ Gun Cards' watch card): a gun with no loaded-ammo
		// item of Brutal Wolfenstein's gets the pack's own counter, and an off-hand gun its own (it used to share the main gun's)
		if (rFeed != F_DIRECT && (bOffhandWeapon || !AmmoType2)) AmmoType2 = bOffhandWeapon ? (class<Ammo>)('RSQBW_OffMagCount') : (class<Ammo>)('RSQBW_MagCount');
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

	clearscope int HudLoaded() const { return (rFeed == F_DIRECT) ? (Ammo1 ? Ammo1.Amount : 0) : (magIn || rFeed == F_PORT ? magRounds : 0) + (chambered ? 1 : 0); }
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

		if (!Mine(plr))
		{
			if (held != H_NONE) LetGo(pm, false);
			if (firing || sIdle) SoundTick(plr, false);
			return;
		}
		SoundTick(plr, true);

		EnsureHands(pm);
		if (bOffhandWeapon || TwoGuns(plr)) handsOn = false;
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
		if (!(plr.cmd.buttons & (bOffhandWeapon ? BT_OFFHANDATTACK : BT_ATTACK))) needRelease = false;

		// The engine fills in AttackDir / OffhandDir when it first draws a VR frame. A tic can run before that (map start under
		// load): calling them then is a call through a null pointer and the engine dies (seen under gdb, AF_AActor_AttackDir).
		if (!pm.OverrideAttackPosDir) return;
		lefty = RSQBW_Util.Lefty();
		if (!rifleInit) { rifleInit = true; LoadRifleBarrel(); }	// picked up shut: the rifle barrel is loaded if there is a round for it
		if (bOffhandWeapon) gp.SetFrom(pm.OffhandPos, pm.OffhandDir(pm, pm.angle, pm.pitch), pm.OffhandDir(pm, pm.angle, pm.pitch + 90), !lefty);
		else gp.SetFrom(pm.AttackPos, pm.AttackDir(pm, pm.angle, pm.pitch), pm.AttackDir(pm, pm.angle, pm.pitch + 90), lefty);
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
					Snd(sMagOut);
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
				Snd(sLoad);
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
		if (rAction == A_BREAK) return HingeMove(rPort + rBoltAxis * (rBoltTravel * openF));
		return rPort;
	}

	// a point on a part that turns on rHinge (the M30's barrels), where it is with the action openF open. Pitch only: negative
	// pitch = what is ahead of the hinge goes down (the drawing's sign, seen in the engine)
	Vector3 HingeMove(Vector3 p)
	{
		double a = rHingeRot.y * openF;
		if (a == 0) return p;
		Vector3 d = p - rHinge;
		double c = cos(a), s = sin(a);
		return rHinge + (d.x * c - d.z * s, d.y, d.x * s + d.z * c);
	}

	// ---- actions -------------------------------------------------------

	void ActionMoved(double b)
	{
		bool back = b >= rBoltTravel * 0.9;
		switch (rAction)
		{
		case A_OPEN:
			if (back && !cocked) { cocked = true; Snd(sBoltBack); }
			break;
		case A_CLOSED:
			if (back && !racked)
			{
				racked = true;
				if (chambered) chambered = false;	// the round in the chamber flies out
				lockedBack = false;
				Snd(sBoltBack);
			}
			break;
		case A_MANUAL:
			if (back && !isOpen)
			{
				isOpen = true;
				if (chambered) chambered = false;	// eject the live round
				cocked = false;
				if (hasCase) { hasCase = false; Eject(); }	// and the spent case, out of the port
				Snd(sBoltBack);
			}
			else if (isOpen && b <= rBoltTravel * 0.1)
			{
				isOpen = false;
				if (magIn && magRounds > 0) { magRounds--; chambered = true; }
				Snd(sBoltFwd);
				if (rSlam && AltOn()) needRelease = false;	// slam fire: a held trigger fires as the pump comes home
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
			Snd(sBoltFwd);
			break;
		case A_OPEN:
			if (!cocked) Snd(sBoltFwd);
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
		Snd(sBoltFwd);
	}

	void ToggleBreak()
	{
		isOpen = !isOpen;
		if (!isOpen) LoadRifleBarrel();	// shutting the Drilling: its rifle barrel takes one round from the Mauser reserve
		Snd(isOpen ? sBoltBack : sBoltFwd);
		if (isOpen && spent > 0)
		{
			// the fired cases fall out as it opens
			class<Actor> cs = RSQBW_Util.ClsActor(rBreakCase);
			for (int i = 0; cs && i < spent; i++)
			{
				let c = Spawn(cs, gp.ToWorld(PortNow() + (frandom(-0.01, 0.01), frandom(-0.01, 0.01), 0)), ALLOW_REPLACE);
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
		Snd(lidOpen ? sBoltBack : sBoltFwd);
	}

	void SeatMag(int rounds)
	{
		magIn = true;
		magRounds = rounds;
		Snd(sMagIn);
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
			if (rAction == A_BREAK) hg = HingeMove(hg);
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
			Snd(sMagOut);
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
		// 2026-12-12 code read: the gun (and this stamp) goes on to the next map, where maptime starts again: the difference
		// came out negative, always "under a second", and muted this until the new map's clock passed the old stamp.
		// A stamp in the future is from the last map: long ago.
		int dt = level.maptime - noAmmoTic;
		if (noAmmoTic > 0 && dt >= 0 && dt < 35) return;
		noAmmoTic = level.maptime;
		pm.A_StartSound(sDry, CHAN_AUTO, CHANF_DEFAULT, 0.8);
		String what = Ammo1 ? Ammo1.GetTag() : "ammo";
		pm.A_Print(String.Format("No %s left", what), 1.5);
	}

	// a point / a direction given in the off hand's drawn frame (a right hand: the engine mirrors it left-right on the
	// off controller), seen from the gun
	// a point / direction of the off hand's DRAWN frame, seen from the gun. The off hand is the mirrored (left) controller for a
	// right-handed player, so its drawn left is the world's right; for a left-handed player it is the right controller, unmirrored.
	Vector3 HandPt(Vector3 d) { return gp.ToLocal(op.ToWorld((d.x, lefty ? d.y : -d.y, d.z))); }
	Vector3 HandDir(Vector3 d) { return gp.DirToLocal(op.DirToWorld((d.x, lefty ? d.y : -d.y, d.z))); }

	// what the off hand shows: a hold frame (0 and up) while it has this gun's part, else -1 open, -2 fist
	clearscope int HandLook()
	{
		if (held == H_MAG || held == H_RAIL || held == H_ROUND) return rHoldFrame;
		if (held == H_BOLT) return -2;
		return -1;
	}

	// THE RSQ TACTICAL RIG'S AMMO POUCH (as BD22 VR Reloaded, its vreload.zs RigPouch): with the rig loaded and its Ammo Pouch
	// on, every magazine, shell and round comes ONLY from the pouch left of the rig's belt buckle. Asked by name
	// (RSQTR_RigService "pouch.at", the off hand: 1 in it, 0 not, -1 no pouch), so nothing needs the rig. "Ammo From the Rig's
	// Pouch Only" (rsqbw_rig_pouch) off, or no answer: the pack's own rule below.
	static int RigPouch(PlayerPawn pm)
	{
		let c = CVar.GetCVar("rsqbw_rig_pouch", pm.player);
		if (c && !c.GetBool()) return -1;
		let s = ServiceIterator.Find("RSQTR_RigService").Next();
		if (!s) return -1;
		return s.GetInt("pouch.at", "", 1, 0, pm);
	}

	bool InPouch(PlayerPawn pm)
	{
		int rp = RigPouch(pm);
		if (rp >= 0) return rp == 1;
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
			Snd(sMagOut);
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
			Snd(sMagIn);
		}
		else
		{
			int n = min(room, Ammo1.Amount);
			if (n <= 0) return;
			Ammo1.Amount -= n;
			magRounds += n;
			Snd(sLoad);
		}
		isOpen = false;
		lockedBack = false;
		if ((rAction == A_CLOSED || rAction == A_MANUAL) && !chambered && magRounds > 0) { magRounds--; chambered = true; }
		if (rAction == A_OPEN) cocked = true;
		if (rAction == A_MANUAL) bolt = 0;
		Snd(sBoltFwd);
	}

	// a handling sound. Brutal Wolfenstein's rack / bolt samples are the whole movement, back AND forward, so when a gun uses one
	// sample for both the forward half is not played again within half a second of the back half (it played twice: test22).
	void Snd(Sound snd)
	{
		if (!Owner || !snd) return;
		int dt = level.maptime - lastSndTic;	// 2026-12-12 code read: a stamp from the last map (negative) is long ago, as NoAmmo
		if (snd == lastSnd && dt >= 0 && dt < 18) return;
		lastSnd = snd; lastSndTic = level.maptime;
		Owner.A_StartSound(snd, CHAN_AUTO);
	}

	void SyncAmmo()
	{
		// an off-hand gun counts into its own item (RSQBW_OffMagCount), so the main gun's count stays its own
		if (bOffhandWeapon && Ammo2 && !(Ammo2 is 'RSQBW_OffMagCount')) return;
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
		case F_DIRECT: return Ammo1 && Ammo1.Amount >= max(1, rPerShot);
		}
		switch (rAction)
		{
		case A_OPEN:   return magIn && magRounds > 0 && cocked;
		case A_CLOSED: return chambered && !racked;
		case A_MANUAL: return chambered && !isOpen;
		case A_BREAK:  return !isOpen && openF < 0.05 && magRounds > 0;
		}
		return (magIn || rFeed == F_PORT) && magRounds >= max(1, rPerShot);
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
		if (!rAuto || semi) needRelease = true;
		if (rExtra == X_SPIN) spinVel = 40;
		if (rExtra == X_BOLT) carrier = 0;	// the bolt flies forward on the shot, then comes back if there is another round

		if (rFeed == F_DIRECT)
		{
			if (Ammo1) Ammo1.Amount = max(0, Ammo1.Amount - max(1, rPerShot));
			if (sCycle) cycleTic = level.maptime + rCycleAt;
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
			magRounds = max(0, magRounds - max(1, rPerShot));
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
				Snd(sMagOut);
			}
		}
		SyncAmmo();
	}

	// ------------------------------------------------------------------
	// Layers
	// ------------------------------------------------------------------

	// the hand itself is handed out and raised by the handler (RSQ_Hands.Upkeep); here the gun only finds it
	void EnsureHands(PlayerPawn pm)
	{
		if (!hands || hands.Owner != pm) hands = RSQ_Hands(pm.FindInventory("RSQ_Hands"));
		handsOn = hands && pm.player.OffhandWeapon == hands;
		if (hands && !bOffhandWeapon) hands.gun = self;
	}

	void SetPart(PlayerInfo plr, int id, bool on, int frame, Actor caller)
	{
		if (bOffhandWeapon && id >= L_MAG && id <= L_EXTRA) id += OFF_LAYERS;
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
	override bool HandlePickup(Inventory item)
	{
		// Brutal Wolfenstein's own Dual Wield key (KEYCONF "dual" = puke 308: StartDualWield) works the pack's dual wield, as
		// BD22 VR Reloaded takes Brutal Doom's token. Only the gun in the main hand answers, once per token.
		if (item && item.GetClassName() == 'StartDualWield' && Owner && Owner.player && Owner.player.ReadyWeapon == self)
		{
			RSQBW_Dual.Toggle(Owner.player);
			item.bPickupGood = true;
			return true;
		}
		if (item.GetClass() == GetClass() && Owner && !RSQBW_Dual.IsCopy(self)) RSQBW_Dual.Second(Owner, self);
		return Super.HandlePickup(item);
	}

	bool rHeldHanded;	// the held magazine is not the same left and right (MG 42 drum): a left-handed player gets frame G
	void ShowHeld(PlayerInfo plr, bool on, int frame) { if (hands) hands.Part(plr, L_HELD, on, sprIdx, (frame == 1 && rHeldHanded && lefty) ? 6 : frame); }

	void ShowAll(PlayerInfo plr)
	{
		let psp = plr.FindPSprite(bOffhandWeapon ? PSP_OFFHANDWEAPON : PSP_WEAPON);
		if (psp && sprIdx >= 0) { psp.Sprite = sprIdx; psp.Frame = 0; }
		ShowGunMag(plr, magIn || held == H_RAIL);
		SetPart(plr, L_BOLT, rAction != A_NONE && (rBoltTravel > 0 || rHingeRot.Length() > 0), 2, self);
		ShowExtra(plr);
	}

	void ShowExtra(PlayerInfo plr)
	{
		bool on = rExtra == X_SPIN || rExtra == X_LID || rExtra == X_BOLT || (rExtra == X_CHAMBER && chambered) || (rExtra == X_LOADED && magRounds > 0);
		let psp = plr.FindPSprite(bOffhandWeapon ? L_EXTRA + OFF_LAYERS : L_EXTRA);
		if (on != (psp != null)) SetPart(plr, L_EXTRA, on, 3, self);
	}

	override void Tick()
	{
		Super.Tick();
		if ((rExtra == X_CHAMBER || rExtra == X_LOADED) && Owner && Owner.player && Mine(Owner.player)) ShowExtra(Owner.player);
	}

	// ------------------------------------------------------------------
	// Rendering: every part's offset, interpolated between tics
	// ------------------------------------------------------------------

	override Vector3, Vector3 ModifyBobLayer3D(Vector3 t, Vector3 r, int layer, double ticfrac)
	{
		if (bOffhandWeapon && layer >= L_MAG + OFF_LAYERS && layer <= L_EXTRA + OFF_LAYERS) layer -= OFF_LAYERS;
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

	action void A_RSQBWDraw()
	{
		if (invoker.sDraw) A_StartSound(invoker.sDraw, CHAN_AUTO);
		invoker.ShowAll(player);
	}

	// trigger let go after firing, and the in-hand loop (DoEffect)
	void SoundTick(PlayerInfo plr, bool mine)
	{
		if (!Owner) return;
		if (firing && (!mine || !(plr.cmd.buttons & (bOffhandWeapon ? BT_OFFHANDATTACK : BT_ATTACK))))
		{
			firing = false;
			if (rFireLoops) Owner.A_StopSound(CHAN_WEAPON);
			if (sFireStop) Owner.A_StartSound(sFireStop, CHAN_AUTO);
		}
		// 2026-12-12 code read: a cycle due further off than rCycleAt was set on the last map (maptime starts again): drop it
		if (cycleTic > 0 && cycleTic - level.maptime > rCycleAt) cycleTic = 0;
		if (cycleTic > 0 && level.maptime >= cycleTic) { cycleTic = 0; if (sCycle && mine) Owner.A_StartSound(sCycle, CHAN_AUTO); }
		if (sIdle)
		{
			int ch = bOffhandWeapon ? CHAN_7 + 1 : CHAN_7;
			bool want = mine && !firing && Ammo1 && Ammo1.Amount > 0;
			bool on = Owner.IsActorPlayingSound(ch, sIdle);
			if (want && !on) Owner.A_StartSound(sIdle, ch, CHANF_LOOPING, 0.6);
			else if (!want && on) Owner.A_StopSound(ch);
		}
	}

	bool AltOn()
	{
		let c = Owner && Owner.player ? CVar.GetCVar("rsqbw_altfire", Owner.player) : null;
		return !c || c.GetBool();
	}

	// the secondary trigger
	action state A_RSQBWAlt()
	{
		let w = invoker;
		if (!w.AltOn() || w.rAlt == ALT_NONE) return ResolveState("ReadyLoop");
		if (w.rAlt == ALT_SELECT)
		{
			w.semi = !w.semi;
			A_Print(w.semi ? "Single shots" : "Automatic", 1.0);
			A_StartSound(w.sDry, CHAN_AUTO, CHANF_DEFAULT, 0.7);
			return ResolveState("AltWait");
		}
		if (w.rAlt == ALT_DRILLING)
		{
			if (w.isOpen || w.openF > 0.05) return ResolveState("ReadyLoop");
			if (player.cmd.buttons & (invoker.bOffhandWeapon ? BT_OFFHANDATTACK : BT_ATTACK))
			{
				// both triggers: both shotgun barrels
				if (!w.CanShoot()) return ResolveState("Dry");
				w.both = true;
				return ResolveState("Shoot");
			}
			if (!w.rifleLoaded) return ResolveState("Dry");
			w.rifleLoaded = false;
			A_StartSound("K98F1", CHAN_WEAPON);
			A_AlertMonsters();
			class<Actor> rp = RSQBW_Util.ClsActor('K98Puff');
			if (!rp) rp = "BulletPuff";
			A_FireBullets(0, 0, -1, 100, rp, FBF_NORANDOM);	// the Kar98k's shot
			w.kick = w.rKick * 1.3; w.kickOld = w.kick * 0.3;
			return ResolveState("AltWait");
		}
		// ALT_GRENADE
		let gr = FindInventory('BWGrenadeAmmo');
		class<Actor> gc = RSQBW_Util.ClsActor('BWPlayerGranate');
		if (!gc || !gr || gr.Amount < 1)
		{
			A_Print("No grenades", 1.0);
			return ResolveState("Dry");
		}
		if (!FindInventory('InfiniteGrenades')) gr.Amount--;
		A_StartSound("Launch/granate", CHAN_WEAPON);
		A_AlertMonsters();
		let g = A_FireProjectile(gc, 0, false, 0, 0);
		if (g) g.vel *= 2.2;		// off a cup launcher, not out of the hand
		w.kick = w.rKick * 1.5; w.kickOld = w.kick * 0.3;
		return ResolveState("GrenadeWait");
	}

	action state A_RSQBWTryFire()
	{
		// a gun in each hand: pointed at the ground, the trigger reloads it (BD22 VR's gesture)
		if (TwoGuns(player) && invoker.gp && invoker.gp.f.z < -0.8 && invoker.rFeed != F_DIRECT)
		{
			invoker.QuickReload(PlayerPawn(self));
			invoker.needRelease = true;
			return ResolveState("AltWait");
		}
		if (invoker.CanShoot())
		{
			if (invoker.rAlt == ALT_DRILLING && invoker.AltOn() && (player.cmd.buttons & BT_ALTATTACK)) invoker.both = true;
			return ResolveState("Shoot");
		}
		if (invoker.needRelease) return ResolveState("ReadyLoop");
		return ResolveState("Dry");
	}

	// one shot of the gun's own BWolf attack (ammo and parts are handled by Shot())
	action void A_RSQBWFire()
	{
		let w = invoker;
		w.firing = true;
		Sound fs = w.sFire;
		if (w.both && w.sFireBoth) fs = w.sFireBoth;
		else if (w.sFire2) { w.fireFlip = !w.fireFlip; if (w.fireFlip) fs = w.sFire2; }
		if (w.rFireLoops) { if (fs && !IsActorPlayingSound(CHAN_WEAPON, fs)) A_StartSound(fs, CHAN_WEAPON, CHANF_LOOPING); }
		else if (fs) A_StartSound(fs, CHAN_WEAPON);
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
			// 2026-12-12 code read: with True Bullets on, Brutal Wolfenstein's DecorativeTracer (its own origin, 12 units off
			// to the side, a random degree off the line) was a second streak beside the round: BD22 VR took its own out for
			// the same reason (2.0.6i). Here we fire it ourselves, so it is skipped at the source (BW's other users untouched).
			if (w.rTracer && !RSQBW_Rounds.On())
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
		if (w.both)
		{
			w.both = false;
			if (w.rDamage > 0 && w.magRounds > 0)
			{
				w.needRelease = false;
				class<Actor> puff2 = RSQBW_Util.ClsActor(w.rPuff);
				if (!puff2) puff2 = "BulletPuff";
				A_FireBullets(w.rSpreadXY, w.rSpreadZ, w.rBullets, w.rDamage, puff2, FBF_NORANDOM);
				w.Shot();
				w.kick *= 1.6;
			}
		}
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
		invoker.SoundTick(player, false);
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
		TNT1 A 0 A_RSQBWDraw;
		#### # 1 A_Raise(12);
		Wait;
	Deselect:
		#### # 0 A_RSQBWPutAway;
		#### # 1 A_Lower(12);
		Wait;
	Ready:
		TNT1 A 0 A_RSQBWShowParts;	// a real sprite here: Weapon.TryPickup validates the Ready frame
	ReadyLoop:
		#### # 1 A_WeaponReady(WRF_ALLOWRELOAD);
		Loop;
	Fire:
		#### # 0 A_RSQBWTryFire;
		Goto ReadyLoop;
	// Brutal Wolf's quick moves (grenade, slide, knife, axe, flip) jump the held gun to these by name;
	// a gun without them loses its picture. In VR the gun stays in your hand, so they just carry on.
	GrenadeFlash:
	SlideFlash:
	KnifeFlash:
	AxeFlash:
	FlipFlash:
		#### # 0;
		Goto Ready;
	Shoot:
		#### # 1 Bright { A_Light(1); A_RSQBWFire(); }
		#### # 1 { A_Light(0); return A_RSQBWWait(); }
	FireEnd:
		#### # 0 A_ReFire;
		Goto ReadyLoop;
	Dry:
		#### # 8 A_RSQBWDry;
		Goto ReadyLoop;
	AltFire:
		#### # 0 A_JumpIf(invoker.rAlt != ALT_DRILLING, 2);
		#### # 4;		// the Drilling: a moment for the other trigger, so both pulled together is both barrels
		#### # 0 A_RSQBWAlt;
		Goto ReadyLoop;
	AltWait:
		#### # 10;
		Goto ReadyLoop;
	GrenadeWait:
		#### # 35;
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

// the loaded rounds of a gun with no loaded-ammo item of Brutal Wolfenstein's, and of the off-hand gun (gun.zs BeginPlay)
class RSQBW_MagCount : Ammo
{
	Default { Inventory.MaxAmount 999; Ammo.BackpackMaxAmount 999; +INVENTORY.IGNORESKILL; +INVENTORY.UNDROPPABLE; +INVENTORY.UNTOSSABLE; Inventory.Icon "TNT1A0"; }
}
class RSQBW_OffMagCount : RSQBW_MagCount {}
