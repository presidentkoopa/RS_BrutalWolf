// Swaps Brutal Wolfenstein's 2D guns for the VR ones. BWolf is DECORATE, so ZScript can't
// inherit from it or 'replaces' it at compile time: everything is by name, at run time.

class RSQBW_Handler : EventHandler
{
	static const string kFrom[] = { "MP40" };
	static const string kTo[]   = { "RSQBW_MP40" };

	override void CheckReplacement(ReplaceEvent e)
	{
		if (!e.Replacee) return;
		Name n = e.Replacee.GetClassName();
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

	// guns that arrive some other way (start items, give, scripts) are swapped in the inventory
	override void WorldTick()
	{
		if (level.maptime % 5) return;
		for (int p = 0; p < MAXPLAYERS; p++)
		{
			if (!playeringame[p] || !players[p].mo) continue;
			let pm = players[p].mo;
			for (int i = 0; i < kFrom.Size(); i++)
			{
				class<Inventory> from = RSQBW_Util.ClsInventory(kFrom[i]);
				class<Inventory> to = RSQBW_Util.ClsInventory(kTo[i]);
				if (!from || !to) continue;
				let old = Weapon(pm.FindInventory(from, false));
				if (!old || old.GetClass() != from) continue;
				let neu = Weapon(pm.FindInventory(to));
				if (!neu)
				{
					pm.GiveInventory(to, 1);
					neu = Weapon(pm.FindInventory(to));
				}
				bool sel = players[p].ReadyWeapon == old || players[p].PendingWeapon == old;
				if (sel && neu) players[p].PendingWeapon = neu;
				old.Destroy();
			}
		}
	}
}
