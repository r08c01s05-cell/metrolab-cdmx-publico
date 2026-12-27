# NM-83A con coches propios hechos a partir de fotografías (316): igual que sync-runtime334 con sufijo 335. linea2-313.js es un script clásico y conserva ?v=313.
from pathlib import Path
import re,subprocess
R=Path(__file__).resolve().parents[1];D=R/'dist';VERSION='335'
changed={Path(p).name for p in subprocess.check_output(['git','diff','HEAD','--relative','--name-only'],cwd=R,text=True).splitlines() if p.startswith('dist/') and p.endswith('.js')}
changed.discard('linea2-313.js')
while True:
 more=set()
 for p in D.glob('*.js'):
  s=p.read_text();n=re.sub(r"(\./([^/'\"]+\.js))(?:\?v=\d+)?(?=['\"])",lambda m:m[1]+'?v='+VERSION if m[2] in changed else m[0],s)
  if n!=s:p.write_text(n);more.add(p.name)
 if more<=changed:break
 changed|=more
p=D/'index.html';s=p.read_text();s=re.sub(r'(src="(?:\./)?([^/"?]+\.js))(?:\?v=\d+)?',lambda m:m[1]+'?v='+VERSION if m[2]in changed else m[0],s);p.write_text(s)
# La subcarpeta alimentacion no cambia en esta revisión, así que no se toca.
print(len(changed),'updated modules')
