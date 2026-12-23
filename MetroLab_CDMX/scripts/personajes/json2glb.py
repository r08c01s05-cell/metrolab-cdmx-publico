import json,struct,base64,sys,os
src,dst=sys.argv[1:3]
for f in sorted(os.listdir(src)):
    if not f.endswith('.json'):continue
    j=json.load(open(os.path.join(src,f)));j.pop('_restpose',None)
    bin=base64.b64decode(j['buffers'][0]['uri'].split(',',1)[1]);j['buffers']=[{'byteLength':len(bin)}]
    js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((4-len(js)%4)%4);bin+=b'\0'*((4-len(bin)%4)%4)
    out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(bin))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bin),0x004E4942)+bin
    open(os.path.join(dst,f.replace('.gltf.json','.glb')),'wb').write(out)
