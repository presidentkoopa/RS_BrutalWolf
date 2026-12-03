// RSQBW maths. Gun frame: metres, x forward (muzzle), y left, z up, origin at the pistol grip.
// World offsets are turned "metric" first: doom units / vr_vunits_per_meter, with the vertical
// axis un-stretched by the level's pixel ratio (QuestZDoom squashes Y by pixelstretch).

class RSQBW_Util abstract
{
	static double VUPM()
	{
		let cv = CVar.FindCVar("vr_vunits_per_meter");
		double v = cv ? cv.GetFloat() : 34.0;
		return v > 0 ? v : 34.0;
	}

	static double Stretch()
	{
		double s = level.pixelstretch;
		return s > 0 ? s : 1.2;
	}

	// run-time class lookup by name (BWolf classes are DECORATE, unknown when ZScript compiles)
	static clearscope class<Actor> ClsActor(Name n) { class<Actor> c = n; return c; }
	static clearscope class<Ammo> ClsAmmo(Name n) { class<Ammo> c = n; return c; }
	static clearscope class<Inventory> ClsInventory(Name n) { class<Inventory> c = n; return c; }

	static Vector3 ToMetric(Vector3 d)
	{
		double u = VUPM();
		return (d.x / u, d.y / u, d.z * Stretch() / u);
	}

	static Vector3 ToUnits(Vector3 m)
	{
		double u = VUPM();
		return (m.x * u, m.y * u, m.z * u / Stretch());
	}

	// Gun-frame vector (metres) -> HUD-model translation (the space ModifyBobLayer3D works in
	// when MODELDEF scales metre OBJs by 100): X right, Y up, Z back.
	static clearscope Vector3 ToHud(Vector3 g)
	{
		return (-g.y, g.z, -g.x);
	}
}

// A hand pose: position (doom units) and unit axes in metric world space.
// The axes come from AttackDir / OffhandDir, i.e. from the very matrix QuestZDoom draws the HUD
// model with and fires along, so the gun frame always matches what the player sees.
// (AttackAngle is not the barrel direction: it carries a -90 degree convention offset.)
class RSQBW_Pose
{
	Vector3 pos, f, l, u;
	double ang, pit, rol;

	static Vector3 DirOf(Vector3 ap)
	{
		double ca = cos(ap.x), sa = sin(ap.x), cp = cos(ap.y), sp = sin(ap.y);
		Vector3 d = (ca * cp, sa * cp, -sp * RSQBW_Util.Stretch());
		return d.Unit();
	}

	// fwd / left given as (angle, pitch, 0) from AttackDir/OffhandDir
	void SetFrom(Vector3 p, Vector3 fwdAP, Vector3 leftAP)
	{
		pos = p;
		f = DirOf(fwdAP);
		Vector3 l0 = DirOf(leftAP);
		u = (f cross l0).Unit();
		l = u cross f;
		ang = atan2(f.y, f.x);
		pit = -asin(clamp(f.z, -1, 1));
		Vector3 hl = (-sin(ang), cos(ang), 0);
		Vector3 hu = (cos(ang) * sin(pit), sin(ang) * sin(pit), cos(pit));
		rol = atan2(l dot hu, l dot hl);
	}

	// doom-unit world point -> this hand's frame (metres)
	Vector3 ToLocal(Vector3 world)
	{
		Vector3 m = RSQBW_Util.ToMetric(world - pos);
		return (m dot f, m dot l, m dot u);
	}

	Vector3 DirToLocal(Vector3 m) { return (m dot f, m dot l, m dot u); }
	Vector3 DirToWorld(Vector3 g) { return f * g.x + l * g.y + u * g.z; }

	// this hand's frame point (metres) -> doom-unit world point
	Vector3 ToWorld(Vector3 g) { return pos + RSQBW_Util.ToUnits(DirToWorld(g)); }
}
