# Bolsos y maleta: cada pieza sigue a un solo hueso. Venian con pesos copiados del cuerpo mas cercano (muslo, pantorrilla, un dedo, el pie)
# y al caminar o sentarse la malla se partia en esquirlas. El bolso y sus asas van con la mano izquierda; la maleta de ruedas, con la raiz.
# uso: python3 rigidos.py carpeta_json    (modifica los .gltf.json en sitio; correr antes de rigclips.py y sitfix.py)
import json,base64,sys,os
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import posar
REGLAS={'bolsa':'hand_l','bolsa_asas':'hand_l','maleta':'Root','maleta_asa':'Root','maleta_nervios':'Root','maleta_ruedas':'Root'}
def run(path):
    m=posar.Modelo(path);J=m.J;hechas=[]
    for nom,hueso in REGLAS.items():
        try:i,p=m.malla(nom)
        except KeyError:continue
        jn=[m.N[j]['name'] for j in m.skin_de(i)['joints']]
        if hueso not in jn:continue
        k=jn.index(hueso)
        for attr,val in (('JOINTS_0',[k,0,0,0]),('WEIGHTS_0',[1,0,0,0])):
            a=J['accessors'][p['attributes'][attr]];bv=J['bufferViews'][a['bufferView']];off=bv.get('byteOffset',0)+a.get('byteOffset',0)
            dt=posar.DT[a['componentType']];n=a['count']
            arr=np.frombuffer(m.B,dt,n*4,off).reshape(-1,4)     # vista sobre el buffer: se escribe en sitio
            arr[:]=np.array(val,dt)
        hechas.append((nom,hueso))
    if hechas:
        J['buffers'][0]={'byteLength':len(m.B),'uri':'data:application/octet-stream;base64,'+base64.b64encode(bytes(m.B)).decode()}
        json.dump(J,open(path,'w'))
    return hechas
if __name__=='__main__':
    for f in sorted(os.listdir(sys.argv[1])):
        if f.endswith('.gltf.json'):print('rigidos',f,run(os.path.join(sys.argv[1],f)))
