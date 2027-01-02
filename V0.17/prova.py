from contatto import Interblocco,nuovo,riscontro
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
import sys
import xml.etree.ElementTree as ET

if not __debug__: raise RuntimeError('Disattivare -O')
reti={n.get('name').lstrip('/'):{x.get('ref')+'.'+x.get('pin') for x in n}
      for n in ET.parse(sys.argv[1]).findall('nets/net')}
for nome,pins in {'IN_J4':'J171.1 K171.11','OUT_J4':'J171.2 K171.14',
    'LOOP':'K171.21 R176.2 R177.1','FB':'J173.5 R175.2 R176.1',
    'GND':'J172.2 J173.2 K171.22 Q172.S R172.2 R174.2 R177.2',
    'VCOIL':'J172.1 D171.1 K171.A1','SW':'D171.2 K171.A2 Q171.D',
    'MID':'Q171.S Q172.D','G0':'R171.2 R172.1 Q171.G','G1':'R173.2 R174.1 Q172.G',
    'REQ':'J173.3 R171.1','WD_OK':'J173.4 R173.1','VREF':'J173.1 R175.1'}.items():
    assert reti[nome]==set(pins.split()),(nome,reti[nome])
for a,b,c in product((.99,1.01),repeat=3):
    for riposo in (True,False):
        r=330*b+(0 if riposo else 1000*c)
        assert riscontro(round(1000*r/(1000*a+r)))==('RIPOSO' if riposo else 'ECCITATO')

def ciclo(path,guasto='',taglio=None):
    k=Interblocco(path)
    for t in range(90):
        if t==taglio:
            k.chiudi()
            break
        fb=570 if 6<=t<32 else 248
        if guasto=='incollato': fb=570
        if guasto=='saldato_in_uso' and t>=32: fb=570
        if guasto=='mancata_presa': fb=248
        if guasto=='rimbalzo' and t in (8,33): fb=248
        if guasto=='caduta' and t==19: fb=248
        if guasto=='filo_aperto' and t==18: fb=1000
        if guasto=='corto' and t==18: fb=0
        req=5<=t<30 or (guasto=='richiesta_fissa' and t>=30)
        zero=not (14<=t<30 and guasto!='mancata_presa' or (guasto=='corrente_residua' and t>=30))
        bobina,arm=k.passo(t+int(guasto=='ritardo' and t>=15),fb,req,
            not(guasto=='termico' and t==18),not(guasto=='watchdog' and t==18),zero)
        assert not arm or (bobina and req and fb==570)
        if k.fase in ('BLOCCO','FINE'):
            assert not bobina and not arm
            break
        if not guasto and taglio is None:
            assert arm==(10<=t<30) and bobina==(5<=t<31)
    return k.fase,t

print('caso,ms,esito,riavvio')
with TemporaryDirectory() as d:
    for g in ('','rimbalzo','incollato','saldato_in_uso','mancata_presa','caduta','filo_aperto',
              'corto','richiesta_fissa','corrente_residua','ritardo','termico','watchdog'):
        p=Path(d)/(g or 'normale')
        nuovo(p)
        esito,t=ciclo(p,g)
        riavvio=Interblocco(p)
        ok=g in ('','rimbalzo')
        assert esito==('FINE' if ok else 'BLOCCO'),(g,esito,t)
        assert riavvio.fase==('VERIFICA' if ok else 'BLOCCO')
        print(f'{g or "normale"},{t},{esito},{riavvio.fase}')
        riavvio.chiudi()
    for i in range(37):
        p=Path(d)/str(i)
        nuovo(p)
        ciclo(p,taglio=i)
        assert Interblocco(p).fase=='BLOCCO'
    p=Path(d)/'assente'
    assert Interblocco(p).fase=='BLOCCO'
    p.write_bytes(b'errore')
    assert Interblocco(p).fase=='BLOCCO'

print('Scenari energetici (mW netti residui)',file=sys.stderr)
for v in (18,24,28,32):
    for i in (5,10,20):
        print(v,i,round((v-2)*(i-.5)*.85-360-60-3.3**2/1.33,2),file=sys.stderr)
