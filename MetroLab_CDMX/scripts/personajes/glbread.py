import json,struct,numpy as np
def load(path):
    d=open(path,'rb').read()
    n=struct.unpack('<I',d[12:16])[0];js=json.loads(d[20:20+n]);o=20+n
    bn=d[o+8:] if o+8<len(d) else b''
    return js,bn
def acc(js,bn,i):
    a=js['accessors'][i];bv=js['bufferViews'][a['bufferView']]
    cnt={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dt={5126:np.float32,5123:np.uint16,5121:np.uint8,5125:np.uint32}[a['componentType']]
    off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(bn,dt,count=a['count']*cnt,offset=off).reshape(-1,cnt)
def body(path,name='cuerpo_mh'):
    js,bn=load(path)
    m=[x for x in js['meshes'] if x['name']==name][0]['primitives'][0]
    P=acc(js,bn,m['attributes']['POSITION']);J=acc(js,bn,m['attributes']['JOINTS_0']);W=acc(js,bn,m['attributes']['WEIGHTS_0'])
    F=acc(js,bn,m['indices']).reshape(-1,3)
    sk=js['skins'][0]['joints'];names=[js['nodes'][j]['name'] for j in sk]
    return P,J,W,F,names
