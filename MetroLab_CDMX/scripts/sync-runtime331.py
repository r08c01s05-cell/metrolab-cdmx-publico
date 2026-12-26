# Efectos 312: igual que sync-runtime296 pero con sufijo 331. El módulo nuevo visual-effects312.js conserva ?v=312 (URL única, sin caché previa).
from pathlib import Path
import re,subprocess
R=Path(__file__).resolve().parents[1];D=R/'dist';VERSION='331'
changed={Path(p).name for p in subprocess.check_output(['git','diff','HEAD','--relative','--name-only'],cwd=R,text=True).splitlines() if p.startswith('dist/') and p.endswith('.js')}
changed.discard('visual-effects312.js')
while True:
 more=set()
 for p in D.glob('*.js'):
  s=p.read_text();n=re.sub(r"(\./([^/'\"]+\.js))(?:\?v=\d+)?(?=['\"])",lambda m:m[1]+'?v='+VERSION if m[2] in changed else m[0],s)
  if n!=s:p.write_text(n);more.add(p.name)
 if more<=changed:break
 changed|=more
p=D/'index.html';s=p.read_text();s=re.sub(r'(src="(?:\./)?([^/"?]+\.js))(?:\?v=\d+)?',lambda m:m[1]+'?v='+VERSION if m[2]in changed else m[0],s);p.write_text(s)
# Subcarpeta alimentacion: activar-3d.js carga visor-3d.js de forma diferida.
a=D/'alimentacion'/'activar-3d.js';s=a.read_text();n=re.sub(r"(import\('\./visor-3d\.js)(?:\?v=\d+)?('\))",lambda m:m[1]+'?v='+VERSION+m[2],s)
if n!=s:a.write_text(n)
print(len(changed),'updated modules')
