// AMMUNITION ON THE HUD for the VR guns. Brutal Wolfenstein's status bar (SBARINFO) picks its ammo display by its own weapon
// classes (IsSelected "MP40" ...), so for these guns it showed nothing. Drawn here in its own font and place: the gun hand's
// gun bottom right (what is loaded, the reserve under it), and with a gun in each hand the off gun's bottom left, beside the
// health (as BD22 VR's VR Row shows each hand's ammo on its side). rsqbw_hud_ammo off hides it.
class RSQBW_HUD : EventHandler
{
	ui Font fnt;

	// x, y: from the screen's left (x >= 0) or right (x < 0) edge and from its bottom, in the status bar's 320x200 units
	ui void Count(RSQBW_Gun g, double x, double y)
	{
		if (!g) return;
		double k = max(1.0, Screen.GetHeight() / 200.0);
		String a = String.Format("%d", g.HudLoaded());
		String b = g.Ammo1 && g.rFeed != RSQBW_Gun.F_DIRECT ? String.Format("%d", g.Ammo1.Amount) : "";
		double cx = x >= 0 ? x * k : Screen.GetWidth() + x * k;
		double cy = Screen.GetHeight() - y * k;
		Screen.DrawText(fnt, Font.CR_WHITE, cx - fnt.StringWidth(a) * k / 2, cy, a, DTA_ScaleX, k, DTA_ScaleY, k);
		if (b != "")
		{
			Font sf = smallfont;
			Screen.DrawText(sf, Font.CR_GRAY, cx - sf.StringWidth(b) * k / 2, cy + (fnt.GetHeight() + 1) * k, b, DTA_ScaleX, k, DTA_ScaleY, k);
		}
	}

	override void RenderOverlay(RenderEvent e)
	{
		let p = players[consoleplayer];
		if (!p.mo || p.mo.health <= 0 || automapactive || gamestate != GS_LEVEL) return;
		let c = CVar.GetCVar("rsqbw_hud_ammo", p);
		if (c && !c.GetBool()) return;
		if (!fnt) { fnt = Font.FindFont("WOLFFONT"); if (!fnt) fnt = bigfont; }
		let m = RSQBW_Gun(p.ReadyWeapon);
		if (m && !(m is 'RSQBW_Melee')) Count(m, -35, 30);	// where Brutal Wolfenstein's own ammo number sits (-35, -18)
		let o = RSQBW_Gun(p.OffhandWeapon);
		if (o) Count(o, 100, 30);
	}
}
