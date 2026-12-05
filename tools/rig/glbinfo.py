import sys, json, struct
for p in sys.argv[1:]:
    d=open(p,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n])
    print('==',p,j.get('asset'))
    print(' extensions', j.get('extensionsUsed'))
    for i,nd in enumerate(j.get('nodes',[])): print('  node',i,nd.get('name'),'mesh',nd.get('mesh'),'children',nd.get('children'),{k:nd[k] for k in ('translation','rotation','scale','matrix') if k in nd})
    for i,m in enumerate(j.get('meshes',[])):
        for pr in m['primitives']:
            a=j['accessors'][pr['attributes']['POSITION']]; print('  mesh',i,m.get('name'),'verts',a['count'],'tris',j['accessors'][pr['indices']]['count']//3 if 'indices' in pr else '?','min',[round(x,3) for x in a['min']],'max',[round(x,3) for x in a['max']],'mat',pr.get('material'),list(pr['attributes']))
    for i,m in enumerate(j.get('materials',[])): print('  material',i,m.get('name'),list(m.get('pbrMetallicRoughness',{}).keys()),[k for k in m if 'Texture' in k])
    for i,im in enumerate(j.get('images',[])): print('  image',i,im.get('name'),im.get('mimeType'),j['bufferViews'][im['bufferView']]['byteLength'] if 'bufferView' in im else im.get('uri'))
    print('  animations',[(a.get('name'),len(a['channels'])) for a in j.get('animations',[])],'skins',len(j.get('skins',[])))
