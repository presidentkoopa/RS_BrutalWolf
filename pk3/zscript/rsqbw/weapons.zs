// The Brutal Wolf VR guns. Every number for the attack (damage, spread, pellets, puff, fire time,
// sound, casing) is Brutal Wolfenstein v0.2's own; the rig numbers are measured on the meshes
// (gun frame: metres, x forward, y left, z up, origin at the grip).

// ---------------- slot 2: pistols ----------------

class RSQBW_Colt1911 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 2; Weapon.SelectionOrder 1900; Inventory.PickupMessage "Picked up a Colt M1911 (SLOT 2)"; Tag "Colt M1911"; }
	override void SetupRig()
	{
		RigAmmo('Colt1911', 'ThompsonMag', 'ColtAmmo', 'RQC1', 8);
		RigMag((0.03, 0, 0.05), (0.384, 0, 0.923), 0.06, (-0.005, 0, -0.035), (0.007, 0, -0.061));
		RigAction(A_CLOSED, (0.0, 0, 0.055), (-1, 0, 0), 0.04); rLockBack = true;
		RigBullets("1911F1", 1, 1, -1, 30, '1911PUFF', 6, false, '45acpCasingSpawn');
		RigSounds("1911R1", "1911R2", "1911R3", "1911R3", "1911R2");
		rKick = 0.02;
		sDraw = "1911R3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_WaltherP38 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 2; Weapon.SelectionOrder 1950; Inventory.PickupMessage "Picked up a Walther P38 (SLOT 2)"; Tag "Walther P38"; }
	override void SetupRig()
	{
		RigAmmo('WaltherP38', '9mmMag', 'P38Ammo', 'RQP3', 8);
		RigMag((0.0278, 0, 0.0362), (0.200, 0, 0.980), 0.06, (0.0128, 0, -0.0322), (0.0085, 0, -0.0538));	// measured by tools/import_p38.py
		RigAction(A_CLOSED, (-0.007, 0, 0.073), (-1, 0, 0), 0.0395); rLockBack = true;	// the slide, by its rear serrations
		RigBullets("38FIRE", 1, 1, -1, 20, 'HITPUFF', 6, false, 'BW9MMCaseSpawn');
		RigSounds("38R1", "38R2", "38R3", "38R3", "38R2");
		rKick = 0.018;
		sDraw = "38UP";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_LugerP08 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 2; Weapon.SelectionOrder 1920; Inventory.PickupMessage "Picked up a Luger P08 (SLOT 2)"; Tag "Luger P08"; }
	override void SetupRig()
	{
		RigAmmo('LugerP08', '9mmMag', 'P08Ammo', 'RQLU', 8);
		RigMag((0.035, 0, 0.055), (0.447, 0, 0.894), 0.06, (-0.012, 0, -0.035), (0.005, 0, -0.059));
		RigAction(A_CLOSED, (-0.03, 0, 0.06), (-0.6, 0, 0.8), 0.03); rLockBack = true;
		rExtra = X_CHAMBER;
		RigBullets("LUGFIRE", 1, 1, -1, 20, 'HITPUFF', 6, false, 'BW9MMCaseSpawn');
		RigSounds("LUGR1", "LUGR2", "LUGR3", "LUGR3", "LUGR2");
		rKick = 0.018;
		sDraw = "38UP";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_Revolver : RSQBW_Gun
{
	Default { Weapon.SlotNumber 2; Weapon.SelectionOrder 1800; Inventory.PickupMessage "Picked up a .357 Revolver (SLOT 2)"; Tag ".357 Revolver"; }
	override void SetupRig()
	{
		RigAmmo('BWRevolver', 'RevolverReserve', 'RevolverAmmo', 'RQRV', 6);
		RigPort((0.044, 0, 0.039), (0.067, 0, 0.13), 0, true);
		RigAction(A_BREAK, (0.069, 0, 0.039), (0, 1, 0), 0.035);	// the cylinder swings out to the left
		rBreakCase = 'PistolCaseSpawn';	// the empties fall out when it opens
		RigBullets("REVF1", 2, 3, -1, 60, 'RevolverPUFF', 9, false, 'None');
		RigSounds("REVR2", "REVR3", "REVR1", "REVR4", "REVR3");
		rKick = 0.025;
		sDraw = "REVUP";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

// ---------------- slot 3: submachine guns, automatic rifles ----------------

class RSQBW_MP40 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 3; Weapon.SelectionOrder 700; Inventory.PickupSound "SMGPCK"; Inventory.PickupMessage "Picked up a Machine Pistole 1940(SLOT 3)"; Obituary "%o was shot down by %k's MP40."; Tag "Machine Pistole 1940"; }
	override void SetupRig()
	{
		RigAmmo('MP40', '9mmMag', 'MPAmmo', 'RQMP', 32);
		RigMag((0.3205, 0.002, 0.101), (0, 0, 1), 0.10, (0.3205, 0.002, -0.07), (0.3205, 0.002, -0.129));
		RigAction(A_OPEN, (0.262, 0.036, 0.117), (-1, 0, 0), 0.085);
		RigBullets("MP40F1", 3, 3, -1, 20, 'HITPUFF', 4, true, 'BW9MMCaseSpawn');
		RigSounds("MP40R1", "MP40R2", "MP40R3", "MP40R3", "MP40R2");
		rKick = 0.014;
		sDraw = "MP40R3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_Thompson : RSQBW_Gun
{
	Default { Weapon.SlotNumber 3; Weapon.SelectionOrder 650; Inventory.PickupMessage "Picked up a Thompson M1A1 (SLOT 3)"; Tag "Thompson M1A1"; }
	override void SetupRig()
	{
		RigAmmo('BWThompson', 'ThompsonMag', 'TommyAmmo', 'RQTH', 30);
		RigMag((0.139, 0, 0.124), (0, 0, 1), 0.09, (0.139, 0, -0.063), (0.139, 0, -0.093));
		RigAction(A_OPEN, (0.100, -0.024, 0.120), (-1, 0, -0.043), 0.099);	// the bolt, its knob on the right (cut from the body 2026-12-04)
		RigBullets("THOMF1", 3, 3, -1, 30, '1911PUFF', 3, true, '45acpCasingSpawn');
		RigSounds("THOMR1", "THOMR2", "THOMR3", "THOMR3", "THOMR2");
		rKick = 0.014;
		rAlt = ALT_SELECT;	// fire selector
		sDraw = "THOMR3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_PPSh41 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 3; Weapon.SelectionOrder 640; Inventory.PickupMessage "Picked up a PPSh-41 (SLOT 3)"; Tag "PPSh-41"; }
	override void SetupRig()
	{
		RigAmmo('BWPapasha', 'PPSHReserve', 'PPSHAmmo', 'RQPP', 71);
		RigMag((0.182, 0.003, 0.055), (0, 0, 1), 0.06, (0.182, 0.003, -0.05), (0.182, 0.003, -0.092));
		RigAction(A_OPEN, (0.225, 0, 0.054), (-1, 0, 0), 0.07);
		RigBullets("PPSHF1", 4, 5, -1, 20, 'HITPUFF', 2, true, '45acpCasingSpawn');
		RigSounds("PPSHR1", "PPSHR2", "PPSHR3", "PPSHR3", "PPSHR2");
		rKick = 0.012;
		rAlt = ALT_SELECT;	// fire selector
		sDraw = "PPSHR3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_StG44 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 3; Weapon.SelectionOrder 600; Inventory.PickupMessage "Picked up a StG 44 (SLOT 3)"; Tag "StG 44"; }
	override void SetupRig()
	{
		RigAmmo('BWSTG44', 'STG44Reserve', 'STGAmmo', 'RQSG', 30);
		RigMag((0.16, 0.002, 0.075), (-0.15, 0, 0.989), 0.06, (0.19, 0.002, -0.08), (0.191, 0.002, -0.194));
		RigAction(A_CLOSED, (0.16, 0, 0.083), (-1, 0, 0), 0.08);
		RigBullets("STG44F1", 2, 2, -1, 40, 'STG44Puff', 5, true, 'MauserCaseSpawn');
		RigSounds("STG44R1", "STG44R2", "STG44R3", "STG44R3", "STG44R2");
		rKick = 0.016;
		rAlt = ALT_SELECT;	// fire selector
		sDraw = "STG44R3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_FG42 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 3; Weapon.SelectionOrder 590; Inventory.PickupMessage "Picked up an FG 42 (SLOT 3)"; Tag "FG 42"; }
	override void SetupRig()
	{
		RigAmmo('BWFG42', 'STG44Reserve', 'FG42Ammo', 'RQFG', 20);
		RigMag((0.033, 0.0, 0.088), (0, -1, 0), 0.06, (0.033, 0.09, 0.088), (0.033, 0.057, 0.078));	// from the left side
		RigAction(A_CLOSED, (0.188, -0.06, 0.06), (-1, 0, 0), 0.08);
		RigBullets("FG42F1", 2, 2, -1, 40, 'STG44Puff', 3, true, 'MauserCaseSpawn');
		RigSounds("FG42R1", "FG42R2", "FG42R3", "FG42R3", "FG42R2");
		rKick = 0.016;
		rAlt = ALT_SELECT;	// fire selector
		sDraw = "FG42R3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_BAR : RSQBW_Gun
{
	Default { Weapon.SlotNumber 3; Weapon.SelectionOrder 580; Inventory.PickupMessage "Picked up a Browning Automatic Rifle (SLOT 3)"; Tag "BAR"; }
	override void SetupRig()
	{
		RigAmmo('BWBAR', '3006Reserve', 'barAmmo', 'RQBA', 20);
		RigMag((0.1532, 0, 0.0508), (0, 0, 1), 0.07, (0.1532, 0, -0.0819), (0.1532, 0, -0.1119));	// measured by tools/import_bar.py
		RigAction(A_OPEN, (0.1165, 0.0346, 0.0343), (-1, 0, 0), 0.117); rHandleStays = true;	// the charging handle, left side: pulled back to cock, it goes forward again and stays there
		rExtra = X_BOLT; rCarrierTravel = 0.076;	// the bolt in the ejection port (carrier.obj, built by tools/import_bar.py)
		RigBullets("BARF1", 5, 5, -1, 100, 'barpuff', 5, true, 'MauserCaseSpawn');
		RigSounds("BARR1", "BARR2", "BARR3", "BARR3", "BARR2");
		rKick = 0.02;
		sDraw = "BARR4";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

// ---------------- slot 4: shotguns ----------------

class RSQBW_TrenchGun : RSQBW_Gun
{
	Default { Weapon.SlotNumber 4; Weapon.SelectionOrder 400; Inventory.PickupMessage "Picked up a Trench Gun (SLOT 4)"; Tag "Trench Gun"; }
	override void SetupRig()
	{
		RigAmmo('BWTGUN', 'BWShells', 'TGUNAmmo', 'RQTR', 8);
		RigPort((0.122, 0, 0.044), (0.122, 0, 0.044), 0, false);
		RigAction(A_MANUAL, (0.25, 0, 0.09), (-1, 0, 0), 0.08);	// pump: back, then forward
		RigBullets("THRGF1", 4, 2, 7, 25, 'ShotgunPuff', 12, false, 'ShotCaseSpawn'); rTracer = false;
		RigSounds("THRGR4", "THRGR4", "THRGR1", "THRGR2", "THRGR4");
		rKick = 0.03;
		rSlam = true;	// M1897: no disconnector
		sDraw = "THRGR3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_Auto5 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 4; Weapon.SelectionOrder 420; Inventory.PickupMessage "Picked up a Browning Auto-5 (SLOT 4)"; Tag "Browning Auto-5"; }
	override void SetupRig()
	{
		RigAmmo('BWAuto5', 'BWShells', 'Auto5Ammo', 'RQA5', 5);
		RigPort((0.163, 0, 0.039), (0.163, 0, 0.039), 0, false);
		RigAction(A_CLOSED, (0.16, -0.035, 0.115), (-1, 0, 0), 0.07); rLockBack = true;
		RigBullets("BR5F1", 5, 3, 10, 16, 'ShotgunPuff', 11, false, 'ShotCaseSpawn'); rTracer = false;
		RigSounds("BR5R1", "BR5R1", "BR5R2", "BR5R2", "BR5R1");
		rKick = 0.028;
		sDraw = "BR5R2";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_M30 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 4; Weapon.SelectionOrder 380; Inventory.PickupMessage "Picked up an M30 Drilling (SLOT 4)"; Tag "M30 Drilling"; }
	override void SetupRig()
	{
		RigAmmo('BWM30', 'BWShells', 'M30Ammo', 'RQM3', 2);
		RigPort((0.12, 0, 0.104), (0.122, 0, 0.104), 0, true);
		RigAction(A_BREAK, (0.3, 0, 0.1), (0, 0, -1), 0.0);
		rHinge = (0.195, 0, 0.072);	// the pin at the front of the action bar; the forearm rides on the barrels
		rHingeRot = (0, -35, 0);	// the barrels drop on the hinge (negative: what is ahead of the hinge goes down)
		rBreakCase = 'ShotCaseSpawn';
		RigBullets("M30F2", 10, 1, 9, 13, 'ShotgunPuff', 15, false, 'None'); rTracer = false;
		RigSounds("M30R1", "M30R2", "M30R1", "M30R3", "M30R2");
		rKick = 0.035;
		rAlt = ALT_DRILLING;	// secondary trigger: the rifle barrel; both triggers: both shotgun barrels
		sDraw = "M30UP"; sFireBoth = "M30F1";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_AA12 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 4; Weapon.SelectionOrder 360; Inventory.PickupMessage "Picked up an AA-12 (SLOT 4)"; Tag "AA-12"; }
	override void SetupRig()
	{
		RigAmmo('BWAA12', 'BWShells', 'AA12Ammo', 'RQAA', 20);
		RigMag((0.11, 0, 0.075), (0, 0, 1), 0.07, (0.11, 0, -0.06), (0.11, 0, -0.123));
		RigAction(A_CLOSED, (0.14, 0, 0.16), (-1, 0, 0), 0.07);
		RigBullets("AA12F1", 4, 2, 10, 16, 'ShotgunPuff', 6, true, 'ShotCaseSpawn'); rTracer = false;
		RigSounds("AA12R1", "AA12R2", "AA12R3", "AA12R3", "AA12R2");
		rKick = 0.025;
		sDraw = "AA12R3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

// ---------------- slot 5: rifles ----------------

class RSQBW_G43 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 5; Weapon.SelectionOrder 500; Inventory.PickupMessage "Picked up a Gewehr 43 (SLOT 5)"; Tag "Gewehr 43"; }
	override void SetupRig()
	{
		RigAmmo('BWG43', 'G43Reserve', 'G43Ammo', 'RQG4', 10);
		RigMag((0.202, 0, 0.06), (0, 0, 1), 0.05, (0.202, 0, 0.0), (0.202, 0, -0.021));
		RigAction(A_CLOSED, (0.10, 0, 0.096), (-1, 0, 0), 0.07); rLockBack = true;	// the bolt carrier (cut from the body 2026-12-04)
		RigBullets("G43F1", 3, 3, -1, 80, 'G43Puff', 10, false, 'MauserCaseSpawn');
		RigSounds("G43R1", "G43R2", "G43R4", "G43R3", "G43R2");
		rKick = 0.022;
		sDraw = "G43UP";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_Garand : RSQBW_Gun
{
	Default { Weapon.SlotNumber 5; Weapon.SelectionOrder 520; Inventory.PickupMessage "Picked up an M1 Garand (SLOT 5)"; Tag "M1 Garand"; }
	override void SetupRig()
	{
		RigAmmo('BWGarand', '3006Reserve', 'GarandAmmo', 'RQGA', 8);
		RigMag((0.14, 0, 0.044), (0, 0, -1), 0.05, (0.14, 0, 0.09), (0.14, 0, 0.044));	// en-bloc clip, down from the top
		rMagEjectEmpty = true;	// ping
		RigAction(A_CLOSED, (0.15, -0.015, 0.095), (-1, 0, 0), 0.07); rLockBack = true; rSeatCloses = true;	// the bolt; a clip pushed home lets it fly forward, as on the real rifle
		RigBullets("GARF1", 3, 3, -1, 100, 'G43Puff', 8, false, 'MauserCaseSpawn');
		RigSounds("GARF2", "GARR2", "GARR1", "GARR3", "GARR2");
		rKick = 0.024;
		sDraw = "GARR3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_Kar98k : RSQBW_Gun
{
	Default { Weapon.SlotNumber 5; Weapon.SelectionOrder 540; Inventory.PickupMessage "Picked up a Karabiner 98k (SLOT 5)"; Tag "Karabiner 98k"; }
	override void SetupRig()
	{
		RigAmmo('BWKar98', 'MauserClip', 'KarAmmo', 'RQKA', 5);
		RigPort((0.13, 0, 0.085), (0.127, 0, 0.09), 5, true);	// a stripper clip into the open bolt
		RigAction(A_MANUAL, (0.05, -0.045, 0.02), (-1, 0, 0), 0.08);
		RigBullets("K98F1", 0, 0, -1, 100, 'K98Puff', 11, false, 'MauserCaseSpawn');
		RigSounds("K98R1", "K98IN", "K98R1", "K98R2", "K98IN");
		rKick = 0.03;
		rAlt = ALT_GRENADE;	// cup launcher: Brutal Wolfenstein's grenades
		sDraw = "K98UP";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

// ---------------- slot 6: machine guns ----------------

class RSQBW_MG42 : RSQBW_Gun
{
	Default { Weapon.SlotNumber 6; Weapon.SelectionOrder 300; Inventory.PickupMessage "Picked up an MG 42 (SLOT 6)"; Tag "MG 42"; }
	override void SetupRig()
	{
		RigAmmo('BWMG42', 'MG42Reserve', 'MG42Ammo', 'RQMG', 100);
		RigMag((0.170, 0.013, 0.088), (0, -1, 0), 0.05, (0.170, 0.095, 0.088), (0.170, 0.118, 0.088)); rHeldHanded = true;	// the belt drum: on from the left, at the feed (its belt lies across the tray)
		RigAction(A_OPEN, (0.111, -0.088, 0.073), (-1, 0, 0), 0.08); rHandleStays = true;	// the charging handle on the right (cut from the body 2026-12-04)
		// the top cover: hinged at the front, latched at the back. Open it to change the belt box; it will not fire open.
		rExtra = X_LID; rLidHinge = (0.222, 0, 0.10); rLidRot = (0, -55, 0); rLidGrab = (-0.06, 0, 0.125);
		RigBullets("MG42F2", 6, 4, -1, 40, 'MG42Puff', 3, true, 'MG42CaseSpawn');
		RigSounds("MG42R1", "MG42R2", "MG42R3", "MG42R3", "MG42R2");
		rKick = 0.012;
		sDraw = "MG42UP"; sFire2 = "MG42F3";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_Gatling : RSQBW_Gun
{
	Default { Weapon.SlotNumber 6; Weapon.SelectionOrder 280; Inventory.PickupMessage "Picked up a Gatling Gun (SLOT 6)"; Tag "Gatling Gun"; }
	override void SetupRig()
	{
		RigAmmo('BWGatling', 'MG42Reserve', 'None', 'RQGT', 0);
		rFeed = F_DIRECT;
		rExtra = X_SPIN;
		rSpinPivot = (0.7, 0.09, -0.025);
		RigBullets("GATF1", 8, 6, -1, 40, 'MG42Puff', 2, true, 'MG42CaseSpawn');
		rKick = 0.008;
		sDraw = "GATUP"; sFireStop = "GATR2";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

// ---------------- slot 7: launchers ----------------

class RSQBW_Panzerfaust : RSQBW_Gun
{
	Default { Weapon.SlotNumber 7; Weapon.SelectionOrder 2500; Inventory.PickupMessage "Picked up a Panzerfaust (SLOT 7)"; Tag "Panzerfaust"; }
	override void SetupRig()
	{
		RigAmmo('BWPANZERFAUST', 'FaustAmmo', 'None', 'RQPF', 1);
		RigMag((0.122, 0, 0.047), (-1, 0, 0), 0.092, (0.447, 0, 0.047), (0.382, 0, -0.028));	// warhead, from the front
		rMagConsume = true;
		RigMissile("PNZF1", 'PanzerFaustGrenade', 17, false);
		RigSounds("PANR1", "PANR1", "PANR1", "PANR1", "PANR1");
		rKick = 0.04;
		sDraw = "PANUP";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_Panzerschreck : RSQBW_Gun
{
	Default { Weapon.SlotNumber 7; Weapon.SelectionOrder 2600; Inventory.PickupMessage "Picked up a Panzerschreck (SLOT 7)"; Tag "Panzerschreck"; }
	override void SetupRig()
	{
		RigAmmo('Panzerschreck', 'PanzerReserve', 'PanzerAmmo', 'RQPS', 1);
		RigMag((0.031, -0.0065, 0.138), (1, 0, 0), 0.25, (-0.54, -0.0065, 0.138), (-0.305, -0.0065, 0.097));	// rocket, in at the back
		rMagConsume = true;
		RigMissile("PANF1", 'PanRocket', 27, false);
		RigSounds("PANR1", "PANR2", "PANR3", "PANR3", "PANR2");
		rKick = 0.04;
		sDraw = "PANUP";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

// ---------------- slot 8: special ----------------

class RSQBW_Flammenwerfer : RSQBW_Gun
{
	Default { Weapon.SlotNumber 8; Weapon.SelectionOrder 2700; Inventory.PickupMessage "Picked up a Flammenwerfer (SLOT 8)"; Tag "Flammenwerfer"; }
	override void SetupRig()
	{
		RigAmmo('BWFM', 'FlammenReserve', 'None', 'RQFL', 0);
		rFeed = F_DIRECT;
		RigMissile("FLAMEF1", 'FlamethrowerMissile', 4, true);
		rKick = 0.004;
		sDraw = "FLAMEUP"; rFireLoops = true; sFireStop = "FLAMEF2"; sIdle = "FLAMELO";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
}

class RSQBW_Tesla : RSQBW_Gun
{
	Default { Weapon.SlotNumber 8; Weapon.SelectionOrder 2800; Inventory.PickupMessage "Picked up a Tesla Gewehr (SLOT 8)"; Tag "Tesla Gewehr"; }
	override void SetupRig()
	{
		RigAmmo('BWTesla', 'EnergyReserve', 'TeslaAmmo', 'RQTE', 50);
		RigMag((-0.186, 0, 0.096), (0, 0, -1), 0.06, (-0.186, 0, 0.15), (-0.186, 0, 0.096));	// battery, down into the top
		rTics = 6; rAuto = true;
		RigSounds("TESR1", "TESR2", "TESR1", "TESR2", "TESR2");
		rKick = 0.01;
		sDraw = "TESUP"; sFireStop = "TESLAOFF";	// as Brutal Wolfenstein's own gun plays them (tools/sounds/check.py)
	}
	States
	{
	Shoot:
		#### # 1 Bright
		{
			A_Light(1);
			A_StartSound("TESLAF1", CHAN_WEAPON);
			invoker.firing = true;
			A_AlertMonsters();
			class<Actor> tp = RSQBW_Util.ClsActor('TeslaPuff');
			class<Actor> ts = RSQBW_Util.ClsActor('BlueShoqueNoSfx');
			A_RailAttack(45, 0, false, "", "", RGF_SILENT | RGF_FULLBRIGHT, 0, tp, 0, 0, 500, 35, 20.0, 1.0, ts, -12, 270, 0);
			A_RailAttack(8, 10, false, "", "", RGF_SILENT | RGF_FULLBRIGHT, 0, tp, 0, 0, 500, 35, 20.0, 1.0, ts, -12, 270, 0);
			A_RailAttack(8, -15, false, "", "", RGF_SILENT | RGF_FULLBRIGHT, 0, tp, 0, 0, 500, 35, 20.0, 1.0, ts, -12, 270, 0);
			invoker.Shot();
		}
		#### # 1 { A_Light(0); return A_RSQBWWait(); }
		Goto FireEnd;
	}
}

// sprite names (registers them for MODELDEF and the psprite code)
class RSQBW_Sprites : Actor
{
	States
	{
	Spawn:
		RQMP ABCDEF 0; RQC1 ABCDEF 0; RQP3 ABCDEF 0; RQLU ABCDEF 0; RQRV ABCDEF 0; RQTH ABCDEF 0; RQPP ABCDEF 0;
		RQSG ABCDEF 0; RQFG ABCDEF 0; RQBA ABCDEF 0; RQTR ABCDEF 0; RQA5 ABCDEF 0; RQM3 ABCDEF 0; RQAA ABCDEF 0;
		RQG4 ABCDEF 0; RQGA ABCDEF 0; RQKA ABCDEF 0; RQMG ABCDEFG 0; RQNB ABCDEF 0; RQLF ABCDEF 0; RQGT ABCDEF 0; RQPF ABCDEF 0; RQPS ABCDEF 0;
		RQFL ABCDEF 0; RQTE ABCDEF 0; RQKN ABCDEF 0; RQAX ABCDEF 0; RQSD ABCDEF 0; RQFS ABCDEF 0;
		RQWH ABC 0; RQWF ABCDEFGHIJKLMNOPQRSTUVWXY 0;	// the off hand: free, and its holds
		Stop;
	}
}

// Brutal Wolfenstein's two special editions, on their gun's model with the steel recoloured (models/rs_bw/lugerp08gold,
// mp40blue: tools/gen_modeldef.py VARIANTS). Ammunition, attack and sounds are Brutal Wolfenstein's own (GLuger.dec,
// BLUEMP40.dec). Same sprite as the gun they are made from, so the rig numbers (holds, ports) are that gun's.
class RSQBW_GoldenP08 : RSQBW_LugerP08
{
	Default { Weapon.SlotNumber 2; Weapon.SelectionOrder 1910; Inventory.PickupMessage "Picked up a shiny Golden Luger (SLOT 2)"; Tag "Golden Luger"; }
	override void SetupRig()
	{
		Super.SetupRig();
		RigAmmo('GoldenP08', 'GoldMag', 'GP08Ammo', 'RQLU', 8);
		RigBullets("GLUGFire", 2, 2, -1, 100, 'K98Puff', 6, false, 'MauserCaseSpawn');
		RigSounds("GLUGR1", "GLUGR2", "GLUGR3", "GLUGR3", "GLUGR2");
		sDraw = "GLUGUP";
	}
}

class RSQBW_BlueMP40 : RSQBW_MP40
{
	Default { Weapon.SlotNumber 3; Weapon.SelectionOrder 690; Inventory.PickupMessage "Picked up a Blau Machine Pistole 1940 (SLOT 3)"; Tag "Blau Machine Pistole 1940"; }
	override void SetupRig()
	{
		Super.SetupRig();
		RigAmmo('BLUEMP40', 'BLUERESERVE', 'BLUEAmmo', 'RQMP', 32);
		RigMissile("PLSMBW", 'Plasma_Ball', 3, true);
		rCasing = 'None';
		RigSounds("BMP40R1", "BMP40R2", "BMP40R3", "BMP40R3", "BMP40R2");
		sDraw = "BMP40R3";
	}
}

// Brutal Wolfenstein's experimental launchers (NebelWerfer.dec, Leichenfaust.dec): one shot, then an automatic reload, all from
// the reserve. Models: tools/import_special.py.
class RSQBW_Nebelwerfer : RSQBW_Gun
{
	Default { Weapon.SlotNumber 7; Weapon.SelectionOrder 2700; Inventory.PickupSound "PNZPCK"; Inventory.PickupMessage "Picked up an experimental portable NebelWerfer (SLOT 7)"; Tag "Portable NebelWerfer"; }
	override void SetupRig()
	{
		// six tubes: rockets go in one at a time at the front of the cluster, from the pouch; shown in the tubes while any is loaded
		RigAmmo('NebelWerfer', 'NebelReserve', 'None', 'RQNB', 6);
		RigPort((0.42, 0, 0.048), (0.44, 0, 0.048), 1, false);
		rExtra = X_LOADED;
		RigMissile("NEBF1", 'NebRocket', 21, false);
		RigSounds("NEBR1", "NEBR1", "NEBR1", "NEBR1", "NEBR1");
		rKick = 0.05;
		sDraw = "PANUP";
	}
}

class RSQBW_Leichenfaust : RSQBW_Gun
{
	Default { Weapon.SlotNumber 9; Weapon.SelectionOrder 2900; Inventory.PickupMessage "Picked up an experimental Leichenfaust 1944 (SLOT 9)"; Tag "LeichenFaust 1944"; Obituary "%o was blown up by %k's Leichenfaust."; }
	override void SetupRig()
	{
		// an energy cell (the Tesla's battery) pushed down into the top of the stock: 200 energy, 50 a shot, as Brutal Wolfenstein
		RigAmmo('Leichenfaust', 'EnergyReserve', 'None', 'RQLF', 200);
		RigMag((-0.043, 0, 0.150), (0, 0, -1), 0.06, (-0.043, 0, 0.204), (-0.043, 0, 0.150));
		rPerShot = 50;
		RigMissile("LCHF1", 'LFBALL', 30, false);
		RigSounds("TESR1", "TESR2", "TESR1", "TESR2", "TESR2");
		rKick = 0.06;
		sDraw = "LCHUP";
	}
}

class RSQBW_Leichenfaust1943 : RSQBW_Leichenfaust
{
	Default { Inventory.PickupSound "L43PCK"; Inventory.PickupMessage "Picked up an experimental Leichenfaust 1943 (SLOT 9)"; Tag "LeichenFaust 1943"; }
	override void SetupRig()
	{
		Super.SetupRig();
		RigAmmo('Leichenfaust_1943', 'LeichenfaustAmmo', 'None', 'RQLF', 3);	// its own charges, one a shot
		rPerShot = 1;
		RigMissile("LCHF1", 'LFBALL_2', 30, false);
	}
}
