"""make_room.py: writes RSQBW-TestRoom.wad: one empty, bright, square room (map RSQROOM) where the player starts with every
RSQBW weapon and full reserve ammunition. Load order: Brutal Wolfenstein, RSQBW, then this wad. It adds "RSQBW Test Room" to
the New Game episode list, and it replaces Brutal Wolfenstein's own test map: New Game > Test map > any skill starts in the room. From the console: map RSQROOM."""
import struct, os
S = 640; H = 192
verts = [(-S, -S), (-S, S), (S, S), (S, -S)]
tm = ['namespace = "zdoom";']
for x, y in verts: tm.append('vertex { x = %d.0; y = %d.0; }' % (x, y))
for i in range(4):
    tm.append('linedef { v1 = %d; v2 = %d; sidefront = %d; blocking = true; }' % (i, (i + 1) % 4, i))
    tm.append('sidedef { sector = 0; texturemiddle = "STONE2"; }')
tm.append('sector { heightfloor = 0; heightceiling = %d; texturefloor = "FLAT5_4"; textureceiling = "CEIL5_1"; lightlevel = 224; }' % H)
tm.append('thing { x = 0.0; y = -320.0; angle = 90; type = 1; skill1 = true; skill2 = true; skill3 = true; skill4 = true; skill5 = true; single = true; coop = true; dm = true; class1 = true; class2 = true; class3 = true; }')
for k in range(2, 5): tm.append('thing { x = %d.0; y = -400.0; angle = 90; type = %d; skill1 = true; skill2 = true; skill3 = true; skill4 = true; skill5 = true; single = true; coop = true; dm = true; class1 = true; class2 = true; class3 = true; }' % ((k - 3) * 96, k))
TEXTMAP = '\n'.join(tm) + '\n'
MAPINFO = '''map MAP99 "RSQBW Test Room"
{
	sky1 = "SKY1"
	cluster = 99
	next = "MAP99"
	nointermission
}
map RSQROOM "RSQBW Test Room"
{
	sky1 = "SKY1"
	cluster = 99
	next = "RSQROOM"
	nointermission
}
episode RSQROOM
{
	name = "RSQBW Test Room"
	noskillmenu
}
GameInfo
{
	AddEventHandlers = "RSQROOM_Handler"
}
'''
ZSCRIPT = '''version "4.5"

// In map RSQROOM every player gets every RSQBW weapon and full reserve ammunition, topped up again whenever a reserve runs dry.
class RSQROOM_Handler : EventHandler
{
	static const String GUNS[] = { %s };

	bool Here() { return level.MapName ~== "RSQROOM" || level.MapName ~== "BWTEST" || level.MapName ~== "MAP99"; }

	void Stock(PlayerPawn mo, bool weapons)
	{
		if (!mo) return;
		{
			for (int i = 0; i < GUNS.Size(); i++)
			{
				class<Inventory> c = GUNS[i];
				if (c && !mo.FindInventory(c)) mo.GiveInventory(c, 1);
				let g = RSQBW_Gun(mo.FindInventory(c));		// a second one of every gun, so each can be tried in both hands at once
				if (g && !g.second) mo.GiveInventory(c, 1);
			}
		}
		for (int i = 0; i < AllActorClasses.Size(); i++)
		{
			let a = (class<Ammo>)(AllActorClasses[i]);
			if (!a || a == 'Ammo') continue;
			let d = GetDefaultByType(a);
			if (d.MaxAmount <= 0) continue;
			let have = mo.FindInventory(a);
			if (weapons ? true : (have == null || have.Amount == 0)) mo.GiveInventory(a, d.MaxAmount);
		}
	}

	override void PlayerSpawned(PlayerEvent e)
	{
		if (Here()) Stock(players[e.PlayerNumber].mo, true);
	}

	override void WorldTick()
	{
		if (!Here()) return;
		if ((level.maptime %% 35) != 0) return;
		for (int i = 0; i < MAXPLAYERS; i++)
			if (playeringame[i]) Stock(players[i].mo, level.maptime == 35);
	}
}
'''
def build(guns, out):
    z = ZSCRIPT % ', '.join('"%s"' % g for g in guns)
    lumps = [('MAPINFO', MAPINFO.encode()), ('ZSCRIPT', z.encode()), ('RSQROOM', b''), ('TEXTMAP', TEXTMAP.encode()), ('ENDMAP', b''), ('BWTEST', b''), ('TEXTMAP', TEXTMAP.encode()), ('ENDMAP', b''), ('MAP99', b''), ('TEXTMAP', TEXTMAP.encode()), ('ENDMAP', b'')]
    data = b''; d = []; off = 12
    for n, b in lumps: d.append((off, len(b), n)); data += b; off += len(b)
    with open(out, 'wb') as f:
        f.write(struct.pack('<4sii', b'PWAD', len(lumps), off)); f.write(data)
        for o, l, n in d: f.write(struct.pack('<ii8s', o, l, n.encode()))
if __name__ == '__main__':
    import re, glob
    here = os.path.dirname(os.path.abspath(__file__)); guns = []
    for p in ('weapons.zs', 'melee.zs'):
        guns += re.findall(r'^class (RSQBW_(?!Off_)\w+) : RSQBW_(?:Gun|Melee|LugerP08|MP40|Leichenfaust)\s*$', open(here + '/../pk3/zscript/rsqbw/' + p).read(), re.M)
    build(guns, here + '/RSQBW-TestRoom.wad'); print(len(guns), 'weapons ->', here + '/RSQBW-TestRoom.wad')
