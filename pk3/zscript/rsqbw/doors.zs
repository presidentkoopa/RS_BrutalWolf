// SLIDE A DOOR BY HAND (owner 2026-12-05: "slide by hand"). Brutal Wolfenstein's doors are polyobject sliding doors
// (Polyobj_DoorSlide, special 8, on the door's faces: arg0 the polyobject, arg2 the byte angle it slides along, arg3 how far).
// Put the free off hand on a door face, hold the grab button (the same one that takes magazines: rsqbw_grabbutton) and
// move the hand along the door: the door follows the hand, from shut to fully open, and stays where you let go. Use still
// opens a door the way Brutal Wolfenstein does. A locked door asks for its key as Use does (CheckKeys).
// The door is moved by Polyobj_OR_Move (special 92), which takes over from the door's own opening or closing.
class RSQBW_Door
{
	int po, lock;
	Vector2 dir;		// unit, along the slide
	double dist;		// how far it slides open
	int byteAng;
	Line face;			// a face line; its v1 moves with the door
	Vector2 home;		// that v1 when the door is shut (at map start)
	Array<Line> faces;
}

class RSQBW_Doors : EventHandler
{
	Array<RSQBW_Door> doors;
	RSQBW_Door held[MAXPLAYERS];
	double handS0[MAXPLAYERS], doorS0[MAXPLAYERS];
	bool wasDown[MAXPLAYERS];

	const REACH = 20.0;		// map units from the door face the hand must be within

	override void WorldLoaded(WorldEvent e)
	{
		// 2026-12-12 code read: this also runs on a save load and on coming back to a hub map, and rebuilt the list
		// from where each door stood THEN: a door left open became "shut" (could not be slid shut, could be dragged a
		// further full slide through the wall). The list and its Lines are saved with the level, so keep them; only
		// let go of any grab (nobody is holding a door at load). Rebuild only if nothing came back with the level.
		if (e.IsSaveGame || e.IsReopen)
		{
			for (int n = 0; n < MAXPLAYERS; n++) { held[n] = null; wasDown[n] = false; }
			if (doors.Size()) return;
		}
		doors.Clear();
		for (int i = 0; i < level.Lines.Size(); i++)
		{
			Line l = level.Lines[i];
			if (l.special != 8 || l.args[0] <= 0) continue;
			RSQBW_Door d = null;
			for (int k = 0; k < doors.Size(); k++) if (doors[k].po == l.args[0]) { d = doors[k]; break; }
			if (!d)
			{
				d = new('RSQBW_Door');
				d.po = l.args[0];
				d.byteAng = l.args[2] & 255;
				double a = d.byteAng * (360.0 / 256.0);
				d.dir = (cos(a), sin(a));
				d.dist = l.args[3];
				d.lock = l.locknumber;
				d.face = l;
				d.home = l.v1.p;
				doors.Push(d);
			}
			d.faces.Push(l);
		}
	}

	static bool On(PlayerInfo p)
	{
		let c = CVar.GetCVar("rsqbw_doors", p);
		return !c || c.GetBool();
	}

	double Open(RSQBW_Door d) { return (d.face.v1.p - d.home) dot d.dir; }

	// the door face nearest the hand, if the hand is on it (within REACH of the segment and between floor and ceiling)
	RSQBW_Door Touch(Vector3 h)
	{
		RSQBW_Door best = null; double bd = REACH;
		for (int i = 0; i < doors.Size(); i++)
		{
			let d = doors[i];
			for (int k = 0; k < d.faces.Size(); k++)
			{
				Line l = d.faces[k];
				Vector2 a = l.v1.p, b = l.v2.p, ab = b - a;
				double len2 = ab dot ab;
				if (len2 < 1) continue;
				double t = clamp(((h.xy - a) dot ab) / len2, 0, 1);
				double dd = (h.xy - (a + ab * t)).Length();
				if (dd >= bd) continue;
				Sector s = l.frontsector;
				if (s && (h.z < s.floorplane.ZatPoint(h.xy) - 8 || h.z > s.ceilingplane.ZatPoint(h.xy) + 8)) continue;
				bd = dd; best = d;
			}
		}
		return best;
	}

	override void WorldTick()
	{
		if (!doors.Size()) return;
		for (int n = 0; n < MAXPLAYERS; n++)
		{
			if (!playeringame[n]) continue;
			let p = players[n];
			let mo = p.mo;
			bool ok = mo && mo.health > 0 && mo.OverrideAttackPosDir && On(p) && RSQ_Hands(p.OffhandWeapon);
			bool down = ok && (p.cmd.buttons & RSQBW_Gun.GrabButtons(p));
			Vector3 h = ok ? mo.OffhandPos : (0, 0, 0);
			if (down && !wasDown[n] && !held[n])
			{
				let d = Touch(h);
				if (d && (d.lock == 0 || mo.CheckKeys(d.lock, false, false)))
				{
					held[n] = d;
					handS0[n] = h.xy dot d.dir;
					doorS0[n] = Open(d);
				}
			}
			if (held[n] && !down) held[n] = null;
			wasDown[n] = down;
			let d = held[n];
			if (!d) continue;
			double want = clamp(doorS0[n] + ((h.xy dot d.dir) - handS0[n]), 0, d.dist);
			double delta = clamp(want - Open(d), -24, 24);
			if (abs(delta) < 0.5) continue;
			int ang = delta > 0 ? d.byteAng : (d.byteAng + 128) & 255;
			int dist = int(abs(delta) + 0.5);
			level.ExecuteSpecial(92, mo, null, false, d.po, dist * 8, ang, dist);	// Polyobj_OR_Move: this tic's stretch
		}
	}
}
