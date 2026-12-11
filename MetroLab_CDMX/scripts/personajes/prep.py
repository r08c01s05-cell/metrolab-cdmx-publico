# Prepara cada personaje para el simulador: clips útiles, texturas a 1024 px (piel, ropa, pelo); el resto lo hace opt.mjs
import json,base64,io,sys,os
from texfix import fix_cloth,recolor_skin,fill_background,SKIN
from PIL import Image
SRC,DST=sys.argv[1],sys.argv[2]
KEEP={'caminar':'Walk','parado':'Idle','sentado':'sentado','sentado_celular':'sentado_celular','tubo':'tubo','celular':'celular',
      'teclear_sentado':'teclear_sentado','telefono':'telefono','explicar':'explicar','contestar':'contestar','apretar':'apretar','revisar':'revisar','teclear_laptop':'teclear_laptop'}
KEEP.update({'Walk':'Walk','Idle':'Idle'})
for _n in ['dedos_%s_%s'%(k,s) for k in ('poste','maleta') for s in ('r','l')]+['dedos_relajados','cara_sorpresa','cara_serio','cara_cansado','cara_feliz','cara_triste','cara_hablar','cuello_izq','cuello_der','cuello_arriba','cuello_abajo','cuello_inclina']:KEEP[_n]=_n
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.gltf.json'): continue
    cid=f[:-10]; J=json.load(open(os.path.join(SRC,f)))
    B=base64.b64decode(J['buffers'][0]['uri'].split(',',1)[1])
    J['animations']=[dict(a,name=KEEP[a['name']]) for a in J['animations'] if a['name'] in KEEP]
    for im in J['images']:
        bv=J['bufferViews'][im.pop('bufferView')]; raw=B[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
        img=Image.open(io.BytesIO(raw)); nm=im.get('name','')
        if 'ropa' in nm and 'nueva' not in nm: img=fill_background(fix_cloth(img),'ropa',grow=4)
        if 'piel' in nm: img=fill_background(img,'piel')
        if 'piel' in nm and cid in SKIN: img=recolor_skin(img,SKIN[cid])
        w,h=img.size; cap=1024 if ('piel' in nm or 'ropa' in nm ) else (1024 if 'mechones' in nm else 512 if 'pelo' in nm else 256); s=min(1,cap/max(w,h)) if 'ojos' not in nm else 1
        if s<1: img=img.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
        out=io.BytesIO()
        if img.mode in ('RGBA','LA') or im.get('mimeType')=='image/png':
            if 'mechones' in nm or nm.endswith('_pelo'): img=img.convert('RGBA').quantize(96,method=Image.FASTOCTREE,dither=Image.NONE)
            img.save(out,'PNG',optimize=True); mt='image/png'
        else:
            img.convert('RGB').save(out,'JPEG',quality=76,optimize=True); mt='image/jpeg'
        im['uri']='data:%s;base64,%s'%(mt,base64.b64encode(out.getvalue()).decode()); im['mimeType']=mt
    json.dump(J,open(os.path.join(DST,cid+'.gltf'),'w'))
    print(cid,[a['name'] for a in J['animations']])
