// Swaps Brutal Wolfenstein's 2D guns for the VR ones. BWolf is DECORATE, so ZScript can't
// inherit from it or 'replaces' it at compile time: everything is by name, at run time.

class RSQBW_Handler : EventHandler
{
	static const string kFrom[] = {
		"MP40", "Colt1911", "WaltherP38", "LugerP08", "BWRevolver", "BWThompson", "BWPapasha", "BWSTG44", "BWFG42", "BWBAR", "BWTGUN", "BWAuto5", "BWM30", "BWAA12", "BWG43", "BWGarand", "BWKar98", "BWKar98Classic", "BWMG42", "BWGatling", "BWPANZERFAUST", "Panzerschreck", "BWFM", "BWTesla", "BWKnifeAndMelee", "BWAxe2", "BWSOD", "Dual1911", "DualP38", "DualP08", "DualRevolver", "DualTommy", "DualPPSH", "DualBAR", "DualMP40", "DualFG42", "DualSTG44", "DualAuto5", "DualM30", "DUALAA12", "DualGarand", "DualG43", "DualMG42", "DualGatling", "DualTesla", "GoldenP08", "BLUEMP40", "NebelWerfer", "Leichenfaust", "Leichenfaust_1943"};
	static const string kTo[] = {
		"RSQBW_MP40", "RSQBW_Colt1911", "RSQBW_WaltherP38", "RSQBW_LugerP08", "RSQBW_Revolver", "RSQBW_Thompson", "RSQBW_PPSh41", "RSQBW_StG44", "RSQBW_FG42", "RSQBW_BAR", "RSQBW_TrenchGun", "RSQBW_Auto5", "RSQBW_M30", "RSQBW_AA12", "RSQBW_G43", "RSQBW_Garand", "RSQBW_Kar98k", "RSQBW_Kar98k", "RSQBW_MG42", "RSQBW_Gatling", "RSQBW_Panzerfaust", "RSQBW_Panzerschreck", "RSQBW_Flammenwerfer", "RSQBW_Tesla", "RSQBW_Knife", "RSQBW_Axe", "RSQBW_Spear", "RSQBW_Colt1911", "RSQBW_WaltherP38", "RSQBW_LugerP08", "RSQBW_Revolver", "RSQBW_Thompson", "RSQBW_PPSh41", "RSQBW_BAR", "RSQBW_MP40", "RSQBW_FG42", "RSQBW_StG44", "RSQBW_Auto5", "RSQBW_M30", "RSQBW_AA12", "RSQBW_Garand", "RSQBW_G43", "RSQBW_MG42", "RSQBW_Gatling", "RSQBW_Tesla", "RSQBW_GoldenP08", "RSQBW_BlueMP40", "RSQBW_Nebelwerfer", "RSQBW_Leichenfaust", "RSQBW_Leichenfaust1943"};

	override void CheckReplacement(ReplaceEvent e)
	{
		if (!e.Replacee) return;
		let on = CVar.FindCVar("sv_rsqbw_replace");
		if (on && !on.GetBool()) return;
		Name n = e.Replacee.GetClassName();
		// Doom's Fist stands for "the bare hand" to the RSQ series (the Wheel's fist card asks what replaces it): ours
		if (n == 'Fist') { e.Replacement = 'RSQBW_Fists'; return; }
		for (int i = 0; i < kFrom.Size(); i++)
		{
			if (n == Name(kFrom[i]))
			{
				class<Actor> to = kTo[i];
				if (to) e.Replacement = to;
				return;
			}
		}
	}

	// 2026-12-12 code read: the scan below turned all 100 names into classes for every player every 5 tics, all game.
	// The classes do not change while the game runs: they are looked up once (null where Brutal Wolfenstein has no such class).
	Array<class<Inventory> > cFrom, cTo;
	void CacheClasses()
	{
		if (cFrom.Size() == kFrom.Size() && cTo.Size() == kTo.Size()) return;
		cFrom.Clear(); cTo.Clear();
		for (int i = 0; i < kFrom.Size(); i++) { cFrom.Push(RSQBW_Util.ClsInventory(kFrom[i])); cTo.Push(RSQBW_Util.ClsInventory(kTo[i])); }
	}

	// guns that arrive some other way (start items, give, scripts) are swapped in the inventory
	override void WorldTick()
	{
		// the off hand, every tic (BD22 VR's Upkeep)
		for (int p = 0; p < MAXPLAYERS; p++)
			if (playeringame[p] && players[p].mo) RSQ_Hands.Upkeep(players[p].mo);
		if (level.maptime % 5) return;
		CacheClasses();
		for (int p = 0; p < MAXPLAYERS; p++)
		{
			if (!playeringame[p] || !players[p].mo) continue;
			let pm = players[p].mo;
			for (int i = 0; i < kFrom.Size(); i++)
			{
				class<Inventory> from = cFrom[i];
				class<Inventory> to = cTo[i];
				if (!from || !to) continue;
				let old = Weapon(pm.FindInventory(from, false));
				if (!old || old.GetClass() != from) continue;
				let neu = Weapon(pm.FindInventory(to));
				if (!neu)
				{
					pm.GiveInventory(to, 1);
					neu = Weapon(pm.FindInventory(to));
				}
				// Brutal Wolfenstein's "Dual" guns are its pair of that gun: ours is the gun with its second one (dual.zs)
				String fn = kFrom[i];
				if (fn.Left(4) ~== "Dual") { let g = RSQBW_Gun(neu); if (g) g.second = true; }
				bool sel = players[p].ReadyWeapon == old || players[p].PendingWeapon == old;
				if (sel && neu) players[p].PendingWeapon = neu;
				old.Destroy();
			}
		}
	}
}
