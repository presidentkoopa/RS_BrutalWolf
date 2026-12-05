"""wtable.py: the weapon table shared by the generators.
dir: (class, sprite, {frame: part})   B magazine / clip / warhead, C action, D extra, E loose round or shell (off hand)"""
import os
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PK3 = os.path.join(REPO, 'pk3') + '/'
R = PK3 + 'models/rs_bw/'
W = {
 'mp40': ('RSQBW_MP40', 'RQMP', {'B': 'mag', 'C': 'bolt'}),
 'colt1911': ('RSQBW_Colt1911', 'RQC1', {'B': 'mag', 'C': 'slide'}),
 'waltherp38': ('RSQBW_WaltherP38', 'RQP3', {'B': 'mag', 'C': 'slide'}),
 'lugerp08': ('RSQBW_LugerP08', 'RQLU', {'B': 'mag', 'C': 'toggle', 'D': 'chambered'}),
 'revolver357': ('RSQBW_Revolver', 'RQRV', {'C': 'cylinder', 'E': 'round'}),
 'thompsonm1a1': ('RSQBW_Thompson', 'RQTH', {'B': 'mag', 'C': 'bolt'}),
 'ppsh41': ('RSQBW_PPSh41', 'RQPP', {'B': 'drum', 'C': 'bolt'}),
 'stg44': ('RSQBW_StG44', 'RQSG', {'B': 'mag', 'C': 'bolt'}),
 'fg42': ('RSQBW_FG42', 'RQFG', {'B': 'mag', 'C': 'bolt'}),
 'bar': ('RSQBW_BAR', 'RQBA', {'B': 'mag', 'C': 'bolt', 'D': 'carrier'}),
 'trenchgun': ('RSQBW_TrenchGun', 'RQTR', {'C': 'pump', 'E': 'shell'}),
 'auto5': ('RSQBW_Auto5', 'RQA5', {'C': 'bolt', 'E': 'shell'}),
 'm30': ('RSQBW_M30', 'RQM3', {'C': 'barrels', 'E': 'shell'}),
 'aa12': ('RSQBW_AA12', 'RQAA', {'B': 'mag', 'C': 'handle'}),
 'g43': ('RSQBW_G43', 'RQG4', {'B': 'mag', 'C': 'bolt'}),
 'm1garand': ('RSQBW_Garand', 'RQGA', {'B': 'clip', 'C': 'bolt'}),
 'kar98k': ('RSQBW_Kar98k', 'RQKA', {'C': 'bolt', 'E': 'round'}),
 'mg42': ('RSQBW_MG42', 'RQMG', {'B': 'belt', 'C': 'handle', 'D': 'cover'}),
 'gatling': ('RSQBW_Gatling', 'RQGT', {'D': 'barrels'}),
 'panzerfaust': ('RSQBW_Panzerfaust', 'RQPF', {'B': 'warhead'}),
 'panzerschreck': ('RSQBW_Panzerschreck', 'RQPS', {'B': 'rocket'}),
 'flammenwerfer': ('RSQBW_Flammenwerfer', 'RQFL', {}),
 'teslagewehr': ('RSQBW_Tesla', 'RQTE', {'B': 'battery'}),
 'nebelwerfer': ('RSQBW_Nebelwerfer', 'RQNB', {'D': 'rockets', 'E': 'round'}),
 'leichenfaust': ('RSQBW_Leichenfaust', 'RQLF', {'B': 'cell'}),
 'knife': ('RSQBW_Knife', 'RQKN', {}),
 'axe': ('RSQBW_Axe', 'RQAX', {}),
 'spearofdestiny': ('RSQBW_Spear', 'RQSD', {}),
}
# The off hand's hold for each held part: a frame of BD22 VR's baked hold mesh (models/rsq_hands/fbx_oh_hold_R.md3, tools/holdref.json).
#   D stick magazine   A wide rifle magazine   H short box magazine   B pistol magazine   E drum   Q ammunition box
#   X shotgun shell    W one round             T short thick round
HOLD = {
 'mp40': 'D', 'thompsonm1a1': 'D', 'stg44': 'A', 'fg42': 'H', 'bar': 'H', 'g43': 'H', 'aa12': 'A',
 'colt1911': 'B', 'waltherp38': 'B', 'lugerp08': 'B',
 'ppsh41': 'E', 'mg42': 'Q', 'teslagewehr': 'H', 'm1garand': 'X',
 'panzerfaust': 'D', 'panzerschreck': 'D', 'leichenfaust': 'H', 'nebelwerfer': 'T',
 'trenchgun': 'X', 'auto5': 'X', 'm30': 'X', 'revolver357': 'W', 'kar98k': 'W',
}
